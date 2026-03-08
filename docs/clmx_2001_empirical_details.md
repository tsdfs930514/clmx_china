# Campbell, Lettau, Malkiel, and Xu (2001) — Empirical Details

**Paper**: "Have Individual Stocks Become More Volatile? An Empirical Exploration of Idiosyncratic Risk"
**Journal**: The Journal of Finance, Vol. LVI, No. 1, February 2001
**Authors**: John Y. Campbell, Martin Lettau, Burton G. Malkiel, Yexiao Xu

---

## 1. Return Decomposition

### 1.1 Notation

| Symbol | Definition |
|--------|-----------|
| `R_jit` | Simple excess return of firm j in industry i in period t (excess over T-bill rate) |
| `R_it` | Excess return of industry i: `R_it = sum_j(w_jit * R_jit)` |
| `R_mt` | Excess market return: `R_mt = sum_i(w_it * R_it)` |
| `w_jit` | Weight of firm j in industry i (market capitalization weight) |
| `w_it` | Weight of industry i in total market |
| `e_it` | Industry-specific residual (market-adjusted) |
| `h_jit` | Firm-specific residual (industry-adjusted) |
| `beta_im` | Beta of industry i w.r.t. market |
| `beta_ji` | Beta of firm j w.r.t. its industry i |

### 1.2 CAPM-Based Decomposition (Equations 1-2)

The CAPM implies zero intercepts in:

**Industry return (Eq. 1)**:
```
R_it = beta_im * R_mt + tilde_e_it
```

**Firm return (Eq. 2)**:
```
R_jit = beta_ji * R_it + tilde_h_jit
      = beta_ji * beta_im * R_mt + beta_ji * tilde_e_it + tilde_h_jit
```

Where `tilde_e_it` and `tilde_h_jit` are CAPM residuals (orthogonal by construction).

**Beta constraints (Eq. 3)**:
```
sum_i(w_it * beta_im) = 1
sum_{j in i}(w_jit * beta_ji) = 1
```

### 1.3 Simplified (Market-Adjusted) Decomposition — USED IN PRACTICE

The paper drops betas to avoid estimating firm-specific parameters.

**Industry return decomposition (Eq. 6)**:
```
R_it = R_mt + e_it
```
This defines `e_it` as the difference between the industry return and the market return. This is a "market-adjusted-return model."

**Relation to CAPM residual (Eq. 7)**:
```
e_it = tilde_e_it + (beta_im - 1) * R_mt
```

**Firm return decomposition (Eq. 10)**:
```
R_jit = R_it + h_jit
```

**Relation to CAPM residual (Eq. 11)**:
```
h_jit = tilde_h_jit + (beta_ji - 1) * R_it
```

### 1.4 Why This Works Without Betas

For a single industry, the covariance terms involving beta remain. But when we take weighted averages across industries, the beta terms cancel out because `sum_i(w_it * beta_im) = 1`:

**Weighted average of industry variances (Eq. 9)**:
```
sum_i(w_it * Var(R_it)) = Var(R_mt) + sum_i(w_it * Var(e_it))
                         = sigma_mt^2 + sigma_et^2
```

**Full decomposition across all firms (Eq. 14)**:
```
sum_i(w_it * sum_{j in i}(w_jit * Var(R_jit)))
  = Var(R_mt) + sum_i(w_it * Var(e_it)) + sum_i(w_it * sigma_h_it^2)
  = sigma_mt^2 + sigma_et^2 + sigma_ht^2
```

Where:
- `sigma_mt^2 = Var(R_mt)` — market variance
- `sigma_et^2 = sum_i(w_it * Var(e_it))` — weighted average industry variance
- `sigma_ht^2 = sum_i(w_it * sigma_h_it^2)` — weighted average firm variance
- `sigma_h_it^2 = sum_{j in i}(w_jit * Var(h_jit))` — weighted average firm variance within industry i

---

## 2. Volatility Estimation Formulas (Equations 17-22)

Let `s` denote the intra-period return interval (daily by default), `t` denote the aggregation period (monthly by default).

### 2.1 Market Volatility — MKT_t (Eq. 17)

```
MKT_t = sigma_hat_mt^2 = sum_{s in t} (R_ms - mu_m)^2
```

Where `mu_m` is the **full-sample mean** of market returns `R_ms` (not a rolling or monthly mean). The authors also experimented with time-varying means but found results "almost identical."

### 2.2 Industry-Specific Squared Residuals (Eq. 18)

For each industry i:
```
sigma_hat_e_it^2 = sum_{s in t} e_is^2
```

Note: these are **raw squared residuals**, NOT demeaned. The residual `e_is = R_is - R_ms` already has mean close to zero by construction.

### 2.3 Average Industry Volatility — IND_t (Eq. 19)

```
IND_t = sum_i(w_it * sigma_hat_e_it^2)
```

Value-weighted average of industry-specific squared residuals across all industries.

### 2.4 Firm-Specific Squared Residuals (Eq. 20)

For each firm j in industry i:
```
sigma_hat_h_jit^2 = sum_{s in t} h_jis^2
```

Where `h_jis = R_jis - R_is` (firm return minus its industry return).

### 2.5 Weighted Average Firm Volatility Within Industry (Eq. 21)

```
sigma_hat_h_it^2 = sum_{j in i}(w_jit * sigma_hat_h_jit^2)
```

### 2.6 Average Firm-Level Volatility — FIRM_t (Eq. 22)

```
FIRM_t = sum_i(w_it * sigma_hat_h_it^2)
```

### 2.7 Additive Property

By construction:
```
Total variance of a typical stock = MKT_t + IND_t + FIRM_t
```

This decomposition holds for the value-weighted average variance across all firms.

---

## 3. Weighting Scheme

- **Value-weighted** using market capitalization
- **Lagged weights**: weights in period t use market capitalization from period **t-1**
- **Fixed within period**: weights are held constant within each month
- The market return is constructed as the weighted average using these same weights (not the CRSP-provided index, though correlation is 0.997)
- Equal-weighted results reported separately as robustness check (bottom panel of Table III)

---

## 4. Sample Definition

- **Data source**: CRSP (Center for Research in Security Prices)
- **Exchanges**: NYSE, AMEX, and Nasdaq
- **Sample period**: July 1962 to December 1997 (for decomposition analysis)
  - Extended sample 1926-1997 for Figure 1 (aggregate market volatility only, using monthly data)
- **Number of firms**: 2,047 in July 1962, increasing to 8,927 in December 1997
- **Excess returns**: Subtract the 30-day T-bill return divided by the number of trading days in a month
- **Filters for correlation/R-squared analysis** (Section III): Exclude stocks with daily returns exceeding 200%, or with zero returns on at least 75% of the days in the last 12 months

---

## 5. Industry Classification

- **Fama-French 49 industries** (actually 48 in Fama and French 1997; CLMX add one extra category for firms not covered by the FF scheme, totaling **49 industries**)
- SIC-based classification as described in Fama and French (1997, "Industry Costs of Equity," JFE)
- Largest industry by avg market cap: Petroleum/Gas (11%), Financial Services (7.8%), Utilities (7.4%)
- Industry with most firms on average: Financial Services (628, growing from 43 to 1,525)
- Industry with fewest firms: Defense (8, growing from 3 to 12)

---

## 6. Data Frequency

### Primary estimation
- **Daily returns** within each month to construct monthly variance estimates
- `s` = daily, `t` = monthly

### Robustness checks
- **Weekly returns** within each month (second panel of Table III)
- **Monthly returns** — when s = t = monthly, volatility measures are just squared monthly returns (third panel of Table III)
- Key finding: trend in FIRM is significantly positive for all three horizons

### For GDP forecasting regressions
- Volatility series are time-aggregated to **quarterly** frequency

### For individual industry output analysis
- Volatility series are time-aggregated to **annual** frequency

---

## 7. Annualization Method

**Monthly variances are annualized by multiplying by 12.**

From the paper (p. 10): "All three series are annualized (multiplied by 12)."

This follows from the assumption that monthly variances are approximately i.i.d., so annual variance = 12 * monthly variance.

Note: Figure 1 uses a different approach — it plots annual **standard deviations** computed from monthly returns within each year (not annualized variances).

---

## 8. Trend Testing

### 8.1 Unit Root Tests (Table II)

- **Method**: Augmented Dickey-Fuller (ADF) tests
- **Specifications**: (a) constant only; (b) constant and linear time trend
- **Test statistics**: Both rho-test and t-test reported
- **Lag selection**: "general to specific" method (Campbell and Perron 1991) — start with many lags, drop insignificant ones
- **Result**: Unit root rejected for all three series at 5% level, regardless of trend or crash treatment
- **5% critical values**:
  - rho-test: -8.00 (constant), -21.5 (constant + trend)
  - t-test: -2.87 (constant), -3.42 (constant + trend)

### 8.2 Deterministic Trend Tests (Table III)

- **Method**: Vogelsang (1998) PS1 test, robust to serial correlation under both I(0) and I(1) errors
- **Model specification (Eq. 23)**:
  ```
  v_t = mu + gamma * t + rho * v_{t-1} + u_t
  u_t = a * u_{t-1} + d(L) * e_t
  ```
  Where `v` is one of {MKT, IND, FIRM}, `gamma` is the linear trend coefficient, `d(L) = sum_{i=0}^{inf} d_i * L^i`
- **Reported**: OLS trend coefficient (multiplied by 10^5), Vogelsang PS statistic, two-sided 90% confidence interval for gamma
- **Key results** (daily data, downweighted crash):
  - MKT: trend = 0.090 * 10^-5, PS = 0.144, 90% CI includes zero — **NOT significant**
  - IND: trend = 0.060 * 10^-5, PS = 0.082, 90% CI includes zero — **NOT significant**
  - FIRM: trend = 0.939 * 10^-5, PS = 0.958, 90% CI = (0.49, 1.42) — **SIGNIFICANT**

---

## 9. Figure Specifications

### Figure 1: Standard Deviation of Value-Weighted Stock Index
- **Y-axis**: Annual standard deviation (of monthly returns within each year)
- **X-axis**: Time, 1926 to 1997
- **Data**: Value-weighted NYSE/AMEX/Nasdaq composite index
- **Method**: For each year, compute std dev of monthly returns within that year
- **Smoothing**: None (annual bars/line)
- **Note**: This is a standard deviation, not a variance

### Figures 2-4: Annualized Volatility Components (MKT, IND, FIRM)
- **Y-axis**: Annualized variance (monthly variance * 12)
- **X-axis**: Time, July 1962 to December 1997
- **Data**: Monthly variance estimates from daily returns within each month
- **Top panels**: Raw monthly time series
- **Bottom panels**: Backwards (lagged) 12-month moving average — `MA(t) = (1/12) * sum_{k=0}^{11} v_{t-k}`
- **NBER recessions**: Shaded in gray
- **Vertical scales**: Different for each figure (not comparable across figures or with Figure 1)
- **Note on October 1987**: MKT value = 0.672 in Oct 1987, about 6x the second highest value; this spike is "cut off in the plot"

---

## 10. Correlation and Lead-Lag Analysis

### 10.1 Contemporaneous Correlations (Table V)

Detrended, crash-downweighted data:

|     | MKT   | IND   | FIRM  |
|-----|-------|-------|-------|
| MKT | 1.000 | 0.641 | 0.800 |
| IND |       | 1.000 | 0.767 |
| FIRM|       |       | 1.000 |

### 10.2 Mean Decomposition (Table VI)

Share of total volatility (full sample, 7/1962-12/1997):
- MKT: 16.0%
- IND: 11.6%
- FIRM: 72.4%

Early subsample (7/1962-6/1971): MKT 16.2%, IND 12.6%, FIRM 71.2%
Late subsample (1/1988-12/1997): MKT 13.4%, IND 9.7%, FIRM 76.9%

### 10.3 Variance Decomposition (Table VI)

Share of time-series variation in total volatility (detrended, crash-downweighted):

|     | MKT   | IND   | FIRM  |
|-----|-------|-------|-------|
| MKT | 0.149 | 0.081 | 0.328 |
| IND |       | 0.027 | 0.133 |
| FIRM|       |       | 0.282 |

(Off-diagonal entries are 2*Cov shares)

### 10.4 Conditional Expectations (Eq. 28)

```
v_t = E_{t-1}[v_t] + xi_t
```

Conditional expectation computed by regressing each volatility series on **4 lags** of all three volatility series.

### 10.5 Granger Causality Tests (Table VII)

- **Method**: Bivariate and trivariate VARs
- **Lag selection**: Akaike Information Criterion (AIC)
- **Data**: Linearly detrended, crash-downweighted
- **Key results** (p-values, bivariate):
  - MKT -> IND: p = 0.000 (5 lags)
  - MKT -> FIRM: p = 0.000 (4 lags)
  - IND -> MKT: p = 0.548 (not significant)
  - IND -> FIRM: p = 0.472 (not significant)
  - FIRM -> MKT: p = 0.008 (2 lags)
  - FIRM -> IND: p = 0.002 (5 lags)
- **Trivariate** (all three series, 4-5 lags per AIC):
  - MKT -> IND: p = 0.027
  - MKT -> FIRM: p = 0.004
  - FIRM -> MKT: p = 0.016
  - Others not significant
- **Conclusion**: Market volatility leads the other series; firm volatility also helps predict market volatility

---

## 11. GDP Forecasting Regressions (Table IX)

### 11.1 General Specification

```
GDP_t = a0 + a1 * GDP_{t-1} + a2 * RVW_{t-1} + a3 * MKT_{t-1} + a4 * IND_{t-1} + a5 * FIRM_{t-1} + u_t
```

Where:
- `GDP_t`: Quarterly GDP growth
- `RVW_{t-1}`: Lagged quarterly return on CRSP value-weighted portfolio
- `MKT`, `IND`, `FIRM`: Quarterly volatility (linearly detrended, crash-downweighted)
- **Standard errors**: Newey-West corrected with optimal lag length (Newey and West 1994)

### 11.2 Key Regression Results

| Regressors | GDP_{t-1} | RVW_{t-1} | MKT_{t-1} | IND_{t-1} | FIRM_{t-1} | R^2 |
|------------|-----------|-----------|-----------|-----------|------------|-----|
| Base | 0.330 (4.20) | 0.020 (2.55) | — | — | — | 0.143 |
| + MKT | 0.251 (2.95) | 0.012 (1.37) | -0.701 (-2.38) | — | — | 0.190 |
| + IND | 0.211 (2.27) | 0.015 (1.76) | — | -1.841 (-2.43) | — | 0.213 |
| + FIRM | 0.238 (2.54) | 0.014 (1.58) | — | — | -0.477 (-3.00) | 0.206 |
| + MKT + IND | 0.199 (2.31) | 0.013 (1.42) | -0.314 (-0.88) | -1.470 (-1.63) | — | 0.219 (p=0.002) |
| + MKT + FIRM | 0.236 (2.56) | 0.013 (1.66) | -0.073 (-0.18) | — | -0.441 (-1.71) | 0.206 (p=0.008) |
| + IND + FIRM | 0.201 (2.34) | 0.013 (1.48) | — | -1.239 (-1.18) | -0.250 (-1.00) | 0.222 (p=0.002) |
| All three | 0.200 (2.14) | 0.013 (1.53) | -0.058 (-0.14) | -1.237 (-1.25) | -0.222 (-0.74) | 0.222 (p=0.006) |

(Newey-West t-statistics in parentheses; p-value is for joint F-test of volatility variables)

### 11.3 Industry-Level Output Forecasting (Eqs. 29-30)

**Pooled regression for industry output residuals (Eq. 29)**:
```
n_it = a0 + a1 * n_{i,t-1} + a2 * R_{i,t-1}
     + a3 * MKT_{t-1} + a4 * IND_{t-1} + a5 * FIRM_{t-1}
     + a6 * IND_{i,t-1} + a7 * FIRM_{i,t-1} + v_it
```

Result: Only firm-specific volatility significant: a7 = -0.158 (t = -2.345), R^2 = 1.2%

**Pooled regression for raw industry output (Eq. 30)**:
```
DY_it = a0 + a1 * DY_{i,t-1} + a2 * DY_{t-1} + a3 * R_{i,t-1}
      + a4 * MKT_{t-1} + a5 * IND_{t-1} + a6 * FIRM_{t-1}
      + a7 * IND_{i,t-1} + a8 * FIRM_{i,t-1} + v_it
```

Result: a8 = -0.190 (t = -2.559), a1 = 0.216 (t = 3.996), R^2 = 6.3%

---

## 12. Cyclical Behavior Analysis

### 12.1 NBER Date Correlations (Table VIII, top panel)

Correlation of volatility with NBER dummy (1 = expansion, 0 = recession). Negative correlation = higher volatility in recessions.

Data: monthly, detrended, crash-downweighted. Reported for raw series `v_t`, conditional expectations `E_{t-1}[v_t]`, and innovations `xi_t`.

Key contemporaneous correlations:
- MKT: -0.420 (raw), -0.498 (conditional)
- IND: -0.472 (raw), -0.529 (conditional)
- FIRM: -0.508 (raw), -0.525 (conditional)

Innovations peak (in absolute value) when leading NBER dates by 3 months.

### 12.2 GDP Growth Correlations (Table VIII, bottom panel)

Quarterly data. Similar pattern. Innovations show highest correlation leading GDP by 1 quarter.

### 12.3 Magnitudes

- Market variance: ~3x higher in recessions vs expansions
- Industry/firm variance: ~2x higher in recessions
- Conditional expectations: MKT ~1.9x, IND ~1.6x, FIRM ~1.5x

---

## 13. October 1987 Crash Treatment

**Method**: Replace the October 1987 observation with the **second-largest observation** in the respective time series. Applied separately to each volatility series (MKT, IND, FIRM).

This is described as "admittedly ad hoc" but important because:
- MKT in Oct 1987 = 0.672, about 6x the second-highest value
- Crash effect is largest for MKT, smaller for IND and FIRM
- Results reported for both raw and downweighted-crash versions

---

## 14. Individual Industry Analysis (Equations 24-27)

When studying individual industries (not averaging across industries), covariance terms no longer cancel. The paper therefore estimates industry betas.

**Industry return decomposition with beta (Eq. 24)**:
```
R_it = beta_im * R_mt + tilde_e_it
```

**Firm return decomposition (Eq. 25)**:
```
R_jit = beta_im * R_mt + tilde_e_it + h_jit*
```

**Industry volatility (Eq. 26)**:
```
Var(R_it) = beta_im^2 * Var(R_mt) + tilde_sigma_it^2
```

**Firm volatility within industry (Eq. 27)**:
```
sum_{j in i}(w_jit * Var(R_jit)) = beta_im^2 * Var(R_mt) + tilde_sigma_it^2 + sigma_h_it^2*
```

Industry betas estimated via OLS, assumed constant over the full sample.

---

## 15. Correlation and R-squared Analysis (Section III, Figure 5)

### 15.1 Pairwise Correlations

- All pairwise correlations among stocks on NYSE/AMEX/Nasdaq
- **Daily data**: calculated each month using previous 12 months of daily observations
- **Monthly data**: calculated each month using previous 60 months of monthly returns
- **Averaging**: equally weighted average of all pairwise correlations
- Number of stocks: ~1,500 to ~8,000 (daily), ~1,000 to ~4,500 (monthly)
- Number of pairs: ~1 million to ~32 million (daily), ~0.5 million to ~10 million (monthly)
- **Result**: Correlations declined from 0.28 to 0.08 (monthly) and 0.12 to 0.02-0.04 (daily)

### 15.2 Market Model R-squared

- For each stock, estimate market model using same rolling windows
- Market index: NYSE/AMEX/Nasdaq composite
- Average R-squared across stocks
- Pattern nearly identical to correlation decline

---

## 16. Diversification Analysis (Figure 6)

### Top panel
- Annualized excess standard deviation each year (from daily data within year)
- Equally weighted portfolios of 2, 5, 20, and 50 randomly selected stocks
- Excess = portfolio std dev minus std dev of equally weighted index of all stocks

### Bottom panel
- Three subsamples: 1963-1973, 1974-1985, 1986-1997
- Annualized excess std dev vs number of stocks in portfolio
- Key finding: in 1986-1997, need ~50 stocks to achieve the same diversification that 20 stocks achieved in earlier subsamples

---

## 17. Key Descriptive Statistics (Table III, daily data, downweighted crash)

| Measure | Mean (*10^-2) | Std Dev (*10^-2) | Trend (*10^-5) | PS-stat | Significant? |
|---------|--------------|-----------------|---------------|---------|-------------|
| MKT | 1.409 | 1.469 | 0.090 | 0.144 | No |
| IND | 1.027 | 0.623 | 0.060 | 0.082 | No |
| FIRM | 6.383 | 2.446 | 0.939 | 0.958 | **Yes** |

Implied annual standard deviations:
- MKT: sqrt(0.01409) = 11.9% -> ~12.3% (paper says "about 12.3 percent" using raw data mean 0.01542)
- IND: sqrt(0.01027) = ~10%
- FIRM: sqrt(0.06436) = ~25%

Market model R-squared for a typical stock: ~17% (= MKT mean / total mean)

---

## 18. Autocorrelation Structure (Table I, downweighted crash)

| Lag | MKT | IND | FIRM |
|-----|------|------|------|
| 1 | 0.494 | 0.591 | 0.776 |
| 2 | 0.383 | 0.463 | 0.727 |
| 3 | 0.313 | 0.438 | 0.686 |
| 4 | 0.160 | 0.415 | 0.584 |
| 6 | 0.183 | 0.384 | 0.572 |
| 12 | 0.087 | 0.316 | 0.471 |

FIRM is the most persistent series.

---

## 19. Cross-Sectional Beta Variance Effects (Equations 15-16)

The simplified decomposition can produce common movements via cross-sectional beta variation:

**Eq. 15**:
```
sigma_et^2 = tilde_sigma_et^2 + CSV_t(beta_im) * sigma_mt^2
```
Where `CSV_t(beta_im) = sum_i(w_it * (beta_im - 1)^2)` is the cross-sectional variance of industry betas.

**Eq. 16**:
```
sigma_ht^2 = tilde_sigma_ht^2 + CSV_t(beta_jm) * sigma_mt^2 + CSV_t(beta_ji) * tilde_sigma_et^2
```

Empirical check: regression coefficient of IND on MKT = 0.27, but CSV of industry betas = only 0.03. So beta variation explains only a small fraction of comovement.

---

## 20. Implementation Checklist for Replication

1. **Get daily stock returns** from CRSP (or equivalent) for all NYSE/AMEX/Nasdaq firms
2. **Compute daily excess returns**: subtract (30-day T-bill rate / number of trading days in month)
3. **Classify firms into 49 industries** using Fama-French SIC mapping
4. **Compute market-cap weights** using lagged (t-1) market capitalization; fix weights within each month
5. **Compute weighted market return**: `R_ms = sum_i(w_is * R_is)` where `R_is = sum_j(w_jis * R_jis)`
6. **Compute residuals**: `e_is = R_is - R_ms` and `h_jis = R_jis - R_is`
7. **Sum daily squared values within each month** for MKT, industry, and firm components
8. **Value-weight** the industry and firm components using w_it
9. **Annualize** by multiplying monthly variances by 12
10. **Detrend** using OLS linear trend before correlation/VAR analysis
11. **Downweight crash**: replace Oct 1987 observation with second-largest value in each series
12. **Test for unit roots**: ADF with "general to specific" lag selection
13. **Test for trends**: Vogelsang (1998) PS1 test
14. **Granger causality**: bivariate and trivariate VARs with AIC lag selection
15. **GDP regressions**: quarterly aggregation, Newey-West standard errors
