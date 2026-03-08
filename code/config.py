"""
config.py - Global configuration for CLMX China A-share replication.

Campbell, Lettau, Malkiel & Xu (2001) volatility decomposition
applied to Chinese A-share market.
"""

import os
from pathlib import Path

# === Paths (override via environment variables) ===
PROJECT_ROOT = Path(os.environ.get("CLMX_PROJECT_ROOT", "F:/volatile/clmx_china"))
DATA_ROOT = Path(os.environ.get("CLMX_DATA_ROOT", "F:/volatile"))

DRESSTK_DIR = DATA_ROOT / "stock_DRESSTK"
STOCK_RETURNS_DIR = DATA_ROOT / "stock_returns"
METADATA_DIR = DATA_ROOT / "share_metadata"
CSRCINDHIS_FILE = METADATA_DIR / "RESSET_CSRCINDHIS_1.xlsx"

# Cached data
CACHE_DIR = PROJECT_ROOT / "data"
PARQUET_CACHE = CACHE_DIR / "dresstk_all.parquet"
FILTERED_CACHE = CACHE_DIR / "filtered_sample.parquet"
WEIGHTS_CACHE = CACHE_DIR / "monthly_weights.parquet"
DECOMPOSITION_CACHE = CACHE_DIR / "decomposition_monthly.parquet"

# Output
OUTPUT_DIR = PROJECT_ROOT / "output"
FIGURES_DIR = OUTPUT_DIR / "figures"
TABLES_DIR = OUTPUT_DIR / "tables"

# === DRESSTK Column Mapping ===
# Chinese_English column names from DRESSTK xlsx files
COL_MAP = {
    "股票代码_Stkcd": "Stkcd",
    "日期_Date": "Date",
    "收盘价(元)_Clpr": "Clpr",
    "已上市流通股(股)_Lsttrdshr": "Lsttrdshr",
    "总股数(股)_Fullshr": "Fullshr",
    "流通股(股)_Trdshr": "Trdshr",
    "日收益率_Dret": "Dret",
    "证监会行业门类代码_Csrciccd1": "Csrciccd1",
    "证监会行业大类代码_Csrciccd2": "Csrciccd2",
    "上市状态_Listedstate": "Listedstate",
    "最新股票名称_Lstknm": "Lstknm",
    "交易时股票代码_Stkcdotrd": "Stkcdotrd",
    "流通市值加权平均市场日收益率_Drettmv": "Drettmv",
    "总市值加权平均市场日收益率_Dretmc": "Dretmc",
    "日无风险收益率_DRfRet": "DRfRet",
}

# Columns to keep from DRESSTK (use original names for loading)
DRESSTK_COLS = list(COL_MAP.keys())

# === Sample Filters ===
# IPO filter: drop first N trading days after listing
IPO_DROP_DAYS = 20

# Industry minimum: at least N stocks per industry-month
INDUSTRY_MIN_STOCKS = 5

# ST stock name patterns
ST_PATTERNS = ["ST", "*ST", "S*ST", "SST", "S ST"]

# B-share code patterns (Stkcd starting with 2 or 9)
B_SHARE_PREFIXES = ("2", "9")

# === Decomposition Parameters ===
# Annualization factor
ANNUALIZE_FACTOR = 12

# Identity check tolerance
IDENTITY_TOL = 1e-10

# === Plotting ===
MOVING_AVG_WINDOW = 12  # 12-month moving average

# Event annotations for China A-share market
EVENTS = {
    "2007-10": "Bull Peak",
    "2008-10": "GFC",
    "2015-06": "Crash",
    "2016-01": "Circuit Breaker",
    "2020-02": "COVID-19",
}
