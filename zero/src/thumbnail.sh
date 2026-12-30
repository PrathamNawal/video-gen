#!/usr/bin/env bash
# rembg cuts the zero out of a Remotion still (edit/zero_still.png); FFmpeg composes the thumbnail.
set -euo pipefail
ZT=${ZT:-/root/zt}; F=${FONT:-$HOME/.fonts/BebasNeue-Regular.ttf}
$ZT/a/bin/rembg i -m u2net edit/zero_still.png edit/zero_cutout.png
ffmpeg -v error -y -f lavfi -i "color=c=0x0b0f1f:s=1280x720" -i edit/zero_cutout.png -filter_complex "[1:v]crop=900:1080:1470:180,scale=-1:760[z];[0:v][z]overlay=W-w-20:(H-h)/2[b];[b]drawtext=fontfile=$F:text='INDIA GAVE':fontsize=130:fontcolor=0xf6f3ec:x=60:y=130,drawtext=fontfile=$F:text='THE WORLD':fontsize=130:fontcolor=0xf6f3ec:x=60:y=270,drawtext=fontfile=$F:text='NOTHING':fontsize=215:fontcolor=0xff9933:x=60:y=420" -frames:v 1 -update 1 out/zero_thumbnail.png
