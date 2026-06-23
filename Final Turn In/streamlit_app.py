from pathlib import Path

import polars as pl
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "Output"
USER_ID = 1696


st.set_page_config(
    page_title="Clear Ledger - Personal Finance Coach",
    layout="wide",
)


st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 2rem;
    }
    .metric-band {
        border: 1px solid #d9e2ec;
        border-radius: 8px;
        padding: 14px 16px;
        background: #ffffff;
    }
    .small-label {
        color: #52616b;
        font-size: 0.82rem;
        margin-bottom: 0.25rem;
    }
    .large-value {
        color: #102a43;
        font-size: 1.55rem;
        font-weight: 700;
        line-height: 1.2;
    }
    .status-pill {
        display: inline-block;
        border-radius: 999px;
        padding: 4px 10px;
        background: #ffe8e8;
        color: #9b1c1c;
        font-size: 0.8rem;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_outputs() -> dict[str, pl.DataFrame]:
    files = {
        "prediction": "prediction_summary_1696.csv",
        "latest_month": "latest_month_summary_1696.csv",
        "trend": "category_trend_1696.csv",
        "recommendations": "recommendations_1696.csv",
        "monthly": "monthly_summary_1696.csv",
    }

    missing_files = [
        filename for filename in files.values() if not (OUTPUT_DIR / filename).exists()
    ]
    if missing_files:
        missing = ", ".join(missing_files)
        st.error(f"Missing required output file(s): {missing}")
        st.stop()

    return {
        name: pl.read_csv(OUTPUT_DIR / filename)
        for name, filename in files.items()
    }


def dollars(value: float) -> str:
    return f"${value:,.2f}"


def pct(value: float) -> str:
    return f"{value:,.1f}%"


outputs = load_outputs()

prediction = outputs["prediction"].row(0, named=True)
latest_month_df = outputs["latest_month"]
trend_df = outputs["trend"]
recommendations_df = outputs["recommendations"]
monthly_df = outputs["monthly"]

latest_month = prediction["latest_month"]
monthly_limit = float(prediction["monthly_limit"])
mtd_spend = float(prediction["month_to_date_spend"])
projected_spend = float(prediction["projected_month_end_spend"])
days_until_limit = int(prediction["days_until_limit"])
limit_status = str(prediction["limit_status"])
model_mae = float(prediction["model_mae"])
model_r2 = float(prediction["model_r2"])


st.title("Clear Ledger Personal Finance Coach")
st.caption(
    f"Customer {USER_ID} | Latest month: {latest_month} | "
    f"Regression MAE: {dollars(model_mae)} | R2: {model_r2:.3f}"
)


control_col, meter_col = st.columns([0.34, 0.66], gap="large")

with control_col:
    st.subheader("Customer Controls")
    with st.form("customer_controls"):
        edited_limit = st.number_input(
            "Set/Edit Monthly Limit",
            min_value=0.0,
            value=monthly_limit,
            step=50.0,
            format="%.2f",
        )
        notification_channel = st.selectbox(
            "Preferred Notification Channel",
            ["push", "email", "sms"],
            index=0,
        )
        snooze_days = st.number_input(
            "Snooze Notifications (days)",
            min_value=0,
            max_value=30,
            value=0,
            step=1,
        )
        save_clicked = st.form_submit_button("Save Controls")

    if save_clicked:
        st.success(
            f"Controls saved: {dollars(edited_limit)} limit, "
            f"{notification_channel} alerts, {snooze_days} snooze day(s)."
        )

    effective_limit = float(edited_limit)

with meter_col:
    st.subheader("Monthly Limit Meter")
    actual_pct = (mtd_spend / effective_limit * 100) if effective_limit else 0
    projected_pct = (projected_spend / effective_limit * 100) if effective_limit else 0
    progress_value = min(projected_pct / 100, 1.0)

    st.progress(progress_value)

    metric_cols = st.columns(4)
    metric_cols[0].metric(
        "Month-to-Date Discretionary Spend",
        dollars(mtd_spend),
        pct(actual_pct),
    )
    metric_cols[1].metric(
        "Predicted Month-End Spend",
        dollars(projected_spend),
        pct(projected_pct),
    )
    metric_cols[2].metric("Monthly Limit", dollars(effective_limit))
    metric_cols[3].metric("Days Until Limit", days_until_limit)

    st.markdown(
        f'<span class="status-pill">{limit_status}</span>',
        unsafe_allow_html=True,
    )


st.divider()

trend_col, latest_col = st.columns([0.68, 0.32], gap="large")

with trend_col:
    st.subheader("Category Trend Chart")
    selected_buckets = st.multiselect(
        "Category Buckets",
        options=sorted(trend_df["category_bucket"].unique().to_list()),
        default=sorted(trend_df["category_bucket"].unique().to_list()),
    )

    trend_filtered = trend_df.filter(pl.col("category_bucket").is_in(selected_buckets))
    trend_pivot = (
        trend_filtered
        .pivot(
            values="monthly_spend",
            index="year_month",
            on="category_bucket",
            aggregate_function="sum",
        )
        .sort("year_month")
    )
    trend_pd = trend_pivot.to_pandas().set_index("year_month")
    st.line_chart(trend_pd, height=440, width="stretch")

with latest_col:
    st.subheader("Latest Month Buckets")
    latest_chart_df = latest_month_df.sort("monthly_spend", descending=True)
    latest_pd = (
        latest_chart_df
        .select(["category_bucket", "monthly_spend"])
        .to_pandas()
        .set_index("category_bucket")
    )
    st.bar_chart(latest_pd, height=440, width="stretch")


st.divider()

st.subheader("Recommendations")

recommendation_rows = recommendations_df.sort("rank").iter_rows(named=True)
for row in recommendation_rows:
    rank = int(row["rank"])
    category = row["category_bucket"]
    rec_type = row["recommendation_type"].replace("_", " ").title()
    reason = row["reason"]
    action = row["recommended_action"]
    savings = float(row["estimated_savings"])

    with st.container(border=True):
        cols = st.columns([0.08, 0.24, 0.44, 0.24])
        cols[0].markdown(f"### #{rank}")
        cols[1].markdown(f"**{rec_type}**")
        cols[1].caption(category)
        cols[2].write(reason)
        cols[2].write(action)
        cols[3].metric("Estimated Savings", dollars(savings))


st.divider()

with st.expander("Monthly Spending Data"):
    st.dataframe(monthly_df.to_pandas(), width="stretch", hide_index=True)

with st.expander("Latest Month Category Data"):
    st.dataframe(latest_month_df.to_pandas(), width="stretch", hide_index=True)
