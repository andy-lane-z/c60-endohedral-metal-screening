#!/bin/bash
# PDF copies of the two reports (GitHub shows PDF files, but not HTML files).
# usage (from anywhere):  bash report/make_pdf.sh          needs Chromium or Chrome; set CHROME=/path/to/it if it is not found
cd "$(dirname "$0")" || exit 1
CHROME=${CHROME:-$(command -v chromium || command -v chromium-browser || command -v google-chrome || echo /opt/pw-browsers/chromium)}
for name in project_report paper_report; do
  "$CHROME" --headless --no-sandbox --no-pdf-header-footer --print-to-pdf="$name.pdf" "file://$PWD/$name.html" 2>/dev/null; ls -lh "$name.pdf" | awk '{print $9, $5}'
done
