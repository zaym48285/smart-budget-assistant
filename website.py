"""Starts the Smart Monthly Budget Assistant website."""
import streamlit as st

home_page = st.Page("website_pages/home.py", title="Home", default=True)
st.navigation([home_page]).run()
