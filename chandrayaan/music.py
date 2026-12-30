"""An original ambient bed, synthesised (nothing to license): tense minor at the crash, lifting to
major at touchdown. Chord changes follow audio/timing.json. Writes audio/score.wav."""
import json, pathlib, wave
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
t_ = json.loads((HERE / "audio" / "timing.json").read_text())
L = {s["id"]: s["start"] for s in t_["segments"]}
dur, sr = t_["total_duration"], 48000
note = lambda m: 440 * 2 ** ((m - 69) / 12)
# (start, MIDI notes): D minor -> B flat -> G minor -> A -> D major -> G -> D
chords = [(0, [38, 50, 57, 62, 65]), (L[2], [34, 46, 53, 62, 65]), (L[3], [31, 43, 55, 58, 62]),
          (L[4], [33, 45, 57, 61, 64]), (L[4] + 2.2, [38, 50, 57, 66, 69]), (L[5], [31, 43, 55, 62, 71]),
          (L[6], [38, 50, 62, 66, 69, 74])]
n = int(dur * sr)
out = np.zeros((n, 2))
for i, (start, notes) in enumerate(chords):
    end = chords[i + 1][0] + 0.7 if i + 1 < len(chords) else dur
    a, b = int(max(0, start - 0.2) * sr), min(n, int(end * sr))
    x = np.arange(b - a) / sr
    env = np.clip(x / 0.8, 0, 1) * np.clip((x[-1] - x) / 0.8, 0, 1)
    for k, m in enumerate(notes):
        for ch, det in enumerate((0.997, 1.003)):
            f = note(m) * det
            tone = np.sin(2 * np.pi * f * x) + 0.25 * np.sin(4 * np.pi * f * x) + 0.08 * np.sin(6 * np.pi * f * x)
            out[a:b, ch] += tone * env * (0.5 if k else 0.8) * (1 + 0.12 * np.sin(2 * np.pi * 0.23 * x + k))
for bt in np.arange(L[2], L[4] + 2.2, 0.6):                      # low pulse building to touchdown
    a = int(bt * sr); x = np.arange(min(n - a, int(0.45 * sr))) / sr
    out[a:a + len(x)] += (2.2 * np.sin(2 * np.pi * note(26) * x) * np.exp(-x * 11))[:, None]
out *= 0.6 / np.abs(out).max()
with wave.open(str(HERE / "audio" / "score.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((out * 32767).astype("<i2").tobytes())
print("audio/score.wav")
