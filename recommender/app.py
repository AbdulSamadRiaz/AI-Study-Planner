from pathlib import Path
from backend.graph_engine import StudyGraphEngine

COURSE_FILE = Path(__file__).resolve().parent.parent / "quizzes and vview queue" / "sample_course.json"


def build_engine(course_path: Path = COURSE_FILE) -> StudyGraphEngine:
    return StudyGraphEngine.from_json(course_path)


def run_cli_demo() -> None:
    engine = build_engine()

    print("=== Valid Topological Order ===")
    order = engine.topological_sort()
    print(" -> ".join(f"{tid} ({engine.topics[tid].name})" for tid in order))

    print("\n=== Top Recommended Topics Now ===")
    for rec in engine.recommend_next_topics(top_k=3):
        print(rec)

    print("\n=== Simulating Quiz on T2 (SQL Joins) = 0.88 ===")
    engine.record_quiz("T2", score=0.88, days_since_review=0)

    print("\n=== Updated Recommendations ===")
    for rec in engine.recommend_next_topics(top_k=3):
        print(rec)


if __name__ == "__main__":
    run_cli_demo()