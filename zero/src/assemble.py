"""Prepare a video-use session: one source per scene (picture + its slice of the voice), a WhisperX
transcript for each in the shape video-use expects, and the EDL that joins them."""
import json, pathlib, subprocess
R = pathlib.Path.cwd(); E = R / "edit"; (E / "transcripts").mkdir(parents=True, exist_ok=True)
T = json.load(open("timeline.json")); W = json.load(open("words.json"))
clips = {"hook": "1_hook", "rules": "2_rules", "route": "3_route", "binary": "4_binary", "end": "5_end"}
sources, ranges = {}, []
for scene, name in clips.items():
    s = T["scenes"][scene]; dur = s["frames"] / 30
    out = E / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"clips/{name}.mp4", "-ss", f"{s['start']:.4f}", "-t", f"{dur:.4f}",
                    "-i", "audio/voice.wav", "-map", "0:v", "-map", "1:a", "-frames:v", str(s["frames"]),
                    "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-c:a", "pcm_s16le", "-f", "mov", str(out)], check=True)
    ids = [l["id"] for l in T["lines"] if l["scene"] == scene]
    words = [{"type": "word", "text": w["word"], "start": round(w["start"] - s["start"], 3), "end": round(w["end"] - s["start"], 3)}
             for w in W if w["line"] in ids]
    (E / "transcripts" / f"{name}.json").write_text(json.dumps({"words": words}))
    sources[name] = str(out)
    ranges.append({"source": name, "start": 0, "end": dur, "beat": scene.upper()})
(E / "edl.json").write_text(json.dumps({"version": 1, "sources": sources, "ranges": ranges, "grade": "none",
                                        "overlays": [], "subtitles": "master.srt", "total_duration_s": 20.0}, indent=1))
