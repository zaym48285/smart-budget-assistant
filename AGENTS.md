# Rules for AI assistants

Project: Smart Monthly Budget Assistant, a Streamlit web app. A user types an expense in
Roman Urdu or English, such as "500 ka petrol dalwaya". The app finds the amount, chooses one
of eight categories (food, transport, bills, rent, shopping, health, education, other),
predicts month-end spending and warns before the budget is crossed.

These rules are permanent:

- Write the least code that does the job. Use only Python, scikit-learn, pandas, joblib,
  Streamlit, Plotly, SQLite and pytest.
- Use full, meaningful names such as `find_amount` and `monthly_budget`.
- Keep functions short, each doing one job, with a one-line explanation.
- Keep website code (`website.py`, `website_pages/`) separate from `budget_brain/` and `storage/`.
- Never open, copy or ask for the test sentences. Never put `private_data/` on GitHub.
- After each task, run the tests (`python -m pytest`), then tell the user in simple words what
  you made and how to check it.
