#!/bin/sh
# Step 1 (documents): fetch the ATCR issues, Technical Directive 39 and the TranStats delay-cause page.
# transportation.gov and bts.gov refuse scripted downloads (HTTP 403 from the CDN), so this pulls the
# Internet Archive's raw ("id_") snapshot of each exact government URL. Hashes are in docs/sources.md.
# Run from the repo root:  sh fetch_docs.sh
set -e
cd "$(dirname "$0")"
D=_local/docs
mkdir -p "$D/atcr" "$D/bts" "$D/web"
while read ts p; do
  name=$(basename "$p" | sed 's/%20/_/g')
  [ -s "$D/atcr/$name" ] || curl -sS -f --retry 3 --max-time 300 -o "$D/atcr/$name" \
    "https://web.archive.org/web/${ts}id_/https://www.transportation.gov/sites/dot.gov/files/$p"
done < docs/atcr_snapshots.txt
[ -s "$D/bts/TD39_On-Time_2025.pdf" ] || curl -sS -f --retry 3 --max-time 300 -o "$D/bts/TD39_On-Time_2025.pdf" \
  "https://web.archive.org/web/20250203062347id_/https://www.bts.gov/sites/bts.dot.gov/files/2024-12/Technical%20Directive%20No%20%2039%20On-Time%202025.pdf"
[ -s "$D/web/ot_delaycause1.html" ] || curl -sS -f --retry 3 --max-time 120 -o "$D/web/ot_delaycause1.html" \
  "https://web.archive.org/web/20260101100359id_/https://www.transtats.bts.gov/OT_Delay/OT_DelayCause1.asp"
shasum -a 256 "$D"/atcr/*.pdf "$D"/bts/*.pdf
