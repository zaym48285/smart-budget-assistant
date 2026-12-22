"""Settings page: monthly budget, fixed costs with due dates, and download my data."""
from datetime import date

import streamlit as st

from storage.expense_database import (FIXED_COST_CATEGORIES, add_fixed_cost, delete_fixed_cost, fixed_costs_for_month,
                                      get_monthly_budget, list_expenses, set_monthly_budget)
from website_pages.common import database, money, rerun_with_message, show_message

today = date.today()
month = today.strftime("%Y-%m")
st.title("Settings")
show_message()

st.subheader("Monthly budget")
with st.form("budget"):
    budget = st.number_input(f"Budget for {today:%B %Y} (Rs)", min_value=0, step=1000,
                             value=get_monthly_budget(database(), month) or 0)
    if st.form_submit_button("Save budget", type="primary"):
        set_monthly_budget(database(), month, budget)
        rerun_with_message(f"Budget saved: {money(budget)}.")

st.subheader("Fixed costs")
st.caption("Rent and bills you pay every month. A matching rent or bill expense marks it as paid, so it is never counted twice.")
fixed_costs = fixed_costs_for_month(database(), month)
if not fixed_costs.empty:
    st.dataframe(fixed_costs[["name", "category", "amount", "due_day", "paid"]], hide_index=True,
                 column_config={"name": "Name", "category": "Category", "due_day": "Due day",
                                "amount": st.column_config.NumberColumn("Amount (Rs)", format="%d"),
                                "paid": st.column_config.CheckboxColumn("Paid this month")})
with st.form("add_fixed_cost", clear_on_submit=True):
    name = st.text_input("Name", placeholder="Hostel rent")
    category = st.selectbox("Category", FIXED_COST_CATEGORIES, format_func=str.capitalize)
    amount = st.number_input("Amount (Rs)", min_value=1, step=500, value=None)
    due_day = st.number_input("Due on day", min_value=1, max_value=31, value=1)
    if st.form_submit_button("Add fixed cost"):
        if not name.strip() or amount is None:
            st.error("Please give a name and an amount.")
        else:
            add_fixed_cost(database(), name.strip(), category, amount, due_day)
            rerun_with_message(f"Added {name.strip()}.")
if not fixed_costs.empty:
    names = fixed_costs.set_index("id").name
    removed = st.selectbox("Remove a fixed cost", names.index, format_func=names.get, index=None, placeholder="Choose one")
    if removed is not None and st.button("Remove"):
        delete_fixed_cost(database(), int(removed))
        rerun_with_message(f"Removed {names[removed]}.")

st.subheader("Your data")
st.download_button("Download my expenses (CSV)", list_expenses(database()).to_csv(index=False),
                   file_name="my_expenses.csv", mime="text/csv")
