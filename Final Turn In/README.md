# Clear Ledger - Personal Finance Coach

## Introduction

Clear Ledger - Personal Finance Coach is a Python and Streamlit application that analyzes customer transaction behavior and turns it into dashboard and chat-based financial guidance. The final assignment output focuses on required user ID `1696`.

For user `1696`, the app reports:

- Month-to-date discretionary spend: `$17,627.59`
- Monthly discretionary limit: `$2,238.00`
- Projected month-end spend: `$17,627.59`
- Days until limit: `0`
- Limit status: `Already over monthly limit`

## Project Structure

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

## Execution Steps

Open a terminal in the `Assignment I` folder.

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the dashboard app:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.port 8501
```

Open the dashboard:

```text
http://localhost:8501
```

Run the chat interface:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_chat_app.py --server.port 8502
```

Open the chat app:

```text
http://localhost:8502
```

## Output Files

The project creates these output files for user `1696`:

```text
Output/category_bucket_summary_1696.csv
Output/category_trend_1696.csv
Output/latest_month_summary_1696.csv
Output/monthly_summary_1696.csv
Output/prediction_summary_1696.csv
Output/recommendations_1696.csv
Output/transactions_1696_clean.csv
```

### Output File Descriptions

`monthly_summary_1696.csv`
: Monthly spend, credits, net amount, and transaction count.

`category_bucket_summary_1696.csv`
: Total historical spending by category bucket.

`category_trend_1696.csv`
: Monthly category-bucket trend data used in the dashboard chart.

`latest_month_summary_1696.csv`
: Latest-month spend by category bucket.

`prediction_summary_1696.csv`
: Monthly limit, MTD spend, projected spend, days until limit, and model metrics.

`recommendations_1696.csv`
: Ranked category-level recommendations and estimated savings.

`transactions_1696_clean.csv`
: Cleaned transaction-level dataset for user `1696`.

## Guardrails

The project uses the following guardrails:

- Final dashboard and chat outputs are filtered to required user ID `1696`.
- Monthly limit is read from `users.csv`, not manually typed into the app.
- Transaction amount strings are cleaned before aggregation.
- MCC descriptions are joined before category bucket assignment.
- Missing `merchant_state` and `zip` values are allowed because online transactions often do not contain physical location data.
- The regression projection cannot be lower than actual month-to-date spending.
- Days until limit is set to `0` when the user is already over limit.
- Streamlit apps read saved output CSVs to keep final screenshots reproducible.

## Dashboard Coverage

`streamlit_app.py` includes:

- Monthly Limit Meter: Actual vs Projected
- Customer Controls
- Predicted Month-End Spend
- Month-to-Date Discretionary Spend
- Category Trend Chart with category buckets
- Recommendations section

## Chat Coverage

`streamlit_chat_app.py` includes:

- Chat interface
- MTD Spend
- Monthly Limit
- Projected Spend

## Notes

The latest available transaction month for user `1696` is `2018-02`. The assignment dashboard is therefore based on that latest month in the provided dataset.
