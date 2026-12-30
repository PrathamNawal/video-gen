"""Voice the script with Kokoro, then time every word with faster-whisper.

  python3 voice.py lines     # script.json -> audio/lines/segNN.wav + audio/segments.json
  (build_narration.py)
  python3 voice.py words     # adds per-word times to audio/timing.json and prints the transcript

Model files (Apache-2.0): kokoro-v1.0.onnx and voices-v1.0.bin from the kokoro-onnx releases,
in $KOKORO_DIR (default ~/models).
"""
import json, os, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
VOICE, SPEED = "am_michael", 1.0


def lines():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    d = pathlib.Path(os.environ.get("KOKORO_DIR", "~/models")).expanduser()
    k = Kokoro(str(d / "kokoro-v1.0.onnx"), str(d / "voices-v1.0.bin"))
    (HERE / "audio" / "lines").mkdir(parents=True, exist_ok=True)
    segs = []
    for ln in json.loads((HERE / "script.json").read_text())["lines"]:
        wav, sr = k.create(ln["spoken"], voice=VOICE, speed=SPEED, lang="en-us")
        sf.write(HERE / "audio" / "lines" / f"seg{ln['id']:02d}.wav", wav, sr)
        segs.append({"id": ln["id"], "scene": "main", "caption": ln["text"], "vo": ln["spoken"], "gap_after": ln.get("gap", 0.3)})
        print(ln["id"], f"{len(wav) / sr:.2f}s")
    (HERE / "audio" / "segments.json").write_text(json.dumps({"segments": segs}, indent=1))


def words():
    import numpy as np
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    # decode with ffmpeg: faster-whisper's PyAV reader breaks on newer PyAV releases
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / "audio" / "narration.m4a"), "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    found, _ = m.transcribe(np.frombuffer(pcm, np.float32), word_timestamps=True, language="en")
    heard = [(w.word.strip(), w.start, w.end) for s in found for w in s.words]
    print("heard:", " ".join(w for w, _, _ in heard))
    p = HERE / "audio" / "timing.json"
    t = json.loads(p.read_text())
    segs = t["segments"]
    cuts = [0.0] + [(a["end"] + b["start"]) / 2 for a, b in zip(segs, segs[1:])] + [t["total_duration"]]
    for k, seg in enumerate(segs):
        mine = [h for h in heard if cuts[k] <= (h[1] + h[2]) / 2 < cuts[k + 1]]
        cap = seg["caption"].split()
        if not mine:
            continue
        # caption words and heard words can differ in count ("6:04" vs "six oh four"): map by letter share
        weight = [max(1, len(re.sub(r"[^A-Za-z0-9]", "", w))) for w in cap]
        starts = [max(seg["start"], h[1]) for h in mine]
        if len(mine) == len(cap):
            seg["words"] = starts
        else:
            acc, out = 0, []
            for n in weight:
                out.append(starts[min(len(starts) - 1, round(acc / sum(weight) * len(starts)))]); acc += n
            seg["words"] = out
        seg["heard"] = [[h[0], round(h[1], 3)] for h in mine]
    p.write_text(json.dumps(t, indent=2))


if __name__ == "__main__":
    {"lines": lines, "words": words}[sys.argv[1]]()
