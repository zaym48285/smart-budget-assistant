"""Checks clean_sentence and choose_category."""
import pytest

from budget_brain.category_model import CATEGORIES, MODEL_FOLDER, choose_category, clean_sentence

model_is_saved = pytest.mark.skipif(not (MODEL_FOLDER / "category_model.joblib").exists(), reason="no trained model yet")


@pytest.mark.parametrize("sentence, cleaned", [
    ("500 ka petrol dalwaya", "amount ka petrol dalwaya"),
    ("Rs.1,500/- ki dawai", "rs amount ki dawai"),
    ("paanch sau ki chai pi", "amount ki chai pi"),
    ("Dhai Hazar ki fees", "amount ki fees"),
    ("de do yaar", "de do yaar"),
])
def test_clean_sentence_replaces_amounts(sentence, cleaned):
    """Amounts in digits or words become the word 'amount'; other words stay."""
    assert clean_sentence(sentence) == cleaned


def test_same_sentence_with_different_amounts_cleans_the_same():
    """The amount does not change what the model sees."""
    assert clean_sentence("500 ka petrol") == clean_sentence("do hazar ka petrol")


@model_is_saved
def test_choose_category_gives_transport_for_petrol():
    """The plan's check: '500 ka petrol dalwaya' is transport."""
    category, confidence, ask_user = choose_category("500 ka petrol dalwaya")
    assert category == "transport"
    assert 0 <= confidence <= 1
    assert ask_user is False


@model_is_saved
def test_choose_category_always_returns_a_known_category():
    """Even nonsense gets one of the eight categories, and a yes/no answer about asking."""
    category, confidence, ask_user = choose_category("xyz qwerty")
    assert category in CATEGORIES
    assert isinstance(ask_user, bool)
