from pathlib import Path

import polars as pl


BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "Dataset"
OUTPUT_DIR = BASE_DIR / "Output"


def money_to_float(value: str) -> float:
    return float(value.replace("$", "").replace(",", "").strip())


def test_money_strings_convert_correctly():
    assert money_to_float("$2,238 ") == 2238.0
    assert money_to_float("$17,627.59") == 17627.59
    assert money_to_float("$-89.00") == -89.0


def test_user_1696_exists():
    users = pl.read_csv(DATASET_DIR / "users.csv")

    user_count = users.filter(pl.col("id") == 1696).height

    assert user_count == 1


def test_monthly_limit_is_2238():
    users = pl.read_csv(DATASET_DIR / "users.csv")

    monthly_limit = (
        users
        .filter(pl.col("id") == 1696)
        .select(
            pl.col("monthly_discretionary_limits")
            .str.replace_all(r"[$, ]", "")
            .cast(pl.Float64)
        )
        .item()
    )

    assert monthly_limit == 2238.0


def test_category_buckets_are_created():
    category_summary = pl.read_csv(OUTPUT_DIR / "category_bucket_summary_1696.csv")
    expected_buckets = {
        "Transportation",
        "Groceries",
        "Dining",
        "Shopping",
        "Utilities",
        "Insurance",
        "Transfers",
        "Other",
    }

    actual_buckets = set(category_summary["category_bucket"].to_list())

    assert expected_buckets.issubset(actual_buckets)


def test_projected_spend_is_not_below_mtd_spend():
    prediction = pl.read_csv(OUTPUT_DIR / "prediction_summary_1696.csv").row(
        0,
        named=True,
    )

    assert prediction["projected_month_end_spend"] >= prediction["month_to_date_spend"]


def test_recommendations_table_has_3_ranked_rows():
    recommendations = pl.read_csv(OUTPUT_DIR / "recommendations_1696.csv")

    assert recommendations.height == 3
    assert recommendations["rank"].to_list() == [1, 2, 3]
