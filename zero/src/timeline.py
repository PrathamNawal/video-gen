"""Lay the cleaned lines on a 20 s timeline; scene cuts sit in the middle of the pauses."""
import json, subprocess, numpy as np, soundfile as sf
SR, TOTAL, LEAD = 48000, 20.0, 0.2
GAP = {"l1": .35, "l2": .35, "l3": .3, "l4": .3, "l5": .4}
script = json.load(open("script.json"))
out, t, lines = np.zeros(int(SR * TOTAL), np.float32), LEAD, []
for l in script:
    # even loudness between the two voices before they are joined
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f"audio/{l['id']}.wav", "-af", "loudnorm=I=-17:TP=-2:LRA=11",
                          "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    w = np.frombuffer(pcm, np.float32)
    a = int(t * SR); out[a:a + len(w)] = w[:len(out) - a]
    lines.append({**l, "start": round(t, 3), "end": round(t + len(w) / SR, 3)})
    t += len(w) / SR + GAP.get(l["id"], 0)
assert lines[-1]["end"] <= TOTAL - 0.4, lines[-1]["end"]
sf.write("audio/voice.wav", out, SR)
order = ["hook", "rules", "route", "binary", "end"]
first = {s: next(l["start"] for l in lines if l["scene"] == s) for s in order}
last = {s: [l["end"] for l in lines if l["scene"] == s][-1] for s in order}
cuts = [0.0] + [round((last[a] + first[b]) / 2 * 30) / 30 for a, b in zip(order, order[1:])] + [TOTAL]
scenes = {s: {"start": cuts[i], "end": cuts[i + 1], "frames": round((cuts[i + 1] - cuts[i]) * 30)} for i, s in enumerate(order)}
json.dump({"lines": lines, "scenes": scenes}, open("timeline.json", "w"), indent=1)
print(json.dumps(scenes), [(l["id"], l["start"], l["end"]) for l in lines])
