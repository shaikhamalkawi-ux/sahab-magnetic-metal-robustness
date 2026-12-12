# Sahab Decision Lab 2.3 — English standalone edition

**Open directly:** https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/decision-lab.html

Or save `docs/decision-lab.html` to your computer and double-click it. The Download standalone HTML button creates a clean portable copy. No server, Python, CDN or login is required for the calculators; external evidence links are optional. Modern browsers with DecompressionStream support are required for compressed XLSX imports. The English-only edition includes all five frozen 2.2 calculator modules, translated interface wording, Excel example/blank/current-table downloads, strict local workbook parsing, and a new three-safeguard workspace. It also embeds a reduced-column display of all 624 archived S54 joint, sampling, held-site and necessity scenarios, with their original numeric values and clear evidence boundaries.

The mean tool preserves the exact original 48-specimen roster, matched 24-result workbook and saved JSON plan. The joint, prepared-extract and correlation tools add local Excel adapters while retaining the existing calculation-specific validation. New geometry and first-hit calculations implement formal Results 2/3; the common-separator witness is an exact integer fixed-residual teaching illustration of Result 1, not a replay of the restricted historical Fe box. S54 scenario retrieval is not a new-data optimizer. Original 2.2 files and the 96-file ENV28 public inventory are preserved.

Rebuild from repository root:

```sh
node app/v23/build_standalone.cjs
python app/v23/test_standalone.py
```

The test requires Playwright and Chromium. The automated browser test checks the standalone file directly offline, workbook downloads and imports, frozen example results, invalid inputs, all tool navigation, and mobile layout. No human usability trial or laboratory validation is claimed. No manuscript or scientific data change. All example workbooks are synthetic, except explicitly identified archived scenario exports. Existing public V34 point-table example remains available by explicit selection.

[ENV28 contribution map](../../supplementary/ENV28/CONTRIBUTIONS.md) · [Mathematical proofs](../../supplementary/ENV28/mathematics/README.md) · [S54 replays](../../supplementary/ENV28/browse/S54/).
