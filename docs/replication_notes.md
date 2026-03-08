# Replication Notes: CLMX 2001 China A-share

This document records all methodological decisions for replicating
Campbell, Lettau, Malkiel & Xu (2001) using Chinese A-share data.

---

## 1. Data Source

- **Primary**: RESSET DRESSTK (日行情) files, 86 xlsx files spanning 2001-2025
- **Contains**: Daily returns (Dret), closing prices (Clpr), tradable shares (Lsttrdshr),
  CSRC industry codes (Csrciccd2), listing status, stock names
- **Advantage**: Single source with all needed fields embedded in each daily record,
  avoiding complex merges

**Difference from CLMX**: CLMX uses CRSP daily returns + SIC-based FF49 industry classification.
We use RESSET with CSRC industry codes directly embedded in the daily data.

---

## 2. Market Definition

- **Universe**: All A-share stocks listed on SSE and SZSE
- **Exclusions**: B-shares (codes starting with 2 or 9), ST stocks, first 20 trading days after IPO

**Difference from CLMX**: CLMX includes NYSE, AMEX, and Nasdaq stocks with minimal filtering.
A-share market has unique features (ST designation, frequent suspensions, IPO lottery effects)
requiring additional filters.

---

## 3. Industry Classification

- **Scheme**: CSRC (证监会) industry classification, 2-character code (Csrciccd2)
- **Source**: Embedded in DRESSTK daily records (time-consistent by construction)
- **Small industries**: Industries with < 5 stocks in a given month are merged into "Other"

**Difference from CLMX**: CLMX uses Fama-French 49 industries based on SIC codes.
CSRC classification is the standard for Chinese regulatory and academic use.
Number of industries: ~20-30 CSRC codes vs 49 FF industries.

---

## 4. Weight Scheme

- **Weight base**: Tradable (float) market cap = Lsttrdshr * Clpr
- **Timing**: Month-end market cap used as weight for the NEXT month (lagged, no look-ahead)
- **Within-month**: Weights fixed within each month
- **Daily re-normalization**: On each trading day, weights are re-normalized among
  stocks that actually trade (have non-missing returns), preserving the identity conditions

**Difference from CLMX**: CLMX uses total market cap from CRSP. We use tradable (float) market cap
because pre-2005 split-share reform, non-tradable shares (国有股、法人股) constituted a large
portion of total shares but were not traded. Float market cap better reflects actual market dynamics.

---

## 5. Market Return

- **Construction**: Self-computed from the same weighted universe: R_m = sum(w_j * R_j)
- **NOT using**: Pre-computed market returns (Drettmv, Dretmc) from RESSET
- **Reason**: Ensures perfect consistency between market return and the decomposition identity

**Same as CLMX**: CLMX also constructs market return from the same weighted average,
though they note high correlation (0.997) with CRSP index.

---

## 6. Excess Returns

- **Baseline**: Using raw returns (not excess)
- **Rationale**: CLMX uses excess returns (minus T-bill), but note that for daily data,
  the risk-free rate is tiny (~0.008%/day) and makes negligible difference.
  The DRfRet field is available for robustness checks.

**Difference from CLMX**: CLMX subtracts 30-day T-bill rate / number of trading days.
This is a minor difference that does not materially affect variance decomposition results.

---

## 7. Suspension Handling

- **Approach**: Stocks without valid returns on a given day are excluded from that day's
  computation. Weights are re-normalized among available stocks.
- **Identity preservation**: Re-normalization ensures sum(w_i * e_i) = 0 and
  sum(w_{j|i} * h_j) = 0 hold exactly each day.
- **No return imputation**: We do NOT impute zero returns for suspended stocks.

**Difference from CLMX**: CRSP data has fewer missing observations. A-share market has
frequent trading suspensions, especially in earlier periods. Our approach is conservative
and maintains the decomposition identity at the cost of time-varying effective sample size.

---

## 8. Variance Estimation

- **MKT**: sum of squared daily market returns within each month (no demeaning)
- **IND**: sum of (w_i * e_i^2) across industries and days within month
- **FIRM**: sum of (w_day * h_j^2) across all stocks and days within month
  (equivalent to sum_i w_i * sum_j w_{j|i} * sum_d h_{j,d}^2)
- **Annualization**: Multiply monthly variance by 12

**Same as CLMX**: CLMX Eq. 17-22. Note CLMX demeands market return using full-sample mean
but states results are "almost identical" without demeaning.

---

## 9. Extreme Values

- **Baseline**: No winsorization
- **Robustness**: 0.1%/99.9% winsorization available

**Same as CLMX**: No winsorization in baseline. CLMX handles only Oct 1987 crash
by replacing with second-largest value (not applicable to Chinese data).

---

## Summary of Key Differences from CLMX

| Dimension | CLMX (US) | This Replication (China) |
|-----------|-----------|------------------------|
| Market | NYSE/AMEX/Nasdaq | SSE + SZSE A-shares |
| Period | 1962-1997 | 2001-2025 |
| Industry | FF 49 (SIC-based) | CSRC (Csrciccd2) |
| Weights | Total market cap | Float market cap |
| Filters | Minimal | B-share, ST, IPO-20d |
| Suspensions | Rare in CRSP | Frequent, re-normalize |
| Returns | Excess (- T-bill) | Raw (T-bill negligible) |
| Data source | CRSP | RESSET DRESSTK |
