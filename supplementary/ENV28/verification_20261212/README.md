# ENV28 — public snapshot verification, 2026-12-12

The original public synchronization inventory on Drive was compared with GitHub main at commit `e3311b70ef51596c910a9fd51f1b53b5c239357f`. All 96 recorded paths matched both their Git blob SHA and size (14,296,259 bytes; 19 Python files); none was missing. The inventory contains only paths and hashes of already-public material, not restricted source records. The original 96 payloads and their published archive bytes remain unchanged.

## Run checks

From repository root:

```sh
python supplementary/ENV28/verification_20261212/verify_public_inventory.py
python supplementary/ENV28/verification_20261212/verify_extended_synthetic.py
```

The first command checks all 96 original files using size, SHA-256 and Git blob SHA-1. The second is a **new** synthetic exact-arithmetic check of existing Results 2 and 3, distinct from the archived ENV25 edge-test counts and not a recovery of that original source. Direct sampling enumeration tests 200 two-stratum geometries, 600 nonconstant vectors and 200 sharp-witness cases. Simultaneous relabeling fixes one reading order to identity, and 5,913 relative order pairs cover 695,482 threshold-crossing sets for panel sizes 1–7. Local results are preserved in [EXTENDED_SYNTHETIC_QA.json](EXTENDED_SYNTHETIC_QA.json).

For original mathematical safeguards, see [mathematics](../mathematics/README.md); for all 13 families, see [contribution map](../CONTRIBUTIONS.md). For S53/S54 replays, see [public companion](../README.md).

No empirical outcome, formula, author-review manuscript, or source archive has been changed. No private historical records, unpublished manuscript or unresolved-rights figures are included. These tests check bounded synthetic cases, not independent laboratory validation. The original ENV25 exhaustive test source remains unrecovered in the reviewed inventory.
