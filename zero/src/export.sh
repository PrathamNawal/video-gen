#!/usr/bin/env bash
# video-use assembles the cut with captions; FFmpeg adds the pad and hits, then exports 4K + 1080p.
set -euo pipefail
ZT=${ZT:-/root/zt}
$ZT/a/bin/python src/assemble.py
$ZT/a/bin/python $ZT/video-use/helpers/render.py edit/edl.json -o "$PWD/edit/assembled.mp4" --build-subtitles --no-loudnorm --fps 30
hit(){ echo "0.45*sin(2*PI*55*(t-$1))*exp(-7*(t-$1))*gte(t\,$1)"; }
ffmpeg -v error -y -i edit/assembled.mp4 \
 -f lavfi -i "aevalsrc=0.05*(sin(2*PI*73.4*t)+0.6*sin(2*PI*110*t)+0.35*sin(2*PI*146.8*t)+0.2*sin(2*PI*220.5*t))*(0.8+0.2*sin(2*PI*0.25*t)):s=48000:d=20" \
 -f lavfi -i "aevalsrc=$(hit 1.525)+$(hit 9.27)+$(hit 17.0):s=48000:d=20" \
 -filter_complex "[1:a]afade=t=in:d=0.8,afade=t=out:st=18.6:d=1.4[pad];[0:a][pad][2:a]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a];[0:v]fade=t=out:st=19.55:d=0.45[v]" \
 -map "[v]" -map "[a]" -frames:v 600 -t 20 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart out/zero_4k.mp4
ffmpeg -v error -y -i out/zero_4k.mp4 -vf scale=1920:-2:flags=lanczos -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a copy -movflags +faststart out/zero_1080p.mp4
cp edit/master.srt out/zero.srt
