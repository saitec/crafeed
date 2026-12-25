#!/usr/bin/env bash
# Film every flower again. Each picture is the average of about 180 renders, so without a graphics card this takes hours. Run it overnight.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p out
X="&ph=1" node run.cjs daisy 1200 192      # phone: the ph=1 framing
node run.cjs daisy 2400 176
X="&ph=1" node run.cjs blossom 1200 192
node run.cjs blossom 2400 176
python3 pack.py daisy_m daisy blossom_m blossom
