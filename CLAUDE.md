# CLAUDE.md — alpha-clinical-trials

## What This Project Is
An equity alpha signal pipeline for pharma/biotech firms that aggregates clinical trial pipeline activity from the AACT database (ClinicalTrials.gov) into firm × month features, trains an expanding-window LightGBM model to predict next-month stock returns, and evaluates the resulting long-short signal via quintile portfolios and Fama-French 5-factor spanning regressions. The signal is expected to be strongest among small/mid-cap firms with low analyst coverage.

## Python Stack
- `pandas`, `numpy` — data manipulation
- `psycopg2` — direct PostgreSQL connection to AACT database
- `wrds` — WRDS database access (CRSP, Compustat, Fama-French)
- `rapidfuzz` — fuzzy name matching for sponsor → CRSP permno linking
- `lightgbm` — gradient boosting ML model (`LGBMRegressor`)
- `scikit-learn` — `QuantileTransformer`, permutation importance
- `statsmodels` — OLS with Newey-West HAC standard errors
- `matplotlib` — charting (presentation-style, mirrors patent notebook)
- `joblib` — optional parallelization

## Data Sources
Raw data lives **locally only** and is never committed to version control:
- `aact_trials_raw.parquet` — cached AACT pull (Phase 2/3, industry-sponsored drug/biologic trials)
- CRSP monthly returns and FF5 factors pulled live from WRDS
- Compustat company names and CCM linkage table pulled live from WRDS

## Credentials Required
Two sets of credentials are needed (set up via `setup_credentials.py`):
- **AACT**: free PostgreSQL database at aact.ctti-clinicaltrials.org — set `AACT_USER` / `AACT_PASS`
- **WRDS**: set `WRDS_USER` and configure `~/.pgpass`

## Files to NEVER Commit
*.parquet, *.csv, *.xlsx, *.png, *.jpg, *.pdf, *.svg, .env
Data/, data/, figures/, output/, Old/, .venv/

## Coding Conventions
- Vectorized operations only — no `iterrows()` or Python loops over DataFrames
- Cross-sectional operations use `.groupby().transform()` or `.groupby().apply()`
- All date alignment to month-end via `pd.offsets.MonthEnd(0)` before merging
- Feature names follow `snake_case`; rank-normalized versions use `_rank` suffix
- Follow existing notebook cell structure and naming conventions (mirrors patent_signal.ipynb)

## Session Start
1. Run `python setup_credentials.py` if credentials are not already configured
2. Load credentials: `export $(cat .env | xargs)`
3. Open `clinical_trial_signal.ipynb` — this is the main entry point
4. AACT data is cached as `aact_trials_raw.parquet` after the first pull; skip Step 1 of the notebook on subsequent runs
