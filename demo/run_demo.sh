#!/usr/bin/env bash
set -euo pipefail
# Run from repository root. The separate demo DB is temporary and deleted when done.
OUT="${1:-demo-output}"
mkdir -p "$OUT"
DB="$(mktemp -d)/company.sqlite"
trap 'rm -rf "$(dirname "$DB")"' EXIT
python -m company_os --db "$DB" run --date 2027-01-01 > "$OUT/day1-run.json"
python -m company_os --db "$DB" approve 2027-01-01:campaign:publish_campaign > "$OUT/day1-approve.json"
python -m company_os --db "$DB" reject 2027-01-01:pipeline:contact_leads > "$OUT/day1-reject.json"
python -m company_os --db "$DB" run --date 2027-01-02 > "$OUT/day2-run.json"
for d in 01 02; do
  day=$((10#$d))
  python -m company_os --db "$DB" trace --date "2027-01-$d" > "$OUT/day${day}-trace.json"
  python -m company_os --db "$DB" artifacts --date "2027-01-$d" > "$OUT/day${day}-artifacts.json"
  python -m company_os --db "$DB" status --date "2027-01-$d" > "$OUT/day${day}-status.json"
done
