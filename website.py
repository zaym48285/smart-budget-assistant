"""Starts the Smart Monthly Budget Assistant website."""
import streamlit as st

from website_pages.common import is_demo_mode

st.set_page_config(page_title="Smart Monthly Budget Assistant", page_icon=":material/savings:")
pages = [
    st.Page("website_pages/add_expense.py", title="Add expense", icon=":material/add_circle:", default=True),
    st.Page("website_pages/dashboard.py", title="Dashboard", icon=":material/dashboard:"),
    st.Page("website_pages/history.py", title="History", icon=":material/history:"),
    st.Page("website_pages/settings.py", title="Settings", icon=":material/settings:"),
]
st.sidebar.title("Smart Monthly Budget Assistant")
st.sidebar.caption("Type expenses in Roman Urdu or English. See where your month is heading.")
if is_demo_mode():
    st.sidebar.info("Demo mode: sample data only. Nothing you add is saved.")
st.navigation(pages).run()
