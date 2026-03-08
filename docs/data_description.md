# CLMX China A-share Volatility Decomposition — Data Description

> For slide / presentation use. Updated: 2026-03-07

---

## 1. Data Source

| Item | Detail |
|------|--------|
| Database | RESSET DRESSTK（锐思日行情数据库） |
| Files | 86 xlsx files |
| Period | 2001-03 ~ 2025-09（295 months） |
| Raw observations | 16,447,398 stock-days |
| After filtering | 13,454,035 stock-days |
| Unique stocks | 4,702 A-share stocks |
| Monthly cross-section | 884 ~ 4,237 stocks |
| Industries (CSRC) | 38 ~ 72 categories |

---

## 2. Sample Construction

| Filter | Description |
|--------|-------------|
| B-shares excluded | Codes starting with 2 or 9 |
| ST stocks excluded | ST, *ST, S*ST, SST, S ST name patterns |
| IPO filter | Drop first 20 trading days after listing |
| Industry minimum | >= 5 stocks per industry-month |
| Suspensions | Excluded on suspension days; weights re-normalized |

---

## 3. Key Variables

| Variable | Description | Source |
|----------|-------------|--------|
| Dret | Daily stock return | DRESSTK |
| Lsttrdshr | Tradable (float) shares | DRESSTK |
| Clpr | Closing price | DRESSTK |
| Csrciccd2 | CSRC industry code (2-char) | DRESSTK |
| FlowMktCap | Float market cap = Lsttrdshr × Clpr | Constructed |
| PE | Price-to-earnings ratio | DRESSTK |

---

## 4. Decomposition Method

Following Campbell, Lettau, Malkiel & Xu (2001):

$$\sigma^2_{TOTAL} = \sigma^2_{MKT} + \sigma^2_{IND} + \sigma^2_{FIRM}$$

- **MKT**: Market-level variance（市场波动率）
- **IND**: Industry-level variance, net of market（行业波动率）
- **FIRM**: Firm-level variance, net of industry（个股波动率）
- **Weights**: Float market cap, lagged one month（流通市值加权，滞后一期）
- **Annualization**: Monthly variance × 12

---

## 5. Summary Statistics (Full Sample Mean)

| Component | Annualized Variance | Annualized Std Dev | Share of Total |
|-----------|--------------------:|-------------------:|---------------:|
| MKT | 0.063 | 25.1% | 36.0% |
| IND | 0.030 | 17.4% | 17.4% |
| FIRM | 0.082 | 28.6% | 46.7% |
| **TOTAL** | **0.175** | **41.8%** | **100%** |

---

## 6. Key Differences from CLMX (US)

| Dimension | CLMX (US, 1963–2021) | This Replication (China) |
|-----------|----------------------|--------------------------|
| Market | NYSE/AMEX/Nasdaq | SSE + SZSE A-shares |
| Period | 1963–2021 | 2001–2025 |
| Industry | Fama-French 49 (SIC) | CSRC 2-char (~38–72) |
| Weights | Total market cap | Float market cap |
| Typical stock vol | ~33% annualized | **~42% annualized** |
| FIRM share | ~68% | **~47%** |
| MKT share | ~20% | **~36%** (higher synchronicity) |

---

## 7. Figure Catalog (9 figures)

| Figure | Title | File |
|--------|-------|------|
| Fig 1 | Market Variance (MKT) time series | `fig1_mkt.png` |
| Fig 2 | Industry Variance (IND) time series | `fig2_ind.png` |
| Fig 3 | Firm Variance (FIRM) time series | `fig3_firm.png` |
| Fig 4 | Three components overlaid (12-mo MA) | `fig4_combined.png` |
| Fig 5 | Number of A-share stocks + FIRM volatility | `fig5_nstocks.png` |
| Fig 6 | Variance decomposition shares (stacked area) | `fig6_shares.png` |
| Fig 7 | Total volatility of a typical A-share stock | `fig7_total_vol.png` |
| Fig 8 | FIRM volatility vs Market PE ratio | `fig8_firm_vs_pe.png` |
| Fig 9 | Three-panel MKT/IND/FIRM (std dev form) | `fig9_three_panel.png` |

All figures saved at 300 DPI in `output/figures/`.

---

## 8. Stylized Facts（典型化事实）

1. **中国A股总波动率远高于美股** — 典型股票年化标准差 ~42% vs 美股 ~25%
2. **市场成分占比显著高于美股** — MKT share ~36% vs 美股 ~15-20%，反映中国股市较高的同涨同跌特征
3. **FIRM 波动率占比略低于美股** — ~47% vs ~50-60%，但仍是最大成分
4. **危机期间 MKT 份额飙升** — 2008 金融危机、2015 股灾期间，市场成分急剧上升
5. **上市公司数量从 ~900 增长至 ~4200** — 注册制改革后加速扩容
6. **波动率与市场估值正相关** — 高 PE 时期伴随高 FIRM 波动率（2007、2015 牛市）
