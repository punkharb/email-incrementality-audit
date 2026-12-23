#!/bin/sh
set -eu
curl --fail --location --silent --show-error --max-time 45 'https://github.com/maks-sh/scikit-uplift-data/releases/download/hillstrom-v1/hillstorm_no_indices.csv.gz' -o source.csv.gz
gzip -dc source.csv.gz > source.csv
sha256sum -c INPUTS.sha256
