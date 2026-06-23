# Initial EDA Summary

## Clear Ledger Personal Finance Coach

This summary documents the first exploratory review of the three source datasets used for the Personal Finance Coach project. The EDA was performed with Polars and supported by notebook-based inspection.

## Dataset 1: `users.csv`

### Three Things Noticed

1. The dataset contains `100` customer records and `15` columns. It includes demographic fields, location fields, income, debt, credit score, number of credit cards, and monthly discretionary limit.

2. The money fields are stored as formatted strings, such as `$53,702 ` and `$2,238 `. These fields need cleaning before modeling or dashboard calculations. The cleaned fields created during analysis were:
   - `per_capita_income_clean`
   - `yearly_income_clean`
   - `total_debt_clean`
   - `monthly_limit_clean`

3. Monthly discretionary limits vary widely across users. The minimum monthly limit is `$17.00`, the average is `$1,844.23`, and the maximum is `$5,282.00`. The required demo user `1696` is present and has a monthly discretionary limit of `$2,238.00`.

## Dataset 2: `cards.csv`

### Three Things Noticed

1. The dataset contains `300` card records and `13` columns. Each card connects back to a customer using `client_id`, and transactions connect to cards through `card_id`.

2. Mastercard and Visa are the dominant card brands. The dataset includes:
   - Mastercard: `160`
   - Visa: `106`
   - Amex: `21`
   - Discover: `13`

3. Most cards have chip capability. The dataset contains `270` chip-enabled cards and `30` non-chip cards. Required demo user `1696` has one Mastercard debit card with card ID `2408`.

## Dataset 3: `transactions.csv`

### Three Things Noticed

1. The transaction dataset is the largest source file, with `699,938` rows and `12` columns. It covers transactions from `2010-01-01` through `2019-10-31`.

2. The most common missing fields are expected transaction-quality fields rather than core analytical fields:
   - `errors`: `688,666` missing values, because most transactions have no error
   - `zip`: `75,571` missing values
   - `merchant_state`: `70,886` missing values

   Missing `zip` and `merchant_state` values are allowed because online transactions often do not include physical merchant geography.

3. The most frequent transaction method is swipe, followed by chip and online transactions:
   - Swipe Transaction: `367,936`
   - Chip Transaction: `261,427`
   - Online Transaction: `70,575`

   The required demo user `1696` has `30,672` transactions. For this user, transaction amounts range from `$-499.00` to `$1,916.19`.

## User 1696 Summary

User `1696` is the required user for the final dashboard and chat interface.

Key values:

- Monthly discretionary limit: `$2,238.00`
- Latest month in output: `2018-02`
- Month-to-date discretionary spend: `$17,627.59`
- Projected month-end spend: `$17,627.59`
- Days until limit: `0`
- Limit status: `Already over monthly limit`

## EDA Implications For The Final App

The EDA shows that the final pipeline needs to:

1. Clean currency strings before aggregation.
2. Validate and preserve the `client_id` and `card_id` relationships.
3. Treat missing merchant geography as acceptable for online transactions.
4. Join MCC codes to create readable spending categories.
5. Focus the final dashboard and chat interface on user `1696`.
