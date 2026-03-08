"""
02_sample_filter.py - Sample filtering for CLMX replication.

Filters applied:
1. Drop B-shares (Stkcd starting with 2 or 9)
2. Drop ST stocks (name contains ST patterns)
3. Drop first 20 trading days after IPO (per stock)
4. Keep only normal listing status
5. Drop rows with missing Dret, Clpr, or Lsttrdshr
6. Drop rows with missing industry code

Output: F:/volatile/clmx_china/data/filtered_sample.parquet
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from config import *  # noqa: F401,F403


def filter_sample(df: pd.DataFrame) -> pd.DataFrame:
    n0 = len(df)
    print(f"Starting sample: {n0:,} obs, {df['Stkcd'].nunique()} stocks")

    # 1. Keep only SSE/SZSE A-share codes
    # SSE: 600xxx, 601xxx, 603xxx, 605xxx, 688xxx (STAR)
    # SZSE: 000xxx, 001xxx, 002xxx, 003xxx, 300xxx, 301xxx (ChiNext)
    stkcd = df["Stkcd"].astype(str).str.strip()
    a_share_mask = stkcd.str.match(
        r"^(000|001|002|003|300|301|600|601|603|605|688)\d{3}$"
    )
    n_dropped = (~a_share_mask).sum()
    df = df[a_share_mask].copy()
    print(f"  After keeping A-shares only: {len(df):,} (dropped {n_dropped:,} non-A-share)")

    # 2. Drop ST stocks (by name at each date)
    if "Lstknm" in df.columns:
        mask_st = df["Lstknm"].astype(str).str.contains(
            r"(?:^|\*)ST|SST|S\s?ST", case=False, na=False
        )
        df = df[~mask_st].copy()
        print(f"  After dropping ST: {len(df):,} (dropped {mask_st.sum():,})")

    # 3. Drop IPO first N trading days
    df.sort_values(["Stkcd", "Date"], inplace=True)
    df["_seq"] = df.groupby("Stkcd").cumcount()
    mask_ipo = df["_seq"] < IPO_DROP_DAYS
    df = df[~mask_ipo].copy()
    df.drop(columns=["_seq"], inplace=True)
    print(f"  After dropping IPO first {IPO_DROP_DAYS} days: {len(df):,} (dropped {mask_ipo.sum():,})")

    # 4. Keep normal listing status
    if "Listedstate" in df.columns:
        before = len(df)
        df = df[df["Listedstate"] == "Norm"].copy()
        print(f"  After keeping Norm status: {len(df):,} (dropped {before - len(df):,})")

    # 5. Drop missing key fields
    before = len(df)
    df = df.dropna(subset=["Dret", "Clpr", "Lsttrdshr"])
    print(f"  After dropping missing Dret/Clpr/Lsttrdshr: {len(df):,} (dropped {before - len(df):,})")

    # Also drop zero or negative Clpr/Lsttrdshr
    before = len(df)
    df = df[(df["Clpr"] > 0) & (df["Lsttrdshr"] > 0)].copy()
    print(f"  After dropping non-positive Clpr/Lsttrdshr: {len(df):,} (dropped {before - len(df):,})")

    # 6. Drop missing industry code
    before = len(df)
    df = df[df["Csrciccd2"].notna() & (df["Csrciccd2"] != "")].copy()
    print(f"  After dropping missing industry: {len(df):,} (dropped {before - len(df):,})")

    # 7. Drop extreme returns (data errors: A-shares have 10%/20% daily limits)
    # Allow up to 22% to accommodate ChiNext/STAR 20% limits + rounding
    before = len(df)
    df = df[df["Dret"].abs() <= 0.22].copy()
    print(f"  After dropping |Dret| > 22%: {len(df):,} (dropped {before - len(df):,})")

    print(f"\nFinal sample: {len(df):,} obs, {df['Stkcd'].nunique()} stocks")
    print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"Industries: {df['Csrciccd2'].nunique()} unique codes")

    return df


def main():
    # Load from parquet cache
    print("Loading data from parquet cache...")
    df = pd.read_parquet(PARQUET_CACHE)
    print(f"Loaded {len(df):,} rows")

    # Apply filters
    df = filter_sample(df)

    # Save
    df.to_parquet(FILTERED_CACHE, index=False)
    print(f"\nSaved to {FILTERED_CACHE}")

    return df


if __name__ == "__main__":
    main()
