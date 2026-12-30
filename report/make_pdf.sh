#!/bin/bash
# PDF copies of the two reports (GitHub shows PDF files, but not HTML files).
# usage (from anywhere):  bash report/make_pdf.sh          needs Chromium or Chrome; set CHROME=/path/to/it if it is not found
cd "$(dirname "$0")" || exit 1
CHROME=${CHROME:-$(command -v chromium || command -v chromium-browser || command -v google-chrome || echo /opt/pw-browsers/chromium)}
fc-list :lang=zh 2>/dev/null | grep -q . || { echo 'no Chinese font on this machine: the PDF files would show empty boxes.  Install one first, for example fonts-noto-cjk or fonts-wqy-zenhei'; exit 1; }
for name in project_report paper_report; do
  rm -f "$name.pdf"; "$CHROME" --headless --no-sandbox --no-pdf-header-footer --print-to-pdf="$name.pdf" "file://$PWD/$name.html" 2>/dev/null
  # the export time is taken out, so that an unchanged report stays an unchanged file
  python3 -c "import re,sys; p=sys.argv[1]; b=open(p,'rb').read(); open(p,'wb').write(re.sub(rb'(Date \(D:)\d{14}', rb'\g<1>20260101000000', b))" "$name.pdf" || exit 1
  echo "report/$name.pdf"
done
