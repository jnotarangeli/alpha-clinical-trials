# alpha-clinical-trials

An equity alpha signal for pharmaceutical and biotech companies derived from clinical trial pipeline activity. The pipeline aggregates firm-level trial data from ClinicalTrials.gov (via the AACT database) into monthly features, trains a LightGBM model in an expanding-window out-of-sample framework, and evaluates whether the resulting long-short signal delivers alpha beyond the Fama-French 5-factor model.

## Research Hypothesis

A firm's clinical trial pipeline reveals information about future earnings potential that is not fully priced by the market. Firms with deeper pipelines, faster enrollment, more phase transitions, and more diversified therapeutic areas should earn higher future returns. The signal is expected to be strongest among small- and mid-cap firms with low analyst coverage, where information asymmetry is highest.

## Data Sources

| Source | Dataset | Access |
|---|---|---|
| AACT (CTTI) | `ctgov.studies`, `ctgov.sponsors`, `ctgov.conditions`, `ctgov.interventions`, `ctgov.outcomes` | Free — register at aact.ctti-clinicaltrials.org |
| WRDS / CRSP | `crsp.msf`, `crsp.msenames` | Monthly stock returns and market cap (2000–2024) |
| WRDS / Fama-French | `ff.fivefactors_monthly` | MKT-RF, SMB, HML, RMW, CMA (2000–2024) |
| WRDS / Compustat | `comp.company` | Firm names for fuzzy sponsor matching |
| WRDS / CCM | `crsp.ccmxpf_linktable` | Compustat gvkey → CRSP permno linking |

All raw data files are stored locally and excluded from version control.

## Pipeline Overview

### `clinical_trial_signal.ipynb` — Main Signal Notebook

1. **AACT Data Pull** — Connect to the AACT PostgreSQL database and extract Phase 2/3 interventional drug and biologic trials sponsored by industry. Filters: industry-sponsored, drug/biological/combination product interventions only. Data is cached locally as `aact_trials_raw.parquet` after the first pull.

2. **Feature Engineering** — Expand each trial across its active months and aggregate to firm × month:

   | Feature Group | Variables | Hypothesis |
   |---|---|---|
   | Pipeline depth | `n_active_p2`, `n_active_p3`, `n_active_total` | Richer pipeline → higher expected value |
   | Enrollment velocity | `enrollment_velocity`, `enrollment_beat` | Faster-than-expected recruitment signals drug demand |
   | Phase momentum | `n_p2_to_p3_transitions_ttm`, `phase_upgrade_ratio` | Phase transitions signal regulatory confidence |
   | Endpoint complexity | `avg_endpoint_length`, `composite_endpoint_ratio` | Complex endpoints → higher failure risk (short signal) |
   | Therapeutic diversity | `n_unique_conditions`, Herfindahl index | Diversification reduces pipeline concentration risk |

3. **CRSP Pull** — Monthly returns for common stocks (share codes 10/11) and Fama-French 5 factors via WRDS.

4. **Firm Matching** — Link AACT free-text sponsor names to CRSP permnos via a two-step approach: (1) `rapidfuzz` token-sort fuzzy matching against Compustat company names (threshold ≥ 85), then (2) gvkey → permno via the CRSP CCM linkage table (`crsp.ccmxpf_linktable`), point-in-time.

5. **Normalization** — Cross-sectional rank-transform all features to [0, 1] each month; log-scaled variants added for count features.

6. **ML Prediction** — Expanding-window `LightGBMRegressor` predicting next-month returns, OOS from 2005, retrained every `RETRAIN_FREQ` months.

7. **Portfolio Construction** — Quintile long-short portfolios (Q5 − Q1), equal- and value-weighted, with a focus on the small/mid-cap sub-universe where information asymmetry is highest.

8. **Factor Spanning** — Newey-West HAC regressions (6 lags) of the L/S return on FF5 (MKT-RF, SMB, HML, RMW, CMA) to test signal independence.

## Requirements

- **AACT account** (free) — register at [aact.ctti-clinicaltrials.org](https://aact.ctti-clinicaltrials.org)
- **WRDS account** with access to CRSP, Compustat, and Fama-French tables
- Python 3.9+

Install dependencies:
```bash
pip install -r requirements.txt
```

Key packages: `pandas`, `numpy`, `lightgbm`, `scikit-learn`, `statsmodels`, `matplotlib`, `wrds`, `psycopg2-binary`, `rapidfuzz`

## How to Run

1. Configure credentials (AACT + WRDS):
   ```bash
   python setup_credentials.py
   ```
   This writes `AACT_USER`, `AACT_PASS`, and `WRDS_USER` to a local `.env` file and optionally adds WRDS to `~/.pgpass`.

2. Load credentials and launch the notebook:
   ```bash
   export $(cat .env | xargs)
   jupyter notebook clinical_trial_signal.ipynb
   ```

3. Run cells end-to-end. AACT data is cached as `aact_trials_raw.parquet` after the first pull — subsequent runs skip the database connection.

## References

- Fama, E. F., & French, K. R. (2015). *A Five-Factor Asset Pricing Model*. Journal of Financial Economics.
- Newey, W. K., & West, K. D. (1987). *A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix*. Econometrica.
- CTTI AACT Database: [aact.ctti-clinicaltrials.org](https://aact.ctti-clinicaltrials.org)
