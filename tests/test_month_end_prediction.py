"""Checks each rule of predict_month_end."""
import pytest

from budget_brain import month_end_prediction
from budget_brain.month_end_prediction import (MODEL_FOLDER, NOT_ENOUGH_INFORMATION, budget_status,
                                               predict_month_end, prediction_inputs)


class FixedModel:
    """A pretend model that always predicts the same number, so results are easy to check by hand."""

    def __init__(self, value):
        self.value = value

    def predict(self, inputs):
        """Returns the same value for every row."""
        import numpy
        return numpy.full(len(inputs), float(self.value))


@pytest.fixture
def model_predicting(monkeypatch):
    """Replaces the saved model with a pretend one that predicts the given amount per remaining day."""
    def use(value):
        monkeypatch.setattr(month_end_prediction, "load_month_end_model",
                            lambda: (FixedModel(value), {"target_form": "per_remaining_day"}))
    return use


def test_inputs_use_the_last_7_days():
    """Inputs are the day, everyday spending so far, and the average of the last 7 days only."""
    assert prediction_inputs(10, [100] * 3 + [200] * 7) == [10, 1700, 200]


@pytest.mark.parametrize("day", [1, 2, 3, 4])
def test_before_day_5_there_is_not_enough_information(day):
    """Days 1 to 4 give no prediction."""
    result = predict_month_end(day, 30, [500] * day, 15000, 3000, 40000)
    assert result == {"status": NOT_ENOUGH_INFORMATION, "predicted_total": None, "left_or_over": None}


def test_total_is_spent_plus_fixed_still_due_plus_rest(model_predicting):
    """Day 10 of 30: 1,000 everyday + 5,000 fixed paid + 2,000 fixed due + 20 days x 100 = 10,000."""
    model_predicting(100)
    result = predict_month_end(10, 30, [100] * 10, 5000, 2000, 20000)
    assert result["predicted_total"] == 10000
    assert result["left_or_over"] == 10000


@pytest.mark.parametrize("days_in_month, expected_total", [(28, 1000 + 18 * 100), (29, 1000 + 19 * 100),
                                                           (30, 1000 + 20 * 100), (31, 1000 + 21 * 100)])
def test_months_of_28_to_31_days(model_predicting, days_in_month, expected_total):
    """The days left depend on the month length."""
    model_predicting(100)
    assert predict_month_end(10, days_in_month, [100] * 10, 0, 0, 50000)["predicted_total"] == expected_total


@pytest.mark.parametrize("day, days_in_month", [(10, 27), (10, 32), (0, 30), (31, 30)])
def test_impossible_days_are_refused(day, days_in_month):
    """Month lengths outside 28 to 31, or days outside the month, raise an error."""
    with pytest.raises(ValueError):
        predict_month_end(day, days_in_month, [100] * 31, 0, 0, 50000)


def test_never_less_than_already_spent(model_predicting):
    """Even if the model predicts negative spending, the total is at least what was already spent."""
    model_predicting(-5000)
    result = predict_month_end(10, 30, [300] * 10, 12000, 0, 50000)
    assert result["predicted_total"] == 3000 + 12000


def test_last_day_adds_nothing_more(model_predicting):
    """On the last day the total is exactly what was spent."""
    model_predicting(999)
    assert predict_month_end(30, 30, [100] * 30, 1000, 0, 50000)["predicted_total"] == 4000


@pytest.mark.parametrize("predicted_total, status", [(8000, "safe"), (9000, "safe"), (9500, "close to budget"),
                                                     (10000, "close to budget"), (10001, "likely to go over")])
def test_status_levels(predicted_total, status):
    """Up to 90% of the budget is safe, up to 100% is close, above is likely to go over."""
    assert budget_status(predicted_total, 10000) == status


@pytest.mark.skipif(not (MODEL_FOLDER / "month_end_model.joblib").exists(), reason="no trained model yet")
def test_saved_model_gives_a_sensible_prediction():
    """The real saved model predicts more than spent so far, and over budget for a big spender."""
    result = predict_month_end(10, 30, [2000] * 10, 15000, 3000, 30000)
    assert result["predicted_total"] > 20000 + 15000 + 3000
    assert result["status"] == "likely to go over"
