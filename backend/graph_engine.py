import heapq
import json
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Set

from backend.models import QuizQuestion, Topic
from recommender.mastery_model import StudentMasteryModel


class StudyGraphEngine:
    def __init__(
        self,
        mastery_threshold: float = 0.80,
        pass_threshold: float = 0.60,
        final_exam_unlock_avg: float = 0.80,
        final_exam_pass_score: float = 0.65,
        mastery_model: StudentMasteryModel | None = None,
    ):
        self.topics: Dict[str, Topic] = {}
        self.adj: Dict[str, List[str]] = defaultdict(list)
        self.prereqs: Dict[str, Set[str]] = defaultdict(set)
        self.mastery_threshold = mastery_threshold
        self.pass_threshold = pass_threshold
        self.final_exam_unlock_avg = final_exam_unlock_avg
        self.final_exam_pass_score = final_exam_pass_score
        self.mastery_model = mastery_model or StudentMasteryModel()

    def add_topic(self, topic: Topic) -> None:
        if topic.last_score is None and topic.quiz_history:
            topic.last_score = topic.quiz_history[-1]
        topic.mastery = self.mastery_model.predict_mastery(topic)
        self.topics[topic.id] = topic

    def add_prerequisite(self, prereq_id: str, target_id: str) -> None:
        if prereq_id not in self.topics or target_id not in self.topics:
            raise ValueError(f"Unknown topic in edge: {prereq_id} -> {target_id}")
        if target_id not in self.adj[prereq_id]:
            self.adj[prereq_id].append(target_id)
        self.prereqs[target_id].add(prereq_id)

    def refresh_mastery(self) -> None:
        for topic in self.topics.values():
            topic.mastery = self.mastery_model.predict_mastery(topic)

    def is_eligible_for_next(self, topic_id: str) -> bool:
        """Returns True if the student scored >= pass_threshold (60%) on the topic."""
        topic = self.topics[topic_id]
        return topic.last_score is not None and topic.last_score >= self.pass_threshold

    def overall_topic_average(self) -> float:
        """Average latest score across all topics in the course (0.0 to 1.0)."""
        if not self.topics:
            return 0.0
        scores = [t.last_score if t.last_score is not None else 0.0 for t in self.topics.values()]
        return sum(scores) / len(scores)

    def all_topics_attempted(self) -> bool:
        return bool(self.topics) and all(t.last_score is not None for t in self.topics.values())

    def is_final_paper_scheduled(self) -> bool:
        """Scheduled once all topics are attempted and overall score across all topics is >= 80%."""
        return self.all_topics_attempted() and self.overall_topic_average() >= self.final_exam_unlock_avg

    def build_final_paper_questions(self, questions_per_topic: int = 2) -> List[dict]:
        """Selects 2 MCQs from each of the 5 topics to build a 10-MCQ final paper."""
        paper: List[dict] = []
        topo_order = self.topological_sort()
        for tid in topo_order:
            topic = self.topics[tid]
            selected = topic.questions[:questions_per_topic]
            for q_item in selected:
                paper.append(
                    {
                        "topic_id": topic.id,
                        "topic_name": topic.name,
                        "q": q_item.q,
                        "options": q_item.options,
                        "answer": q_item.answer,
                    }
                )
        return paper

    def topological_sort(self) -> List[str]:
        """Returns a valid learning order using Kahn's algorithm; raises if cyclic."""
        in_degree = {tid: len(self.prereqs[tid]) for tid in self.topics}
        ready = [tid for tid, deg in in_degree.items() if deg == 0]
        order: List[str] = []

        while ready:
            current = ready.pop(0)
            order.append(current)
            for nxt in self.adj[current]:
                in_degree[nxt] -= 1
                if in_degree[nxt] == 0:
                    ready.append(nxt)

        if len(order) != len(self.topics):
            raise ValueError("Cycle detected: course graph must be a DAG.")
        return order

    def record_quiz(self, topic_id: str, score: float, days_since_review: int = 0) -> Topic:
        if topic_id not in self.topics:
            raise KeyError(f"Topic not found: {topic_id}")
        topic = self.topics[topic_id]
        clamped = max(0.0, min(1.0, score))
        topic.last_score = clamped
        topic.quiz_history.append(clamped)
        topic.days_since_review = max(0, days_since_review)
        topic.mastery = self.mastery_model.predict_mastery(topic)
        return topic

    def _priority_key(self, topic_id: str) -> float:
        topic = self.topics[topic_id]
        mastery_gap = 1.0 - topic.mastery
        downstream_boost = len(self.adj[topic_id]) * 0.15
        started_boost = 0.1 if topic.quiz_history else 0.0
        retry_boost = 0.2 if (topic.last_score is not None and topic.last_score < self.pass_threshold) else 0.0
        score = 0.65 * mastery_gap + downstream_boost + started_boost + retry_boost
        return -round(score, 4)

    def recommend_next_topics(self, top_k: int = 3) -> List[dict]:
        """Recommends unlocked topics that are not yet mastered, ordered by priority queue."""
        self.refresh_mastery()

        unmet_counts = {
            tid: sum(
                1
                for p_id in self.prereqs[tid]
                if not self.is_eligible_for_next(p_id)
            )
            for tid in self.topics
        }

        pq: List[tuple[float, str]] = []
        for tid, topic in self.topics.items():
            if unmet_counts[tid] == 0 and topic.mastery < self.mastery_threshold:
                heapq.heappush(pq, (self._priority_key(tid), tid))

        recommendations: List[dict] = []
        while pq and len(recommendations) < top_k:
            neg_score, tid = heapq.heappop(pq)
            topic = self.topics[tid]
            recommendations.append(
                {
                    "topic_id": topic.id,
                    "name": topic.name,
                    "last_score": topic.last_score,
                    "mastery": topic.mastery,
                    "priority_score": -neg_score,
                    "unlocks": [self.topics[n].name for n in self.adj[tid]],
                }
            )
        return recommendations

    def get_topic_statuses(self) -> List[dict]:
        self.refresh_mastery()
        topo_order = self.topological_sort()
        ranks = {tid: idx + 1 for idx, tid in enumerate(topo_order)}
        rows: List[dict] = []

        for tid in topo_order:
            topic = self.topics[tid]
            unmet = [
                f"{self.topics[p].name} (<60%)"
                for p in self.prereqs[tid]
                if not self.is_eligible_for_next(p)
            ]
            if unmet:
                status = "Locked"
            elif topic.mastery >= self.mastery_threshold:
                status = "Mastered"
            elif self.is_eligible_for_next(tid):
                status = "Eligible (Next Unlocked)"
            else:
                status = "Unlocked (Score >=60%)"

            rows.append(
                {
                    "topo_order": ranks[tid],
                    "id": topic.id,
                    "name": topic.name,
                    "status": status,
                    "last_score": f"{int(topic.last_score * 100)}%" if topic.last_score is not None else "Not taken",
                    "mastery": topic.mastery,
                    "difficulty": topic.difficulty,
                    "waiting_on": unmet,
                }
            )
        return rows

    @classmethod
    def from_json(cls, json_path: str | Path) -> "StudyGraphEngine":
        data = json.loads(Path(json_path).read_text(encoding="utf-8"))
        engine = cls(
            mastery_threshold=float(data.get("mastery_threshold", 0.8)),
            pass_threshold=float(data.get("pass_threshold", 0.6)),
        )

        for item in data.get("topics", []):
            questions = [
                QuizQuestion(
                    q=q_item["q"],
                    options=list(q_item["options"]),
                    answer=q_item["answer"],
                )
                for q_item in item.get("questions", [])
            ]
            engine.add_topic(
                Topic(
                    id=item["id"],
                    name=item["name"],
                    difficulty=float(item.get("difficulty", 0.5)),
                    quiz_history=[float(x) for x in item.get("quiz_history", [])],
                    days_since_review=int(item.get("days_since_review", 0)),
                    questions=questions,
                )
            )

        for prereq_id, target_id in data.get("prerequisites", []):
            engine.add_prerequisite(prereq_id, target_id)

        engine.topological_sort()
        return engine