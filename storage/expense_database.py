"""Saves expenses, monthly budgets and fixed costs in SQLite, and adds them up for a month."""
import calendar
import sqlite3
from pathlib import Path

import pandas as pd

DATABASE_FILE = Path(__file__).resolve().parent.parent / "private_data" / "expenses.db"
FIXED_COST_CATEGORIES = ["rent", "bills"]
MATCH_TOLERANCE = 0.25   # a rent or bill expense pays a fixed cost if the amounts differ by at most 25%

TABLES = """
CREATE TABLE IF NOT EXISTS fixed_costs (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, amount INTEGER NOT NULL, due_day INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS monthly_budgets (month TEXT PRIMARY KEY, amount INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY, spent_on TEXT NOT NULL, amount INTEGER NOT NULL, category TEXT NOT NULL,
    sentence TEXT NOT NULL, model_category TEXT, corrected INTEGER NOT NULL DEFAULT 0,
    fixed_cost_id INTEGER REFERENCES fixed_costs(id) ON DELETE SET NULL);
"""

SAMPLE_FIXED_COSTS = [("Hostel rent", "rent", 15000, 1), ("Electricity", "bills", 3000, 10), ("Internet", "bills", 2000, 15)]
SAMPLE_EXPENSES = [(1, 15000, "rent", "hostel ka kiraya 15000 diya"), (2, 1500, "transport", "petrol dalwaya 1,500 ka"),
                   (3, 1200, "education", "notes aur photocopy 1200"), (5, 2000, "bills", "internet bill 2,000"),
                   (6, 2500, "shopping", "naye jootay liye dhai hazar ke"), (9, 800, "health", "dawai li 800 ki"),
                   (11, 3100, "bills", "bijli ka bill 3100 aaya"), (14, 1800, "other", "dost ko gift 1,800 ka")]
SAMPLE_DAILY_EXPENSES = [(450, "food", "lunch pe 450 lag gaye"), (250, "transport", "rickshaw 250 ka"),
                         (120, "food", "chai samosay 120"), (600, "food", "dinner 600 ka")]


def open_database(path=DATABASE_FILE):
    """Opens (and creates if needed) the database; ':memory:' gives one that is never written to a file."""
    if path != ":memory:":
        Path(path).parent.mkdir(exist_ok=True)
    connection = sqlite3.connect(path, check_same_thread=False)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(TABLES)
    return connection


def find_matching_fixed_cost(connection, expense_id):
    """Returns the id of the unpaid fixed cost that this rent or bill expense pays, or None."""
    spent_on, amount, category = connection.execute(
        "SELECT spent_on, amount, category FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    if category not in FIXED_COST_CATEGORIES:
        return None
    unpaid = connection.execute("""
        SELECT id, amount FROM fixed_costs WHERE category = ? AND id NOT IN (
            SELECT fixed_cost_id FROM expenses
            WHERE fixed_cost_id IS NOT NULL AND substr(spent_on, 1, 7) = ? AND id != ?)""",
        (category, spent_on[:7], expense_id)).fetchall()
    close = [(abs(cost - amount), cost_id) for cost_id, cost in unpaid if abs(cost - amount) <= MATCH_TOLERANCE * cost]
    return min(close)[1] if close else None


def link_fixed_cost(connection, expense_id):
    """Marks the matching fixed cost as paid by this expense, so it is never counted twice."""
    connection.execute("UPDATE expenses SET fixed_cost_id = ? WHERE id = ?",
                       (find_matching_fixed_cost(connection, expense_id), expense_id))


def add_expense(connection, spent_on, amount, category, sentence, model_category):
    """Saves a confirmed expense, notes whether the user changed the model's category, and returns its id."""
    cursor = connection.execute(
        "INSERT INTO expenses (spent_on, amount, category, sentence, model_category, corrected) VALUES (?, ?, ?, ?, ?, ?)",
        (str(spent_on), int(amount), category, sentence, model_category, int(category != model_category)))
    link_fixed_cost(connection, cursor.lastrowid)
    connection.commit()
    return cursor.lastrowid


def update_expense(connection, expense_id, spent_on, amount, category):
    """Changes an expense's date, amount or category, and checks again which fixed cost it pays."""
    connection.execute(
        "UPDATE expenses SET spent_on = ?, amount = ?, category = ?, corrected = (? IS NOT model_category) WHERE id = ?",
        (str(spent_on), int(amount), category, category, expense_id))
    link_fixed_cost(connection, expense_id)
    connection.commit()


def delete_expense(connection, expense_id):
    """Deletes one expense; a fixed cost it paid becomes unpaid again."""
    connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    connection.commit()


def list_expenses(connection, month=None):
    """Returns all expenses, or one month's ('2026-12'), newest first."""
    return pd.read_sql("SELECT * FROM expenses WHERE ? IS NULL OR substr(spent_on, 1, 7) = ? ORDER BY spent_on DESC, id DESC",
                       connection, params=(month, month))


def set_monthly_budget(connection, month, amount):
    """Saves the budget for a month such as '2026-12'."""
    connection.execute("INSERT OR REPLACE INTO monthly_budgets (month, amount) VALUES (?, ?)", (month, int(amount)))
    connection.commit()


def get_monthly_budget(connection, month):
    """Returns the month's budget, or the latest earlier one, or None if no budget was ever set."""
    row = connection.execute("SELECT amount FROM monthly_budgets WHERE month <= ? ORDER BY month DESC LIMIT 1", (month,)).fetchone()
    return row[0] if row else None


def add_fixed_cost(connection, name, category, amount, due_day):
    """Saves a rent or bill paid every month, and returns its id."""
    cursor = connection.execute("INSERT INTO fixed_costs (name, category, amount, due_day) VALUES (?, ?, ?, ?)",
                                (name, category, int(amount), int(due_day)))
    connection.commit()
    return cursor.lastrowid


def delete_fixed_cost(connection, fixed_cost_id):
    """Deletes a fixed cost; expenses that paid it stay."""
    connection.execute("DELETE FROM fixed_costs WHERE id = ?", (fixed_cost_id,))
    connection.commit()


def fixed_costs_for_month(connection, month):
    """Returns every fixed cost with 'paid' showing whether an expense paid it in this month."""
    return pd.read_sql("""
        SELECT id, name, category, amount, due_day, id IN (
            SELECT fixed_cost_id FROM expenses WHERE fixed_cost_id IS NOT NULL AND substr(spent_on, 1, 7) = ?) AS paid
        FROM fixed_costs ORDER BY due_day""", connection, params=(month,)).astype({"paid": bool})


def daily_totals(expenses, days_in_month):
    """Returns the amount spent on each day of the month, as a list."""
    days = expenses.spent_on.str[8:10].astype(int)
    return [int(amount) for amount in expenses.amount.groupby(days).sum().reindex(range(1, days_in_month + 1), fill_value=0)]


def month_numbers(connection, month):
    """Adds up one month: budget, spending, spending per day and category, and fixed costs paid and still due."""
    expenses = list_expenses(connection, month)
    days_in_month = calendar.monthrange(int(month[:4]), int(month[5:7]))[1]
    is_fixed = expenses.category.isin(FIXED_COST_CATEGORIES)
    fixed_costs = fixed_costs_for_month(connection, month)
    return {
        "budget": get_monthly_budget(connection, month),
        "days_in_month": days_in_month,
        "spent": int(expenses.amount.sum()),
        "spending_by_day": daily_totals(expenses, days_in_month),
        "everyday_spending_by_day": daily_totals(expenses[~is_fixed], days_in_month),
        "fixed_costs_paid": int(expenses[is_fixed].amount.sum()),
        "fixed_costs_still_due": int(fixed_costs[~fixed_costs.paid].amount.sum()),
        "by_category": expenses.groupby("category").amount.sum().sort_values(ascending=False),
    }


def add_sample_data(connection, today):
    """Fills a database with a believable month of student spending up to today, for demo mode."""
    set_monthly_budget(connection, today.strftime("%Y-%m"), 45000)
    for fixed_cost in SAMPLE_FIXED_COSTS:
        add_fixed_cost(connection, *fixed_cost)
    for day, amount, category, sentence in SAMPLE_EXPENSES:
        if day <= today.day:
            add_expense(connection, today.replace(day=day), amount, category, sentence, category)
    for day in range(1, today.day + 1):
        amount, category, sentence = SAMPLE_DAILY_EXPENSES[day % len(SAMPLE_DAILY_EXPENSES)]
        add_expense(connection, today.replace(day=day), amount, category, sentence, category)
