"""
06_plot.py - Generate CLMX replication figures.

Produces 13 figures with unified Mediterranean color palette.
"""

import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from config import *  # noqa: F401,F403

PE_CACHE = CACHE_DIR / "pe_monthly.parquet"

# ── Color Palette (Mediterranean) ──────────────────────────────────────
C_MKT = "#264653"   # dark teal — market
C_IND = "#2A9D8F"   # teal green — industry
C_FIRM = "#E76F51"  # terracotta — firm
C_VW = "#264653"    # indigo — value-weighted
C_EW = "#2A9D8F"    # teal — equal-weighted
C_PE = "#F4A261"    # sandy orange — PE / accent
C_AREA = "#A8B2BD"  # warm grey — n_stocks area
C_TOTAL = "#5E4FA2" # muted purple — total volatility
C_CN = "#E76F51"    # terracotta — China bars
C_US = "#264653"    # dark teal — US bars
C_EVENT = "#8D99AE" # blue-grey — event lines
COMP_COLORS = [C_MKT, C_IND, C_FIRM]

# ── Global rcParams ────────────────────────────────────────────────────
plt.rcParams.update({
    "font.sans-serif": ["SimHei", "Microsoft YaHei", "Arial"],
    "axes.unicode_minus": False,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.5,
})


# ── Helpers ────────────────────────────────────────────────────────────

def add_events(ax, ymax):
    """Add vertical event lines."""
    for date_str, label in EVENTS.items():
        try:
            d = pd.Timestamp(date_str + "-01")
            ax.axvline(d, color=C_EVENT, ls="--", alpha=0.7, lw=1.2)
            ax.text(d, ymax * 0.96, label, rotation=90,
                    fontsize=8, va="top", ha="right", color="#555555",
                    fontweight="bold")
        except Exception:
            pass


def _ts_setup(ax, dates):
    """Common time-series axis formatting."""
    ax.xaxis.set_major_locator(mdates.YearLocator(5))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(dates.min(), dates.max())


def _save(fig, filename):
    out = FIGURES_DIR / filename
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {out}")


# ── Figure 1-3: Single component (variance) ───────────────────────────

def plot_single_component(monthly, col, title, ylabel, filename, color):
    fig, ax = plt.subplots(figsize=(12, 4.5))
    dates, vals = monthly["Date"], monthly[col]
    ma = vals.rolling(MOVING_AVG_WINDOW, min_periods=6).mean()

    ax.bar(dates, vals, width=25, alpha=0.25, color=color, label="Monthly")
    ax.plot(dates, ma, color=color, lw=2.2, label=f"{MOVING_AVG_WINDOW}-mo MA")
    add_events(ax, vals.max())
    ax.set_title(title, fontsize=15)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.set_xlabel("Year", fontsize=11)
    ax.legend(loc="upper right", framealpha=0.9)
    _ts_setup(ax, dates)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 4: Combined overlay ─────────────────────────────────────────

def plot_combined(monthly, filename="fig4_combined.png"):
    fig, ax = plt.subplots(figsize=(12, 5))
    dates = monthly["Date"]
    for col, color, lab in [
        ("MKT_ann", C_MKT, "MKT (Market)"),
        ("IND_ann", C_IND, "IND (Industry)"),
        ("FIRM_ann", C_FIRM, "FIRM (Firm)"),
    ]:
        ma = monthly[col].rolling(MOVING_AVG_WINDOW, min_periods=6).mean()
        ax.plot(dates, ma, color=color, lw=2.2, label=lab)

    ymax = max(monthly[c].rolling(MOVING_AVG_WINDOW, min_periods=6).mean().max()
               for c in ["MKT_ann", "IND_ann", "FIRM_ann"])
    add_events(ax, ymax)
    ax.set_title("CLMX Volatility Decomposition: China A-shares\n"
                 "(12-month Moving Average, Annualized)", fontsize=15)
    ax.set_ylabel("Annualized Variance", fontsize=11)
    ax.set_xlabel("Year", fontsize=11)
    ax.legend(loc="upper right", fontsize=10, framealpha=0.9)
    _ts_setup(ax, dates)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 5: Number of stocks + FIRM ──────────────────────────────────

def plot_nstocks(monthly, filename="fig5_nstocks.png"):
    fig, ax1 = plt.subplots(figsize=(12, 4.5))
    dates = monthly["Date"]
    ns = monthly["n_stocks"]
    firm_ma = monthly["FIRM_ann"].rolling(MOVING_AVG_WINDOW, min_periods=6).mean()

    ax1.fill_between(dates, 0, ns, alpha=0.25, color=C_AREA, label="Number of Stocks")
    ax1.plot(dates, ns, color=C_AREA, lw=0.8)
    ax1.set_ylabel("Number of A-share Stocks", fontsize=11, color="#555")
    ax1.tick_params(axis="y", labelcolor="#555")
    ax1.set_ylim(0, ns.max() * 1.15)

    ax2 = ax1.twinx()
    ax2.spines["right"].set_visible(True)
    ax2.plot(dates, firm_ma, color=C_FIRM, lw=2.5, label="FIRM 12-mo MA")
    ax2.set_ylabel("FIRM Annualized Variance", fontsize=11, color=C_FIRM)
    ax2.tick_params(axis="y", labelcolor=C_FIRM)

    add_events(ax1, ns.max() * 1.15)
    ax1.set_title("Number of A-share Stocks and FIRM Volatility", fontsize=15)
    ax1.set_xlabel("Year", fontsize=11)
    _ts_setup(ax1, dates)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", framealpha=0.9)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 6: Variance shares (stacked area) ──────────────────────────

def _compute_shares(monthly, mkt_col, ind_col, firm_col):
    mkt = monthly[mkt_col].rolling(MOVING_AVG_WINDOW, min_periods=6).mean()
    ind = monthly[ind_col].rolling(MOVING_AVG_WINDOW, min_periods=6).mean()
    frm = monthly[firm_col].rolling(MOVING_AVG_WINDOW, min_periods=6).mean()
    tot = mkt + ind + frm
    return mkt / tot * 100, ind / tot * 100, frm / tot * 100


def plot_variance_shares(monthly, filename="fig6_shares.png"):
    fig, ax = plt.subplots(figsize=(12, 4.5))
    dates = monthly["Date"]
    ms, is_, fs = _compute_shares(monthly, "MKT_ann", "IND_ann", "FIRM_ann")

    ax.stackplot(dates, ms, is_, fs,
                 labels=["MKT (Market)", "IND (Industry)", "FIRM (Firm)"],
                 colors=COMP_COLORS, alpha=0.75)
    add_events(ax, 100)
    ax.set_title("Variance Decomposition Shares: China A-shares\n"
                 "(12-month Moving Average)", fontsize=15)
    ax.set_ylabel("Share of Total Variance (%)", fontsize=11)
    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylim(0, 100)
    ax.legend(loc="upper right", fontsize=10, framealpha=0.9)
    _ts_setup(ax, dates)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 7: VW total volatility ─────────────────────────────────────

def _plot_total(ax, dates, std, std_ma, color, title):
    ax.bar(dates, std, width=25, alpha=0.2, color=color, label="Monthly")
    ax.plot(dates, std_ma, color=color, lw=2.2, label=f"{MOVING_AVG_WINDOW}-mo MA")
    add_events(ax, std.max())
    ax.set_title(title, fontsize=12, loc="left", fontweight="bold")
    ax.set_ylabel("Annualized Std Dev (%)", fontsize=10)
    ax.legend(loc="upper right", fontsize=9, framealpha=0.9)
    m = std_ma.mean()
    ax.axhline(m, color=color, ls=":", alpha=0.45)
    ax.text(dates.iloc[-1], m, f" Mean={m:.1f}%", fontsize=9, va="bottom", color=color)


def plot_total_volatility(monthly, filename="fig7_total_vol.png"):
    fig, ax = plt.subplots(figsize=(12, 4.5))
    dates = monthly["Date"]
    std = np.sqrt(monthly["TOTAL_ann"]) * 100
    std_ma = std.rolling(MOVING_AVG_WINDOW, min_periods=6).mean()

    _plot_total(ax, dates, std, std_ma, C_VW,
                "Value-Weighted (VW) Total Volatility")
    ax.set_xlabel("Year", fontsize=11)
    _ts_setup(ax, dates)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 10: EW total volatility ────────────────────────────────────

def plot_ew_total_volatility(monthly, filename="fig10_ew_total_vol.png"):
    fig, ax = plt.subplots(figsize=(12, 4.5))
    dates = monthly["Date"]
    std = np.sqrt(monthly["EW_TOTAL_ann"]) * 100
    std_ma = std.rolling(MOVING_AVG_WINDOW, min_periods=6).mean()

    _plot_total(ax, dates, std, std_ma, C_EW,
                "Equal-Weighted (EW) Total Volatility")
    ax.set_xlabel("Year", fontsize=11)
    _ts_setup(ax, dates)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 11: VW + EW two-panel ──────────────────────────────────────

def plot_vw_ew_combined(monthly, filename="fig11_vw_ew_total.png"):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    dates = monthly["Date"]
    vw = np.sqrt(monthly["TOTAL_ann"]) * 100
    ew = np.sqrt(monthly["EW_TOTAL_ann"]) * 100
    ymax = max(vw.max(), ew.max()) * 1.05

    for ax, std, color, title in [
        (ax1, vw, C_VW, "Value-Weighted (VW) Total Volatility"),
        (ax2, ew, C_EW, "Equal-Weighted (EW) Total Volatility"),
    ]:
        std_ma = std.rolling(MOVING_AVG_WINDOW, min_periods=6).mean()
        _plot_total(ax, dates, std, std_ma, color, title)
        ax.set_ylim(0, ymax)

    ax2.set_xlabel("Year", fontsize=11)
    _ts_setup(ax2, dates)
    fig.suptitle("Total Volatility of a Typical A-share Stock\n"
                 "(Annualized Standard Deviation)", fontsize=15, y=1.01)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 12: VW + EW shares (Campbell 2022 Fig 4) ───────────────────

def plot_shares_vw_ew(monthly, filename="fig12_shares_vw_ew.png"):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8.5), sharex=True)
    dates = monthly["Date"]
    labels = ["MKT (Market)", "IND (Industry)", "FIRM (Firm)"]

    panels = [
        (ax1, "MKT_ann", "IND_ann", "FIRM_ann",
         "Value-Weighted (VW) Shares"),
        (ax2, "EW_MKT_ann", "EW_IND_ann", "EW_FIRM_ann",
         "Equal-Weighted (EW) Shares"),
    ]
    for ax, mc, ic, fc, title in panels:
        ms, is_, fs = _compute_shares(monthly, mc, ic, fc)
        ax.stackplot(dates, ms, is_, fs, labels=labels,
                     colors=COMP_COLORS, alpha=0.75)
        add_events(ax, 100)
        ax.set_title(title, fontsize=12, loc="left", fontweight="bold")
        ax.set_ylabel("Share (%)", fontsize=10)
        ax.set_ylim(0, 100)
        ax.legend(loc="upper right", fontsize=9, framealpha=0.9)

    ax2.set_xlabel("Year", fontsize=11)
    _ts_setup(ax2, dates)
    fig.suptitle("Shares in Total Variance: China A-shares\n"
                 "(12-month Moving Average)", fontsize=15, y=1.01)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 8: FIRM vs PE ──────────────────────────────────────────────

def build_pe_cache():
    """Extract monthly market-cap-weighted PE from DRESSTK xlsx files."""
    if PE_CACHE.exists():
        print(f"PE cache exists: {PE_CACHE}")
        return pd.read_parquet(PE_CACHE)

    print("Building PE monthly cache from DRESSTK xlsx files...")
    import glob
    xlsx_files = sorted(glob.glob(str(DRESSTK_DIR / "RESSET_DRESSTK_*.xlsx")))
    print(f"Found {len(xlsx_files)} xlsx files")

    pe_col_map = {
        "股票代码_Stkcd": "Stkcd",
        "日期_Date": "Date",
        "市盈率_PE": "PE",
        "已上市流通股(股)_Lsttrdshr": "Lsttrdshr",
        "收盘价(元)_Clpr": "Clpr",
    }
    chunks = []
    for i, f in enumerate(xlsx_files):
        df = pd.read_excel(f, usecols=list(pe_col_map.keys()), engine="calamine")
        df.rename(columns=pe_col_map, inplace=True)
        chunks.append(df)
        if (i + 1) % 10 == 0:
            print(f"  Read {i + 1}/{len(xlsx_files)} files...")

    raw = pd.concat(chunks, ignore_index=True)
    raw["Date"] = pd.to_datetime(raw["Date"])
    raw["YearMonth"] = raw["Date"].dt.to_period("M").astype(str)
    raw = raw.dropna(subset=["PE", "Lsttrdshr", "Clpr"])
    raw = raw[raw["PE"] > 0]
    raw["FlowMktCap"] = raw["Lsttrdshr"] * raw["Clpr"]

    monthly_last = raw.sort_values("Date").groupby(["Stkcd", "YearMonth"]).last().reset_index()

    def weighted_median_pe(group):
        pe, w = group["PE"].values, group["FlowMktCap"].values
        idx = np.argsort(pe)
        pe_s, w_s = pe[idx], w[idx]
        cum = np.cumsum(w_s)
        mi = np.searchsorted(cum, cum[-1] * 0.5)
        return pe_s[min(mi, len(pe_s) - 1)]

    pe_monthly = monthly_last.groupby("YearMonth").apply(weighted_median_pe).reset_index()
    pe_monthly.columns = ["YearMonth", "PE_weighted_median"]
    pe_monthly["Date"] = pd.to_datetime(pe_monthly["YearMonth"] + "-01")
    pe_monthly.sort_values("Date", inplace=True)
    pe_monthly.to_parquet(PE_CACHE, index=False)
    print(f"Saved PE cache: {PE_CACHE} ({len(pe_monthly)} months)")
    return pe_monthly


def plot_firm_vs_pe(monthly, filename="fig8_firm_vs_pe.png"):
    pe_monthly = build_pe_cache()
    pe_monthly["YearMonth"] = pe_monthly["YearMonth"].astype(str)
    mc = monthly.copy()
    mc["YearMonth"] = mc["YearMonth"].astype(str)
    merged = mc.merge(pe_monthly[["YearMonth", "PE_weighted_median"]],
                      on="YearMonth", how="inner")
    if len(merged) < 12:
        print("WARNING: Insufficient PE data for Figure 8, skipping.")
        return

    dates = merged["Date"]
    firm_ma = merged["FIRM_ann"].rolling(MOVING_AVG_WINDOW, min_periods=6).mean()
    pe_ma = merged["PE_weighted_median"].rolling(MOVING_AVG_WINDOW, min_periods=6).mean()

    fig, ax1 = plt.subplots(figsize=(12, 4.5))
    ax1.plot(dates, firm_ma, color=C_FIRM, lw=2.5, label="FIRM 12-mo MA")
    ax1.set_ylabel("FIRM Annualized Variance", fontsize=11, color=C_FIRM)
    ax1.tick_params(axis="y", labelcolor=C_FIRM)

    ax2 = ax1.twinx()
    ax2.spines["right"].set_visible(True)
    ax2.plot(dates, pe_ma, color=C_PE, lw=2.5, label="Market PE (weighted median, 12-mo MA)")
    ax2.set_ylabel("Market PE Ratio", fontsize=11, color=C_PE)
    ax2.tick_params(axis="y", labelcolor=C_PE)

    add_events(ax1, firm_ma.max() * 1.1)
    ax1.set_title("FIRM Volatility vs Market PE Ratio: China A-shares", fontsize=15)
    ax1.set_xlabel("Year", fontsize=11)
    _ts_setup(ax1, dates)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper right", framealpha=0.9)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 9: Three-panel std dev ─────────────────────────────────────

def plot_three_panel_stddev(monthly, filename="fig9_three_panel.png"):
    fig, axes = plt.subplots(3, 1, figsize=(12, 11), sharex=True)
    dates = monthly["Date"]
    comps = [
        ("MKT_ann", "MKT (Market)", C_MKT),
        ("IND_ann", "IND (Industry)", C_IND),
        ("FIRM_ann", "FIRM (Firm)", C_FIRM),
    ]
    for ax, (col, lab, color) in zip(axes, comps):
        std = np.sqrt(monthly[col]) * 100
        ma = std.rolling(MOVING_AVG_WINDOW, min_periods=6).mean()
        ax.bar(dates, std, width=25, alpha=0.2, color=color, label="Monthly")
        ax.plot(dates, ma, color=color, lw=2.2, label=f"{MOVING_AVG_WINDOW}-mo MA")
        add_events(ax, std.max())
        ax.set_ylabel("Std Dev (%)", fontsize=10)
        ax.set_title(lab, fontsize=12, loc="left", fontweight="bold")
        ax.legend(loc="upper right", fontsize=9, framealpha=0.9)
        m = ma.mean()
        ax.axhline(m, color=color, ls=":", alpha=0.45)
        ax.text(dates.iloc[-1], m, f" {m:.1f}%", fontsize=8, va="bottom", color=color)

    axes[-1].set_xlabel("Year", fontsize=11)
    _ts_setup(axes[-1], dates)
    fig.suptitle("CLMX Volatility Decomposition (Std Dev): China A-shares", fontsize=15, y=1.01)
    fig.tight_layout()
    _save(fig, filename)


# ── Figure 13: China vs US ────────────────────────────────────────────

def plot_china_vs_us(monthly, filename="fig13_china_vs_us.png"):
    # US values: weighted average of CLMX period (1962-1997) and post-1997 (1998-2021)
    # from Campbell, Lettau, Malkiel & Xu (2022), VW annual std devs:
    #   CLMX period: MKT=12%, IND=9%, FIRM=26%  |  Post-1997: MKT=18%, IND=14%, FIRM=28%
    # Converted to annualized variance and averaged over 35+24=59 years
    us_mkt, us_ind, us_firm = 0.0217, 0.0128, 0.0720
    us_total = us_mkt + us_ind + us_firm

    cn_mkt = monthly["MKT_ann"].mean()
    cn_ind = monthly["IND_ann"].mean()
    cn_firm = monthly["FIRM_ann"].mean()
    cn_total = cn_mkt + cn_ind + cn_firm

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5),
                                    gridspec_kw={"width_ratios": [1.2, 1]})

    # Left: grouped bar
    comps = ["MKT", "IND", "FIRM", "TOTAL"]
    cn_s = [np.sqrt(v) * 100 for v in [cn_mkt, cn_ind, cn_firm, cn_total]]
    us_s = [np.sqrt(v) * 100 for v in [us_mkt, us_ind, us_firm, us_total]]
    x = np.arange(len(comps))
    w = 0.34
    b1 = ax1.bar(x - w / 2, cn_s, w, label="China A-shares (2001–2025)",
                 color=C_CN, alpha=0.85)
    b2 = ax1.bar(x + w / 2, us_s, w, label="US (1963–2021)",
                 color=C_US, alpha=0.85)
    for bars in [b1, b2]:
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.4,
                     f"{h:.1f}%", ha="center", va="bottom", fontsize=8.5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(comps, fontsize=11)
    ax1.set_ylabel("Annualized Std Dev (%)", fontsize=11)
    ax1.set_title("Volatility Level", fontsize=13, fontweight="bold")
    ax1.legend(fontsize=8.5, loc="upper left", framealpha=0.9)
    ax1.set_ylim(0, max(cn_s) * 1.22)

    # Right: stacked horizontal bar
    cn_sh = [cn_mkt / cn_total * 100, cn_ind / cn_total * 100, cn_firm / cn_total * 100]
    us_sh = [us_mkt / us_total * 100, us_ind / us_total * 100, us_firm / us_total * 100]
    slab = ["MKT", "IND", "FIRM"]
    yp = [1, 0]
    bh = 0.45

    for yi, shares in [(yp[0], cn_sh), (yp[1], us_sh)]:
        left = 0
        for i, (s, c) in enumerate(zip(shares, COMP_COLORS)):
            ax2.barh(yi, s, bh, left=left, color=c, alpha=0.85)
            if s > 8:
                ax2.text(left + s / 2, yi, f"{slab[i]}\n{s:.1f}%",
                         ha="center", va="center", fontsize=8.5,
                         fontweight="bold", color="white")
            left += s

    ax2.set_yticks(yp)
    ax2.set_yticklabels(["China\nA-shares", "US\n1963–2021"], fontsize=11)
    ax2.set_xlabel("Share of Total Variance (%)", fontsize=11)
    ax2.set_title("Variance Shares", fontsize=13, fontweight="bold")
    ax2.set_xlim(0, 100)

    fig.suptitle("China A-shares vs US: Volatility Decomposition", fontsize=15, y=1.02)
    fig.tight_layout()
    _save(fig, filename)


# ── Main ──────────────────────────────────────────────────────────────

def main():
    print("Loading decomposition results...")
    monthly = pd.read_parquet(DECOMPOSITION_CACHE)
    monthly["Date"] = pd.to_datetime(monthly["Date"])
    monthly.sort_values("Date", inplace=True)
    print(f"Loaded {len(monthly)} months")

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # Fig 1-3: single components
    plot_single_component(monthly, "MKT_ann",
                          "Market Variance (MKT): China A-shares",
                          "Annualized Variance", "fig1_mkt.png", C_MKT)
    plot_single_component(monthly, "IND_ann",
                          "Industry Variance (IND): China A-shares",
                          "Annualized Variance", "fig2_ind.png", C_IND)
    plot_single_component(monthly, "FIRM_ann",
                          "Firm-level Variance (FIRM): China A-shares",
                          "Annualized Variance", "fig3_firm.png", C_FIRM)

    plot_combined(monthly)           # Fig 4
    plot_nstocks(monthly)            # Fig 5
    plot_variance_shares(monthly)    # Fig 6
    plot_total_volatility(monthly)   # Fig 7
    plot_firm_vs_pe(monthly)         # Fig 8
    plot_three_panel_stddev(monthly) # Fig 9
    plot_ew_total_volatility(monthly)  # Fig 10
    plot_vw_ew_combined(monthly)     # Fig 11
    plot_shares_vw_ew(monthly)       # Fig 12
    plot_china_vs_us(monthly)        # Fig 13

    print("\nAll figures generated successfully.")


if __name__ == "__main__":
    main()
