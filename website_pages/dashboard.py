"""Dashboard page: this month's budget, spending, month-end prediction and charts."""
from datetime import date
from itertools import accumulate

import plotly.express as px
import streamlit as st

from budget_brain.month_end_prediction import NOT_ENOUGH_INFORMATION, predict_month_end
from storage.expense_database import fixed_costs_for_month, month_numbers
from website_pages.common import database, money

today = date.today()
month = today.strftime("%Y-%m")
numbers = month_numbers(database(), month)
st.title(f"Dashboard: {today:%B %Y}")

if numbers["budget"] is None:
    st.info("Set your monthly budget in Settings to see your warnings.")
    st.stop()
if numbers["spent"] == 0:
    st.info("No expenses yet this month. Try: 500 ka petrol dalwaya")
    st.stop()

prediction = predict_month_end(today.day, numbers["days_in_month"], numbers["everyday_spending_by_day"],
                               numbers["fixed_costs_paid"], numbers["fixed_costs_still_due"], numbers["budget"])
left_now = numbers["budget"] - numbers["spent"]
if prediction["status"] == NOT_ENOUGH_INFORMATION:
    st.info(f"You have {money(left_now)} left. The month-end prediction starts on day 5.")
elif prediction["status"] == "likely to go over":
    st.error(f"Likely to go over: at this rate you will spend {money(prediction['predicted_total'])}, "
             f"{money(-prediction['left_or_over'])} over your budget.")
elif prediction["status"] == "close to budget":
    st.warning(f"Close to budget: at this rate only {money(prediction['left_or_over'])} will be left at month end.")
else:
    st.success(f"Safe: at this rate {money(prediction['left_or_over'])} will be left at month end.")

budget_column, spent_column, left_column, predicted_column = st.columns(4)
budget_column.metric("Budget", money(numbers["budget"]))
spent_column.metric("Spent", money(numbers["spent"]))
left_column.metric("Left", money(left_now))
predicted_column.metric("Month-end", money(prediction["predicted_total"]) if prediction["predicted_total"] is not None else "Day 5+")

by_category = numbers["by_category"]
category_chart = px.bar(x=by_category.values, y=by_category.index.str.capitalize(), orientation="h",
                        labels={"x": "Rs", "y": ""}, title="Spending by category this month")
st.plotly_chart(category_chart.update_yaxes(autorange="reversed"))

days = list(range(1, today.day + 1))
spent_by_day = list(accumulate(numbers["spending_by_day"][:today.day]))
daily_chart = px.line(x=days, y=spent_by_day, markers=True, labels={"x": "Day of month", "y": "Rs spent so far"},
                      title="Spending so far against your budget")
daily_chart.add_hline(y=numbers["budget"], line_dash="dash", annotation_text="Budget")
st.plotly_chart(daily_chart)

still_due = fixed_costs_for_month(database(), month).query("not paid")
if not still_due.empty:
    st.subheader("Fixed costs still to pay")
    for cost in still_due.itertuples():
        st.write(f"{cost.name}: {money(cost.amount)}, due on day {cost.due_day}")
