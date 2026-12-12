# ENV28-aligned public reproducibility companion

This snapshot extends the earlier ENV12/ENV13 and V34 public companions with the subsequent **S53 and S54 public-source replays**, independent exact joint-correlation verification, and a map of the specialized mathematical contributions. The corresponding private author-review manuscript remains ENV28, *Magnetic Susceptibility for Soil-Metal Assay Decisions: Conditional Bounds and Retrospective Evidence*. This is a repository synchronization, not a new scientific manuscript version, preprint, journal submission or journal acceptance.

## Start here

- [Contribution map](CONTRIBUTIONS.md) — the three formal results and thirteen contribution families, established mathematical foundations, available replay routes and restrictions.
- [Mathematical safeguards](mathematics/README.md) — concise formulas, proofs and the archived ENV25 synthetic edge-test record, with a separate runnable synthetic example checker.
- [S53 point-table code and protocol](browse/S53/) — 219 Whidbey rows (strict 217), 107 Deliktas matches, Arapli coding exclusion; [complete original replay ZIP](open_source_replays/Sahab_ENV17_S53_PublicSource_Replay_STAGED.zip).
- [S53 Arapli coding/unit audit](browse/S53_Arapli/) — no guessed scaling or chemical performance; [complete original audit ZIP](open_source_replays/Sahab_ENV17_S53_Arapli_Coding_Audit_STAGED.zip).
- [S54 uncertainty, fuzzy and robust-sampling code](browse/S54/) — conditional perturbation bounds, sign necessity, joint correlation, pooled minimax brackets and seven-site held-out transfer, including adverse cases. The [complete archive is preserved in nine byte-exact ordered parts](open_source_replays/S54_parts/manifest.json) because a single large-blob transfer failed. No numerical content was dropped.
- [Independent exact joint verifier](joint_independent/) — separate Fraction/Gram implementation of the same conditional enclosure; archived QA: 2,409 numeric fields, 360 exact endpoint pairs and 600 vertex checks.
- [Verify and prepare all archives](verify_public_snapshot.py).

## Reproduce

Clone the repository, enter `supplementary/ENV28`, and use Python 3.13.5 (standard library for the archive verifier and S54). Do not use `python -O`.

```sh
python verify_public_snapshot.py
python verify_public_snapshot.py --prepare replay_workspace
python mathematics/verify_synthetic_examples.py
```

The first command checks the two ZIPs, all nine S54 parts, the reconstructed original ZIP SHA-256, CRCs and all archived manifest payloads. The second writes a fresh workspace with all three exact original ZIPs, extracted replay trees and the original independent runner. The `browse/` tree is a readable mirror of selected original scripts, protocols, QA and smaller results; it is not a substitute for the full archive tree.

From `replay_workspace`:

```sh
python -m pip install -r S53/requirements.txt
python S53/run_all.py
python S53_Arapli/run_all.py
python S54/run_all.py
python joint_independent/run.py
```

S53 uses its original pinned numerical dependencies. Its earlier clean replay matched nine output files. The Arapli audit matched two output files. The S54 packet's earlier clean replay checked 23 outputs: 22 byte-identical, one QA file differing only in its packaging counter (all scientific checks/counts equal). Those are archived replay results; the repository integrity check alone does not rerun the full numerical suite. The independent joint verifier uses the S54 reconstructed original archive and compares its output with its archived QA. The synthetic checker illustrates formal Results 2 and 3; it is not the original ENV25 exhaustive test code or independent empirical validation.

## Source rights and scope

The three public-source archives retain source attribution and CC BY 4.0 notices recorded in the original source metadata: [Whidbey](https://doi.org/10.1594/PANGAEA.965545), [Deliktas](https://doi.org/10.1594/PANGAEA.959672), and [Arapli](https://doi.org/10.1594/PANGAEA.983469), including the [chemical](https://doi.org/10.1594/PANGAEA.983484) and [physical](https://doi.org/10.1594/PANGAEA.983485) child tables. Attribution, transformations, assumptions and source admission remain in the exact archives. This snapshot does not grant a new blanket license to author-created research materials or other historical sources. The original filenames and STAGED notices are retained as historical provenance, not an assertion that all-author manuscript approval or public preprint permission has been obtained.

Historical restricted source-holder records, confidential reviewer bundles, correspondence, draft manuscript PDFs and LaTeX, and the third-party figure whose reproduction rights remain unresolved are excluded. The published V34 archive and previously published code remain unchanged. No claim of new measurements, independent field validation, calibrated possibility membership, exact global weighted minimax optimization, current Sahab contamination, or laboratory cost savings is made. A positive pooled result is not a new-site decision guarantee. The Arapli chemical coding remains unresolved.
