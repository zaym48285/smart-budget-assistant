"""Predicts total spending at the end of the month and warns before the budget is crossed."""
import json
from functools import lru_cache
from pathlib import Path

import joblib

FIRST_PREDICTION_DAY = 5
CLOSE_TO_BUDGET_SHARE = 0.9   # a predicted total above 90% of the budget is "close to budget"
NOT_ENOUGH_INFORMATION = "not enough information yet"
MODEL_FOLDER = Path(__file__).resolve().parent.parent / "trained_models"


def check_month(day, days_in_month, everyday_spending_by_day):
    """Stops with a clear error if the day, month length or daily spending list does not make sense."""
    if not 28 <= days_in_month <= 31:
        raise ValueError("A month has 28 to 31 days.")
    if not 1 <= day <= days_in_month:
        raise ValueError("The day must be inside the month.")
    if len(everyday_spending_by_day) < day:
        raise ValueError("Give everyday spending for every day up to today.")


def prediction_inputs(day, everyday_spending_by_day):
    """Returns the model inputs: day of month, everyday spending so far, and average daily everyday spending in the last 7 days."""
    last_7_days = everyday_spending_by_day[max(0, day - 7):day]
    return [day, sum(everyday_spending_by_day[:day]), sum(last_7_days) / len(last_7_days)]


def remaining_everyday(model, target_form, inputs, days_left):
    """Predicts everyday spending for the rest of the month for one or more rows; never below zero, zero on the last day."""
    prediction = model.predict(inputs)
    if target_form == "per_remaining_day":
        prediction = prediction * days_left
    return prediction.clip(min=0) * (days_left > 0)


def budget_status(predicted_total, monthly_budget):
    """Says whether the predicted total is safe, close to budget, or likely to go over."""
    if predicted_total > monthly_budget:
        return "likely to go over"
    return "close to budget" if predicted_total > CLOSE_TO_BUDGET_SHARE * monthly_budget else "safe"


@lru_cache(maxsize=1)
def load_month_end_model():
    """Loads the saved model and its details file, once."""
    model = joblib.load(MODEL_FOLDER / "month_end_model.joblib")
    details = json.loads((MODEL_FOLDER / "month_end_model_details.json").read_text(encoding="utf-8"))
    return model, details


def predict_month_end(day, days_in_month, everyday_spending_by_day, fixed_costs_paid, fixed_costs_still_due, monthly_budget):
    """Returns the predicted month-end total, the amount left (negative means over) and a status."""
    check_month(day, days_in_month, everyday_spending_by_day)
    if day < FIRST_PREDICTION_DAY:
        return {"status": NOT_ENOUGH_INFORMATION, "predicted_total": None, "left_or_over": None}
    model, details = load_month_end_model()
    inputs = prediction_inputs(day, everyday_spending_by_day)
    spent_so_far = inputs[1] + fixed_costs_paid
    rest_of_month = remaining_everyday(model, details["target_form"], [inputs], days_in_month - day)[0]
    predicted_total = round(max(spent_so_far, spent_so_far + fixed_costs_still_due + rest_of_month))
    return {"status": budget_status(predicted_total, monthly_budget), "predicted_total": predicted_total,
            "left_or_over": monthly_budget - predicted_total}
