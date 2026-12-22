"""Opens every page in demo mode (memory only, nothing written to a file) and tries the main actions."""
import pytest
from streamlit.testing.v1 import AppTest

from storage.expense_database import list_expenses


@pytest.fixture(autouse=True)
def demo_mode(monkeypatch):
    """Runs every website test in demo mode."""
    monkeypatch.setenv("DEMO_MODE", "true")


def open_page(file_name):
    """Runs one page file and returns it, ready to click."""
    return AppTest.from_file(f"../{file_name}", default_timeout=30).run()


def button(page, label):
    """Finds a button by its text."""
    return next(found for found in page.button if found.label == label)


def test_website_starts_with_the_project_name():
    """website.py runs and shows the project name in the sidebar."""
    page = open_page("website.py")
    assert not page.exception
    assert page.sidebar.title[0].value == "Smart Monthly Budget Assistant"


def test_add_expense_checks_then_saves_only_after_confirmation():
    """Typing an expense shows the amount and category; it is saved only after 'Save expense'."""
    page = open_page("website_pages/add_expense.py")
    expenses_before = len(list_expenses(page.session_state["database"]))
    page.text_area[0].input("500 ka petrol dalwaya")
    button(page, "Check").click().run()
    assert page.number_input[0].value == 500
    assert page.selectbox[0].value == "transport"
    assert len(list_expenses(page.session_state["database"])) == expenses_before
    button(page, "Save expense").click().run()
    assert not page.exception
    assert "Saved Rs 500 for transport" in page.toast[0].value
    assert len(list_expenses(page.session_state["database"])) == expenses_before + 1


@pytest.mark.parametrize("file_name", ["website_pages/dashboard.py", "website_pages/history.py", "website_pages/settings.py"])
def test_pages_open_without_errors(file_name):
    """Dashboard, History and Settings open with the demo sample data."""
    assert not open_page(file_name).exception


def test_dashboard_shows_a_clear_status():
    """The dashboard shows one coloured message about the budget."""
    page = open_page("website_pages/dashboard.py")
    messages = [element.value for element in [*page.success, *page.warning, *page.error, *page.info]]
    assert any(word in " ".join(messages) for word in ["On track", "Close to budget", "Likely to go over", "day 5"])
    assert "You have Rs" in " ".join(messages) or "already" in " ".join(messages)


def test_history_deletes_only_after_confirmation():
    """Delete asks first; 'Yes, delete' removes one expense."""
    page = open_page("website_pages/history.py")
    expenses_before = len(list_expenses(page.session_state["database"]))
    button(page, "Delete this expense").click().run()
    assert len(list_expenses(page.session_state["database"])) == expenses_before
    button(page, "Yes, delete").click().run()
    assert len(list_expenses(page.session_state["database"])) == expenses_before - 1


def test_settings_adds_a_fixed_cost():
    """A new fixed cost appears after adding it."""
    page = open_page("website_pages/settings.py")
    page.text_input[0].input("Gym")
    page.number_input[1].set_value(2500)
    button(page, "Add fixed cost").click().run()
    assert not page.exception
    assert "Added Gym" in page.toast[0].value
