"""Chooses one of eight categories for an expense sentence, such as transport for "500 ka petrol dalwaya"."""
import json
from functools import lru_cache
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

from budget_brain.amount_finder import find_candidates, split_into_tokens

CATEGORIES = ["food", "transport", "bills", "rent", "shopping", "health", "education", "other"]
AMOUNT_WORD = "amount"
MODEL_FOLDER = Path(__file__).resolve().parent.parent / "trained_models"


def clean_sentence(sentence):
    """Lowercases a sentence and replaces every amount, in digits or words, with the word 'amount'."""
    tokens = split_into_tokens(sentence)
    for _, start, end in reversed(find_candidates(tokens, use_number_words=True)):
        tokens[start:end] = [AMOUNT_WORD]
    return " ".join(tokens)


def make_model(model_type, ngram_range, strength):
    """Builds an untrained model: character TF-IDF, then Logistic Regression (strength = C) or Naive Bayes (strength = alpha)."""
    features = TfidfVectorizer(analyzer="char_wb", ngram_range=tuple(ngram_range), sublinear_tf=True)
    if model_type == "logistic_regression":
        return make_pipeline(features, LogisticRegression(C=strength, max_iter=2000))
    return make_pipeline(features, MultinomialNB(alpha=strength))


@lru_cache(maxsize=1)
def load_category_model():
    """Loads the saved model and its details file, once."""
    model = joblib.load(MODEL_FOLDER / "category_model.joblib")
    details = json.loads((MODEL_FOLDER / "category_model_details.json").read_text(encoding="utf-8"))
    return model, details


def choose_category(sentence):
    """Returns the category, the confidence (0 to 1) and whether the app should ask the user to choose."""
    model, details = load_category_model()
    probabilities = model.predict_proba([clean_sentence(sentence)])[0]
    best = probabilities.argmax()
    confidence = float(probabilities[best])
    return str(model.classes_[best]), confidence, confidence < details["confidence_level"]
