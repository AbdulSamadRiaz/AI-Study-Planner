import math
from backend.models import Topic


class StudentMasteryModel:
    """Estimates topic mastery from quiz history, difficulty, and review recency."""

    def __init__(self, ema_alpha: float = 0.6, decay_rate: float = 0.08):
        self.ema_alpha = ema_alpha
        self.decay_rate = decay_rate

    def predict_mastery(self, topic: Topic) -> float:
        if not topic.quiz_history:
            return 0.0

        ema_score = topic.quiz_history[0]
        for score in topic.quiz_history[1:]:
            ema_score = self.ema_alpha * score + (1.0 - self.ema_alpha) * ema_score

        difficulty_cutoff = 0.3 + 0.2 * topic.difficulty
        logit = 4.0 * (ema_score - difficulty_cutoff)
        base_mastery = 1.0 / (1.0 + math.exp(-logit))

        retention = math.exp(-self.decay_rate * max(0, topic.days_since_review))
        return round(base_mastery * retention, 4)