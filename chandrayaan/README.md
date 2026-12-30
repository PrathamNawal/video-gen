# Far South: Chandrayaan-3 in 20 seconds

A code-drawn illustration (not footage) built on the `cinematic-film` skill.
Voice: Kokoro `am_michael`. Word timings: faster-whisper `small.en`. Export: FFmpeg.
`land.json` is Natural Earth 110m land (public domain). `fonts/` licences are in `fonts/LICENSES.txt`.

## Rebuild

```bash
pip install skia-python numpy pillow scipy soundfile kokoro-onnx faster-whisper   # Linux also: libegl1 libgl1 espeak-ng
# put kokoro-v1.0.onnx and voices-v1.0.bin (kokoro-onnx releases) in ~/models
cd chandrayaan; S=../.claude/skills/cinematic-film/scripts
python3 voice.py lines
python3 $S/build_narration.py --project . --target 20 --lead 0.3 --tail 1.5
HF_HUB_DISABLE_XET=1 python3 voice.py words
python3 $S/prep_assets.py --project .
python3 music.py
python3 $S/render.py --project . --cues && python3 $S/build_sfx.py --project .
python3 $S/mix_soundtrack.py --project . --music audio/score.wav --music-db -9 --sfx-db -6 --fade-in 0.3 --fade-out 1.2 --duck-ratio 3
python3 $S/render.py --project . --size 3840x2160 --crf 18 --out out/clean_4k.mp4
python3 $S/burn_captions.py --project . --video out/clean_4k.mp4 --audio audio/mix.m4a --out out/chandrayaan3_4k.mp4
ffmpeg -i out/chandrayaan3_4k.mp4 -vf scale=1920:-2:flags=lanczos -crf 23 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart out/chandrayaan3_1080p.mp4
```

## Facts used

- Chandrayaan-2's lander crash-landed in September 2019.
- Chandrayaan-3 launched from Sriharikota on 14 July 2023.
- Vikram landed on 23 August 2023 at about 6:04 pm IST (some sources say 6:03).
- India became the fourth country to soft-land on the Moon, and the first to land near its south pole.
