"""Shared helpers for the website pages: this visitor's database, money format and short messages."""
import os
from datetime import date

import streamlit as st

from storage.expense_database import DATABASE_FILE, add_sample_data, open_database


def is_demo_mode():
    """Says whether demo mode is on: the DEMO_MODE setting is 'true' (used for the public link)."""
    return os.environ.get("DEMO_MODE", "").strip().lower() == "true"


def database():
    """Returns this visitor's database: the private file (BUDGET_DATABASE_FILE can point elsewhere), or in demo mode memory only."""
    if "database" not in st.session_state:
        if is_demo_mode():
            st.session_state.database = open_database(":memory:")
            add_sample_data(st.session_state.database, date.today())
        else:
            st.session_state.database = open_database(os.environ.get("BUDGET_DATABASE_FILE") or DATABASE_FILE)
    return st.session_state.database


def money(amount):
    """Shows an amount as 'Rs 1,500'."""
    return f"Rs {amount:,.0f}"


def rerun_with_message(message):
    """Reloads the page and then shows a short message, such as 'Saved'."""
    st.session_state.message = message
    st.rerun()


def show_message():
    """Shows the message saved by rerun_with_message once, as a small pop-up (not green: green means safe)."""
    if "message" in st.session_state:
        st.toast(st.session_state.pop("message"), icon=":material/check_circle:")


def ask_politely(message):
    """Shows a friendly note in the main colour, for missing or unclear input."""
    st.info(message, icon=":material/edit_note:")
