# India gave the world nothing (20 s)

The invention of zero, made only with the tools from the "16 free GitHub repos" post. Nothing from the rest of this repo is used.

| Tool | Job here |
| --- | --- |
| Chatterbox | Opening and closing lines |
| Kokoro | Middle narration |
| DeepFilterNet, auto-editor | Clean each line, trim dead air |
| faster-whisper | Check what the voices actually said |
| WhisperX | Word timings for scenes and captions |
| HyperFrames | Hook |
| Manim (manimgl) | Brahmagupta's rules |
| Motion Canvas | Numerals: India, Baghdad, Europe |
| Remotion | Computer scene, end card, thumbnail still |
| video-use | Assembly and captions (`src/video-use-4k.patch`) |
| PySceneDetect | Check the cuts landed where planned |
| rembg (u2net) | Thumbnail cut-out |
| FFmpeg | Pad, hits, loudness, 4K and 1080p export |
| Firecrawl (self-hosted) | Read the Kokoro and Chatterbox model pages for licences |
| yt-dlp | Not used: YouTube was blocked on the build network |

## Rebuild

Tools live in `$ZT` (default `/root/zt`): Python venvs `a` (whisperx, faster-whisper, kokoro-onnx, auto-editor, scenedetect,
rembg[cpu,cli]), `b` (chatterbox-tts), `m` (manimgl), npm folders `hf`, `rem`, `mc`, a `video-use` clone and the
`deep-filter` binary. Kokoro model files go in `~/models`, Bebas Neue and Inter in `~/.fonts`. Run from this folder:

```bash
$ZT/a/bin/python src/voice_kokoro.py && $ZT/b/bin/python src/voice_chatterbox.py
./src/clean_voice.sh
$ZT/a/bin/python src/timeline.py && $ZT/a/bin/python src/transcribe.py
python3 src/build_data.py
# render each scene to clips/1_hook.mp4 .. 5_end.mp4 at 3840x2160, 30 fps:
#   hyperframes render src/hyperframes --resolution 4k
#   manimgl src/manim_rules.py Rules -w -r 3840x2160   (camera fps and background in a config file)
#   node render.mjs  in a copy of src/motioncanvas inside $ZT/mc
#   remotion render index.jsx Binary|End --scale=2     in a copy of src/remotion inside $ZT/rem
./src/export.sh
# remotion still index.jsx End edit/zero_still.png --frame=80 --scale=2 --props='{"clean":true}'
./src/thumbnail.sh
```

## Facts used

- Brahmagupta's Brahmasphutasiddhanta (628) gave the first rules for computing with zero.
- Al-Khwarizmi wrote on Indian numerals in Baghdad around 825. Fibonacci's Liber Abaci (1202) spread them in Europe.
