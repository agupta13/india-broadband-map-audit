#!/bin/bash
# Fetch the public Network Anubhav vector tiles that the MySpeed dashboard loads
# (https://anubhav.trai.gov.in/citizen/my-speed/dashboard). Tile URL template and
# version string v20260908 come from the dashboard JS (js_evidence/1bvcblfavpr5z.js).
# Usage: fetch_tiles.sh <empty output dir>
set -u
OUT="$1"; mkdir -p "$OUT"; cd "$OUT" || exit 1
UA="Mozilla/5.0 (Macintosh) Chrome/131"; REF="https://anubhav.trai.gov.in/"; V="v20260908"
BASE="https://tiles.trai.gov.in"
# z4 tiles x10-12, y6-7 cover India; these are the six tiles the dashboard requests at load.
LAYERS="myspeed/hex/data/-1-coverage myspeed/hex/data/-1-download myspeed/hex/data/-1-upload myspeed/hex/data/-2-download myspeed/lsa/data/-1-download myspeed/lsa/data/-2-download myspeed/district/data/-1-download myspeed/district/data/-2-download idt/data/-1-5G-coverage"
date -u +"fetched_utc %Y-%m-%dT%H:%M:%SZ" > fetch_log.txt
for L in $LAYERS; do for x in 10 11 12; do for y in 6 7; do
  f="$(echo "$L" | tr '/' '_')__4_${x}_${y}.pbf"
  curl -sS -m 120 -A "$UA" -e "$REF" -o "$f" -w "$L 4/$x/$y %{http_code} %{size_download}\n" "$BASE/$L/4/$x/$y.pbf?_=$V" >> fetch_log.txt
done; done; done
shasum -a 256 *.pbf > SHA256SUMS
