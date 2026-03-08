# CLMX Volatility Decomposition: China A-shares

Replication of Campbell, Lettau, Malkiel & Xu (2001) three-level volatility decomposition applied to the Chinese A-share market (2001–2025).

## References

- Campbell, J. Y., Lettau, M., Malkiel, B. G., & Xu, Y. (2001). Have Individual Stocks Become More Volatile? An Empirical Exploration of Idiosyncratic Risk. *The Journal of Finance*, 56(1), 1–43. https://doi.org/10.1111/0022-1082.00318
- Campbell, J. Y., Lettau, M., Malkiel, B. G., & Xu, Y. (2022). Idiosyncratic Equity Risk Two Decades Later. *Critical Finance Review*, 11(3–4), 441–484. https://doi.org/10.1561/104.00000114

## Method

Following CLMX (2001), we decompose total stock return variance into three components:

$$\sigma^2_{TOTAL} = \sigma^2_{MKT} + \sigma^2_{IND} + \sigma^2_{FIRM}$$

- **MKT**: Market-level variance
- **IND**: Industry-level variance, net of market
- **FIRM**: Firm-level (idiosyncratic) variance, net of industry

Both value-weighted (VW, using float market cap) and equal-weighted (EW) decompositions are computed. Monthly variance × 12 for annualization. See `docs/replication_notes.md` for full methodological details.

### Sample Filters

| Filter | Description |
|--------|-------------|
| B-shares | Excluded (codes starting with 2 or 9) |
| ST stocks | Excluded (ST, \*ST, S\*ST, SST, S ST) |
| IPO filter | Drop first 20 trading days after listing |
| Industry minimum | ≥ 5 stocks per industry-month |
| Suspensions | Excluded on suspension days; weights re-normalized |

## Summary Statistics

| Component | Ann. Variance | Ann. Std Dev | Share |
|-----------|-------------:|-------------:|------:|
| MKT | 0.063 | 25.1% | 36.0% |
| IND | 0.030 | 17.4% | 17.4% |
| FIRM | 0.082 | 28.6% | 46.7% |
| **TOTAL** | **0.175** | **41.8%** | **100%** |

## Selected Figures

### Three-Component Decomposition (12-month MA)

The core CLMX decomposition — MKT, IND, and FIRM variance components over 2001–2025. FIRM (idiosyncratic) volatility dominates throughout, with MKT spiking during the 2008 GFC, 2015 crash, and COVID-19.

![Fig 4](output/figures/fig4_combined.png)

### China vs US Comparison

Comparison with US market using Campbell et al. (2022) extended sample (1963–2021). China has substantially higher total volatility (41.8% vs 32.6%), driven primarily by elevated market-level co-movement (MKT share 36% vs 20%).

![Fig 13](output/figures/fig13_china_vs_us.png)

### Variance Shares Over Time

Stacked area chart showing MKT/IND/FIRM shares of total variance. During crises (2008, 2015), the MKT share surges as stocks move in lockstep. In calm periods, FIRM share dominates at 50–60%.

![Fig 6](output/figures/fig6_shares.png)

### VW vs EW Total Volatility

Value-weighted vs equal-weighted total volatility of a typical A-share stock. EW volatility (mean 46.7%) is consistently higher than VW (mean 39.8%), reflecting the higher volatility of small-cap stocks.

![Fig 11](output/figures/fig11_vw_ew_total.png)

### Number of Stocks and FIRM Volatility

The A-share market grew from ~900 stocks (2001) to ~4,200 (2025), accelerating after the registration-based IPO reform. FIRM volatility co-moves with listing waves, consistent with Campbell et al. (2022) Figure 9.

![Fig 5](output/figures/fig5_nstocks.png)

### All Figures

| Figure | Description | File |
|--------|-------------|------|
| Fig 1 | Market Variance (MKT) time series | `fig1_mkt.png` |
| Fig 2 | Industry Variance (IND) time series | `fig2_ind.png` |
| Fig 3 | Firm Variance (FIRM) time series | `fig3_firm.png` |
| Fig 4 | Three components overlaid (12-mo MA) | `fig4_combined.png` |
| Fig 5 | Number of stocks + FIRM volatility | `fig5_nstocks.png` |
| Fig 6 | Variance shares (stacked area) | `fig6_shares.png` |
| Fig 7 | Total volatility (VW) | `fig7_total_vol.png` |
| Fig 8 | FIRM volatility vs Market PE | `fig8_firm_vs_pe.png` |
| Fig 9 | Three-panel MKT/IND/FIRM (std dev) | `fig9_three_panel.png` |
| Fig 10 | Total volatility (EW) | `fig10_ew_total_vol.png` |
| Fig 11 | VW vs EW total volatility (two-panel) | `fig11_vw_ew_total.png` |
| Fig 12 | VW vs EW variance shares (two-panel) | `fig12_shares_vw_ew.png` |
| Fig 13 | China vs US comparison | `fig13_china_vs_us.png` |

All figures saved at 300 DPI in `output/figures/`.

## Reproduction

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Place RESSET DRESSTK xlsx files in the directory specified by `DRESSTK_DIR` in `code/config.py`.

3. Run the pipeline:
   ```
   python code/run_all.py
   ```
   Or step by step:
   ```
   python code/01_load_data.py       # Load and parse DRESSTK xlsx files
   python code/02_sample_filter.py   # Apply sample filters
   python code/03_weights.py         # Compute monthly float market cap weights
   python code/04_decompose.py       # Run CLMX decomposition (VW + EW)
   python code/05_diagnostics.py     # Sample diagnostics
   python code/06_plot.py            # Generate all 13 figures
   ```

4. Outputs saved to `output/figures/` and `output/tables/`.

## Project Structure

```
clmx_china/
├── code/
│   ├── config.py            # Paths, parameters, column mappings
│   ├── 01_load_data.py      # Load DRESSTK xlsx → parquet
│   ├── 02_sample_filter.py  # Sample construction
│   ├── 03_weights.py        # Float market cap weights
│   ├── 04_decompose.py      # CLMX decomposition (VW + EW)
│   ├── 05_diagnostics.py    # Diagnostics and validation
│   ├── 06_plot.py           # All 13 figures
│   └── run_all.py           # Master pipeline script
├── data/                    # Intermediate parquet caches (gitignored)
├── docs/
│   ├── replication_notes.md # Methodological decisions
│   ├── data_description.md  # Data description for slides
│   └── ...
├── output/
│   ├── figures/             # 13 PNG figures (300 DPI)
│   └── tables/              # Diagnostic tables
├── requirements.txt
└── README.md
```

## Data Source

**All raw data comes from the RESSET (锐思) Financial Research Database.**

| Item | Detail |
|------|--------|
| Database | RESSET DRESSTK (日行情数据库) |
| Files | 86 xlsx files |
| Period | 2001-03 to 2025-09 (295 months) |
| Raw observations | 16,447,398 stock-days |
| After filtering | 13,454,035 stock-days |
| Unique stocks | 4,702 A-share stocks |

**Data is NOT included in this repository** due to licensing restrictions. To reproduce, obtain the DRESSTK daily trading data from [RESSET](http://www.resset.cn/) and place the xlsx files in the path specified in `code/config.py`.

### Variables Used

| Variable | Chinese Name | Description |
|----------|-------------|-------------|
| `Dret` | 日收益率 | Daily stock return |
| `Lsttrdshr` | 已上市流通股 | Float (tradable) shares |
| `Clpr` | 收盘价 | Closing price |
| `Csrciccd2` | 证监会行业大类代码 | CSRC industry code (2-char) |
| `Lstknm` | 最新股票名称 | Stock name (for ST filtering) |
| `PE` | 市盈率 | Price-to-earnings ratio |

## License

Code is provided for academic research purposes. Raw data is proprietary to RESSET and is not redistributable.
