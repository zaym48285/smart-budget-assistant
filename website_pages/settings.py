"""Settings page: monthly budget, fixed costs with due dates, and download my data."""
from datetime import date

import streamlit as st

from storage.expense_database import (FIXED_COST_CATEGORIES, add_fixed_cost, delete_fixed_cost, fixed_costs_for_month,
                                      get_monthly_budget, list_expenses, set_monthly_budget)
from website_pages.common import ask_politely, database, is_demo_mode, money, rerun_with_message, show_message

today = date.today()
month = today.strftime("%Y-%m")
st.title("Settings")
show_message()

with st.container(border=True):
    st.subheader("Monthly budget")
    with st.form("budget", border=False):
        budget = st.number_input(f"Budget for {today:%B %Y} (Rs)", min_value=0, step=1000,
                                 value=get_monthly_budget(database(), month) or 0)
        if st.form_submit_button("Save budget", type="primary"):
            set_monthly_budget(database(), month, budget)
            rerun_with_message(f"Budget saved: {money(budget)}.")

with st.container(border=True):
    st.subheader("Fixed costs")
    st.caption("Rent and bills you pay every month. When you add a matching rent or bill, it is marked as paid, so it is never counted twice.")
    fixed_costs = fixed_costs_for_month(database(), month)
    for cost in fixed_costs.itertuples():
        st.write(f"**{cost.name}**: {money(cost.amount)}, due on day {cost.due_day} · "
                 f"{'paid this month' if cost.paid else 'not paid yet'}")
    with st.form("add_fixed_cost", clear_on_submit=True, border=False):
        name = st.text_input("Name", placeholder="Hostel rent")
        category_column, amount_column, day_column = st.columns(3)
        category = category_column.selectbox("Type", FIXED_COST_CATEGORIES, format_func=str.capitalize)
        amount = amount_column.number_input("Amount (Rs)", min_value=1, step=500, value=None)
        due_day = day_column.number_input("Due on day", min_value=1, max_value=31, value=1)
        if st.form_submit_button("Add fixed cost", icon=":material/add:"):
            if not name.strip() or amount is None:
                ask_politely("Please give the fixed cost a name and an amount.")
            else:
                add_fixed_cost(database(), name.strip(), category, amount, due_day)
                rerun_with_message(f"Added {name.strip()}.")
    if not fixed_costs.empty:
        names = fixed_costs.set_index("id").name
        removed = st.selectbox("Remove a fixed cost", names.index, format_func=names.get, index=None, placeholder="Choose one")
        if removed is not None and st.button("Remove", icon=":material/delete:"):
            delete_fixed_cost(database(), int(removed))
            rerun_with_message(f"Removed {names[removed]}.")

with st.container(border=True):
    st.subheader("Your data")
    st.caption("Demo mode: this sample data disappears when you leave." if is_demo_mode()
               else "Your expenses are saved only on this computer. Download a copy any time.")
    st.download_button("Download my expenses (CSV)", list_expenses(database()).to_csv(index=False),
                       file_name="my_expenses.csv", mime="text/csv", icon=":material/download:")
