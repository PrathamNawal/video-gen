"""faster-whisper: what is actually said (QA). WhisperX: forced alignment of the script for captions."""
import json, re, whisperx
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
audio = whisperx.load_audio("audio/voice.wav")
segs, _ = m.transcribe(audio, language="en", vad_filter=False)
print("faster-whisper heard:", " ".join(s.text.strip() for s in segs))
T = json.load(open("timeline.json"))
al, meta = whisperx.load_align_model(language_code="en", device="cpu", model_name="facebook/wav2vec2-base-960h")
res = whisperx.align([{"text": l["say"].replace("...", ","), "start": l["start"], "end": l["end"]} for l in T["lines"]], al, meta, audio, "cpu")
words, flat, k = [], res["word_segments"], 0       # WhisperX re-splits by sentence: consume the flat list in order
for l in T["lines"]:
    n = len(l["say"].replace("...", ",").split())
    spoken, k = flat[k:k + n], k + n
    shown = l["text"].split()
    if l["id"] == "l3":                                    # "six twenty eight" is shown as "628,"
        spoken = [spoken[0], {**spoken[1], "end": spoken[3].get("end")}] + spoken[4:]
    assert len(spoken) == len(shown), (l["id"], shown, [w["word"] for w in spoken])
    for d, w in zip(shown, spoken):
        words.append({"line": l["id"], "word": d, "start": round(w["start"], 3), "end": round(w["end"], 3)})
json.dump(words, open("words.json", "w"), indent=1)
print(len(words), "words aligned")
