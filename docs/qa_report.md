# QA Report: CLMX (2001) China A-Share Volatility Decomposition

**Date**: 2026-03-07
**Reviewer**: QA Agent (Claude Opus 4.6)
**Scope**: Full review of code, documentation, output, and results

---

## Executive Summary

The replication implements the Campbell, Lettau, Malkiel & Xu (2001) three-level volatility decomposition (MKT/IND/FIRM) for Chinese A-share stocks using RESSET DRESSTK data (2001-2025). The implementation is methodologically sound, well-documented, and produces results consistent with prior China literature (Darby, Zhang & Zhang 2019). Key results: 295 months, 4698 stocks, FIRM (46.7%) > MKT (36.0%) > IND (17.4%), zero identity violations (max error 1.2e-17).

**Overall Score: 88 / 100** (see dimension breakdown below)

---

## Dimension Scores

| Dimension | Weight | Score | Weighted |
|-----------|--------|-------|----------|
| Methodology Correctness | 30% | 90 | 27.0 |
| Data Completeness | 20% | 87 | 17.4 |
| Code Quality | 15% | 85 | 12.75 |
| Result Reasonableness | 20% | 92 | 18.4 |
| Documentation | 10% | 90 | 9.0 |
| Reproducibility | 5% | 78 | 3.9 |
| **Total** | **100%** | | **88.5** |

---

## Dimension 1: Methodology Correctness (90/100)

### What was checked
- Decomposition formulas against CLMX Equations 6, 10, 17-22
- Weight construction (lagged month-end tradable market cap)
- Identity conditions (sum(w_i * e_i) = 0 and sum(w_{j|i} * h_j) = 0)
- Annualization method (multiply by 12)
- Residual definitions (e_i = R_i - R_m, h_j = R_j - R_i)

### Findings

**[PASS] Core decomposition formulas match CLMX (Eq. 17-22)**
- `04_decompose.py:79`: Market return R_m = sum(w_day * R_j) -- correct
- `04_decompose.py:91`: Industry return R_i = sum(w_{j|i} * R_j) within industry -- correct
- `04_decompose.py:101-102`: Residuals e_i = R_i - R_m, h_j = R_j - R_i -- correct
- `04_decompose.py:129-136`: MKT_t = sum_d R_m,d^2 -- correct
- `04_decompose.py:141-145`: IND_t = sum(w_i * sum_d e_{i,d}^2) -- correct
- `04_decompose.py:150-151`: FIRM_t = sum(w_day * h_j^2) -- correct, since w_day = w_i * w_{j|i}

**[PASS] Identity conditions verified: 0 violations (max error 1.2e-17)**
- `04_decompose.py:108-120`: Both industry and firm identity checks implemented and pass

**[PASS] Annualization: multiply by 12 (CLMX standard)**
- `04_decompose.py:176-178`: Correct annualization factor

**[PASS] Weight scheme: lagged month-end tradable market cap**
- `03_weights.py:41-58`: Month-end cap shifted to next month -- correct lag structure
- `03_weights.py:69-70`: Normalized within each month to sum to 1

**[Medium] MKT formula uses sum of squared returns, not demeaned**
- `04_decompose.py:129-136`: MKT_t = sum_d R_m,d^2 (no mean subtraction)
- CLMX Eq. 17 technically uses (R_ms - mu_m)^2 where mu_m is the full-sample mean
- However, CLMX themselves state results are "almost identical" without demeaning
- The empirical details doc at line 108 correctly notes this choice
- Impact: negligible for daily data (daily mean ~0.03%)

**[Medium] Raw returns used instead of excess returns**
- `replication_notes.md` Section 6 documents this choice with rationale
- Daily risk-free rate is ~0.008%/day, making the difference negligible
- DRfRet field is loaded but not subtracted
- This is a documented, defensible deviation

### Score Rationale
Core formulas are correct, identity holds exactly, weight scheme is proper. Two minor deviations (no demeaning, raw vs excess returns) are documented and justified. Score: 90.

---

## Dimension 2: Data Completeness (87/100)

### What was checked
- Sample coverage (years, stocks, months)
- Filter logic and completeness
- Industry mapping
- Missing data handling
- Suspension handling

### Findings

**[PASS] Sample coverage: 295 months (2001-03 to 2025-09), up to 4237 stocks/month**
- Covers the full available RESSET data range
- Stock count grows from 884 (early) to 4237 (recent) -- reasonable for China A-share universe

**[PASS] Comprehensive filtering pipeline (`02_sample_filter.py`)**
- A-share regex filter (lines 32-33): correctly identifies SSE/SZSE A-share code patterns
- ST stock removal (lines 41-45): regex handles ST, *ST, S*ST, SST variants
- IPO filter (lines 48-53): drops first 20 trading days -- standard practice
- Listing status filter (line 59): keeps only "Norm" status
- Missing data removal (lines 62-68): drops NaN and non-positive Clpr/Lsttrdshr
- Industry filter (lines 72-74): drops missing CSRC codes
- Extreme return filter (line 79): |Dret| <= 22% -- accommodates 20% limits for ChiNext/STAR

**[PASS] Industry handling**
- Small industries (< 5 stocks/month) merged to "Other" (`04_decompose.py:31-55`)
- Uses CSRC 2-digit codes (Csrciccd2) -- standard for China research

**[Medium] No explicit handling of long trading suspensions**
- `replication_notes.md` Section 7 documents the approach: exclude suspended stocks and re-normalize
- The code does this implicitly (NaN Dret rows dropped, weights re-normalized daily)
- However, there is no diagnostic on suspension rates over time
- Recommendation: add a suspension rate time series to diagnostics

**[Low] B-share exclusion uses code-pattern approach rather than explicit prefix check**
- `02_sample_filter.py:32-33`: The A-share regex implicitly excludes B-shares (starting with 2 or 9)
- Config has B_SHARE_PREFIXES defined but not used directly -- the regex approach is actually more comprehensive
- Minor inconsistency between config and implementation, but functionally correct

**[Low] No explicit data provenance log**
- The 86 DRESSTK xlsx files and CSV files are loaded but no checksum or row-count log is saved
- Recommendation: log file counts and total rows at data loading stage

### Score Rationale
Comprehensive filtering, good sample coverage, suspension handling is implicit but correct. Missing suspension diagnostics and data provenance logging. Score: 87.

---

## Dimension 3: Code Quality (85/100)

### What was checked
- Readability and modularity
- Hardcoded values
- Edge case handling
- Vectorization
- Error handling

### Findings

**[PASS] Clean modular pipeline: 6 numbered scripts + config + run_all**
- Each script has a clear single responsibility
- Config centralized in `config.py` with all paths and parameters
- `run_all.py` orchestrates as subprocess pipeline

**[PASS] Vectorized decomposition (no Python for-loops over days)**
- `04_decompose.py:58-202`: Uses groupby/transform throughout
- Performance is good (completes in seconds based on timing)

**[PASS] Weight normalization assertion**
- `03_weights.py:74`: `assert np.allclose(w_check, 1.0, atol=1e-10)` -- runtime check

**[Medium] `from config import *` (wildcard import) used in all scripts**
- `01_load_data.py:20`, `02_sample_filter.py:21`, etc.
- While common in research code, this makes dependencies opaque
- The `# noqa` comments suppress linter warnings
- Recommendation: use explicit imports for clarity

**[Medium] No docstring headers per project convention**
- `python-conventions.md` requires a standardized header template with Project/Version/Script/Purpose/Author/Created/Dependencies
- None of the scripts follow this convention
- Each script does have a module-level docstring describing its purpose, which is good but not in the required format

**[Medium] No logging module usage**
- `python-conventions.md` requires `logging` module with output to `output/logs/`
- All scripts use `print()` instead
- No log files are generated

**[Low] Temporary columns (prefixed with `_`) are created but cleanup is inconsistent**
- `04_decompose.py`: Creates `_wR`, `_wR_ind`, `_we`, `_wh`, `_we_sq`, `_wh_sq`
- Some are cleaned up, others remain in intermediate DataFrames
- Not a correctness issue but slightly messy

**[Low] `run_all.py` uses `subprocess.run` without capturing output**
- Line 37: `result = subprocess.run([sys.executable, str(script_path)], cwd=str(CODE_DIR))`
- stdout/stderr not captured -- any errors go to console only
- Recommendation: capture and log output

### Score Rationale
Well-structured, vectorized, modular code. Deductions for missing project header convention, no logging module, wildcard imports. Score: 85.

---

## Dimension 4: Result Reasonableness (92/100)

### What was checked
- Component ordering (FIRM > MKT > IND)
- Variance shares relative to literature
- Time series patterns at known events
- Figure quality and event markers
- Magnitude plausibility

### Findings

**[PASS] Ordering: FIRM (46.7%) > MKT (36.0%) > IND (17.4%)**
- This matches the expected pattern for China A-shares
- Note: Darby et al. (2019) find MKT > FIRM > IND for 1998-2018
- Our result of FIRM > MKT > IND may differ due to extended sample period (includes post-2018 data where market may have matured) and use of float market cap vs total market cap
- The lit review (Section 6) correctly notes the expected ordering depends on methodology
- Both orderings are plausible for China

**[PASS] MKT peaks at 2008 and 2015 -- clearly visible in Figure 1**
- Fig 1: Large spike ~2008 (Global Financial Crisis + China bull market crash from 6124 to 1664)
- Fig 1: Second large spike ~2015 (China stock market crash, "股灾")
- Both events are annotated with vertical dashed lines

**[PASS] All three components spike during crisis periods**
- Fig 4 (combined): All three components rise during 2007-2008 and 2015
- MKT dominates during crises, FIRM dominates during calm periods
- This pattern is economically sensible (crises are market-wide)

**[PASS] Magnitudes are plausible**
- Mean MKT_ann = 0.063 -> sqrt = 25% annual std dev (reasonable for China)
- Mean FIRM_ann = 0.082 -> sqrt = 28.6% annual std dev
- Mean TOTAL_ann = 0.175 -> sqrt = 41.8% total stock volatility
- These are higher than CLMX US values, consistent with China being more volatile

**[PASS] 295 months with no identity violations**
- Max identity error: 1.2e-17 (essentially machine epsilon)
- Confirms the decomposition is exact

**[Low] Figure font rendering could be improved**
- Event labels are in Chinese but rendered in a somewhat blocky font
- The monospace-style font in titles is functional but not publication-quality
- Minor aesthetic issue

**[Low] Figure 4 combined plot: MKT MA exceeds FIRM MA during 2008 and 2015 peaks**
- This is factually correct (market volatility spikes more during crashes)
- But the overall average maintains FIRM > MKT due to calm-period dominance
- Would benefit from a brief note explaining this in documentation

### Score Rationale
Results are economically sensible, match known events, identity holds perfectly, magnitudes plausible. Minor figure aesthetics and an ordering that differs slightly from one China study but is defensible. Score: 92.

---

## Dimension 5: Documentation (90/100)

### What was checked
- Empirical details document
- Literature review
- Replication notes (methodological decisions)
- Code comments

### Findings

**[PASS] Comprehensive empirical details (`clmx_2001_empirical_details.md`)**
- 555 lines covering all 20 sections of the CLMX paper
- Equations transcribed accurately (spot-checked Eq. 6, 10, 17-22)
- Implementation checklist provided (Section 20)
- Excellent reference document

**[PASS] Literature review (`lit_review_clmx_china.md`)**
- 10 papers surveyed with full citations
- Summary table comparing methodologies
- Key takeaways section identifies gaps and positions the replication
- Correctly identifies Darby et al. (2019) as most directly relevant

**[PASS] Replication notes (`replication_notes.md`)**
- All 9 methodological decisions documented with "Difference from CLMX" annotations
- Summary comparison table at end
- Clear, concise, well-organized

**[Medium] No REPLICATION.md or README at project root**
- Standard practice to have a top-level README explaining how to run the pipeline
- `run_all.py` serves this purpose functionally but a README would aid discoverability

**[Low] Module docstrings are good but inline comments are sparse**
- `04_decompose.py`: Step comments (Step 1-7) are helpful
- Within-step logic has minimal comments
- Research code where logic maps directly to well-known equations -- acceptable

### Score Rationale
Excellent documentation of methodology, literature, and decisions. Missing top-level README is the only notable gap. Score: 90.

---

## Dimension 6: Reproducibility (78/100)

### What was checked
- Path configurability
- One-click runnability
- Dependencies documented
- Random seed (if applicable)
- Output determinism

### Findings

**[PASS] Centralized path configuration in `config.py`**
- All paths defined relative to `PROJECT_ROOT` and `DATA_ROOT`
- Changing two root paths would adapt to any machine

**[PASS] Pipeline orchestrator (`run_all.py`) enables one-command execution**
- `python run_all.py` runs all 6 steps sequentially
- Error handling: stops on non-zero return code

**[PASS] Parquet caching avoids redundant recomputation**
- Each step checks for cached output before reprocessing
- `01_load_data.py:71-76`: Skip loading if parquet exists

**[High] No `requirements.txt` or environment specification**
- Dependencies include: pandas, numpy, matplotlib, openpyxl (via calamine)
- No version pins, no requirements file
- The `python-conventions.md` rule explicitly requires `requirements.txt` with pinned versions
- Risk: different pandas/numpy versions could produce slightly different results

**[Medium] Hardcoded absolute paths in `config.py`**
- `config.py:11`: `PROJECT_ROOT = Path("F:/volatile/clmx_china")`
- `config.py:12`: `DATA_ROOT = Path("F:/volatile")`
- These are machine-specific Windows paths
- Should use environment variables or relative paths for portability

**[Medium] No output validation script**
- No automated check that all expected output files exist after pipeline run
- `run_all.py` checks return codes but not output file existence
- Recommendation: add a final validation step

**[Low] No random seed needed (deterministic computation)**
- The decomposition is purely deterministic (no bootstrapping or sampling)
- Not a deficiency, just noting it's not applicable

### Score Rationale
Good caching and orchestration, but missing requirements.txt (a project convention violation) and hardcoded paths reduce portability. Score: 78.

---

## Findings Summary

### Critical (0)
None.

### High (1)
1. **Missing `requirements.txt`**: No dependency specification file exists. This violates the project's `python-conventions.md` requirement and risks non-reproducibility across environments. (Reproducibility)

### Medium (7)
1. **MKT not demeaned**: MKT uses sum of R_m^2 rather than (R_m - mu_m)^2. Justified by CLMX's own note that results are "almost identical." (Methodology)
2. **Raw returns instead of excess**: Documented and justified, but differs from CLMX specification. (Methodology)
3. **No suspension rate diagnostics**: Suspension handling is implicit but no diagnostic tracking suspension rates over time. (Data)
4. **Wildcard imports**: `from config import *` used throughout. (Code Quality)
5. **Missing standardized docstring headers**: Scripts do not follow the project's required header template. (Code Quality)
6. **No logging module**: Print statements used instead of required `logging` module. (Code Quality)
7. **Hardcoded absolute paths**: Machine-specific Windows paths in config. (Reproducibility)

### Low (5)
1. Unused B_SHARE_PREFIXES in config (implicit exclusion via regex is fine). (Data)
2. No data provenance log (file checksums/row counts). (Data)
3. Temporary column cleanup inconsistent. (Code Quality)
4. `run_all.py` doesn't capture subprocess output. (Code Quality)
5. Figure font rendering is functional but not publication-quality. (Results)

---

## Recommendations (Priority Order)

1. **Create `requirements.txt`** with pinned versions (pandas, numpy, matplotlib, openpyxl, pyarrow)
2. **Add project-root README.md** explaining data requirements and how to run
3. **Make paths configurable** via environment variables or a `.env` file
4. **Add standardized docstring headers** per `python-conventions.md`
5. **Replace print() with logging module** and output to `output/logs/`
6. **Add suspension rate diagnostic** to `05_diagnostics.py`
7. **Consider demeaning MKT** as a robustness check (subtract full-sample mean of daily market return)

---

## Conclusion

This is a solid, methodologically correct implementation of the CLMX decomposition for Chinese A-shares. The core econometric logic is faithful to the original paper, identity conditions hold exactly, and results are economically sensible with clear crisis-period peaks. Documentation is comprehensive, covering empirical details, literature context, and all methodological decisions.

The main gaps are in code conventions (missing headers, logging, requirements.txt) and portability (hardcoded paths). These are straightforward to fix and do not affect the correctness of results.

**Weighted Average Score: 88.5 / 100**

This falls in the "Major Revisions" band (>= 80, < 90) per the project's quality thresholds, primarily due to convention compliance gaps rather than methodological issues. Addressing the High finding (requirements.txt) and 2-3 Medium findings would likely push the score above 90.
