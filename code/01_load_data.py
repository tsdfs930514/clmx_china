"""
01_load_data.py - Load and merge data from CSVs and DRESSTK xlsx.

Strategy:
  - CSVs (stock_returns): Fast, have Dret + Csrciccd2 + Lstknm + DRfRet
  - DRESSTK xlsx (calamine engine): Needed for Lsttrdshr, Clpr, Listedstate
  - Merge on (Stkcd, Date), cache to parquet

Output: F:/volatile/clmx_china/data/dresstk_all.parquet
"""

import sys
import time
from pathlib import Path
import warnings

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from config import *  # noqa: F401,F403

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

DRESSTK_EXTRACT = {
    "股票代码_Stkcd": "Stkcd",
    "日期_Date": "Date",
    "已上市流通股(股)_Lsttrdshr": "Lsttrdshr",
    "收盘价(元)_Clpr": "Clpr",
    "上市状态_Listedstate": "Listedstate",
}


def load_csvs() -> pd.DataFrame:
    csv_files = sorted(STOCK_RETURNS_DIR.glob("RESSET_DRET_*.csv"))
    print(f"Loading {len(csv_files)} CSV files...")
    dfs = []
    t0 = time.time()
    for i, f in enumerate(csv_files, 1):
        df = pd.read_csv(
            f,
            usecols=["Stkcd", "Lstknm", "Csrciccd1", "Csrciccd2", "Date", "Dret", "DRfRet"],
            dtype={"Stkcd": str, "Csrciccd1": str, "Csrciccd2": str, "Lstknm": str},
            parse_dates=["Date"],
        )
        dfs.append(df)
    df_all = pd.concat(dfs, ignore_index=True)
    print(f"  CSVs: {len(df_all):,} rows in {time.time()-t0:.0f}s")
    return df_all


def load_dresstk() -> pd.DataFrame:
    xlsx_files = sorted(DRESSTK_DIR.glob("RESSET_DRESSTK_*.xlsx"))
    print(f"Loading {len(xlsx_files)} DRESSTK xlsx files (calamine)...")
    dfs = []
    t0 = time.time()
    for i, f in enumerate(xlsx_files, 1):
        df = pd.read_excel(f, engine="calamine")
        available = {c: v for c, v in DRESSTK_EXTRACT.items() if c in df.columns}
        df = df[list(available.keys())].copy()
        df.rename(columns=available, inplace=True)
        dfs.append(df)
        if i % 10 == 0:
            print(f"  {i}/{len(xlsx_files)} ({time.time()-t0:.0f}s)")
    df_all = pd.concat(dfs, ignore_index=True)
    df_all["Stkcd"] = df_all["Stkcd"].astype(str).str.zfill(6)
    print(f"  DRESSTK: {len(df_all):,} rows in {time.time()-t0:.0f}s")
    return df_all


def main():
    if PARQUET_CACHE.exists():
        print(f"Cache exists: {PARQUET_CACHE}")
        df = pd.read_parquet(PARQUET_CACHE)
        print(f"  {len(df):,} rows, {df['Stkcd'].nunique()} stocks, "
              f"{df['Date'].min()} to {df['Date'].max()}")
        return df

    returns_df = load_csvs()
    mktcap_df = load_dresstk()

    # Standardize types
    returns_df["Stkcd"] = returns_df["Stkcd"].astype(str).str.strip().str.zfill(6)
    returns_df["Date"] = pd.to_datetime(returns_df["Date"])
    mktcap_df["Date"] = pd.to_datetime(mktcap_df["Date"])
    returns_df["Dret"] = pd.to_numeric(returns_df["Dret"], errors="coerce")
    mktcap_df["Lsttrdshr"] = pd.to_numeric(mktcap_df["Lsttrdshr"], errors="coerce")
    mktcap_df["Clpr"] = pd.to_numeric(mktcap_df["Clpr"], errors="coerce")

    # Merge
    print("Merging...")
    df = returns_df.merge(mktcap_df, on=["Stkcd", "Date"], how="inner")
    print(f"  {len(df):,} rows ({len(df)/len(returns_df)*100:.1f}% matched)")

    df.sort_values(["Stkcd", "Date"], inplace=True)
    df.reset_index(drop=True, inplace=True)

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(PARQUET_CACHE, index=False)
    print(f"Saved to {PARQUET_CACHE}")
    print(f"  {df['Stkcd'].nunique()} stocks, {df['Date'].min()} to {df['Date'].max()}")

    return df


if __name__ == "__main__":
    main()
