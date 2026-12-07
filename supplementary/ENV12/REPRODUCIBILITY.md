# ENV12 reproducibility guide

## Version and use

Use the [inspected scientific baseline](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/tree/388862b30c821da407a3886ab4c42aedba894196) for the commands below. All repository links in this guide identify that immutable commit. Run replays in a fresh working copy so generated outputs can be compared with the archived files.

The full V34 ZIP has SHA-256:

```text
4971969d21f1ba09741e2551eba952a21ef2bb1d4cd33334066e45cb7e73cb95
```

The [release guide](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/README.md) records its original 55 ZIP entries and 54 manifested payloads. The original ZIP layout differs from the browsable repository layout: its scripts expect a directory named `data_confidential/`. That directory name is inherited from the historical package; the archived primary analytic inputs are already public. Extract the complete ZIP before running its verifier.

## Public reproduction map

| Analysis or tool | Public input and implementation | Output or inspection target |
|---|---|---|
| Fe-adjusted nonnegative target-family range | [V34 primary inputs](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/tree/388862b30c821da407a3886ab4c42aedba894196/release/data), [weight-family implementation](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/code/target_family_robustness.py) | [Derived summary](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/results/V34_Derived_Summary.csv); [original verifier](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/code/verify_v34.py) |
| Held-out target-weight stability | [Stability script](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/code/run_v34_stability.py) | [Held-out summary](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/results/heldout_summary.json); split files in the complete ZIP |
| Common-target paired-channel evaluation | [Common-target script](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/code/run_v34_common_target_heldout.py) | [Common-target summary](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/results/common_target_heldout_summary.json) |
| Training-fraction sensitivity | [Sensitivity script](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/code/run_v34_train_fraction_sensitivity.py) | [Sensitivity summary](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/results/heldout_train_fraction_sensitivity.json) |
| Alternative Fe adjustment and reference scaling | [Fe/environmental script](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/code/run_v34_environmental_and_fe_sensitivity.py) | [Fe sensitivity CSV](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/results/fe_adjustment_sensitivity.csv), [environmental benchmark](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/results/environmental_benchmark.json) |
| Controlled simulation | [Simulation script](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/code/run_v34_simulation.py) | [Simulation summary](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/results/simulation_summary.json) |
| S14.1 matched-split comparators | [Replay and attributed input copies](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/tree/388862b30c821da407a3886ab4c42aedba894196/supplementary/S14_1) | [Recorded comparator outputs](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/tree/388862b30c821da407a3886ab4c42aedba894196/supplementary/S14_1/results), [hash manifest](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/supplementary/S14_1/SHA256SUMS.txt) |
| R4 deletion/sign-feasibility diagnostic | [Replay](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/supplementary/R4/reproduce_R4.py), using the existing public Sahab 48-row matrix | Locally generated `R4_replay_check.json`; [recorded interpretation](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/supplementary/R4/README.md) |
| Public-input Mafraq staged elemental readings | [EP81 replay](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/supplementary/EP81_public/transfer.py), using the attributed public workbook identified below | [Aggregate summary](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/supplementary/EP81_public/stage_transfer_summary.csv), [recorded QA](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/supplementary/EP81_public/transfer_QA.json) |
| Fixed audit, joint-assay and prepared-extract demonstrations | [Decision Lab guide](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/app/README.md), [fixed-audit notebook](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/app/Sahab_Decision_Demo.ipynb) | [Browser tests](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/app/test_decision_lab_v2.py), [recorded app QA](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/app/QA_v2.json) |

The code paths refer to their archived computational scope. The expanded ENV12 source-reconciliation and source-error analyses are documented in the submission materials; the V34 endpoint calculation alone does not reproduce every later enclosure or alternative mapping.

## Replay procedures

### 1. Obtain the fixed public snapshot

Create a fresh clone and select the inspected commit:

```sh
git clone https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness.git
cd sahab-magnetic-metal-robustness
git checkout --detach 388862b30c821da407a3886ab4c42aedba894196
```

Python dependencies can be installed in an isolated environment. The archived V34 requirements declare NumPy >= 2.0, SciPy >= 1.14 and pandas >= 2.2. They are version ranges, not a complete lockfile. Record the actual installed versions alongside any new replay output.

### 2. Full V34 archive: integrity, numerical agreement and byte identity

From the repository root, verify and extract the complete ZIP:

```sh
python -c "import hashlib,pathlib; p=pathlib.Path('release/Sahab_V34_GitHub_Complete_Reproducibility_20261012.zip'); assert hashlib.sha256(p.read_bytes()).hexdigest()=='4971969d21f1ba09741e2551eba952a21ef2bb1d4cd33334066e45cb7e73cb95'; print('ZIP SHA-256 verified')"
python -m zipfile -e release/Sahab_V34_GitHub_Complete_Reproducibility_20261012.zip ../sahab-v34-replay
python -m pip install -r ../sahab-v34-replay/requirements.txt
```

At the extracted archive root, check the original payload manifest:

```sh
cd ../sahab-v34-replay
python verify_release.py
```

The original strict verifier also compares regenerated CSV bytes:

```sh
PYTHONDONTWRITEBYTECODE=1 python code/verify_v34.py
```

The [recorded portability audit](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/docs/PORTABILITY_AUDIT_20261012.md) distinguishes numerical agreement from strict byte identity under newer libraries. If the strict comparison differs, retain that result and run the separate numerical audit from the repository root:

```sh
cd ../sahab-magnetic-metal-robustness
PYTHONDONTWRITEBYTECODE=1 python audit/verify_cross_environment.py ../sahab-v34-replay
```

The secondary audit checks 80 independently formulated SLSQP comparisons and all 16,000 held-out rows across the archived study/channel and target-family cases. Its default row-level numerical tolerance is `1e-7`; the SLSQP comparison threshold is `2e-8`. Read its printed errors and dependency versions rather than treating an output filename as proof of a pass. The [workflow](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/.github/workflows/verify-v34.yml) keeps archive integrity, strict byte comparison and numerical agreement as separate checks.

### 3. S14.1 matched-split comparators

From the repository root:

```sh
python -m pip install -r supplementary/S14_1/requirements.txt
python supplementary/S14_1/code/replay_s14_1.py --inputs supplementary/S14_1/inputs_public --results supplementary/S14_1/results_rebuilt
```

The script checks the Git blob identities of the three public analytical inputs, reconstructs the fixed split protocol, and writes four comparator CSVs plus `S14_1_replay_summary.json` into the new output directory. Its recorded acceptance condition is `all_pass: true` for 21 printed-value checks across 8,000 dependent split records. Compare new files with the archived `results/` directory while keeping the archived files intact.

| Output field | Meaning |
|---|---|
| `split` | Index within the fixed repeated-split sequence |
| `selected_test_r` | Held-out correlation using weights fitted on training observations |
| `equal_raw_test_r` | Held-out equal-coefficient comparator |
| `sd_test_r` | Held-out comparator scaled using training-set standard deviations |
| `selected_gt_equal`, `selected_gt_sd` | Per-split comparison indicators |
| `bg_rows`, `bg_test_r` | Sahab-only training-background support and corresponding comparator |

The rows reuse the same observed samples. Their count describes computational repetitions.

### 4. R4 sign-feasibility diagnostic

From the repository root:

```sh
python -m pip install numpy
python supplementary/R4/reproduce_R4.py
```

The script uses only the previously released 48-row Sahab analytical input. It enumerates deletion subsets with exact integer arithmetic for linear Fe adjustment, then checks the specified log and quadratic Fe sensitivities numerically. The recorded minimum deletion counts are N4 = 1 and N5 = 4 for linear Fe, and N4 = 0 and N5 = 2 for both alternative adjustments. The generated `supplementary/R4/R4_replay_check.json` records the enumeration. N4 denotes Mn, Cu, Ni and Zn; N5 adds Pb.

### 5. Mafraq public-input staged readings

Obtain `Iron Factory.xlsx` from the [related Mafraq repository](https://github.com/shaikhamalkawi-ux/iron-factory-copper-screening/blob/e3ace152472be5b4e96d2d59b74e473aa0f2f757/source/Iron%20Factory.xlsx). The EP81 script requires the already public, metadata-sanitized workbook with:

- SHA-256: `1f403f49d399643455cffaad47d4445dee8acfba40ca14b6452283bd9e7e6b8b`
- Git blob: `fbd85aa0a54b6dd63a70c979975ec0ab03d376bf`

The input link pins the inspected Mafraq commit; the script also enforces both file identities. The implementation uses Python's standard library.

```sh
python supplementary/EP81_public/transfer.py "/path/to/Iron Factory.xlsx"
```

Outputs are written to `supplementary/EP81_public/results/`. Compare `stage_transfer_summary.csv` and `transfer_QA.json` with the released aggregates. The script also generates a local per-record ledger; this companion does not redistribute that ledger.

| Aggregate field | Meaning |
|---|---|
| `scope`, `N`, `J` | Declared analysis scope, records and target count |
| `K`, `threshold` | Extraction-stage setting and training-threshold rule |
| `positive`, `prefix_certified` | Positive records and records resolved by the prior-stage prefix |
| `complete`, `unresolved_full` | Full-panel and unresolved-only reading counts |
| `alphabetical`, `uniform`, `prefix_ratio` | Reading counts for the compared orderings; uniform is the exact permutation mean |
| `oracle` | Best possible reading-count comparator with outcome knowledge |
| `ratio_minus_alpha` | Ratio-order count minus alphabetical count; negative favors ratio ordering |
| `ratio_gain_vs_alpha_pct` | Percentage difference in reading counts relative to alphabetical ordering |

The recorded aggregate audit includes all 45 settings, 1,341 specimen replays and 22,626 permutation checks, including 35 ratio-order wins, one tie and nine losses. Counts measure elemental readings in a retrospective archive; financial cost and operating time are separate quantities.

Source attribution: Al-Momani et al., *Environments* 2026, 13(11), 627, [doi:10.3390/environments13110627](https://doi.org/10.3390/environments13110627). This comparison and the related paper use the same archive.

### 6. Decision Lab and numerical browser checks

The [live application](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/) supports interactive exploration. For a fixed-code inspection, open the four HTML pages from the selected snapshot locally and consult the [application guide](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/app/README.md).

The test requires NumPy, SciPy, Playwright and a Chromium executable. With Chromium available at the script's default `/usr/bin/chromium`:

```sh
python -m pip install numpy scipy playwright
python app/test_decision_lab_v2.py
```

For another installed Chromium path, set the script's `CHROMIUM` environment variable to that executable. Run in a disposable working copy: the test writes `app/QA_v2.json`.

The recorded app audit has 29 checks. It exercises finite-population count calculations, minimum fixed-audit sizes, target-range computations and browser interactions using synthetic tables and the existing public Sahab example. These checks assess implementation behavior; the manuscript supplies the scientific assumptions and interpretation.

## Availability and interpretation

| Evidence | Availability and scope |
|---|---|
| Sahab primary V34 matrix, Amman primary matrix, matched Zagreb surface matrix | Already public in the linked release, with source-specific provenance |
| S14.1 comparator inputs/outputs and R4 replay | Public reproduction of their stated historical analytical tasks |
| Mafraq EP81 replay | Public script and aggregate outputs; input identity tied to the already released workbook |
| App numerical examples and browser implementation | Public synthetic examples and the attributed public Sahab subset |
| Additional original-precision crosswalks, source-holder matrices and private per-record evidence | Access conditions documented with the submission materials; this companion does not publish or reconstruct them |
| ENV12 manuscript and submission source | Distributed separately for author review |

Sahab's original measurement sources are El-Hasan (2002) and El-Hasan, Al-Nawiseh and Lataifeh (2009). The 48-row analytical matrix is a reconciled subset of the historical record. Zagreb values are attributed adaptations of Frančišković-Bilinski et al. (2023), [doi:10.3390/min13121481](https://doi.org/10.3390/min13121481), under that source's CC BY 4.0 terms. The [rights crosswalk](https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/388862b30c821da407a3886ab4c42aedba894196/release/docs/SOURCE_RIGHTS_AND_CROSSWALK.md) retains the separate Jordanian provenance and the unresolved Amman sample-8 input-definition difference.

This is an editorial documentation release. Existing data and computational results remain frozen, and the verification counts above are read from their recorded audits. A new replay should preserve its actual command, dependency versions, generated outputs and any discrepancies.

