"""Brahmagupta's rules for zero, drawn with Manim (3b1b). Times come from the WhisperX words."""
import json, pathlib
from manimlib import *

ROOT = pathlib.Path(__file__).resolve().parents[1]
T = json.loads((ROOT / "timeline.json").read_text())
W = json.loads((ROOT / "words.json").read_text())
T0, DUR = T["scenes"]["rules"]["start"], T["scenes"]["rules"]["frames"] / 30
at = lambda word: next(w["start"] for w in W if w["line"] == "l3" and w["word"].startswith(word)) - T0
SAFFRON, CREAM, DIM = "#FF9933", "#F6F3EC", "#8E9BC4"


class Rules(Scene):
    def until(self, t):
        if t - self.time > 1 / 60:
            self.wait(t - self.time)

    def construct(self):
        year = Text("628 CE", font="Bebas Neue", font_size=150, color=SAFFRON).move_to(UP * 2.95)
        name = Text("BRAHMAGUPTA", font="Bebas Neue", font_size=72, color=CREAM).move_to(UP * 1.75)
        book = Text("Brahmasphutasiddhanta", font="Inter", font_size=26, color=DIM).move_to(UP * 1.15)
        ghost = Circle(radius=2.6).set_stroke("#2A3566", width=40).set_fill(opacity=0).move_to(DOWN * 0.4)
        ghost.stretch(0.75, 0)
        self.until(0.05)
        self.play(ShowCreation(ghost), run_time=0.6)
        self.until(at("628"))
        self.play(FadeIn(year, shift=UP * 0.4), run_time=0.45)
        self.until(at("Brahmagupta"))
        self.play(Write(name), FadeIn(book), run_time=0.65)
        rows = [("a + 0 = a", at("first"), 0.25), ("a − 0 = a", at("rules") + 0.35, -0.85), ("a × 0 = 0", at("zero"), -1.95)]
        for text, t, y in rows:
            eq = Text(text, font="Inter", font_size=66, t2c={"0": SAFFRON}, color=CREAM).move_to(UP * y)
            self.until(t)
            self.play(FadeIn(eq, scale=1.35), run_time=0.3)
        self.until(DUR)
