import json, os, soundfile as sf
from kokoro_onnx import Kokoro
d = os.path.expanduser("~/models")
k = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin")
for l in json.load(open("script.json")):
    if l["voice"] == "kokoro":
        w, sr = k.create(l["say"], voice="bm_george", speed=1.1, lang="en-us")
        sf.write(f"audio/{l['id']}_raw.wav", w, sr)
        print(l["id"], len(w) / sr)
