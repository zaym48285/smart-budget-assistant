# Smart Monthly Budget Assistant

A web app that helps students keep to a monthly budget. You type an expense the way you would text
a friend, in Roman Urdu or English, such as **"500 ka petrol dalwaya"**. The app:

1. **finds the amount** (Rs 500), in digits or in words such as "dhai hazar";
2. **chooses one of eight categories** (food, transport, bills, rent, shopping, health, education, other),
   and asks you when it is unsure;
3. **predicts your month-end total** and **warns you** before you cross your budget.

Everything runs on your own computer, and your expenses are saved in a private file that never leaves it.

| Dashboard | Adding an expense (phone) |
|---|---|
| ![Dashboard on a laptop](docs/screenshots/laptop_dashboard.png) | ![Adding an expense on a phone](docs/screenshots/phone_add_expense_confirm.png) |

More screenshots, at laptop and phone width, are in [`docs/screenshots`](docs/screenshots).
They show made-up expenses.

## How to run it

You need Python 3.12 and Git. On Windows:

```
git clone https://github.com/zaym48285/smart-budget-assistant.git
cd smart-budget-assistant
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run website.py
```

The website opens at http://localhost:8501. Start in **Settings** (set your budget and your rent and
bills), then add expenses. Run the tests with `python -m pytest`.

### Demo mode (public link)

Demo mode shows sample data that lives only in each visitor's browser session. Nothing a visitor
types is written to a file, and visitors never see each other's data.

- **On your computer (PowerShell):** `$env:DEMO_MODE="true"; streamlit run website.py`
- **On Streamlit Community Cloud:** create the app from this repository with main file `website.py`.
  Under *Advanced settings*, choose **Python 3.12** and paste this into **Secrets**:

  ```toml
  DEMO_MODE = "true"
  ```

  **Always set this on the public app.** Without it, all visitors would share one database file.

## How it works

| Part | Method | File |
|---|---|---|
| Amount | Rules: digits (500, Rs.500/-, 1,500, 2.5k) and a readable list of Roman Urdu and English number words (paanch sau, dhai hazar, paune do sau). With two numbers, nearby words such as Rs, ka, ke and ki pick the price. | `budget_brain/amount_finder.py` |
| Category | The amount is replaced by one common word, then TF-IDF on character n-grams with Logistic Regression. Naive Bayes was trained for comparison. Below a confidence level, the app asks the user. | `budget_brain/category_model.py` |
| Month-end total | Spending so far + fixed costs not yet paid + remaining everyday spending predicted by Linear Regression (inputs: day of month, everyday spending so far, average daily spending in the last 7 days). Rent and bills are counted once. | `budget_brain/month_end_prediction.py` |
| Storage | SQLite. Each expense keeps the original sentence, the model's category and whether the user corrected it. A rent or bill payment marks the matching fixed cost as paid. | `storage/expense_database.py` |

## Folders

```
website.py               starts the website
website_pages/           one file per page: add expense, dashboard, history, settings
budget_brain/            amount finder, category model, month-end prediction
storage/                 the SQLite expense database
trained_models/          the saved models and their details files
notebooks/               data preparation (Colab), training and final test (Kaggle)
tests/                   automatic tests (python -m pytest)
docs/                    form text, labelling guide, screenshots, report outline, demo script
check_sentences.py       checks a sentences file; prints row numbers only
score_amount_finder.py   scores the amount finder on a sentences file
private_data/            datasets and your expense database; never on GitHub
```

## Data

- **Training and validation sentences** (992 and 72) were **AI-generated**.
- **Template sentences** (1,600) were made from the training sentences in `notebooks/prepare_data.ipynb`.
- **The 100 test sentences were written by friends.** They were used once, in the final test, and never for training or choosing settings.
- **Months are simulated:** 500 made-up student months (400 training, 100 test) with rent, bills, daily spending and occasional large costs.

## Results (final test, run once)

From `notebooks/final_test.ipynb`, on the 100 test sentences written by friends and the 100 simulated test months.

| What | Result | Target | |
|---|---|---|---|
| Amount found correctly | **100%** | at least 95% | Met |
| Category, macro F1 (Logistic Regression with templates) | **0.836** (95% interval 0.754 to 0.899) | at least 0.80 | Met |
| Month-end prediction, average error | **Rs 6,440** on day 10, **Rs 4,929** on day 15, **Rs 3,817** on day 20 | none set | Reported |
| Over-budget warning, F1-score | **0.736** | none set | Reported |

The category score meets the target, but the lower end of its interval (0.754) is below 0.80, so with
a different group of friends it could fall short. The interval was meant to resample whole writers, but every
test sentence had its own writer ID, so in practice it resampled single sentences.

On the test sentences the app asked the user about 14 of 100 sentences, and was right 90.7% of the time when
it did not ask.

### Comparison with the other methods (same final test)

| Category model | Macro F1 |
|---|---|
| Logistic Regression, training sentences only | 0.847 |
| **Logistic Regression with templates (the app's model)** | **0.836** |
| Naive Bayes, training sentences only | 0.833 |
| Naive Bayes with templates | 0.866 |

The app's model was chosen on the validation sentences before the test, and was not changed afterwards.
On the test, Naive Bayes with templates did best; all four are within each other's confidence intervals.

| Month-end prediction, average error | Day 10 | Day 15 | Day 20 | Warning F1 (average) |
|---|---|---|---|---|
| **Linear Regression (the app)** | **Rs 6,440** | **Rs 4,929** | **Rs 3,817** | **0.736** |
| Fair average (fixed costs added once) | Rs 8,744 | Rs 6,872 | Rs 5,193 | 0.742 |
| Plain average (rent and bills stretched) | Rs 45,780 | Rs 26,125 | Rs 14,374 | 0.695 |

Linear Regression predicts the month-end total best on every day. For the over-budget warning, the fair
average is about as good (0.742 against 0.736).

## Limitations

- **The models learned from AI-written sentences.** Real users write in more varied ways; 100 test sentences is a small check.
- **The category interval is wide** (0.754 to 0.899), because the test has only about 12 sentences per category.
  Every test sentence had its own writer ID, so the interval could not account for sentences by the same person.
- **The month-end model learned from simulated months.** Real students' spending may follow other patterns, so the prediction errors could be larger in real use.
- **The prediction is still Rs 3,800 to Rs 6,400 off on average**, and the warning F1 of 0.736 means some warnings are wrong and some over-budget months are missed. The simpler fair average warns about as well.
- **Amounts in unusual spellings** that are not in the number-word list are not found; the user then types the amount.
- **Fixed costs are matched by type and amount** (within 25%). A bill that changes a lot from month to month may not be matched.
- **Demo mode keeps nothing:** visitor data disappears when they leave. The real version saves only on the user's own computer.
