import json, sys, torch, soundfile as sf
from chatterbox.tts import ChatterboxTTS
torch.manual_seed(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
m = ChatterboxTTS.from_pretrained(device="cpu")
for l in json.load(open("script.json")):
    if l["voice"] == "chatterbox":
        w = m.generate(l["say"], exaggeration=0.65, cfg_weight=0.4)
        sf.write(f"audio/{l['id']}_raw.wav", w.squeeze().numpy(), m.sr)
        print(l["id"], w.shape[-1] / m.sr)
