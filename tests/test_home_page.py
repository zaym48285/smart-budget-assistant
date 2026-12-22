"""Checks that the home page opens and shows the project name."""
from streamlit.testing.v1 import AppTest


def test_home_page_shows_title():
    """The home page runs without errors and shows the project name."""
    home_page = AppTest.from_file("../website_pages/home.py").run()
    assert not home_page.exception
    assert home_page.title[0].value == "Smart Monthly Budget Assistant"
