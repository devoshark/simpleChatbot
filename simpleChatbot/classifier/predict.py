import json
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from config import MIN_INTENT_CONFIDENCE


@lru_cache(maxsize=1)
def get_classifier():
    """Entraîne le classificateur au premier appel (quelques millisecondes)."""
    path = Path(__file__).with_name("intents.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    model = make_pipeline(
        TfidfVectorizer(strip_accents="unicode", ngram_range=(1, 2)),
        LogisticRegression(max_iter=1500, class_weight="balanced"),
    )
    model.fit([d["text"] for d in data], [d["intent"] for d in data])
    return model


def predict_intent(text):
    model = get_classifier()
    probabilities = model.predict_proba([text])[0]
    best = probabilities.argmax()
    intent = str(model.classes_[best])
    confidence = float(probabilities[best])
    if confidence < MIN_INTENT_CONFIDENCE:
        intent = "unknown"
    return {"intent": intent, "confidence": confidence}
