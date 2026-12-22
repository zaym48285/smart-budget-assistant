"""Add expense page: type an expense, confirm or change the amount and category, then save."""
from datetime import date

import streamlit as st

from budget_brain.amount_finder import find_amount
from budget_brain.category_model import CATEGORIES, choose_category
from storage.expense_database import add_expense
from website_pages.common import database, money, rerun_with_message, show_message

st.title("Add an expense")
connection = database()
show_message()

with st.form("type_expense", clear_on_submit=True):
    sentence = st.text_area("What did you spend on?", placeholder="500 ka petrol dalwaya", height=100)
    if st.form_submit_button("Check", type="primary") and sentence.strip():
        category, confidence, ask_user = choose_category(sentence)
        st.session_state.draft = {"sentence": sentence.strip(), "amount": find_amount(sentence),
                                  "category": category, "ask_user": ask_user}

draft = st.session_state.get("draft")
if draft:
    st.write(f"You wrote: *{draft['sentence']}*")
    if draft["amount"] is None:
        st.warning("I could not find the amount. Please type it.")
    if draft["ask_user"]:
        st.warning("I am not sure about the category. Please choose one.")
    with st.form("confirm_expense"):
        amount = st.number_input("Amount (Rs)", min_value=1, step=50, value=draft["amount"])
        category = st.selectbox("Category", CATEGORIES, format_func=str.capitalize, placeholder="Choose a category",
                                index=None if draft["ask_user"] else CATEGORIES.index(draft["category"]))
        spent_on = st.date_input("Date", value=date.today(), max_value=date.today())
        if st.form_submit_button("Save expense", type="primary"):
            if amount is None or category is None:
                st.error("Please fill in the amount and choose a category.")
            else:
                add_expense(connection, spent_on, amount, category, draft["sentence"], draft["category"])
                del st.session_state.draft
                rerun_with_message(f"Saved {money(amount)} for {category}.")
