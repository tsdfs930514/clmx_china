"""
04_decompose.py - CLMX three-level volatility decomposition (vectorized).

Implements Campbell, Lettau, Malkiel & Xu (2001) decomposition:
  R_j = R_m + e_i + h_j    (simplified, no betas)
  where:
    R_m = sum(w_j * R_j)           [market return, value-weighted]
    R_i = sum(w_{j|i} * R_j)       [industry return, within-industry VW]
    e_i = R_i - R_m                [industry residual]
    h_j = R_j - R_i                [firm residual]

Monthly variance components (CLMX Eq. 17-22):
  MKT_t  = sum_{d in t} R_m,d^2
  IND_t  = sum_i w_i * sum_{d in t} e_{i,d}^2
  FIRM_t = sum_i w_i * sum_{j in i} w_{j|i} * sum_{d in t} h_{j,d}^2

Output: F:/volatile/clmx_china/data/decomposition_monthly.parquet
"""

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from config import *  # noqa: F401,F403


def merge_small_industries(df: pd.DataFrame) -> pd.DataFrame:
    """Merge industries with < INDUSTRY_MIN_STOCKS into 'Other'."""
    # Count unique stocks per industry-month
    ind_counts = (
        df.groupby(["YearMonth", "Csrciccd2"])["Stkcd"]
        .nunique()
        .reset_index(name="n_stocks")
    )
    # Merge small_ind into df to identify rows to change
    small = ind_counts[ind_counts["n_stocks"] < INDUSTRY_MIN_STOCKS][
        ["YearMonth", "Csrciccd2"]
    ]
    if len(small) == 0:
        return df

    df = df.merge(
        small.assign(_small=True),
        on=["YearMonth", "Csrciccd2"],
        how="left",
    )
    n_merged = df["_small"].sum()
    df.loc[df["_small"] == True, "Csrciccd2"] = "Other"  # noqa: E712
    df.drop(columns=["_small"], inplace=True)
    print(f"Merged {n_merged:,} obs from small industries into 'Other'")
    return df


def run_decomposition(df: pd.DataFrame) -> pd.DataFrame:
    """
    Vectorized CLMX decomposition.

    Strategy: compute everything at stock-day level using groupby,
    then aggregate to monthly. Avoids Python for-loops over days.
    """
    t0 = time.time()
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])
    df["YearMonth"] = df["Date"].dt.to_period("M")

    # Merge small industries
    df = merge_small_industries(df)

    # === Step 1: Daily re-normalized weights ===
    # w_month is the month-start weight; re-normalize within each day's available stocks
    daily_w_sum = df.groupby("Date")["w_month"].transform("sum")
    df["w_day"] = df["w_month"] / daily_w_sum

    # === Step 2: Market return (daily) ===
    df["_wR"] = df["w_day"] * df["Dret"]
    R_m_daily = df.groupby("Date")["_wR"].sum().rename("R_m")
    df = df.merge(R_m_daily, on="Date", how="left")

    # === Step 3: Industry weights and returns ===
    # Industry weight = sum of stock weights within industry on each day
    df["w_ind"] = df.groupby(["Date", "Csrciccd2"])["w_day"].transform("sum")

    # Within-industry weight (normalized)
    df["w_within"] = df["w_day"] / df["w_ind"]

    # Industry return = within-industry value-weighted return
    df["_wR_ind"] = df["w_within"] * df["Dret"]
    R_i_daily = (
        df.groupby(["Date", "Csrciccd2"])["_wR_ind"]
        .sum()
        .rename("R_i")
        .reset_index()
    )
    df = df.merge(R_i_daily, on=["Date", "Csrciccd2"], how="left")

    # === Step 4: Residuals ===
    df["e_i"] = df["R_i"] - df["R_m"]  # industry residual
    df["h_j"] = df["Dret"] - df["R_i"]  # firm residual

    # === Step 5: Identity checks (sample of days) ===
    # Check: sum(w_i * e_i) = 0 for each day
    # Since e_i is constant within industry and w_i = sum of w_day within industry,
    # we can check using unique industry-day combinations
    ind_day = df.drop_duplicates(["Date", "Csrciccd2"])[["Date", "Csrciccd2", "w_ind", "e_i"]]
    ind_day["_we"] = ind_day["w_ind"] * ind_day["e_i"]
    identity_ind = ind_day.groupby("Date")["_we"].sum().abs()
    n_violations_ind = (identity_ind > IDENTITY_TOL).sum()
    print(f"Industry identity check: {n_violations_ind} violations out of {len(identity_ind)} days")
    print(f"  Max |sum(w_i * e_i)|: {identity_ind.max():.2e}")

    # Check: sum(w_{j|i} * h_j) = 0 for each industry-day
    df["_wh"] = df["w_within"] * df["h_j"]
    identity_firm = df.groupby(["Date", "Csrciccd2"])["_wh"].sum().abs()
    n_violations_firm = (identity_firm > IDENTITY_TOL).sum()
    print(f"Firm identity check: {n_violations_firm} violations out of {len(identity_firm)} industry-days")
    print(f"  Max |sum(w_{{j|i}} * h_j)|: {identity_firm.max():.2e}")

    # === Step 6: Squared components ===
    df["R_m_sq"] = df["R_m"] ** 2
    df["e_i_sq"] = df["e_i"] ** 2
    df["h_j_sq"] = df["h_j"] ** 2

    # === Step 7: Monthly aggregation ===
    # MKT_t = sum_d R_m,d^2 (one value per day, so use unique days)
    mkt_monthly = (
        df.drop_duplicates("Date")
        .groupby("YearMonth")
        .agg(
            MKT=("R_m_sq", "sum"),
            n_days=("Date", "count"),
        )
    )

    # IND_t = sum_i w_i * sum_d e_{i,d}^2
    # = sum over days [ sum_i w_i * e_{i,d}^2 ]
    # At industry-day level: w_i * e_i^2, then sum over industries per day, then sum over days per month
    ind_day["_we_sq"] = ind_day["w_ind"] * ind_day["e_i"] ** 2
    # Need YearMonth for ind_day
    date_to_ym = df[["Date", "YearMonth"]].drop_duplicates()
    ind_day = ind_day.merge(date_to_ym, on="Date", how="left")
    ind_monthly = ind_day.groupby("YearMonth")["_we_sq"].sum().rename("IND")

    # FIRM_t = sum_i w_i * sum_j w_{j|i} * sum_d h_{j,d}^2
    # At stock-day level: w_day * h_j^2 (since w_day = w_i * w_{j|i})
    # Then sum over all stocks per day, then sum over days per month
    df["_wh_sq"] = df["w_day"] * df["h_j_sq"]
    firm_monthly = df.groupby("YearMonth")["_wh_sq"].sum().rename("FIRM")

    # === EW (Equal-Weighted) three-component decomposition ===
    # EW market return: (1/N_d) * sum_j R_j,d
    ew_Rm = df.groupby("Date")["Dret"].mean().rename("EW_Rm")
    df = df.merge(ew_Rm, on="Date", how="left")

    # EW industry return: (1/n_{i,d}) * sum_{j in i} R_j,d
    ew_Ri = (
        df.groupby(["Date", "Csrciccd2"])["Dret"]
        .mean()
        .rename("EW_Ri")
        .reset_index()
    )
    df = df.merge(ew_Ri, on=["Date", "Csrciccd2"], how="left")

    # EW residuals
    df["ew_e_i"] = df["EW_Ri"] - df["EW_Rm"]
    df["ew_h_j"] = df["Dret"] - df["EW_Ri"]

    # EW_MKT = sum_d (EW_Rm_d)^2
    ew_mkt_daily = df.drop_duplicates("Date")[["Date", "YearMonth", "EW_Rm"]]
    ew_mkt_daily["_ew_Rm_sq"] = ew_mkt_daily["EW_Rm"] ** 2
    ew_mkt_monthly = ew_mkt_daily.groupby("YearMonth")["_ew_Rm_sq"].sum().rename("EW_MKT")

    # EW_IND = sum_d (1/K_d) * sum_i (ew_e_i,d)^2
    # where K_d = number of industries on day d
    ew_ind_day = df.drop_duplicates(["Date", "Csrciccd2"])[["Date", "Csrciccd2", "ew_e_i"]].copy()
    ew_ind_day["_ew_e_sq"] = ew_ind_day["ew_e_i"] ** 2
    # (1/K) * sum_i e_i^2 per day
    ew_ind_daily_mean = ew_ind_day.groupby("Date")["_ew_e_sq"].mean()
    ew_ind_daily_ym = ew_ind_daily_mean.reset_index()
    ew_ind_daily_ym.columns = ["Date", "_ew_ind_mean"]
    ew_ind_daily_ym = ew_ind_daily_ym.merge(date_to_ym, on="Date")
    ew_ind_monthly = ew_ind_daily_ym.groupby("YearMonth")["_ew_ind_mean"].sum().rename("EW_IND")

    # EW_FIRM = sum_d (1/N_d) * sum_j (ew_h_j,d)^2
    df["_ew_h_sq"] = df["ew_h_j"] ** 2
    ew_firm_daily = df.groupby("Date")["_ew_h_sq"].mean()
    ew_firm_daily_ym = ew_firm_daily.reset_index()
    ew_firm_daily_ym.columns = ["Date", "_ew_firm_mean"]
    ew_firm_daily_ym = ew_firm_daily_ym.merge(date_to_ym, on="Date")
    ew_firm_monthly = ew_firm_daily_ym.groupby("YearMonth")["_ew_firm_mean"].sum().rename("EW_FIRM")

    # Sample stats
    stats_monthly = df.groupby("YearMonth").agg(
        n_stocks=("Stkcd", "nunique"),
        n_industries=("Csrciccd2", "nunique"),
    )

    # Identity stats per month
    identity_ind_monthly = identity_ind.reset_index()
    identity_ind_monthly.columns = ["Date", "identity_ind"]
    identity_ind_monthly = identity_ind_monthly.merge(date_to_ym, on="Date")
    identity_monthly = identity_ind_monthly.groupby("YearMonth")["identity_ind"].max().rename("identity_ind_max")

    # Combine
    monthly = (
        mkt_monthly
        .join(ind_monthly)
        .join(firm_monthly)
        .join(ew_mkt_monthly)
        .join(ew_ind_monthly)
        .join(ew_firm_monthly)
        .join(stats_monthly)
        .join(identity_monthly)
        .reset_index()
    )

    # Annualize
    monthly["MKT_ann"] = monthly["MKT"] * ANNUALIZE_FACTOR
    monthly["IND_ann"] = monthly["IND"] * ANNUALIZE_FACTOR
    monthly["FIRM_ann"] = monthly["FIRM"] * ANNUALIZE_FACTOR
    monthly["TOTAL_ann"] = monthly["MKT_ann"] + monthly["IND_ann"] + monthly["FIRM_ann"]
    monthly["EW_MKT_ann"] = monthly["EW_MKT"] * ANNUALIZE_FACTOR
    monthly["EW_IND_ann"] = monthly["EW_IND"] * ANNUALIZE_FACTOR
    monthly["EW_FIRM_ann"] = monthly["EW_FIRM"] * ANNUALIZE_FACTOR
    monthly["EW_TOTAL_ann"] = monthly["EW_MKT_ann"] + monthly["EW_IND_ann"] + monthly["EW_FIRM_ann"]

    # Timestamp for plotting
    monthly["Date"] = monthly["YearMonth"].dt.to_timestamp()

    elapsed = time.time() - t0
    print(f"\nDecomposition complete in {elapsed:.1f}s")
    print(f"  {len(monthly)} months, {df['Date'].nunique()} trading days")
    print(f"\nMean annualized variances:")
    print(f"  MKT:   {monthly['MKT_ann'].mean():.6f}")
    print(f"  IND:   {monthly['IND_ann'].mean():.6f}")
    print(f"  FIRM:  {monthly['FIRM_ann'].mean():.6f}")
    print(f"  TOTAL: {monthly['TOTAL_ann'].mean():.6f}")

    total_mean = monthly["TOTAL_ann"].mean()
    print(f"\nShares of total:")
    print(f"  MKT:  {monthly['MKT_ann'].mean() / total_mean * 100:.1f}%")
    print(f"  IND:  {monthly['IND_ann'].mean() / total_mean * 100:.1f}%")
    print(f"  FIRM: {monthly['FIRM_ann'].mean() / total_mean * 100:.1f}%")

    ordering = monthly["FIRM_ann"].mean() > monthly["MKT_ann"].mean() > monthly["IND_ann"].mean()
    print(f"\n  Ordering FIRM > MKT > IND: {'PASS' if ordering else 'CHECK'}")

    return monthly


def main():
    print("Loading sample with weights...")
    in_path = CACHE_DIR / "sample_with_weights.parquet"
    df = pd.read_parquet(in_path)
    print(f"Loaded {len(df):,} rows")

    monthly = run_decomposition(df)

    monthly.to_parquet(DECOMPOSITION_CACHE, index=False)
    print(f"\nSaved to {DECOMPOSITION_CACHE}")

    return monthly


if __name__ == "__main__":
    main()
