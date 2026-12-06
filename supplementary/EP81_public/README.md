# Public-input replay of staged elemental determinations (EP81)

This standalone standard-library Python script uses the already public, metadata-sanitized 32-record workbook from the related Mafraq study, not the private original workbook. Retrieve `Iron Factory.xlsx` from its original [repository](https://github.com/shaikhamalkawi-ux/iron-factory-copper-screening/blob/main/source/Iron%20Factory.xlsx). The source is the article-associated archive for Al-Momani et al., *Environments* 2026, 13(11), 627, https://doi.org/10.3390/environments13110627 . Preserve original attribution and applicable source terms. The script requires SHA-256 `1f403f49d399643455cffaad47d4445dee8acfba40ca14b6452283bd9e7e6b8b` and Git blob `fbd85aa0a54b6dd63a70c979975ec0ab03d376bf`.

```
python transfer.py /path/to/Iron\ Factory.xlsx
```

The script writes results beside itself. It compares alphabetical, exact uniform fixed order and prior-stage ratio order using held-group thresholds and recorded operational increments. Its `stage_transfer_private.csv` is a derived per-record ledger written locally, not included in this release. The public aggregate `stage_transfer_summary.csv` and `transfer_QA.json` match a fresh replay byte-for-byte. All 45 settings, 1,341 specimen replays, and 22,626 permutation checks are retained, including 35 wins, one tie and nine losses for ratio versus alphabetical ordering. The related Mafraq paper and this complementary analysis reuse the same historical archive; they are not independent field validation. No actual financial/time saving or assay substitution is asserted. No prior private original, thesis PDF, private source reconciliation or new data right is released. The earlier Zenodo DOI is not claimed to identify the exact later public workbook.
