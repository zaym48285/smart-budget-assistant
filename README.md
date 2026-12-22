# Smart Monthly Budget Assistant

A Streamlit web app for students. Type an expense in Roman Urdu or English, such as
"500 ka petrol dalwaya". The app finds the amount, picks a category, predicts your
month-end spending and warns you before you cross your budget.

## Run it (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run website.py
```

Run the tests with `python -m pytest`.

Check a sentences file with `python check_sentences.py private_data/training_sentences.csv`.
It prints row numbers only, never the sentences.

Score the amount finder with `python score_amount_finder.py private_data/validation_sentences.csv`.

## Pages

- **Add expense:** type an expense, check the amount and category, then save.
- **Dashboard:** budget, spent, left, month-end prediction with a warning, and charts.
- **History:** search, filter, edit and delete.
- **Settings:** monthly budget, fixed costs (rent and bills) and CSV download.

Your expenses are saved in `private_data/expenses.db` on your computer only.

**Demo mode** (for a public link): set `DEMO_MODE=true`. The app then shows sample data kept in memory
for each visitor and never writes anything to a file. In PowerShell: `$env:DEMO_MODE="true"; streamlit run website.py`

## Folders

- `website.py` and `website_pages/`: the website
- `budget_brain/`: amount finder, category model, month-end prediction
- `storage/`: the SQLite expense database
- `trained_models/`, `notebooks/`, `tests/`
- `private_data/`: datasets, kept off GitHub
