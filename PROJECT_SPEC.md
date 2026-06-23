# Personal Finance Coach & Spending Analyzer

## Introduction

The Personal Finance Coach & Spending Analyzer is a Python and Streamlit application for ClearLedger. It reduces manual transaction review by loading card, user, and transaction data, creating spending categories, projecting month-end discretionary spending, and presenting recommendations through a dashboard and chat interface.

The final demo focuses on required user ID `1696`. For this user, the application calculates month-to-date spend, monthly discretionary limit usage, projected month-end spend, days until limit, category trends, and ranked savings recommendations.

## Problem Statement

ClearLedger users currently need to manually tag many transactions before receiving useful financial insights. This delays time-to-value and contributes to churn. The project solves this by creating a single workflow that automatically prepares user-level transaction data, maps transactions into category buckets, predicts spending pressure, and presents personalized guidance.

For user `1696`, the system found:

- Monthly discretionary limit: `$2,238.00`
- Latest month: `2018-02`
- Month-to-date discretionary spend: `$17,627.59`
- Projected month-end spend: `$17,627.59`
- Days until limit: `0`
- Limit status: `Already over monthly limit`

## Architecture Overview

The application follows a staged AI-assisted coding workflow:

1. Validate datasets and schemas.
2. Clean transaction values and parse dates.
3. Join Merchant Category Code descriptions.
4. Create category buckets for dashboard reporting.
5. Aggregate user-level monthly and category spending.
6. Train a regression model using historical monthly spending.
7. Apply guardrails to projected spend.
8. Generate ranked recommendations.
9. Render a Streamlit dashboard.
10. Render a Streamlit chat interface.

The notebook workflow created the output CSV files. The Streamlit apps read those saved outputs so the final dashboard and chat screenshots are stable and reproducible.

## Folder Structure

```text
Assignment I/
  Code/
    mcc_codes.json
  Dataset/
    cards.csv
    transactions.csv
    users.csv
  Output/
    category_bucket_summary_1696.csv
    category_trend_1696.csv
    latest_month_summary_1696.csv
    monthly_summary_1696.csv
    prediction_summary_1696.csv
    recommendations_1696.csv
    transactions_1696_clean.csv
  streamlit_app.py
  streamlit_chat_app.py
  PROJECT_SPEC.md
  README.md
  requirements.txt
```

## Dataset Specification

### `transactions.csv`

Transaction-level records with transaction ID, date, client ID, card ID, amount, transaction method, merchant information, MCC code, and error status.

Important fields:

- `client_id`: customer identifier used to filter user `1696`
- `date`: transaction timestamp
- `amount`: transaction amount stored as a string with currency formatting
- `mcc`: merchant category code
- `merchant_city`, `merchant_state`, `zip`: merchant location fields
- `errors`: transaction error field

### `users.csv`

Customer profile records with demographic and financial information.

Important fields:

- `id`: user/customer ID
- `monthly_discretionary_limits`: monthly discretionary spending limit
- `credit_score`, `yearly_income`, `total_debt`: financial profile fields

### `cards.csv`

Card records linked to customers.

Important fields:

- `client_id`: customer identifier
- `id`: card ID linked to transactions as `card_id`
- `card_type`, `card_brand`, `credit_limit`: card attributes

### `mcc_codes.json`

Merchant Category Code lookup table used to map numeric MCC values into readable category descriptions.

## Module Specification

### Data Validation

Dataframely schemas validate the expected columns and data types for cards, users, and transactions. The validation pass produced:

- `cards`: 300 valid rows, 0 invalid rows
- `transactions`: 699,938 valid rows, 0 invalid rows
- `users`: 100 valid rows, 0 invalid rows

### Data Cleaning

The cleaning workflow:

- Parses transaction dates into datetime values.
- Converts currency strings into numeric amounts.
- Joins MCC descriptions.
- Creates `spend_amount` and `credit_amount`.
- Filters required user `1696`.
- Creates year, month, and year-month fields.

### Category Bucketing

MCC descriptions are grouped into dashboard-friendly category buckets:

- Transportation
- Groceries
- Dining
- Shopping
- Utilities
- Insurance
- Transfers
- Other

### Spending Analytics

The application creates monthly summaries, latest-month summaries, category bucket totals, and category trend data. These outputs drive the dashboard and recommendation sections.

### Regression Prediction

A linear regression model is trained on historical monthly spending for user `1696`. Features include month index, year, month number, monthly credits, transaction count, lagged monthly spend, and rolling average spend. The model predicts month-end discretionary spend.

Model results:

- Mean absolute error: `$676.86`
- R-squared: `0.757`

### Recommendations

Recommendations are ranked by current-month spending pressure and estimated savings potential. For user `1696`, the top recommendations are:

1. Transportation cutback
2. Grocery budget cap
3. Merchant review for Other spending

### Streamlit Dashboard

`streamlit_app.py` shows:

- Monthly Limit Meter: Actual vs Projected
- Customer Controls
- Predicted Month-End Spend
- Month-to-Date Discretionary Spend
- Category Trend Chart
- Recommendations

### Streamlit Chat Interface

`streamlit_chat_app.py` shows:

- Chat interface
- MTD Spend
- Monthly Limit
- Projected Spend

The chat responses are grounded in the saved prediction, category, and recommendation outputs for user `1696`.

## Environment & Configuration

The project uses Python with the packages listed in `requirements.txt`.

Main libraries:

- Polars for data processing
- Dataframely for schema validation
- scikit-learn for regression
- Plotly for charts
- Streamlit for dashboard and chat UI

Run dashboard:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.port 8501
```

Run chat app:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_chat_app.py --server.port 8502
```

## Known Constraints & Limitations

- The transaction dataset ends in `2018-02`, so the latest month is historical rather than current calendar data.
- User `1696` is already over the monthly discretionary limit in the latest month. The model therefore reports `0` days until limit.
- Some `merchant_state` and `zip` values are missing, mostly for online transactions. These missing geography values are allowed and not treated as invalid.
- The Streamlit chat interface uses deterministic coaching responses grounded in saved outputs. It does not require a live LLM API key.
- The regression model is intentionally simple and explainable for assignment purposes.

## Evaluation Checklist

- [x] Planning prompt used to define the end-to-end AI-assisted coding workflow.
- [x] Dataset schemas validated with Dataframely.
- [x] User `1696` selected for final dashboard and chat outputs.
- [x] Currency fields cleaned and converted to numeric values.
- [x] MCC descriptions joined to transactions.
- [x] Category buckets created for trend analysis.
- [x] Monthly spend, credits, and net amount calculated.
- [x] Regression model trained on user transaction history.
- [x] Guardrail applied so projected spend cannot be below actual MTD spend.
- [x] Days until limit calculated.
- [x] Ranked recommendations generated.
- [x] Streamlit dashboard built.
- [x] Streamlit chat interface built.
- [x] `README.md` created.
- [x] `requirements.txt` created with package versions.
