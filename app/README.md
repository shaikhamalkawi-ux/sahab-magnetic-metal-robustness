# Sahab interactive research companion

HTML + JavaScript is the primary application interface. The standalone HTML files implement two previously developed research prototypes. Python is retained for scientific reproduction and verification only. They contain only the original computational logic and synthetic training examples, not private source-holder matrices. No external script dependencies or network requests are used by the calculators. They are not validated laboratory software.

- **Quick calculator and application hub:** `index.html` (the exact fixed-look union-count calculation from EP77).
- **Joint assay planner:** `joint-assay.html` (unchanged EP77 HTML; synthetic full-panel and second-stage examples).
- **Prepared-extract reading planner:** `prepared-extract.html` (unchanged EP79 HTML; four synthetic specimens, two elements, positive/negative/HOLD decisions).
- **[Python scientific reproduction notebook](https://colab.research.google.com/github/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/main/app/Sahab_Decision_Demo.ipynb):** editable counts, exact Python integer calculation, no data download; a Google account may be needed to run it.

If a GitHub Pages deployment is enabled, the public browser hub is https://shaikhamalkawi-ux.github.io/sahab-magnetic-metal-robustness/ . Until that deployment is confirmed, download the HTML files from `docs/` together and open `index.html` locally. The notebook is reserved for reproducibility and is not required for using the HTML interface. For the complete historical public numerical baseline, see the repository's existing `release/` and `supplementary/` directories. The app implements the fixed-look union-count audit and prepared-extract reading-order decision; it does not rerun all historical results or extend their scope.

No private Zagreb data, raw restricted source matrices, manuscript drafts, or private replay fixtures are included. Public data already in the archive retain their original source rights and attribution. This is not a blanket licence for third-party data.
