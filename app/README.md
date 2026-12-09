# Sahab Soil-Metal Decision Lab 2.2

Downloadable Excel training roster, blank roster and selected laboratory results, plus the saved JSON plan, are available from the Arabic and English guides and mean planner. The calculation/import scripts are unchanged. See [release notes](v22/README.md) and [QA](v22/QA.json). The synthetic fixed result remains 11.5966666667 mg/kg with sampling SE 0.2703147209 mg/kg.

---

# Sahab Soil-Metal Decision Lab 2.1

**Guided entry:** [Arabic](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/start.html) · [English](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/start-en.html)

Decision Lab 2.1 adds a decision-led guide and a finite-batch mean planner, preserving the four 2.0 computational engines. Open the guided entry or download all `docs/*.html` files and open `start.html` or `start-en.html`. No Python or account is required for the browser calculations. New mean planner: one endpoint, 2–500 records, fixed sample, complete return. SRS is default. Rank strata require a predeclared auxiliary and justification, with an exact geometry-based loss ceiling. The fixed synthetic replay returns 24 of 48 assays, mean 11.5966666667 mg/kg, sampling SE 0.2703147209 mg/kg. The new-draw synthetic example varies with the draw. Neither example is field evidence.

The mean planner accepts CSV/TSV/paste and limited local XLSX: one visible unfiltered sheet, contiguous literal cells, text IDs, General-format numerical cells, no hidden/merged cells or formulas, max 500 data rows and 1 MB file. Invalid imports clear stale results; no automatic unit correction or imputation. The legacy tools retain their existing CSV input. No data is submitted to a remote calculation service. Test and example materials for the new mean planner are in `app/v21/`. The 2.0 engine guide below remains valid. A user study and laboratory approval have not been completed; the companion is not validated laboratory software.

---

# Sahab Soil-Metal Decision Lab 2.0

**Primary public application:** https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/

The browser application is HTML + JavaScript, with no Python runtime, account, server-side calculations or external script dependencies. Open the Pages site, or download the four `docs/*.html` files together and open `index.html` locally. Python is reserved for scientific reproduction and verification. Pages serves the public static files; the application does not send entered measurements to a server.

## Choose one task

| Tool | Ready-to-run example | Output |
|---|---|---|
| [Fixed audit and zero-hit planning](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/) | R=36, a=12, x=0, nominal 95%; target upper count=2 | Upper count 6 of 24 unassayed, confidence sensitivity, design-weighted estimate, planning minimum 23 conditional on zero hits, charts, CSV/JSON and print |
| [Iron and target robustness](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/target-robustness.html) | Existing public V34 Sahab N4, 48 matched rows, or synthetic table | Raw and linearly Fe-adjusted signed correlation ranges, per-target and equal-coefficient correlations, extremizing witnesses, local CSV input, JSON/CSV and print |
| [Joint chemical-assay planner](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/joint-assay.html) | Synthetic full panel or second-stage example | Freeze one plan, specimen list, per-endpoint and union count report, workload ledger |
| [Prepared-extract reading planner](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/prepared-extract.html) | One-click complete synthetic example | Next-reading queue, positive/below-threshold/HOLD decisions, actual reading counts, CSV/JSON log |

Use the fixed audit only with a predeclared finite remainder, one uniform draw without replacement, complete binary classification and no substitution. The zero-hit planning minimum is conditional, not an adaptive stopping rule. The prepared-extract prototype assumes all extracts already prepared, compatible prior quantities and valid declared uncertainty intervals. No concentration reconstruction, environmental clearance, mandated-assay omission, field efficacy or measured cost savings are claimed.

## Numerical robustness page

The N4 example is an already-public six-column subset of [V34 Sahab48_primary.csv at the historical commit](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/be01aec88b37efa830103fde2ed42da91b05dc77/release/data/Sahab48_primary.csv), source Git blob `6e7a7bf8092ec635a2e2177332005cae85445b12`. It preserves row order and decimal text for Large_Xin (renamed magnetic), Fe, Mn, Cu, Ni and Zn. Sample IDs and activity labels are excluded. N4 does not include Pb. Source attribution and applicable rights: [V34 crosswalk](../release/docs/SOURCE_RIGHTS_AND_CROSSWALK.md). No new raw records, private source-holder matrices or manuscript draft are redistributed.

The browser computes signed finite-table extrema using centered and optionally Fe-residualized columns, column normalization, and all nonempty active faces with reorthogonalized QR solves. It admits at most 8 target columns and 2,000 complete rows, conservatively rejects ill-conditioned matrices, and returns approximate numerical extrema, not source-error enclosures, interval certificates or inference on new sites. Witnesses are not recommended pollution indices. For the full historical analysis use the frozen [Python reference](../release/code/target_family_robustness.py), [release guide](../release/README.md), and [fixed-audit reproduction notebook](Sahab_Decision_Demo.ipynb).

## Verification

Run `python app/test_decision_lab_v2.py` with NumPy, SciPy and Playwright plus Chromium (`CHROMIUM` may specify its executable). This public test uses only the embedded permitted example and synthetic tables; it independently enumerates finite-population probabilities, verifies minimal fixed audit sizes, compares browser target ranges and witness values against SciPy NNLS, and exercises the four browser tools. See [QA_v2.json](QA_v2.json). The historical v1 QA and test remain archived; use the v2 test for the current pages. These are numerical and browser regression checks, not physical laboratory or field validation. No blanket licence is asserted over third-party data.
