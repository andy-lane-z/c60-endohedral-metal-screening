#!/bin/bash
# Rebuild everything that is made from the calculations: index, data tables, page of the materials, figures, reports, PDF copies.
# usage (from anywhere):  bash report/update.sh          needs Python 3 with numpy, scipy, matplotlib, Pillow, openpyxl, pypdf, and Chrome or Chromium
set -e; cd "$(dirname "$0")/.."
export SOURCE_DATE_EPOCH=1798256800                    # fixed date inside the figure files, so that an unchanged figure stays an unchanged file
python3 calculations/build_index.py
python3 data/make_tables.py
python3 materials/make_materials.py
python3 figures/make_paper_figures.py
python3 figures/make_si_figures.py
python3 figures/make_report_figures.py
python3 figures/make_slide_figures.py                  # panels for the slides; the PowerPoint itself: node figures/make_slides.js (needs pptxgenjs and jszip)
python3 report/make_report.py
python3 report/make_paper_report.py
bash report/make_pdf.sh
