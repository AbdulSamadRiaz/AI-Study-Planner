from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class QuizQuestion:
    q: str
    options: List[str]
    answer: str


@dataclass
class Topic:
    id: str
    name: str
    difficulty: float = 0.5
    quiz_history: List[float] = field(default_factory=list)
    days_since_review: int = 0
    mastery: float = 0.0
    questions: List[QuizQuestion] = field(default_factory=list)
    last_score: Optional[float] = None


@dataclass
class PrerequisiteEdge:
    prereq_id: str
    target_id: str