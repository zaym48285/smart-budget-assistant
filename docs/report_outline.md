# Report outline

Write each section in your own words. Change the headings to match your proposal's order.
Every number below comes from the final test; do not add numbers from training or validation as results.

## 1. Introduction
- The problem: students lose track of small daily spending and notice too late that the month's budget is gone.
- The idea: type an expense as you would text a friend, in Roman Urdu or English; the app does the rest.
- Goals from the proposal: find the amount, choose the category, predict the month-end total, warn early.

## 2. Related work and background
- Budget apps that need forms and dropdowns, and why typing one sentence is easier.
- Roman Urdu: no fixed spelling (hazar, hazaar, hzar), mixed with English.
- Short background on TF-IDF, Logistic Regression, Naive Bayes and Linear Regression (one paragraph each).

## 3. Data
- Training (992) and validation (72) sentences: **AI-generated**. Say why, and what this means for the results.
- Test sentences: **100 written by friends**, kept apart and used once.
- Template sentences: 1,600 made from training patterns (new items, amounts in digits and words, spellings, word order).
- Simulated months: 500 student months (400 training, 100 test); rent on the 1st, bills, weekday and time-of-month effects, occasional large costs; budgets set so about half go over.
- Labelling guide and the rule for confusing cases (for example, gym is health).
- Privacy: no names, no real spending, data never on GitHub, sentences never printed.

## 4. Method
### 4.1 Amount finder
- Rules for digits and number words; special words (dhai, dedh, sava, paune, sarhe); choosing the price when there are two numbers.
### 4.2 Category model
- Replacing the amount with one word; TF-IDF with character n-grams; Logistic Regression and Naive Bayes; with and without templates.
- Choosing settings on validation only; the confidence level below which the app asks (0.45).
### 4.3 Month-end prediction
- Spending so far + fixed costs not yet paid + predicted everyday spending.
- Linear Regression inputs; trained on days 5 to 25 of the training months; compared with a plain and a fair average.
- Rules: no prediction before day 5, never below what was spent, months of 28 to 31 days.
### 4.4 The website
- Four pages; confirm before saving; fixed costs counted once; demo mode with in-memory data only.
- Screenshot of the dashboard and of adding an expense (from `docs/screenshots`).

## 5. Results (final test)
- Amount: **100%** correct (target 95%: met).
- Category: macro F1 **0.836**, 95% interval **0.754 to 0.899** (target 0.80: met, but the interval reaches below it).
  Each test sentence had its own writer ID, so the interval resampled sentences. Compare all four models: Naive Bayes with templates scored 0.866.
- How often the app asks: 14 of 100 test sentences; right 90.7% when it does not ask.
- Month-end prediction error: **Rs 6,440** (day 10), **Rs 4,929** (day 15), **Rs 3,817** (day 20).
- Warning F1: **0.736** (fair average 0.742, plain average 0.695).
- Three or four typical mistakes, read yourself from the rows in `mistakes_row_numbers.csv`.
- Charts and confusion matrix from `final_test_results`.

## 6. Discussion and limitations
- Why AI-generated training data can still work, and why the test on friends' sentences matters.
- Why the interval is wide (about 12 test sentences per category).
- Simulated months versus real spending.
- What the warning F1 means for a user (false alarms versus missed warnings).

## 7. Conclusion and future work
- What was achieved against each goal.
- Next steps: collect real sentences, learn from user corrections (already saved in the database), real months.

## 8. Ethics, privacy and use of AI tools
- Voluntary, anonymous data collection; local storage; demo mode saves nothing.
- How AI help with coding was used, as agreed with your teacher.

## Appendix
- How to run (from the README), folder structure, test list.
