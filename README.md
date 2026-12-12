# Sahab soil-metal magnetic susceptibility — research companion

This public repository accompanies the retrospective, decision-specific study **Magnetic Susceptibility for Soil-Metal Assay Decisions: Conditional Bounds and Retrospective Evidence**. The current private author-review manuscript is ENV28; the scientific baseline and earlier V34 archive remain unchanged. No journal submission, acceptance, preprint, or manuscript DOI is asserted.

## Latest reproducibility: ENV28-aligned companion

**[Start with the public reproducibility companion](supplementary/ENV28/README.md)**. It includes the complete S53 public sediment replay, separate Arapli coding audit, complete S54 fuzzy–robust sampling and held-site replay (reconstructible original archive), the independent exact joint verifier, and a [map of all 13 contribution families](supplementary/ENV28/CONTRIBUTIONS.md). The [three mathematical safeguards](supplementary/ENV28/mathematics/README.md) describe their established foundations and exact scope. Archived outputs include adverse and inconclusive findings; no new empirical results were calculated for this repository synchronization.

```sh
cd supplementary/ENV28
python verify_public_snapshot.py
python verify_public_snapshot.py --prepare replay_workspace
python mathematics/verify_synthetic_examples.py
```

## Decision Lab 2.2

[English](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/start-en.html) · [Arabic](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/start.html) · [Mean planner and downloadable examples](https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/mean-estimator.html) · [Version 2.2 code and QA](app/v22/README.md). Browser-based research demonstrations; not a validated laboratory protocol. The fixed audit, target robustness, joint-assay and prepared-extract planners remain available. [Notebook](app/Sahab_Decision_Demo.ipynb).

## Earlier frozen public releases

- [V34 exact public archive](release/Sahab_V34_GitHub_Complete_Reproducibility_20261012.zip) and [release guide](release/README.md).
- [ENV12](supplementary/ENV12/README.md), [ENV13](supplementary/ENV13/README.md), [S14.1](supplementary/S14_1/README.md), [R4](supplementary/R4/README.md) and [EP81 public stage-transfer](supplementary/EP81_public/README.md).
- [Previous README, exact historical snapshot](docs/README_HISTORICAL_BEFORE_ENV28_SYNC.md) — historical author-review and release status, not the current manuscript status.

## Access and interpretation

Public-source datasets retain original CC BY 4.0 attribution and source-specific conditions. The [ENV28 companion](supplementary/ENV28/README.md) explains scope and reproduction. Confidential historical source-holder inputs and author-review manuscripts remain separate; reviewer-only authorization is not public redistribution. No general surrogate-assay replacement, current contamination assessment, prospective field/laboratory validation or measured cost savings is claimed. Existing historical citation records remain frozen; no new Zenodo DOI or blanket licensing claim is made.
