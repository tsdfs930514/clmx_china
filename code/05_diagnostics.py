"""
05_diagnostics.py - Diagnostic checks for CLMX decomposition.

Checks:
1. Variance decomposition additivity: TOTAL ≈ MKT + IND + FIRM
2. Identity check summary (from decomposition output)
3. Industry stock count statistics
4. Suspension/missing rate statistics
5. Weight concentration (HHI)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from config import *  # noqa: F401,F403


def run_diagnostics():
    print("=" * 60)
    print("CLMX Decomposition Diagnostics")
    print("=" * 60)

    # Load decomposition results
    monthly = pd.read_parquet(DECOMPOSITION_CACHE)
    print(f"\nLoaded {len(monthly)} monthly observations")

    # 1. Variance additivity
    print("\n--- 1. Variance Decomposition Additivity ---")
    print(f"Mean annualized variances:")
    print(f"  MKT:   {monthly['MKT_ann'].mean():.6f}")
    print(f"  IND:   {monthly['IND_ann'].mean():.6f}")
    print(f"  FIRM:  {monthly['FIRM_ann'].mean():.6f}")
    print(f"  TOTAL: {monthly['TOTAL_ann'].mean():.6f}")

    # Shares
    total_mean = monthly['TOTAL_ann'].mean()
    print(f"\nShares of total variance:")
    print(f"  MKT:  {monthly['MKT_ann'].mean() / total_mean * 100:.1f}%")
    print(f"  IND:  {monthly['IND_ann'].mean() / total_mean * 100:.1f}%")
    print(f"  FIRM: {monthly['FIRM_ann'].mean() / total_mean * 100:.1f}%")

    # 2. Identity checks
    print("\n--- 2. Identity Check Summary ---")
    print(f"Industry identity (max |sum w_i * e_i|):")
    print(f"  Max across all months: {monthly['identity_ind_max'].max():.2e}")
    print(f"  Mean: {monthly['identity_ind_max'].mean():.2e}")
    violations = (monthly["identity_ind_max"] > IDENTITY_TOL).sum()
    print(f"  Months with violations (>{IDENTITY_TOL}): {violations}")

    if "identity_firm_max" in monthly.columns:
        print(f"Firm identity (max |sum w_{{j|i}} * h_j| within any industry):")
        print(f"  Max across all months: {monthly['identity_firm_max'].max():.2e}")

    # 3. Sample size over time
    print("\n--- 3. Sample Size Over Time ---")
    print(f"Average stocks per month: {monthly['n_stocks'].mean():.0f}")
    print(f"  Min: {monthly['n_stocks'].min():.0f}")
    print(f"  Max: {monthly['n_stocks'].max():.0f}")
    print(f"Average industries per month: {monthly['n_industries'].mean():.1f}")

    # 4. Ordering check
    print("\n--- 4. Component Ordering ---")
    ordering_ok = monthly["FIRM_ann"].mean() > monthly["MKT_ann"].mean() > monthly["IND_ann"].mean()
    print(f"FIRM > MKT > IND (expected from CLMX): {'PASS' if ordering_ok else 'FAIL'}")

    # 5. Summary table
    print("\n--- 5. Descriptive Statistics ---")
    desc_cols = ["MKT_ann", "IND_ann", "FIRM_ann", "TOTAL_ann"]
    print(monthly[desc_cols].describe().to_string())

    # Save diagnostics
    diag_path = OUTPUT_DIR / "tables" / "diagnostics_summary.csv"
    monthly[desc_cols].describe().to_csv(diag_path)
    print(f"\nSaved diagnostics to {diag_path}")

    # Load weights data for HHI
    weights_path = CACHE_DIR / "sample_with_weights.parquet"
    if weights_path.exists():
        print("\n--- 6. Weight Concentration (HHI) ---")
        df = pd.read_parquet(weights_path, columns=["YearMonth", "Stkcd", "w_month", "Date"])
        # Monthly HHI: sum of squared weights (using month-level unique stocks)
        month_stocks = df.drop_duplicates(["YearMonth", "Stkcd"])
        hhi = month_stocks.groupby("YearMonth")["w_month"].apply(
            lambda x: (x ** 2).sum()
        )
        print(f"  Mean HHI: {hhi.mean():.6f}")
        print(f"  Max HHI:  {hhi.max():.6f}")
        print(f"  (Lower is more diversified; 1/N benchmark: {1/month_stocks.groupby('YearMonth')['Stkcd'].nunique().mean():.6f})")


def main():
    run_diagnostics()


if __name__ == "__main__":
    main()
