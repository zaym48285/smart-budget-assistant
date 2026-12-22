"""History page: search and filter expenses, edit one, or delete it after confirming."""
from datetime import date

import streamlit as st

from budget_brain.category_model import CATEGORIES
from storage.expense_database import delete_expense, list_expenses, update_expense
from website_pages.common import ask_politely, database, money, rerun_with_message, show_message


def nice_date(spent_on):
    """Shows a saved date such as '2026-12-05' as '05 Dec 2026'."""
    return date.fromisoformat(spent_on).strftime("%d %b %Y")


st.title("History")
st.caption("Find, correct or remove an expense.")
show_message()
expenses = list_expenses(database())
if expenses.empty:
    st.info("No expenses yet. Try: **500 ka petrol dalwaya** on the Add expense page.", icon=":material/lightbulb:")
    st.stop()

search = st.text_input("Search", placeholder="petrol", icon=":material/search:")
month_column, category_column = st.columns(2)
month = month_column.selectbox("Month", ["All months"] + sorted(expenses.spent_on.str[:7].unique(), reverse=True))
categories = category_column.multiselect("Category", CATEGORIES, format_func=str.capitalize, placeholder="All categories")

shown = expenses[expenses.sentence.str.contains(search, case=False, regex=False)]
if month != "All months":
    shown = shown[shown.spent_on.str.startswith(month)]
if categories:
    shown = shown[shown.category.isin(categories)]
if shown.empty:
    ask_politely("Nothing matches. Try another word, or choose All months.")
    st.stop()

st.caption(f"{len(shown)} expenses, {money(shown.amount.sum())} in total")
st.dataframe(shown.assign(spent_on=shown.spent_on.map(nice_date), amount=shown.amount.map(money),
                          category=shown.category.str.capitalize())
             [["spent_on", "amount", "category", "sentence"]], hide_index=True,
             column_config={"spent_on": "Date", "amount": "Amount", "category": "Category", "sentence": "You wrote"})

st.subheader("Edit or delete")
by_id = shown.set_index("id")
expense_id = st.selectbox("Choose an expense", by_id.index, format_func=lambda chosen: (
    f"{nice_date(by_id.spent_on[chosen])} · {money(by_id.amount[chosen])} · {by_id.category[chosen].capitalize()} · "
    f"{by_id.sentence[chosen]}"))
expense = by_id.loc[expense_id]
with st.form(f"edit_{expense_id}"):
    spent_on = st.date_input("Date", value=date.fromisoformat(expense.spent_on), format="DD/MM/YYYY")
    amount = st.number_input("Amount (Rs)", min_value=1, step=50, value=int(expense.amount))
    category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(expense.category), format_func=str.capitalize)
    if st.form_submit_button("Save changes", type="primary", icon=":material/check:"):
        update_expense(database(), int(expense_id), spent_on, amount, category)
        rerun_with_message("Changes saved.")

if st.session_state.get("confirm_delete") != expense_id:
    if st.button("Delete this expense", icon=":material/delete:"):
        st.session_state.confirm_delete = expense_id
        st.rerun()
else:
    ask_politely(f"Delete {money(expense.amount)} for {expense.category}? This cannot be undone.")
    yes_column, no_column = st.columns(2)
    if yes_column.button("Yes, delete", type="primary", width="stretch"):
        delete_expense(database(), int(expense_id))
        del st.session_state.confirm_delete
        rerun_with_message("Expense deleted.")
    if no_column.button("Cancel", width="stretch"):
        del st.session_state.confirm_delete
        st.rerun()
