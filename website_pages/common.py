"""Shared helpers for the website pages: this visitor's database, money format and short messages."""
import os
from datetime import date

import streamlit as st

from storage.expense_database import add_sample_data, open_database


def is_demo_mode():
    """Says whether demo mode is on: the DEMO_MODE setting is 'true' (used for the public link)."""
    return os.environ.get("DEMO_MODE", "").strip().lower() == "true"


def database():
    """Returns this visitor's database: the private file, or in demo mode sample data kept only in memory."""
    if "database" not in st.session_state:
        if is_demo_mode():
            st.session_state.database = open_database(":memory:")
            add_sample_data(st.session_state.database, date.today())
        else:
            st.session_state.database = open_database()
    return st.session_state.database


def money(amount):
    """Shows an amount as 'Rs 1,500'."""
    return f"Rs {amount:,.0f}"


def rerun_with_message(message):
    """Reloads the page and shows a short success message at the top."""
    st.session_state.message = message
    st.rerun()


def show_message():
    """Shows the message saved by rerun_with_message, once."""
    if "message" in st.session_state:
        st.success(st.session_state.pop("message"))
