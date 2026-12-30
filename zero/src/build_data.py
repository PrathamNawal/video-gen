"""Turn timeline.json + words.json into the numbers each graphics tool needs (scene-local seconds)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[1]
T = json.loads((R / "timeline.json").read_text()); W = json.loads((R / "words.json").read_text())
sc = T["scenes"]
def at(line, word, scene):
    return round(next(w["start"] for w in W if w["line"] == line and w["word"].lower().startswith(word.lower())) - sc[scene]["start"], 3)
dur = sc["hook"]["frames"] / 30
times = {"words": [at("l1", w, "hook") for w in ("India", "gave", "the", "world")], "nothing": at("l1", "nothing", "hook"),
         "and": at("l2", "And", "hook"), "changed": at("l2", "changed", "hook")}
p = R / "src" / "hyperframes" / "index.html"
tpl = R / "src" / "hyperframes" / "index.template.html"
if not tpl.exists():
    tpl.write_text(p.read_text())
p.write_text(tpl.read_text().replace("__DUR__", f"{dur:.4f}").replace("__TIMES__", json.dumps(times)))
(R / "src" / "motioncanvas" / "data.json").write_text(json.dumps(
    {"duration": sc["route"]["frames"] / 30, "baghdad": at("l4", "Baghdad", "route"), "europe": at("l4", "Europe", "route")}))
(R / "src" / "remotion" / "data.json").write_text(json.dumps(
    {"binaryFrames": sc["binary"]["frames"], "endFrames": sc["end"]["frames"], "today": at("l5", "Today", "binary"),
     "computer": at("l5", "computer", "binary"), "zeros": at("l5", "zeros", "binary"),
     "idea": at("l6", "idea", "end"), "indiaWord": at("l6", "India", "end")}))
print("data written")
