"""Dashboard page: one sentence about the budget, the key numbers, and two charts."""
from datetime import date
from itertools import accumulate

import plotly.express as px
import streamlit as st

from budget_brain.month_end_prediction import NOT_ENOUGH_INFORMATION, predict_month_end
from storage.expense_database import fixed_costs_for_month, month_numbers
from website_pages.common import database, money

STATUS_LOOK = {  # how each status is shown: green, amber or red, always with words
    "safe": (st.success, ":material/check_circle:", "On track"),
    "close to budget": (st.warning, ":material/error:", "Close to budget"),
    "likely to go over": (st.error, ":material/warning:", "Likely to go over"),
}


def budget_sentence(left_now, prediction):
    """Writes the dashboard's first sentence, such as 'You have Rs 8,200 left. At this rate you will go over by Rs 1,500.'"""
    now = f"You have {money(left_now)} left." if left_now >= 0 else f"You are already {money(-left_now)} over budget."
    if prediction["status"] == NOT_ENOUGH_INFORMATION:
        return f"{now} The month-end prediction starts on day 5."
    if prediction["left_or_over"] < 0:
        return f"{now} At this rate you will go over by {money(-prediction['left_or_over'])}."
    return f"{now} At this rate you will finish the month with {money(prediction['left_or_over'])} to spare."


def money_axis(figure, axis):
    """Shows an axis in rupees with thousands separators."""
    return figure.update_layout({f"{axis}axis": {"tickprefix": "Rs ", "tickformat": ",.0f", "title": None}})


today = date.today()
month = today.strftime("%Y-%m")
numbers = month_numbers(database(), month)
st.title("Dashboard")
st.caption(today.strftime("%B %Y"))

if numbers["budget"] is None:
    st.info("Set your monthly budget in **Settings** to see how you are doing.", icon=":material/savings:")
    st.stop()
if numbers["spent"] == 0:
    st.info("No expenses yet this month. Try: **500 ka petrol dalwaya** on the Add expense page.", icon=":material/lightbulb:")
    st.stop()

prediction = predict_month_end(today.day, numbers["days_in_month"], numbers["everyday_spending_by_day"],
                               numbers["fixed_costs_paid"], numbers["fixed_costs_still_due"], numbers["budget"])
left_now = numbers["budget"] - numbers["spent"]
show_status, icon, label = STATUS_LOOK.get(prediction["status"], (st.info, ":material/schedule:", "Too early to tell"))
show_status(f"**{label}.** {budget_sentence(left_now, prediction)}", icon=icon)

budget_column, spent_column = st.columns(2)
left_column, predicted_column = st.columns(2)
budget_column.metric("Budget", money(numbers["budget"]), border=True)
spent_column.metric("Spent so far", money(numbers["spent"]), border=True)
left_column.metric("Left", money(left_now), border=True)
predicted_column.metric("Expected month-end total", border=True,
                        value=money(prediction["predicted_total"]) if prediction["predicted_total"] is not None else "From day 5")

by_category = numbers["by_category"]
category_chart = px.bar(x=by_category.values, y=by_category.index.str.capitalize(), orientation="h",
                        text=[money(amount) for amount in by_category.values], title="Where your money went this month")
category_chart.update_traces(hovertemplate="%{y}: Rs %{x:,.0f}<extra></extra>", textposition="outside", textangle=0, cliponaxis=False)
category_chart.update_xaxes(range=[0, by_category.max() * 1.25])  # room for the labels
st.plotly_chart(money_axis(category_chart.update_yaxes(autorange="reversed", title=None), "x"))

days = list(range(1, today.day + 1))
daily_chart = px.line(x=days, y=list(accumulate(numbers["spending_by_day"][:today.day])), markers=True,
                      title="Total spent so far, against your budget")
daily_chart.update_traces(hovertemplate="Day %{x}: Rs %{y:,.0f}<extra></extra>")
daily_chart.add_hline(y=numbers["budget"], line_dash="dash", line_color="#6B7385", annotation_text=f"Budget {money(numbers['budget'])}")
daily_chart.update_xaxes(title="Day of the month", range=[0.5, numbers["days_in_month"] + 0.5])
daily_chart.update_yaxes(rangemode="tozero")
st.plotly_chart(money_axis(daily_chart, "y"))

still_due = fixed_costs_for_month(database(), month).query("not paid")
if not still_due.empty:
    st.subheader("Still to pay this month")
    for cost in still_due.itertuples():
        st.write(f"**{cost.name}**: {money(cost.amount)}, due on day {cost.due_day}")
