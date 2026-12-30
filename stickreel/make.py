"""'5 MINUTES AWAY': a 60 s vertical stick-figure comedy. Original drawings, Kokoro voices, synthesised sound.

  python make.py --stills     # one still per scene -> out/stills.png
  python make.py              # out/five_minutes_away.mp4
Needs skia-python, kokoro-onnx, soundfile, numpy, ffmpeg; Kokoro model files in $KOKORO_DIR (~/models).
"""
import math, os, pathlib, random, subprocess, sys
import numpy as np, skia, soundfile as sf
from kokoro_onnx import Kokoro

W, H, FPS, TOTAL, SR = 1080, 1920, 30, 60.0, 48000
OUT = pathlib.Path(__file__).resolve().parent / "out"
INK, PAPER, WHITE = 0xFF1C1B22, 0xFFFBF5E6, 0xFFFFFFFF
RED, BLUE, ORANGE, GREEN, YELLOW, BROWN, GREY = 0xFFE0453A, 0xFF2F6FE0, 0xFFF58A1F, 0xFF2E9E57, 0xFFFFD23F, 0xFF9A6236, 0xFFB9B6AE
FLOOR = 1450
VOICES = {"RAJ": ("am_michael", 1.1), "SAM": ("am_puck", 1.1), "WAITER": ("bm_george", 1.05)}

# scene: (name, minimum seconds, [(who, start offset, shown text, spoken text)])
SCENES = [
    ("cafe1", 4.6, [("RAJ", .7, "Bro, where are you? I'm already here.", None)]),
    ("bed", 5.6, [("SAM", 1.0, "Relax! I'm 5 minutes away.", "Relax! I'm five minutes away.")]),
    ("cafe2", 4.2, [("RAJ", .9, "It's been 45 minutes.", "It's been forty five minutes.")]),
    ("bath", 6.0, [("SAM", .5, "Traffic is crazy, bro!", None), ("SAM", 2.8, "BEEP BEEP! HONK!", "Beep beep! Honnnk!")]),
    ("cafe3", 3.6, [("RAJ", .5, "Send me your LIVE location.", "Send me your live location.")]),
    ("dog", 6.6, [("SAM", .4, "Live location?! Oh no.", None), ("SAM", 2.7, "TOMMY! Come here, buddy!", "Tommy! Come here, buddy!")]),
    ("map", 8.0, [("RAJ", .5, "Whoa, you're doing 60!", "Whoa, you're doing sixty!"), ("SAM", 2.5, "I'm a fast driver.", None),
                  ("RAJ", 4.6, "Why are you circling a pole?", None), ("SAM", 6.6, "...Parking.", "Parking.")]),
    ("later", 8.2, [("WAITER", 1.8, "Sir, this is your 14th chai.", "Sir, this is your fourteenth chai."),
                    ("RAJ", 4.9, "He's 5 minutes away.", "He's five minutes away.")]),
    ("arrive", 6.8, [("SAM", 1.2, "SURPRISE! Told you. 5 minutes!", "Surprise! Told you. Five minutes!"), ("SAM", 4.4, "Bro...? Where are you?", "Bro? Where are you?")]),
    ("twist", 6.4, [("RAJ", 1.4, "Relax. I'm 5 minutes away.", "Relax. I'm five minutes away.")]),
]

def P(color, width=None, alpha=1.0):
    p = skia.Paint(AntiAlias=True, Color=color)
    if alpha < 1: p.setAlphaf(alpha)
    if width:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(width)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

clamp = lambda x: max(0.0, min(1.0, x))
pop = lambda u: 0 if u <= 0 else 1 + 2.7 * (min(u, 1) - 1) ** 3 + 1.7 * (min(u, 1) - 1) ** 2
FONT = skia.Typeface.MakeFromFile(os.path.expanduser("~/.fonts/BebasNeue-Regular.ttf"))
HAND = skia.Typeface("Inter", skia.FontStyle.Bold())
T = 0.0   # current time, drives the hand-drawn wobble

def line(c, pts, color=INK, w=13, close=False, fill=None, j=2.4):
    """A wobbly hand-drawn polyline: the jitter changes 8 times a second."""
    rng = random.Random(int(T * 8) * 7919 + int(sum(x * 3 + y for x, y in pts)))
    path = skia.Path(); seq = list(pts) + ([pts[0]] if close else [])
    path.moveTo(*seq[0])
    for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
        path.quadTo((x0 + x1) / 2 + rng.uniform(-j, j) * 2, (y0 + y1) / 2 + rng.uniform(-j, j) * 2, x1 + rng.uniform(-j, j), y1 + rng.uniform(-j, j))
    if fill is not None: c.drawPath(path, P(fill))
    c.drawPath(path, P(color, w))

def circle(c, x, y, r, color=INK, w=13, fill=WHITE):
    pts = [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
    line(c, pts, color, w, close=True, fill=fill, j=1.5)

def box(c, x0, y0, x1, y1, fill=WHITE, color=INK, w=11):
    line(c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color, w, close=True, fill=fill)

def text(c, s, x, y, size, color=INK, face=FONT, outline=None):
    f = skia.Font(face, size); x -= f.measureText(s) / 2
    if outline is not None: c.drawString(s, x, y, f, P(outline, size * .14))
    c.drawString(s, x, y, f, P(color))

def face(c, x, y, mood, talking, r=82):
    ex, ey = r * .36, -r * .15
    mouth = y + r * .42
    for s in (-1, 1):
        if mood == "sleep":
            line(c, [(x + s * ex - 15, y + ey), (x + s * ex + 15, y + ey)], w=9)
        elif mood == "panic":
            circle(c, x + s * ex, y + ey, 21, w=7); c.drawCircle(x + s * ex, y + ey, 6, P(INK))
        else:
            c.drawCircle(x + s * ex, y + ey, 10, P(INK))
        if mood == "angry": line(c, [(x + s * (ex + 22), y + ey - 36), (x + s * (ex - 18), y + ey - 18)], w=10)
        if mood == "smug": line(c, [(x + s * (ex - 18), y + ey - 28), (x + s * (ex + 20), y + ey - (38 if s > 0 else 26))], w=8)
    if talking:
        o = 10 + 16 * abs(math.sin(T * 17))
        c.drawOval(skia.Rect.MakeXYWH(x - 22, mouth - o / 2, 44, o + 6), P(INK))
    elif mood in ("happy", "smug"):
        line(c, [(x - 30, mouth - 8), (x, mouth + 14), (x + 30, mouth - 8)], w=9)
    elif mood in ("angry", "sad", "dead"):
        line(c, [(x - 28, mouth + 12), (x, mouth - 4), (x + 28, mouth + 12)], w=9)
    elif mood == "panic":
        circle(c, x, mouth + 4, 17, w=7, fill=INK)
    else:
        line(c, [(x - 24, mouth), (x + 24, mouth)], w=9)

def man(c, x, hip, mood="flat", talking=False, hair="raj", handL=None, handR=None, legs=None, lean=0, head=None):
    """Stick figure; hip=(x, hip). Hands and feet are absolute points."""
    bob = 4 * math.sin(T * 3)
    neck = (x + lean, hip - 190 + bob); hx, hy = head or (neck[0] + lean * .3, neck[1] - 82)
    feet = legs or [(x - 90, hip + 210), (x + 90, hip + 210)]
    for i, ft in enumerate(feet):
        line(c, [(x, hip), ((x + ft[0]) / 2 + (-14 if i == 0 else 14), (hip + ft[1]) / 2), ft])
    line(c, [neck, (x, hip)])
    sh = (neck[0], neck[1] + 36)
    hands = [handL or (x - 115, hip - 20), handR or (x + 115, hip - 20)]
    for i, hd in enumerate(hands):
        line(c, [sh, ((sh[0] + hd[0]) / 2 + (-26 if i == 0 else 26), (sh[1] + hd[1]) / 2 + 22), hd])
    circle(c, hx, hy, 82)
    if hair == "raj":
        line(c, [(hx - 66, hy - 48), (hx - 34, hy - 108), (hx - 4, hy - 82), (hx + 22, hy - 112), (hx + 68, hy - 50)], w=12, fill=INK)
    elif hair == "sam":
        for k in range(-3, 4):
            line(c, [(hx + k * 20, hy - 76 + abs(k) * 5), (hx + k * 31, hy - 128 + abs(k) * 9)], w=11)
    elif hair == "waiter":
        box(c, hx - 56, hy - 118, hx + 56, hy - 76, fill=RED, w=9)
    face(c, hx, hy, mood, talking)
    return hx, hy

def phone(c, x, y, rot=0, color=BLUE):
    c.save(); c.translate(x, y); c.rotate(rot); box(c, -28, -48, 28, 48, fill=color, w=8); c.restore()

def chai(c, x, y, steam=True):
    line(c, [(x - 28, y - 56), (x + 28, y - 56), (x + 20, y), (x - 20, y)], w=8, close=True, fill=0xFFE3A368)
    if steam:
        for s in (-10, 12):
            line(c, [(x + s, y - 68), (x + s + 10 * math.sin(T * 4 + s), y - 92), (x + s - 6 * math.sin(T * 4), y - 118)], GREY, 6)

def floor(c):
    line(c, [(40, FLOOR), (360, FLOOR + 4), (720, FLOOR - 3), (1040, FLOOR)], w=10)

def cafe_set(c, night=False, closed=False):
    box(c, 120, 480, 960, 600, fill=GREY if closed else YELLOW)
    text(c, "PAPPU CHAI CORNER", 540, 568, 84)
    line(c, [(150, 600), (150, FLOOR)], w=10); line(c, [(930, 600), (930, FLOOR)], w=10)
    floor(c)

def table(c, x):
    line(c, [(x - 150, 1240), (x + 150, 1240)], BROWN, 22)
    line(c, [(x, 1240), (x, FLOOR - 4)], BROWN, 16); line(c, [(x - 70, FLOOR - 4), (x + 70, FLOOR - 4)], BROWN, 14)

def stool(c, x):
    line(c, [(x - 70, 1262), (x + 70, 1262)], BROWN, 18)
    for s in (-55, 55): line(c, [(x + s * .8, 1262), (x + s, FLOOR)], BROWN, 13)

def seated_raj(c, mood, talking, **kw):
    stool(c, 330)
    man(c, 330, 1250, mood, talking, "raj", legs=[(430, FLOOR), (500, FLOOR)], **kw)

def clock(c, x, y, speed):
    circle(c, x, y, 70, w=10)
    for ln, k in ((52, 1), (34, 1 / 12)):
        a = T * speed * k - math.pi / 2
        line(c, [(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], w=9, j=.5)

def banner(c, s, y, size=74, fill=YELLOW, t=1.0, rot=-2):
    if t <= 0: return
    k = pop(t * 4); f = skia.Font(FONT, size); wd = f.measureText(s) + 70
    c.save(); c.translate(540, y); c.rotate(rot); c.scale(k, k)
    box(c, -wd / 2, -size * .72, wd / 2, size * .5, fill=fill, w=9); text(c, s, 0, size * .25, size)
    c.restore()

def bubble(c, who, s, head, u, shout=False):
    f = skia.Font(HAND, 66 if shout else 54); words, rows = s.split(), [""]
    for w in words:
        trial = (rows[-1] + " " + w).strip()
        if f.measureText(trial) > 640 and rows[-1]: rows.append(w)
        else: rows[-1] = trial
    lh = f.getSize() * 1.22; wd = max(f.measureText(r) for r in rows) + 80; ht = lh * len(rows) + 56
    cx = min(max(head[0], wd / 2 + 95), W - wd / 2 - 95); bottom = head[1] - 165
    col = {"RAJ": BLUE, "SAM": ORANGE, "WAITER": RED}[who]; k = pop(u * 5)
    c.save(); c.translate(cx, bottom); c.scale(k, k); c.translate(-cx, -bottom)
    r = skia.Rect.MakeLTRB(cx - wd / 2, bottom - ht, cx + wd / 2, bottom)
    tail = skia.Path(); tx = min(max(head[0], r.left() + 60), r.right() - 60)
    tail.moveTo(tx - 30, bottom - 4); tail.lineTo(head[0], bottom + 55); tail.lineTo(tx + 30, bottom - 4)
    c.drawRoundRect(r, 46, 46, P(WHITE)); c.drawRoundRect(r, 46, 46, P(col, 11))
    c.drawPath(tail, P(col, 11)); c.drawPath(tail, P(WHITE))
    for i, row in enumerate(rows):
        c.drawString(row, cx - f.measureText(row) / 2, r.top() + 28 + lh * (i + .78), f, P(INK))
    box(c, r.left() + 36, r.top() - 40, r.left() + 46 + 34 * len(who), r.top() + 14, fill=col, w=7)
    text(c, who, r.left() + 41 + 17 * len(who), r.top() + 4, 46, WHITE)
    c.restore()

def bed(c, mood, talking, hair, who_x=330):
    box(c, 120, 1100, 190, FLOOR, fill=BROWN); box(c, 190, 1260, 930, 1350, fill=WHITE)
    box(c, 200, 1190, 420, 1265, fill=0xFFDCE8FF)
    head = (who_x, 1150)
    circle(c, *head, 82)
    if hair == "sam":
        for k in range(-3, 4): line(c, [(head[0] + k * 20, head[1] - 76), (head[0] + k * 32, head[1] - 126)], w=11)
    else:
        line(c, [(head[0] - 66, head[1] - 48), (head[0] - 30, head[1] - 108), (head[0] + 20, head[1] - 90), (head[0] + 68, head[1] - 50)], w=12, fill=INK)
    face(c, *head, mood, talking)
    br = 8 * math.sin(T * 2.4)
    line(c, [(390, 1250), (520, 1150 - br), (760, 1185 - br), (900, 1255), (910, 1340), (390, 1340)], close=True, fill=0xFF7FB0F5)
    for s in (210, 910): line(c, [(s, 1350), (s, FLOOR)], BROWN, 18)
    floor(c)
    return head

def dog(c, x, y, run=False):
    ph = math.sin(T * 24) * 34 if run else 0
    for dx, s in ((-70, 1), (-35, -1), (45, 1), (80, -1)):
        line(c, [(x + dx, y - 70), (x + dx + ph * s, y)], w=12)
    line(c, [(x - 85, y - 105), (x + 80, y - 105), (x + 95, y - 65), (x - 85, y - 62)], w=12, close=True, fill=0xFFF1C27A)
    line(c, [(x - 85, y - 100), (x - 135, y - 140 - 24 * math.sin(T * 15))], w=12)
    circle(c, x + 125, y - 135, 52, fill=0xFFF1C27A)
    line(c, [(x + 105, y - 175), (x + 75, y - 120)], BROWN, 22)
    c.drawCircle(x + 140, y - 148, 8, P(INK)); c.drawCircle(x + 176, y - 126, 11, P(INK))
    line(c, [(x + 140, y - 108), (x + 152, y - 82)], RED, 14)

def scene(c, name, t, dur, talking):
    """Draw one scene; returns {speaker: head position} for the bubbles."""
    heads = {}
    say = lambda w: talking == w
    if name == "cafe1":
        cafe_set(c); seated_raj(c, "happy" if t < 2 else "flat", say("RAJ"), handR=(440, 1010)); table(c, 660)
        phone(c, 450, 990, 12); chai(c, 660, 1228); clock(c, 800, 900, 1.5); heads["RAJ"] = (330, 978)
    elif name == "bed":
        bed(c, "sleep", say("SAM"), "sam"); heads["SAM"] = (330, 1070)
        phone(c, 440, 1150, 70, ORANGE)
        for i in range(3):
            u = (t * .6 + i / 3) % 1
            text(c, "Z", 470 + u * 260, 1080 - u * 250, 60 + 50 * u, BLUE)
        clock(c, 860, 820, .5)
        banner(c, "DISTANCE FROM BED: 0 METRES", 1570, 66, t=t - 3.2)
    elif name == "cafe2":
        cafe_set(c); seated_raj(c, "angry" if t > 1 else "flat", say("RAJ"), handR=(440, 1010)); table(c, 660)
        phone(c, 450, 990, 12)
        for i in range(3): chai(c, 590 + i * 75, 1228, i == 2)
        clock(c, 800, 900, 14); heads["RAJ"] = (330, 978)
    elif name == "bath":
        box(c, 640, 780, 960, 1120, fill=0xFFCDE9F5); line(c, [(690, 1060), (760, 880)], WHITE, 14)
        box(c, 660, 1150, 940, 1200); line(c, [(800, 1200), (800, FLOOR)], w=20); floor(c)
        br = 26 * math.sin(T * 22)
        hx, hy = man(c, 400, 1240, "smug", say("SAM"), "sam", handL=(470 + br, 1010), handR=(590, 1010))
        line(c, [(450 + br, 1010), (398 + br, 988)], GREEN, 13); phone(c, 600, 990, -14, ORANGE)
        for i in range(5):
            circle(c, 340 + (i * 47) % 150, 1030 - (t * 80 + i * 60) % 210, 14 + i * 3, BLUE, 5)
        heads["SAM"] = (hx, hy)
        banner(c, "*SOUND EFFECTS BY SAM*", 1570, 66, t=t - 3.6)
    elif name == "cafe3":
        cafe_set(c); table(c, 660)
        hx, hy = man(c, 340, 1240, "angry", say("RAJ"), "raj", handR=(520, 930), handL=(230, 1190))
        phone(c, 535, 900, 18); heads["RAJ"] = (hx, hy)
    elif name == "dog":
        floor(c); box(c, 90, 900, 330, FLOOR - 3, fill=0xFFE8D2B0); circle(c, 290, 1190, 15, w=7)
        if t < 2.6:
            man(c, 540, 1240, "panic", say("SAM"), "sam", handL=(420, 950), handR=(660, 950)); heads["SAM"] = (540, 968)
        else:
            run = clamp((t - 4.9) / 1.3); dx = 760 + run * 560
            man(c, 430, 1240, "smug" if t > 4.6 else "panic", say("SAM"), "sam",
                handR=(min(dx - 110, 640), 1280) if run == 0 else (560, 930)); heads["SAM"] = (430, 968)
            dog(c, dx, FLOOR, run > 0); phone(c, dx - 10, FLOOR - 105, 90, ORANGE)
            if run > 0:
                for i in range(4): line(c, [(dx - 260 - i * 30, 1310 + i * 34), (dx - 170, 1310 + i * 34)], GREY, 9)
            banner(c, "GENIUS.", 1590, 90, GREEN, t - 5.6)
    elif name == "map":
        box(c, 110, 620, 970, 1290, fill=0xFFDFF0D8, w=16)
        for x in (330, 640): line(c, [(x, 630), (x + 60, 1280)], WHITE, 38)
        for y in (830, 1090): line(c, [(120, y), (960, y + 40)], WHITE, 38)
        box(c, 790, 660, 930, 760, fill=YELLOW); text(c, "CHAI", 860, 732, 56)
        if t < 4.4:
            px = 180 + 700 * ((t * .42) % 1); py = 1120 - 260 * ((t * .42) % 1) + 50 * math.sin(t * 9)
        else:
            px, py = 480 + 120 * math.cos(t * 9), 960 + 90 * math.sin(t * 9)
            circle(c, 480, 960, 20, w=8, fill=GREY)
        line(c, [(px, py), (px - 30, py - 60), (px + 30, py - 60)], w=9, close=True, fill=RED); circle(c, px, py - 74, 34, w=9, fill=RED)
        text(c, "SAM \u2022 LIVE", px, py - 128, 48, RED, outline=WHITE)
        r = man(c, 210, 1590, "panic" if t < 4 else "angry", say("RAJ"), "raj", legs=[(140, 1760), (280, 1760)])
        s = man(c, 850, 1590, "smug", say("SAM"), "sam", handL=(760, 1500), legs=[(780, 1760), (920, 1760)])
        box(c, 680, 1480, 800, 1530, fill=ORANGE); text(c, "PARATHA", 740, 1522, 36)
        heads["RAJ"], heads["SAM"] = (230, 1318), (850, 1318)
    elif name == "later":
        if t < 1.4:
            c.drawColor(INK); k = pop(t * 3)
            c.save(); c.translate(540, 900); c.scale(k, k); text(c, "3 HOURS", 0, 0, 240, YELLOW); text(c, "LATER...", 0, 210, 200, WHITE); c.restore()
            return heads
        cafe_set(c); seated_raj(c, "dead", say("RAJ")); table(c, 620)
        line(c, [(280, 1040), (300, 1150), (330, 1200), (360, 1150), (382, 1040)], 0xFF8C8980, 14, fill=0xFFD8D5CD)
        for i in range(9): chai(c, 520 + (i % 4) * 68, 1228 - (i // 4) * 62, i == 8)
        for k in range(5): line(c, [(150, 790), (150 + 220 * math.cos(k * .39), 790 + 220 * math.sin(k * .39))], GREY, 4)
        for rr in (80, 150): line(c, [(150 + rr * math.cos(k * .39), 790 + rr * math.sin(k * .39)) for k in range(5)], GREY, 4)
        man(c, 870, 1240, "flat", say("WAITER"), "waiter", handL=(760, 1150)); chai(c, 755, 1150)
        heads["RAJ"], heads["WAITER"] = (330, 978), (870, 968)
    elif name == "arrive":
        c.drawColor(0xFFC9CDEB); circle(c, 880, 480, 70, w=9, fill=0xFFFFF6C2); circle(c, 850, 460, 62, 0xFFC9CDEB, 2, 0xFFC9CDEB)
        cafe_set(c, closed=True)
        for y in range(660, FLOOR - 30, 70): line(c, [(165, y), (915, y)], GREY, 14)
        c.save(); c.translate(700, 1020); c.rotate(-7); box(c, -185, -90, 185, 70, fill=RED); text(c, "CLOSED", 0, 40, 130, WHITE); c.restore()
        x = -150 + 500 * clamp(t / 1.1); sw = math.sin(T * 16) * 80 if t < 1.1 else 80
        man(c, x, 1240, "happy" if t < 3.6 else "panic", say("SAM"), "sam",
            handL=(x - 160, 930) if 1.1 < t < 3.6 else None, handR=(x + 160, 930) if 1.1 < t < 3.6 else (x + 95, 1000),
            legs=[(x - sw, FLOOR), (x + sw, FLOOR)])
        if t >= 3.6: phone(c, x + 100, 985, -10, ORANGE)
        heads["SAM"] = (x, 968)
    elif name == "twist":
        bed(c, "smug" if t > 1 else "sleep", say("RAJ"), "raj"); heads["RAJ"] = (330, 1070)
        phone(c, 450, 1140, 60)
        box(c, 660, 440, 1000, 1030, fill=0xFFC9CDEB); text(c, "MEANWHILE, SAM", 830, 1010, 50)
        man(c, 830, 820, "panic" if t < 3.4 else "angry", False, "sam", handL=(755, 790), handR=(905, 790), legs=[(785, 940), (875, 940)])
        banner(c, "TAG THAT FRIEND", 1590, 96, t=t - 4.2)
    return heads

# ------------------------------------------------------------------ audio
def voices():
    d = pathlib.Path(os.environ.get("KOKORO_DIR", "~/models")).expanduser()
    k = Kokoro(str(d / "kokoro-v1.0.onnx"), str(d / "voices-v1.0.bin"))
    clips = []
    for name, mn, lines in SCENES:
        row = []
        for who, off, shown, spoken in lines:
            v, speed = VOICES[who]
            wav, sr = k.create(spoken or shown, voice=v, speed=speed, lang="en-us")
            wav = np.interp(np.arange(0, len(wav), sr / SR), np.arange(len(wav)), wav)
            nz = np.nonzero(np.abs(wav) > .01)[0]; wav = wav[nz[0]:nz[-1] + 1]
            wav *= .09 / max(1e-6, np.sqrt(np.mean(wav ** 2)))
            row.append([who, off, shown, wav])
        clips.append(row)
    return clips

def timeline(clips):
    """Push lines later if the one before is still talking, then fit the scenes to exactly TOTAL seconds."""
    durs = []
    for (name, mn, _), row in zip(SCENES, clips):
        end = 0
        for l in row:
            l[1] = max(l[1], end + .15); end = l[1] + len(l[3]) / SR
        durs.append(max(mn, end + .7))
    spare = TOTAL - sum(durs)
    if spare < -3: sys.exit(f"script runs {-spare:.1f}s long")
    durs = [d + spare / len(durs) for d in durs]
    starts = [sum(durs[:i]) for i in range(len(durs))]
    for row, d in zip(clips, durs):
        assert all(l[1] + len(l[3]) / SR < d for l in row), "a line overruns its scene"
    return starts, durs

def soundtrack(clips, starts, durs):
    n = int(TOTAL * SR); mix = np.zeros(n); rng = np.random.default_rng(3)
    def put(sig, at, g=1.0):
        a = int(at * SR); b = min(n, a + len(sig))
        if b > a: mix[a:b] += sig[:b - a] * g
    tt = lambda s: np.arange(int(s * SR)) / SR
    def tone(f, s, decay=8): x = tt(s); return np.sin(2 * np.pi * f * x) * np.exp(-decay * x) * np.clip(x * 200, 0, 1)
    def sweep(f0, f1, s): x = tt(s); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(x))) / SR) * np.sin(np.pi * x / s)
    def noise(s): x = tt(s); return np.convolve(rng.uniform(-1, 1, len(x)), np.ones(30) / 30, "same") * np.sin(np.pi * x / s)
    names = [s[0] for s in SCENES]
    at = {nm: st for nm, st in zip(names, starts)}
    for st, row in zip(starts, clips):
        put(noise(.3), st - .15, .5) if st else None
        for who, off, shown, wav in row:
            put(sweep(350, 800, .09), st + off - .06, .18); put(wav, st + off)
    for i in range(3): put(noise(1.0), at["bed"] + i * 1.7 + .1, .35)
    for i in range(16): put(tone(2200, .05, 90), at["cafe2"] + i * .22, .15)
    for d in (4.95, 5.3): put(sweep(520, 260, .16) + noise(.16), at["dog"] + d, .35)
    for i in range(14): put(tone(1300, .07, 50), at["map"] + i * .55, .08)
    for i, f in enumerate((392, 370, 349, 330)): put(tone(f, .5, 3) + .4 * tone(f * 2, .5, 4), at["arrive"] + 2.9 + i * .34, .22)
    put(tone(1568, .8, 4) + tone(2093, .8, 5), at["twist"] + 4.2, .2); put(tone(90, .5, 9), at["later"], .7)
    mel = [60, 64, 67, 69, 67, 64, 62, 65, 69, 67, 65, 62]        # bouncy plucked loop
    i, beat = 0, .3
    while i * beat < TOTAL:
        nm = names[max(k for k, s in enumerate(starts) if s <= i * beat)]
        if nm not in ("arrive", "later"):
            put(tone(440 * 2 ** ((mel[i % 12] - 69) / 12), .28, 14), i * beat, .05)
            if i % 4 == 0: put(tone(440 * 2 ** ((mel[i % 12] - 93) / 12), .4, 9), i * beat, .09)
        i += 1
    sf.write(OUT / "audio.wav", np.clip(mix, -1, 1), SR)

# ------------------------------------------------------------------ picture
def frame(surface, t, clips, starts, durs):
    global T
    T = t
    i = max(k for k, s in enumerate(starts) if s <= t + 1e-6); lt = t - starts[i]; name = SCENES[i][0]
    current = None
    for l in clips[i]:
        if lt >= l[1]: current = l
    talking = current[0] if current and lt < current[1] + len(current[3]) / SR else None
    with surface as c:
        c.clear(PAPER)
        for y in range(120, H, 80): c.drawLine(0, y, W, y, P(0xFFD5E2F0, 3))
        c.save()
        if name == "arrive" and 2.9 < lt < 3.4: c.translate(random.uniform(-12, 12), random.uniform(-12, 12))
        z = 1.1 + .03 * clamp(lt / durs[i]); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
        heads = scene(c, name, lt, durs[i], talking)
        if current and lt < current[1] + len(current[3]) / SR + .7:
            bubble(c, current[0], current[2], heads[current[0]], (lt - current[1]) * 1.0 + .05, current[2].startswith("BEEP"))
        c.restore()
        if not (name == "later" and lt < 1.4):
            banner(c, "WHEN YOUR FRIEND SAYS \u201c5 MINUTES AWAY\u201d", 230, 64, rot=-1.5)
    return surface.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)

def main():
    OUT.mkdir(exist_ok=True)
    clips = voices(); starts, durs = timeline(clips)
    print("scene seconds:", [round(d, 1) for d in durs])
    surface = skia.Surface(W, H)
    if "--stills" in sys.argv:
        from PIL import Image
        picks = [starts[i] + l[1] + .7 for i, row in enumerate(clips) for l in row]
        picks += [starts[5] + durs[5] - .4, starts[7] + .7, starts[9] + durs[9] - .5]
        sheet = Image.new("RGB", (6 * 360, 3 * 640), "black")
        for k, t in enumerate(sorted(picks)[:18]):
            sheet.paste(Image.fromarray(frame(surface, t, clips, starts, durs)).convert("RGB").resize((360, 640)), ((k % 6) * 360, (k // 6) * 640))
        sheet.save(OUT / "stills.png"); return
    soundtrack(clips, starts, durs)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(OUT / "audio.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-c:v", "libx264", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), "-movflags", "+faststart",
                           str(OUT / "five_minutes_away.mp4")], stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        ff.stdin.write(frame(surface, n / FPS, clips, starts, durs).tobytes())
    ff.stdin.close()
    if ff.wait(): sys.exit("ffmpeg failed")

if __name__ == "__main__":
    main()
