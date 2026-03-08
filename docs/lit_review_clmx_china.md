# Literature Review: CLMX Volatility Decomposition Applied to China A-Share Market

**Compiled**: 2026-03-07
**Purpose**: Survey existing literature applying the Campbell, Lettau, Malkiel & Xu (2001) volatility decomposition methodology to Chinese A-share stock market data.

---

## 1. Foundational Papers (CLMX Original & Follow-ups)

### 1.1 Campbell, Lettau, Malkiel & Xu (2001)

- **Citation**: Campbell, J.Y., Lettau, M., Malkiel, B.G. and Xu, Y. (2001). "Have Individual Stocks Become More Volatile? An Empirical Exploration of Idiosyncratic Risk." *Journal of Finance*, 56(1), 1-43.
- **Main findings**: Using a beta-free variance decomposition, they disaggregate total stock return volatility into market-level (MKT), industry-level (IND), and firm-level (FIRM) components. Over 1962-1997 in the U.S., they find a significant upward trend in firm-level (idiosyncratic) volatility, while market and industry volatility remain relatively stable. The ordering is FIRM > MKT > IND. Correlations among individual stocks decline, and the number of stocks needed for diversification increases.
- **Methodology**: Value-weighted variance decomposition using SIC industry classification; no beta estimation required. Monthly volatility measures constructed from daily returns.
- **Data**: CRSP daily returns, 1962-1997.

### 1.2 Xu & Malkiel (2003)

- **Citation**: Xu, Y. and Malkiel, B.G. (2003). "Investigating the Behavior of Idiosyncratic Volatility." *Journal of Business*, 76(4), 613-644.
- **Main findings**: Confirm the upward trend in idiosyncratic volatility using Fama-French three-factor model residuals. The trend is not solely driven by NASDAQ. They attribute it to (1) increasing institutional ownership, especially of small stocks, and (2) higher expected earnings growth rates.
- **Methodology**: Fama-French 3-factor residual-based IVOL; cross-sectional regressions.
- **Data**: CRSP/Compustat, post-WWII period.

### 1.3 Brandt, Brav, Graham & Kumar (2010)

- **Citation**: Brandt, M.W., Brav, A., Graham, J.R. and Kumar, A. (2010). "The Idiosyncratic Volatility Puzzle: Time Trend or Speculative Episodes?" *Review of Financial Studies*, 23(2), 863-899.
- **Main findings**: The CLMX upward trend reverses by 2003, falling back to pre-1990s levels. The rise and reversal is concentrated among low-priced stocks with high retail ownership, suggesting an episodic phenomenon driven by retail trading rather than a secular trend. Importantly, they note that different decomposition methods (CLMX vs. four-factor) yield virtually the same results.
- **Methodology**: CLMX decomposition + cross-sectional regressions; conditional trend estimation.
- **Data**: CRSP, 1962-2008.

### 1.4 Campbell, Lettau, Malkiel & Xu (2022)

- **Citation**: Campbell, J.Y., Lettau, M., Malkiel, B.G. and Xu, Y. (2022). "Idiosyncratic Equity Risk Two Decades Later." NBER Working Paper No. 29916.
- **Main findings**: Updated estimates through 2021. After spiking in 1999-2000, idiosyncratic volatility declined, but sharp increases occurred during the 2008-2009 GFC and 2020-2021 COVID pandemic. Market microstructure effects are not first-order important. Fundamental factors and investor sentiment drive volatility fluctuations.
- **Methodology**: Same CLMX decomposition framework, extended sample.
- **Data**: CRSP, 1962-2021.

---

## 2. Direct Applications of CLMX to China

### 2.1 Darby, Zhang & Zhang (2019) -- **Most Directly Relevant**

- **Citation**: Darby, J., Zhang, H. and Zhang, J. (2019). "The Idiosyncratic Risk in Chinese Stock Market." SSRN Working Paper No. 3409074.
- **Main findings**:
  - Apply the CLMX beta-free volatility decomposition to China, 1998-2018.
  - **Ordering differs from U.S.**: MKT mean (7.038) > FIRM mean (4.711) > IND mean (3.134). This is MKT > FIRM > IND, contrasting with the U.S. finding of FIRM > MKT > IND.
  - **No long-term trend** in any of the three volatility series.
  - FIRM volatility is best described by an autoregressive process with regime shifts tied to structural market reforms and volatile market episodes.
  - MKT and IND are highly correlated (0.811); FIRM has low correlation with MKT (0.342) and IND (0.107).
  - The manufacturing industry accounts for the largest share of aggregate firm volatility and is a lead indicator for other industries.
  - Institutional investor trading activity is positively associated with idiosyncratic volatility.
- **Methodology**: CLMX decomposition following Brandt et al. (2010); CSRC industry classification (2012 Revision); regime-switching models (Markov-switching AR).
- **Data**: CSMAR, daily returns for all Shanghai and Shenzhen listed firms, 1998-2018. Sample grows from 804 firms (1998) to 3,568 firms (2018).
- **Key difference from CLMX original**: Uses CSRC industry classification (not SIC); equal-weighted or value-weighted (need to verify); regime-switching analysis added.

### 2.2 Nartea, Wu & Liu (2013)

- **Citation**: Nartea, G.V., Wu, J. and Liu, Z. (2013). "Does Idiosyncratic Volatility Matter in Emerging Markets? Evidence from China." *Journal of International Financial Markets, Institutions and Money*, 27, 137-160.
- **Main findings**:
  - No evidence of a long-term trend in idiosyncratic volatility time series in China.
  - Idiosyncratic volatility is best characterized by an autoregressive process with regime shifts coinciding with structural market reforms.
  - Negative IVOL-return relationship exists: evidence of a negative idiosyncratic volatility effect.
  - The IVOL effect may be driven by investor preference for high-IVOL (lottery-type) stocks.
- **Methodology**: CLMX-style decomposition for time series analysis; Fama-MacBeth regressions for cross-sectional pricing.
- **Data**: Chinese A-share stocks; period covers the major reform era.
- **Key difference from CLMX**: Focuses on pricing implications (IVOL puzzle) in addition to decomposition; regime-switching framework.

---

## 3. Related China Studies (IVOL Measurement, Not Full CLMX Decomposition)

### 3.1 Zuo, Zheng & Xu (2011) / 左浩苗, 郑鸣, 许林 (2011)

- **Citation**: 左浩苗, 郑鸣, 许林 (2011). "中国股票市场特质波动率与横截面收益研究" [Idiosyncratic Volatility and Cross-Sectional Returns in the Chinese Stock Market]. 北京航空航天大学学报(社科版).
- **Main findings**:
  - Negative relationship between lagged IVOL and future average returns in China.
  - After controlling for turnover, IVOL's explanatory power for cross-sectional returns weakens significantly.
  - Attributed to China's retail-dominated investor structure and short-selling constraints.
- **Methodology**: Fama-French factor model residuals for IVOL estimation; Fama-MacBeth regressions.
- **Data**: Chinese A-share stocks.
- **Relevance**: Shows turnover (speculation proxy) absorbs much of IVOL's pricing role in China, consistent with Brandt et al. (2010) retail trading hypothesis.

### 3.2 Mei, Scheinkman & Xiong (2009)

- **Citation**: Mei, J., Scheinkman, J.A. and Xiong, W. (2009). "Speculative Trading and Stock Prices: Evidence from Chinese A-B Share Premia." *Annals of Economics and Finance*, 10(2), 225-255.
- **Main findings**:
  - Speculative trading (driven by heterogeneous beliefs under short-sale constraints) explains a significant fraction of the A-B share price premium.
  - Chinese A-share market has extremely high volatility and turnover (average annual turnover ~500% for A shares, 1991-2001).
  - Negative correlation between turnover and float supports speculative trading theories.
- **Methodology**: Panel regressions of A-B premia on turnover and float; event studies around regulatory changes.
- **Data**: Shanghai and Shenzhen dual-listed A-B shares.
- **Relevance**: Provides context for why China has high overall volatility -- speculative trading under short-sale constraints inflates prices and volatility, especially for A shares.

### 3.3 Morck, Yeung & Yu (2000)

- **Citation**: Morck, R., Yeung, B. and Yu, W. (2000). "The Information Content of Stock Markets: Why Do Emerging Markets Have Synchronous Stock Price Movements?" *Journal of Financial Economics*, 58(1-2), 215-260.
- **Main findings**:
  - Stock prices move more synchronously (higher R-squared from market model) in poor/emerging economies than in rich ones.
  - Higher synchronicity implies less firm-specific information is capitalized into prices.
  - China, as a classic emerging market, exhibits high price synchronicity.
  - Strong property rights promote informed arbitrage and more firm-specific price variation.
- **Methodology**: Cross-country R-squared comparisons from market model regressions.
- **Data**: 40+ countries.
- **Relevance**: Provides theoretical foundation for why MKT > FIRM in China (high synchronicity = less firm-specific information = lower relative FIRM volatility), directly explaining why the CLMX ordering differs from the U.S.

### 3.4 Chen & Zhang (2009) / 陈国进, 张贻军 (2009)

- **Citation**: 陈国进, 张贻军 (2009). Heterogeneous beliefs and stock market bubbles/crashes. Xiamen University (WISE).
- **Main findings**:
  - Heterogeneous beliefs play a significant role in the formation of stock market bubbles and crash events in China.
  - Related work by Chen examines realized jump volatility, "good" vs "bad" uncertainty, and policy sensitivity of individual stock risk characteristics in China.
- **Methodology**: Various (event studies, jump detection, regime analysis).
- **Data**: Chinese A-share stocks, CSMAR.
- **Relevance**: Provides a mechanism (heterogeneous beliefs + short-sale constraints) for the high market-level volatility observed in the CLMX decomposition of Chinese stocks.

---

## 4. International / Cross-Country Comparisons

### 4.1 Analyzing Idiosyncratic Volatility in Emerging Markets (WCE 2012)

- **Citation**: Various authors (2012). "Analyzing the Idiosyncratic Volatility Character of Emerging Markets." *Proceedings of the World Congress on Engineering 2012*, WCE2012, pp. 475-480.
- **Main findings**: Turkey (ISE): Idiosyncratic volatility is the biggest component of total volatility but shows no trend during 2007-2010. Market volatility has a slow decreasing trend. IVOL is not a significant predictor of future returns.
- **Relevance**: Confirms that the CLMX U.S. pattern (upward IVOL trend, FIRM > MKT) does not generalize to emerging markets.

### 4.2 Cross-Country Fundamental IVOL Analysis (2021)

- **Citation**: Various authors (2021). "Idiosyncratic Return Volatility and the Role of Firm Fundamentals: A Cross-Country Analysis." *Global Finance Journal*.
- **Main findings**: Positive relation between fundamental IVOL and return IVOL exists only in developed economies. In emerging markets with poor legal institutions and weak shareholder protection, fundamental IVOL does not translate into return IVOL.
- **Relevance**: Explains why firm-level fundamentals may not drive FIRM volatility in China as strongly as in the U.S.

---

## 5. Summary Table

| Paper | Sample Period | Market | Ordering (Avg Levels) | Long-term Trend? | Data Source | Industry Classification |
|-------|-------------|--------|----------------------|-----------------|-------------|------------------------|
| CLMX (2001) | 1962-1997 | U.S. | FIRM > MKT > IND | Yes (FIRM rises) | CRSP | SIC |
| Xu & Malkiel (2003) | Post-WWII | U.S. | FIRM rises | Yes (FIRM rises) | CRSP | FF 3-factor |
| Brandt et al. (2010) | 1962-2008 | U.S. | Same as CLMX | No (episodic) | CRSP | CLMX + FF |
| CLMX (2022) | 1962-2021 | U.S. | Same as CLMX | No (post-2000 reversal) | CRSP | SIC |
| **Darby, Zhang & Zhang (2019)** | **1998-2018** | **China** | **MKT > FIRM > IND** | **No** | **CSMAR** | **CSRC** |
| **Nartea, Wu & Liu (2013)** | Various | **China** | N/A (focus on pricing) | **No (regime shifts)** | **Chinese stocks** | **N/A** |
| Morck, Yeung & Yu (2000) | Cross-section | 40+ countries | High sync in EM | N/A | Various | N/A |

---

## 6. Key Takeaways for Our Research

1. **Ordering**: In China, MKT > FIRM > IND (Darby et al. 2019), contrasting with the U.S. FIRM > MKT > IND. This reflects China's higher stock price synchronicity (Morck et al. 2000) and speculation-driven market-level volatility (Mei et al. 2009).

2. **No trend**: Unlike the original CLMX finding of rising FIRM volatility in the U.S. (later shown to be episodic by Brandt et al. 2010), Chinese markets show no long-term trend. Regime shifts tied to market reforms are more important than secular trends.

3. **Data source**: CSMAR is the standard data source for Chinese applications. Industry classification follows CSRC guidelines rather than SIC codes.

4. **Institutional vs. retail**: In the U.S., institutional ownership drives IVOL (Xu & Malkiel 2003). In China, institutional *trading* (not just holdings) matters (Darby et al. 2019), while retail speculation plays a dominant role in overall market volatility.

5. **Gap**: While Darby et al. (2019) provide a comprehensive CLMX application to China, their paper remains a working paper. There is room for updated analysis covering recent periods (2019-2025), especially given COVID-19 volatility spikes and recent market reforms (e.g., registration-based IPO system, short-selling expansion).

6. **Weighting scheme**: The original CLMX uses value-weighted decomposition. Given the extreme market cap concentration in China (large SOEs), the choice between equal-weighted and value-weighted decomposition may significantly affect results.

---

## References (Full List)

1. Brandt, M.W., Brav, A., Graham, J.R. and Kumar, A. (2010). "The Idiosyncratic Volatility Puzzle: Time Trend or Speculative Episodes?" *Review of Financial Studies*, 23(2), 863-899.
2. Campbell, J.Y., Lettau, M., Malkiel, B.G. and Xu, Y. (2001). "Have Individual Stocks Become More Volatile? An Empirical Exploration of Idiosyncratic Risk." *Journal of Finance*, 56(1), 1-43.
3. Campbell, J.Y., Lettau, M., Malkiel, B.G. and Xu, Y. (2022). "Idiosyncratic Equity Risk Two Decades Later." NBER Working Paper No. 29916.
4. Chen, G. and Zhang, Y. (2009). "Heterogeneous Beliefs and Stock Market Volatility." Xiamen University WISE.
5. Darby, J., Zhang, H. and Zhang, J. (2019). "The Idiosyncratic Risk in Chinese Stock Market." SSRN Working Paper No. 3409074.
6. Mei, J., Scheinkman, J.A. and Xiong, W. (2009). "Speculative Trading and Stock Prices: Evidence from Chinese A-B Share Premia." *Annals of Economics and Finance*, 10(2), 225-255.
7. Morck, R., Yeung, B. and Yu, W. (2000). "The Information Content of Stock Markets: Why Do Emerging Markets Have Synchronous Stock Price Movements?" *Journal of Financial Economics*, 58(1-2), 215-260.
8. Nartea, G.V., Wu, J. and Liu, Z. (2013). "Does Idiosyncratic Volatility Matter in Emerging Markets? Evidence from China." *Journal of International Financial Markets, Institutions and Money*, 27, 137-160.
9. Xu, Y. and Malkiel, B.G. (2003). "Investigating the Behavior of Idiosyncratic Volatility." *Journal of Business*, 76(4), 613-644.
10. Zuo, H., Zheng, M. and Xu, L. (2011). "Idiosyncratic Volatility and Cross-Sectional Returns in the Chinese Stock Market." *Journal of BUAA (Social Sciences Edition)*.
