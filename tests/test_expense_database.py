"""Checks saving, editing and deleting expenses, budgets, and fixed costs that are never counted twice."""
from datetime import date

import pandas as pd
import pytest

from storage.expense_database import (add_expense, add_fixed_cost, add_sample_data, delete_expense, delete_fixed_cost,
                                      fixed_costs_for_month, get_monthly_budget, list_expenses, month_numbers,
                                      open_database, set_monthly_budget, update_expense)

MONTH = "2026-12"


@pytest.fixture
def database():
    """A fresh database kept in memory only."""
    return open_database(":memory:")


def test_saving_keeps_sentence_model_category_and_correction(database):
    """A saved expense keeps the original sentence, the model's category and whether the user changed it."""
    add_expense(database, date(2026, 12, 3), 500, "transport", "500 ka petrol dalwaya", "transport")
    add_expense(database, date(2026, 12, 4), 300, "food", "chai 300", "other")
    saved = list_expenses(database).set_index("sentence")
    assert saved.loc["500 ka petrol dalwaya", "amount"] == 500
    assert saved.loc["500 ka petrol dalwaya", "corrected"] == 0
    assert saved.loc["chai 300", "model_category"] == "other"
    assert saved.loc["chai 300", "corrected"] == 1


def test_editing_changes_amount_category_and_correction(database):
    """Editing changes the expense and updates whether it differs from the model's choice."""
    expense_id = add_expense(database, date(2026, 12, 3), 500, "transport", "500 ka petrol", "transport")
    update_expense(database, expense_id, date(2026, 12, 5), 700, "other")
    edited = list_expenses(database).iloc[0]
    assert (edited.spent_on, edited.amount, edited.category, edited.corrected) == ("2026-12-05", 700, "other", 1)


def test_deleting_removes_the_expense(database):
    """A deleted expense is gone."""
    expense_id = add_expense(database, date(2026, 12, 3), 500, "food", "lunch 500", "food")
    delete_expense(database, expense_id)
    assert list_expenses(database).empty


def test_listing_one_month(database):
    """Only the chosen month's expenses are listed."""
    add_expense(database, date(2026, 11, 30), 100, "food", "chai", "food")
    add_expense(database, date(2026, 12, 1), 200, "food", "lunch", "food")
    assert list_expenses(database, MONTH).amount.tolist() == [200]


def test_budget_carries_over_to_later_months(database):
    """A month without its own budget uses the latest earlier one."""
    assert get_monthly_budget(database, MONTH) is None
    set_monthly_budget(database, "2026-11", 40000)
    assert get_monthly_budget(database, MONTH) == 40000
    set_monthly_budget(database, MONTH, 45000)
    assert get_monthly_budget(database, MONTH) == 45000


def test_matching_rent_marks_fixed_cost_paid_and_is_not_counted_twice(database):
    """Paying rent marks the fixed cost paid, so it leaves 'still due' and is counted once."""
    add_fixed_cost(database, "Hostel rent", "rent", 15000, 1)
    assert month_numbers(database, MONTH)["fixed_costs_still_due"] == 15000
    add_expense(database, date(2026, 12, 1), 15000, "rent", "kiraya 15000", "rent")
    numbers = month_numbers(database, MONTH)
    assert fixed_costs_for_month(database, MONTH).paid.tolist() == [True]
    assert (numbers["fixed_costs_paid"], numbers["fixed_costs_still_due"], numbers["spent"]) == (15000, 0, 15000)


def test_fixed_cost_is_paid_only_once_per_month(database):
    """A second rent payment in the same month does not pay the same fixed cost again."""
    add_fixed_cost(database, "Hostel rent", "rent", 15000, 1)
    add_expense(database, date(2026, 12, 1), 15000, "rent", "kiraya", "rent")
    second_id = add_expense(database, date(2026, 12, 2), 15000, "rent", "kiraya again", "rent")
    assert pd.isna(list_expenses(database).set_index("id").loc[second_id, "fixed_cost_id"])


def test_bill_matches_the_closest_fixed_cost_only(database):
    """A bill pays the fixed cost with the nearest amount; very different amounts match nothing."""
    add_fixed_cost(database, "Electricity", "bills", 3000, 10)
    internet_id = add_fixed_cost(database, "Internet", "bills", 2000, 15)
    add_expense(database, date(2026, 12, 15), 2100, "bills", "internet bill 2100", "bills")
    add_expense(database, date(2026, 12, 16), 9000, "bills", "gas cylinder 9000", "bills")
    paid = fixed_costs_for_month(database, MONTH).set_index("id").paid
    assert paid[internet_id] and paid.sum() == 1


def test_fixed_cost_is_paid_again_next_month(database):
    """Paid in November does not mean paid in December."""
    add_fixed_cost(database, "Hostel rent", "rent", 15000, 1)
    add_expense(database, date(2026, 11, 1), 15000, "rent", "kiraya", "rent")
    assert fixed_costs_for_month(database, MONTH).paid.tolist() == [False]


def test_deleting_or_editing_the_payment_makes_the_fixed_cost_unpaid(database):
    """Deleting the payment, or changing it to another category, makes the fixed cost due again."""
    add_fixed_cost(database, "Hostel rent", "rent", 15000, 1)
    expense_id = add_expense(database, date(2026, 12, 1), 15000, "rent", "kiraya", "rent")
    update_expense(database, expense_id, date(2026, 12, 1), 15000, "shopping")
    assert fixed_costs_for_month(database, MONTH).paid.tolist() == [False]
    update_expense(database, expense_id, date(2026, 12, 1), 15000, "rent")
    delete_expense(database, expense_id)
    assert month_numbers(database, MONTH)["fixed_costs_still_due"] == 15000


def test_deleting_a_fixed_cost_keeps_its_payment(database):
    """Removing a fixed cost keeps the expense that paid it."""
    fixed_cost_id = add_fixed_cost(database, "Hostel rent", "rent", 15000, 1)
    add_expense(database, date(2026, 12, 1), 15000, "rent", "kiraya", "rent")
    delete_fixed_cost(database, fixed_cost_id)
    assert len(list_expenses(database)) == 1 and fixed_costs_for_month(database, MONTH).empty


def test_month_numbers_split_everyday_and_fixed_spending(database):
    """Everyday spending per day leaves out rent and bills; the total includes them."""
    add_expense(database, date(2026, 12, 1), 15000, "rent", "kiraya", "rent")
    add_expense(database, date(2026, 12, 2), 300, "food", "lunch", "food")
    numbers = month_numbers(database, MONTH)
    assert numbers["days_in_month"] == 31 and numbers["spent"] == 15300
    assert numbers["everyday_spending_by_day"][:3] == [0, 300, 0]
    assert numbers["spending_by_day"][:3] == [15000, 300, 0]


def test_sample_data_pays_its_fixed_costs(database):
    """Demo sample data stays up to today and pays rent and bills that are already due."""
    add_sample_data(database, date(2026, 12, 20))
    numbers = month_numbers(database, MONTH)
    assert list_expenses(database).spent_on.max() <= "2026-12-20"
    assert numbers["budget"] == 45000 and numbers["fixed_costs_still_due"] == 0
