"""
03_weights.py - Compute month-start tradable market cap weights.

Weight scheme (following CLMX baseline):
- Weight = tradable market cap at month-start (last trading day of previous month)
- w_j = Lsttrdshr_{t-1} * Clpr_{t-1} for stock j
- Weights are fixed within each month
- Weights re-normalized within available (trading) stocks each day

Output: Adds 'YearMonth' and 'w_month' columns to the filtered data.
        Saves to F:/volatile/clmx_china/data/sample_with_weights.parquet
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from config import *  # noqa: F401,F403


def compute_monthly_weights(df: pd.DataFrame) -> pd.DataFrame:
    """Compute month-start tradable market cap weights."""

    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])

    # Year-month identifier
    df["YearMonth"] = df["Date"].dt.to_period("M")

    # Tradable market cap = Lsttrdshr * Clpr
    df["FlowMktCap"] = df["Lsttrdshr"] * df["Clpr"]

    # Get month-end market cap for each stock (last trading day of month)
    # This becomes the weight for NEXT month
    df.sort_values(["Stkcd", "Date"], inplace=True)

    # For each stock-month, get the last day's market cap
    month_end = (
        df.groupby(["Stkcd", "YearMonth"])
        .agg(
            MonthEndCap=("FlowMktCap", "last"),
            MonthEndDate=("Date", "max"),
        )
        .reset_index()
    )

    # Shift forward: month-end cap becomes next month's weight
    month_end.sort_values(["Stkcd", "YearMonth"], inplace=True)
    month_end["NextYearMonth"] = month_end.groupby("Stkcd")["YearMonth"].shift(-1)

    # Create weight lookup: (Stkcd, NextYearMonth) -> MonthEndCap
    weight_lookup = month_end.dropna(subset=["NextYearMonth"]).copy()
    weight_lookup = weight_lookup[["Stkcd", "NextYearMonth", "MonthEndCap"]].rename(
        columns={"NextYearMonth": "YearMonth", "MonthEndCap": "w_raw"}
    )

    # Merge weights back to daily data
    df = df.merge(weight_lookup, on=["Stkcd", "YearMonth"], how="left")

    # Drop first month for each stock (no lagged weight available)
    before = len(df)
    df = df.dropna(subset=["w_raw"]).copy()
    print(f"Dropped {before - len(df):,} obs without lagged weights (first month per stock)")

    # Normalize weights within each month (total market weight)
    month_total_w = df.groupby("YearMonth")["w_raw"].transform("sum")
    df["w_month"] = df["w_raw"] / month_total_w

    # Verify normalization
    w_check = df.groupby("YearMonth")["w_month"].sum()
    assert np.allclose(w_check, 1.0, atol=1e-10), "Weights don't sum to 1!"
    print(f"Weight normalization check passed (all months sum to 1.0)")

    # Summary stats
    print(f"\nWeight summary by year:")
    df["Year"] = df["Date"].dt.year
    yearly = df.groupby("Year").agg(
        n_stocks=("Stkcd", "nunique"),
        max_w=("w_month", "max"),
        hhi=("w_month", lambda x: (x ** 2).sum() / len(x.unique()) if len(x) > 0 else 0),
    )
    print(yearly.to_string())
    df.drop(columns=["Year"], inplace=True)

    return df


def main():
    print("Loading filtered sample...")
    df = pd.read_parquet(FILTERED_CACHE)
    print(f"Loaded {len(df):,} rows")

    df = compute_monthly_weights(df)

    out_path = CACHE_DIR / "sample_with_weights.parquet"
    df.to_parquet(out_path, index=False)
    print(f"\nSaved to {out_path}")
    print(f"Final: {len(df):,} obs, {df['Stkcd'].nunique()} stocks, "
          f"{df['YearMonth'].nunique()} months")

    return df


if __name__ == "__main__":
    main()
