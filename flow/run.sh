#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${PDK_ROOT:?Set PDK_ROOT to the IHP-Open-PDK checkout containing ihp-sg13g2}"
export PDK=ihp-sg13g2
python3 layout/toolchain_pin.py
sha256sum --check rtl/modexp.sha256
# Claim a fresh output directory before redirecting any reports.
mkdir flow/build

klt() { python3 -m klayout_tools.cli "$@"; }
klt synthesize flow/request-synth.json --pdk "$PDK" --format json > flow/build/synth.json
klt place-and-route flow/request-par.json --pdk "$PDK" --format json > flow/build/par.json
gds=flow/build/route/modexp.gds
klt extract "$gds" --deck sg13g2 --abstract-cells 'sg13g2_*' --def-net-names \
    -o flow/build/modexp.gate.spice --format json > flow/build/extract.json
klt lvs flow/request-lvs.json --format json > flow/build/lvs.json
# In findings-only mode exit 4 means antenna ratios were ungraded. The ERC
# connectivity verdict and coverage are checked below, including on exit 4.
rc=0
klt erc "$gds" flow/erc-spec.json --top modexp --findings-only --compact \
    --format json > flow/build/erc.json || rc=$?
if [[ $rc != 0 && $rc != 4 ]]; then exit "$rc"; fi
python3 flow/check.py
