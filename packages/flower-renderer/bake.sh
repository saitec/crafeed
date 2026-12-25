#!/usr/bin/env bash
# Film every flower again. Each picture is the average of many renders, so without a graphics card this takes a good hour.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p out
# the first screen and the blossom. ph=1 is the phone framing
X="&ph=1" node run.cjs daisy 1200 88
node run.cjs daisy 2400 72
X="&ph=1" node run.cjs blossom 1200 80
node run.cjs blossom 2400 72
python3 sky.py; python3 pack.py daisy_m daisy blossom_m blossom
# the meadows
for n in pond garden gold dawn night lake; do X="&ph=1" node run.cjs "$n" 860 50; node run.cjs "$n" 1920 50; python3 meadow.py "${n}_m" "$n"; done
# the brand cards, and the small flowers
for k in petsy cosmix necesera dressfolk countrybean oddgiraffe myavni; do X="&a=.5982" node run.cjs "x_card-$k" 1130 56; done
for k in white pink magenta coral lilac butter; do node run.cjs "x_one-$k" 560 56; done
X="&a=1.858" node run.cjs x_bud 400 56
for k in white pink coral butter; do node run.cjs "x_petal-$k" 320 56; done
python3 pieces.py cards bits
