#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum -c INPUTS.sha256 FREEZE.sha256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python -B stage1.py source.csv > "$tmp/development.json"
cmp development.json "$tmp/development.json"
python -B stage2.py freeze source.csv > "$tmp/policy.json"
cmp policy.json "$tmp/policy.json"
python -B stage2.py evaluate source.csv --policy policy.json > "$tmp/holdout.json"
cmp holdout.json "$tmp/holdout.json"
python -B - <<'PY'
from stage2 import estimate
from math import isclose
# hypothetical paired differences in cents: [0, 100, 200]
r=estimate(3,300,50000)
assert isclose(r['mean_usd'],1)
assert isclose(r['se_usd'],1/(3**0.5))
assert isclose(r['ci95_usd'][0],1-1.96/(3**0.5))
print('Paired interval fixture passed.')
PY
echo 'Verified source, frozen rule and all three JSON files byte-for-byte.'
