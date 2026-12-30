#!/usr/bin/env bash
# DeepFilterNet cleans each voice line, then auto-editor trims the dead air.
set -euo pipefail
ZT=${ZT:-/root/zt}; mkdir -p audio/df
for i in l1 l2 l3 l4 l5 l6; do
  ffmpeg -v error -y -i audio/${i}_raw.wav -ar 48000 -ac 1 audio/${i}_48.wav
  $ZT/deep-filter -a 18 -o audio/df audio/${i}_48.wav
  $ZT/a/bin/auto-editor audio/df/${i}_48.wav --margin 0.08sec --edit audio:threshold=0.02 -o audio/$i.wav --no-open
done
