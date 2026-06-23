from pathlib import Path

import polars as pl
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "Output"
USER_ID = 1696


st.set_page_config(
    page_title="Clear Ledger - Coach Chat",
    layout="wide",
)


@st.cache_data
def load_outputs() -> dict[str, pl.DataFrame]:
    files = {
        "prediction": "prediction_summary_1696.csv",
        "latest_month": "latest_month_summary_1696.csv",
        "recommendations": "recommendations_1696.csv",
    }

    missing_files = [
        filename for filename in files.values() if not (OUTPUT_DIR / filename).exists()
    ]
    if missing_files:
        st.error(f"Missing required output file(s): {', '.join(missing_files)}")
        st.stop()

    return {
        name: pl.read_csv(OUTPUT_DIR / filename)
        for name, filename in files.items()
    }


def dollars(value: float) -> str:
    return f"${value:,.2f}"


def build_response(prompt: str, context: dict) -> str:
    prompt_lower = prompt.lower()
    top_category = context["top_category"]
    second_category = context["second_category"]

    if "limit" in prompt_lower or "over" in prompt_lower:
        return (
            f"You are already over the monthly discretionary limit. "
            f"Your limit is {dollars(context['monthly_limit'])}, while month-to-date "
            f"spend is {dollars(context['mtd_spend'])}. The projected month-end spend "
            f"is {dollars(context['projected_spend'])}, so the safest action is to pause "
            f"nonessential spending for the rest of {context['latest_month']}."
        )

    if "recommend" in prompt_lower or "save" in prompt_lower or "cut" in prompt_lower:
        return (
            f"The highest-impact recommendation is to reduce {top_category} spending. "
            f"That bucket is the largest current-month category, followed by "
            f"{second_category}. Start with the ranked recommendations below because "
            f"they target the categories with the largest projected savings."
        )

    if "category" in prompt_lower or "spending" in prompt_lower:
        return (
            f"Your largest current-month spending bucket is {top_category}. "
            f"The next biggest bucket is {second_category}. These categories explain "
            f"most of the gap between your {dollars(context['monthly_limit'])} limit "
            f"and your {dollars(context['mtd_spend'])} month-to-date spend."
        )

    return (
        f"For user {USER_ID}, the key picture is: MTD spend is "
        f"{dollars(context['mtd_spend'])}, the monthly limit is "
        f"{dollars(context['monthly_limit'])}, and projected month-end spend is "
        f"{dollars(context['projected_spend'])}. Ask about limits, categories, or "
        f"recommendations to get a more specific coaching answer."
    )


outputs = load_outputs()
prediction = outputs["prediction"].row(0, named=True)
latest_month_df = outputs["latest_month"].sort("monthly_spend", descending=True)
recommendations_df = outputs["recommendations"].sort("rank")

mtd_spend = float(prediction["month_to_date_spend"])
monthly_limit = float(prediction["monthly_limit"])
projected_spend = float(prediction["projected_month_end_spend"])
latest_month = str(prediction["latest_month"])
limit_status = str(prediction["limit_status"])
days_until_limit = int(prediction["days_until_limit"])

top_categories = latest_month_df["category_bucket"].head(2).to_list()
top_category = top_categories[0] if top_categories else "Unknown"
second_category = top_categories[1] if len(top_categories) > 1 else "Unknown"

coach_context = {
    "mtd_spend": mtd_spend,
    "monthly_limit": monthly_limit,
    "projected_spend": projected_spend,
    "latest_month": latest_month,
    "limit_status": limit_status,
    "days_until_limit": days_until_limit,
    "top_category": top_category,
    "second_category": second_category,
}


st.title("Clear Ledger Coach Chat")
st.caption(f"Customer {USER_ID} | Latest month: {latest_month}")

metric_cols = st.columns(3)
metric_cols[0].metric("MTD Spend", dollars(mtd_spend))
metric_cols[1].metric("Monthly Limit", dollars(monthly_limit))
metric_cols[2].metric("Projected Spend", dollars(projected_spend))

status_cols = st.columns(2)
status_cols[0].info(f"Limit status: {limit_status}")
status_cols[1].info(f"Days until limit: {days_until_limit}")

st.divider()

chat_col, rec_col = st.columns([0.62, 0.38], gap="large")

with chat_col:
    st.subheader("Chat Interface")

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    f"I reviewed user {USER_ID}'s spending. MTD spend is "
                    f"{dollars(mtd_spend)}, the monthly limit is "
                    f"{dollars(monthly_limit)}, and projected spend is "
                    f"{dollars(projected_spend)}. What would you like to review?"
                ),
            }
        ]

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_prompt = st.chat_input("Ask about spending, limits, categories, or savings")
    if user_prompt:
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.write(user_prompt)

        response = build_response(user_prompt, coach_context)
        st.session_state.messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.write(response)

with rec_col:
    st.subheader("Ranked Recommendations")
    for row in recommendations_df.iter_rows(named=True):
        with st.container(border=True):
            st.markdown(f"**#{int(row['rank'])} {row['category_bucket']}**")
            st.write(row["recommended_action"])
            st.metric("Estimated Savings", dollars(float(row["estimated_savings"])))
