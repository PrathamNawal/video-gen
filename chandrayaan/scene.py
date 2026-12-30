"""Far South: a 20 second film on Chandrayaan-3, India's landing near the Moon's south pole.

Everything is drawn in code (an illustration, not footage). Four stations on one board, one camera:
  A the 2019 crash  ->  B Earth, launch  ->  C the Moon, south pole  ->  D the surface, touchdown
Hits are timed to the measured word times in audio/timing.json.
Coastlines: Natural Earth 110m land (public domain), no political borders.
"""
import json
import math
import pathlib
import re

import numpy as np
import skia

from engine import BigText, Film, Item, Stamp, clamp, ease_in_out, ease_out_cubic, paint, ramp, draw_text

HERE = pathlib.Path(__file__).resolve().parent
SAFFRON, GREEN, WHITE = (255, 153, 51), (30, 160, 70), (246, 243, 236)
DIM, GOLD = (168, 182, 208), (222, 170, 66)
A, B, C, D = (0, 0), (7000, 0), (13500, -300), (13500, 6000)


def fill(c, path_or_rect, rgb, a=1.0, **kw):
    p = paint(rgb, a, **kw)
    (c.drawRect if isinstance(path_or_rect, skia.Rect) else c.drawPath)(path_or_rect, p)


def poly(pts, close=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def radial(x, y, r, colors, stops=None):
    cols = [skia.Color(*c) for c in colors]
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), r, cols, stops))
    return p


class Stars(Item):
    z = -50

    def __init__(self):
        super().__init__(-1)
        rng = np.random.default_rng(3)
        n = 9000
        self.pts = np.column_stack([rng.uniform(-6000, 20000, n), rng.uniform(-5000, 10000, n)])
        self.r = 1.5 + 6 * rng.random(n) ** 3
        self.ph = rng.uniform(0, 6.28, n)

    def draw(self, c, res, t):
        v = res.view
        x, y = self.pts[:, 0], self.pts[:, 1]
        for i in np.nonzero((x > v.left()) & (x < v.right()) & (y > v.top()) & (y < v.bottom()))[0]:
            a = 0.45 + 0.35 * math.sin(self.ph[i] + t * 2.2)
            c.drawCircle(float(x[i]), float(y[i]), float(self.r[i]), paint((225, 232, 255), a))


def lander(c, x, y, s, tilt=0.0, flame=0.0, t=0.0, broken=False):
    """Vikram-like lander, feet at (x, y). s = half width of the body."""
    c.save(); c.translate(x, y); c.rotate(tilt)
    if flame > 0:
        for dx in (-0.45, 0.45):
            ln = s * (1.5 + 0.25 * math.sin(t * 47 + dx * 9)) * flame
            fill(c, poly([(dx * s - s * .17, -s * .55), (dx * s + s * .17, -s * .55), (dx * s, -s * .55 + ln)]), (255, 150, 50), .9, blur=s * .07)
            fill(c, poly([(dx * s - s * .08, -s * .55), (dx * s + s * .08, -s * .55), (dx * s, -s * .55 + ln * .6)]), (255, 240, 200), .95, blur=s * .03)
    leg = paint((188, 192, 204), stroke=s * .09)
    for i, sx in enumerate((-1, 1)):
        foot = (sx * s * 1.55, -s * .05) if not (broken and i == 1) else (sx * s * 2.1, -s * .9)
        c.drawLine(sx * s * .8, -s * 1.15, *foot, leg)
        c.drawLine(sx * s * .65, -s * .65, *foot, paint((140, 146, 160), stroke=s * .05))
        c.drawOval(skia.Rect.MakeXYWH(foot[0] - s * .25, foot[1] - s * .07, s * .5, s * .14), paint((170, 172, 182)))
    body = skia.Rect.MakeLTRB(-s, -s * 1.85, s, -s * .55)
    fill(c, body, GOLD)
    rng = np.random.default_rng(12)                                   # crinkled gold foil
    for _ in range(46):
        px, py = rng.uniform(-s * .93, s * .7), rng.uniform(-s * 1.8, -s * .8)
        w, h = rng.uniform(.08, .26) * s, rng.uniform(.08, .24) * s
        tone = [(255, 214, 120), (178, 126, 40), (240, 190, 80)][rng.integers(3)]
        fill(c, poly([(px, py), (px + w, py + h * .2), (px + w * .4, py + h)]), tone, .8)
    for sx in (-1, 1):                                                # side solar panels
        r = skia.Rect.MakeXYWH(sx * s * 1.02 - (s * .16 if sx < 0 else 0), -s * 1.82, s * .16, s * 1.2)
        fill(c, r, (34, 54, 108))
        for k in range(1, 5):
            c.drawLine(r.left(), r.top() + k * r.height() / 5, r.right(), r.top() + k * r.height() / 5, paint((120, 150, 220), .8, stroke=s * .015))
    for k, col in enumerate((SAFFRON, WHITE, GREEN)):                 # tricolour
        fill(c, skia.Rect.MakeXYWH(-s * .28, -s * 1.5 + k * s * .12, s * .56, s * .12), col)
    c.drawCircle(0, -s * 1.32, s * .045, paint((20, 50, 150)))
    fill(c, skia.Rect.MakeXYWH(-s * .7, -s * 2.0, s * 1.4, s * .17), (150, 156, 170))
    c.drawLine(s * .35, -s * 2.0, s * .55, -s * 2.55, paint((200, 204, 214), stroke=s * .04))
    c.drawOval(skia.Rect.MakeXYWH(s * .33, -s * 2.72, s * .46, s * .2), paint((214, 218, 228)))
    fill(c, poly([(-s * .35, -s * .55), (s * .35, -s * .55), (s * .22, -s * .32), (-s * .22, -s * .32)]), (90, 94, 108))
    c.restore()


class Ground(Item):
    """A patch of lunar surface: a gently curved horizon at y0 with craters and rocks."""
    z = 1

    def __init__(self, cx, y0, seed):
        super().__init__(-1)
        self.cx, self.y0 = cx, y0
        rng = np.random.default_rng(seed)
        self.craters = [(rng.uniform(-3600, 3600), rng.uniform(90, 1500), rng.uniform(60, 330) * rng.random() + 50) for _ in range(46)]
        self.craters.sort(key=lambda k: k[1])
        self.rocks = [(rng.uniform(-3600, 3600), rng.uniform(40, 1500), rng.uniform(8, 34)) for _ in range(240)]
        xs = np.linspace(-4200, 4200, 90)
        jit = np.convolve(rng.uniform(-26, 26, 96), np.ones(7) / 7, "valid")
        self.line = [(cx + x, y0 + (x / 4200) ** 2 * 260 + j) for x, j in zip(xs, jit)]

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.cx - 4200, self.y0 - 100, self.cx + 4200, self.y0 + 2600)

    def draw(self, c, res, t):
        path = poly(self.line + [(self.cx + 4200, self.y0 + 2600), (self.cx - 4200, self.y0 + 2600)])
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, self.y0), skia.Point(0, self.y0 + 1100)],
                                                   [skia.Color(158, 158, 164), skia.Color(48, 50, 58)]))
        c.drawPath(path, p)
        c.save(); c.clipPath(path, True)
        for x, dy, r in self.craters:
            sq = 0.16 + dy / 9000
            box = skia.Rect.MakeXYWH(self.cx + x - r, self.y0 + dy - r * sq, 2 * r, 2 * r * sq)
            c.drawOval(box.makeOffset(0, r * sq * .3), paint((205, 205, 208), .35))
            c.drawOval(box, paint((34, 35, 42), .55))
        for x, dy, r in self.rocks:
            c.drawOval(skia.Rect.MakeXYWH(self.cx + x, self.y0 + dy, r * 2, r), paint((28, 29, 34), .6))
            c.drawOval(skia.Rect.MakeXYWH(self.cx + x, self.y0 + dy - r * .4, r * 1.6, r * .7), paint((190, 190, 194), .7))
        c.restore()


class Crash(Item):
    z = 5

    def __init__(self, x, y, t_hit):
        super().__init__(-1)
        self.x, self.y, self.t_hit = x, y, t_hit

    def cues(self):
        return [("boom", self.t_hit, 0.45, {})]

    def shakes(self):
        return [(self.t_hit, 26, 0.5)]

    def draw(self, c, res, t):
        u = ramp(t, 0.0, self.t_hit) ** 2                             # falls, tumbling, then lies broken
        x, y = self.x - 520 * (1 - u), self.y - 1150 * (1 - u)
        lander(c, x, y, 190, tilt=-25 + 95 * u, flame=0.6 * (math.sin(t * 31) > -0.2) if u < 1 else 0, t=t, broken=u >= 1)
        v = ramp(t, self.t_hit, 1.1)
        if v > 0:
            rng = np.random.default_rng(4)
            for _ in range(70):
                ang, sp = rng.uniform(math.pi, 2 * math.pi), rng.uniform(150, 800)
                d = sp * ease_out_cubic(v)
                c.drawCircle(self.x + math.cos(ang) * d, self.y + math.sin(ang) * d * .45, rng.uniform(16, 70),
                             paint((190, 190, 196), 0.5 * (1 - v * .75), blur=26))
            for _ in range(14):
                ang, sp = rng.uniform(math.pi, 2 * math.pi), rng.uniform(200, 700)
                d = sp * ease_out_cubic(v)
                px, py = self.x + math.cos(ang) * d, self.y + math.sin(ang) * d * .25 + 60 * v
                fill(c, poly([(px, py), (px + 46, py + 8), (px + 14, py + 34)]), GOLD if rng.random() < .5 else (170, 174, 186))


def ortho(lat, lon, lat0=18.0, lon0=78.0):
    lat, lon, lat0, lon0 = map(math.radians, (lat, lon, lat0, lon0))
    x = math.cos(lat) * math.sin(lon - lon0)
    y = math.cos(lat0) * math.sin(lat) - math.sin(lat0) * math.cos(lat) * math.cos(lon - lon0)
    front = math.sin(lat0) * math.sin(lat) + math.cos(lat0) * math.cos(lat) * math.cos(lon - lon0)
    return x, -y, front


class Earth(Item):
    z = 2

    def __init__(self, x, y, r):
        super().__init__(-1)
        self.x, self.y, self.r = x, y, r
        self.land = skia.Path()
        for f in json.loads((HERE / "land.json").read_text())["features"]:
            g = f["geometry"]
            for rings in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
                pts, seen = [], False
                for lon, lat in rings[0]:
                    px, py, front = ortho(lat, lon)
                    if front < 0:                                     # far side: push to the limb
                        n = math.hypot(px, py) or 1
                        px, py = px / n, py / n
                    else:
                        seen = True
                    pts.append((x + px * r, y + py * r))
                if seen:
                    self.land.addPath(poly(pts))

    def bounds(self, res):
        r = self.r * 1.3
        return skia.Rect.MakeLTRB(self.x - r, self.y - r, self.x + r, self.y + r)

    def draw(self, c, res, t):
        x, y, r = self.x, self.y, self.r
        c.drawCircle(x, y, r * 1.02, paint((90, 160, 255), .55, blur=r * .09))
        c.drawCircle(x, y, r, radial(x - r * .3, y - r * .4, r * 1.7, [(48, 120, 205), (14, 46, 100), (4, 12, 34)]))
        c.save(); c.clipPath(skia.Path().addCircle(x, y, r), True)
        fill(c, self.land, (92, 158, 112))
        c.drawCircle(x, y, r, radial(x - r * .35, y - r * .45, r * 1.75, [(0, 0, 0, 0), (0, 0, 8, 40), (0, 2, 14, 215)], [0, .5, 1]))
        c.restore()


class Moon(Item):
    z = 2

    def __init__(self, x, y, r):
        super().__init__(-1)
        self.x, self.y, self.r = x, y, r
        rng = np.random.default_rng(21)
        self.craters = []
        for _ in range(230):
            ang, d = rng.uniform(0, 6.283), math.sqrt(rng.random()) * .97
            self.craters.append((ang, d, r * (.012 + .11 * rng.random() ** 3)))
        self.maria = [(rng.uniform(-.55, .45) * r, rng.uniform(-.6, .25) * r, rng.uniform(.15, .34) * r) for _ in range(9)]

    def bounds(self, res):
        r = self.r * 1.2
        return skia.Rect.MakeLTRB(self.x - r, self.y - r, self.x + r, self.y + r)

    def draw(self, c, res, t):
        x, y, r = self.x, self.y, self.r
        c.drawCircle(x, y, r * 1.01, paint((200, 210, 235), .28, blur=r * .07))
        c.drawCircle(x, y, r, paint((172, 172, 176)))
        c.save(); c.clipPath(skia.Path().addCircle(x, y, r), True)
        for dx, dy, rr in self.maria:
            c.drawCircle(x + dx, y + dy, rr, paint((112, 114, 124), .55, blur=rr * .3))
        for ang, d, cr in self.craters:
            c.save(); c.translate(x + math.cos(ang) * d * r, y + math.sin(ang) * d * r)
            c.rotate(math.degrees(ang)); c.scale(max(.25, math.sqrt(1 - d * d)), 1)
            c.drawCircle(cr * .12, cr * .12, cr, paint((222, 222, 226), .34))
            c.drawCircle(0, 0, cr * .9, paint((118, 118, 128), .58))
            c.restore()
        c.drawCircle(x, y, r, radial(x - r * .4, y - r * .45, r * 1.8, [(255, 255, 255, 30), (0, 0, 0, 0), (2, 4, 14, 225)], [0, .4, 1]))
        c.restore()


class PoleMark(Item):
    z = 20

    def __init__(self, x, y, r, t_in):
        super().__init__(t_in)
        self.x, self.y, self.r = x, y, r

    def cues(self):
        return [("pop", self.t_in, 0.9, {})]

    def draw(self, c, res, t):
        u = ease_out_cubic(ramp(t, self.t_in, .5))
        if u <= 0:
            return
        r = self.r * (2.2 - 1.2 * u)
        c.drawOval(skia.Rect.MakeXYWH(self.x - r, self.y - r * .42, 2 * r, r * .84), paint(SAFFRON, u, stroke=16))
        k = (t - self.t_in) % 1.0
        rr = self.r * (1 + 1.3 * k)
        c.drawOval(skia.Rect.MakeXYWH(self.x - rr, self.y - rr * .42, 2 * rr, rr * .84), paint(SAFFRON, .7 * (1 - k), stroke=9))
        c.drawCircle(self.x, self.y, 24, paint(SAFFRON, u))


class Flight(Item):
    """The path from Earth to the Moon, drawing itself, with the spacecraft at its head."""
    z = 30

    def __init__(self, t0, t1):
        super().__init__(t0)
        self.t1 = t1
        self.path = skia.Path()
        (bx, by), (cx, cy) = B, C
        lx, ly, _ = ortho(13.72, 80.23)                               # lifts off from Sriharikota
        self.path.moveTo(bx + lx * 820, by + ly * 820)
        self.path.cubicTo(bx + 1500, by - 1900, bx - 1700, by - 500, bx + 200, by + 1050)
        self.path.cubicTo(bx + 2300, by + 2000, cx - 3000, cy - 2100, cx - 1000, cy - 700)
        self.path.cubicTo(cx - 300, cy - 200, cx - 700, cy + 900, cx - 60, cy + 870)
        self.pm = skia.PathMeasure(self.path, False)

    def cues(self):
        return [("whoosh", self.t_in, 0.6, {})]

    def draw(self, c, res, t):
        u = ease_in_out(ramp(t, self.t_in, self.t1 - self.t_in))
        if u <= 0:
            return
        L = self.pm.getLength()
        seg = skia.Path(); self.pm.getSegment(0, L * u, seg, True)
        p = paint(SAFFRON, .9, stroke=15)
        p.setPathEffect(skia.DashPathEffect.Make([52, 40], 0))
        c.drawPath(seg, p)
        pos, tan = self.pm.getPosTan(L * u)
        c.save(); c.translate(pos.x(), pos.y()); c.rotate(math.degrees(math.atan2(tan.y(), tan.x())))
        c.drawCircle(0, 0, 90, paint((255, 190, 110), .4, blur=50))
        fill(c, skia.Rect.MakeXYWH(-42, -30, 84, 60), GOLD)
        for sy in (-1, 1):
            fill(c, skia.Rect.MakeXYWH(-24, sy * 36 - (52 if sy < 0 else 0), 48, 52), (60, 90, 170))
        fill(c, poly([(42, -22), (78, 0), (42, 22)]), (210, 214, 224))
        c.restore()


class Descent(Item):
    """Vikram comes down and touches at t_down; the rover then drives out."""
    z = 6

    def __init__(self, x, y, t0, t_down, t_rover):
        super().__init__(-1)
        self.x, self.y, self.t0, self.t_down, self.t_rover = x, y, t0, t_down, t_rover

    def cues(self):
        return [("riser", self.t_down - 1.3, 0.45, {"dur": 1.25}), ("boom", self.t_down, 0.7, {})]

    def shakes(self):
        return [(self.t_down, 14, 0.45)]

    def draw(self, c, res, t):
        u = clamp((t - self.t0) / (self.t_down - self.t0))
        y = self.y - 1150 * (1 - u) ** 1.7
        v = ramp(t, self.t_down, 1.5)
        rv = ramp(t, self.t_rover, 0.5)
        if rv > 0:                                                    # ramp and rover
            d = ease_in_out(ramp(t, self.t_rover + .2, 3.2))
            rx, ry = self.x + 330 + 420 * d, self.y + 40 + 50 * d
            fill(c, poly([(self.x + 120, self.y - 150), (self.x + 190, self.y - 165), (self.x + 420, self.y + 30), (self.x + 330, self.y + 45)]), (150, 154, 166), rv)
            for k in range(1, 9):                                     # wheel tracks
                tx = rx - 90 - k * 52
                if tx > self.x + 370:
                    c.drawLine(tx, ry + 2, tx + 24, ry + 4, paint((40, 40, 48), .6, stroke=12))
            fill(c, skia.Rect.MakeXYWH(rx - 105, ry - 118, 210, 62), GOLD, rv)
            fill(c, poly([(rx - 120, ry - 122), (rx + 40, ry - 122), (rx - 10, ry - 232), (rx - 165, ry - 232)]), (44, 70, 140), rv)
            c.drawLine(rx + 70, ry - 118, rx + 78, ry - 190, paint((200, 204, 214), rv, stroke=10))
            fill(c, skia.Rect.MakeXYWH(rx + 52, ry - 216, 62, 34), (214, 218, 228), rv)
            for k in (-1, 0, 1):
                wx = rx + k * 82
                c.drawCircle(wx, ry - 30, 34, paint((46, 48, 58), rv))
                c.drawCircle(wx, ry - 30, 14, paint((168, 172, 184), rv))
                a = d * 14
                c.drawLine(wx, ry - 30, wx + 30 * math.cos(a), ry - 30 + 30 * math.sin(a), paint((168, 172, 184), rv, stroke=6))
        lander(c, self.x, y, 215, flame=(1 - ramp(t, self.t_down - .05, .12)) * ramp(t, self.t0, .2), t=t)
        dust = ramp(t, self.t_down - .55, .5) * (1 - v)
        if dust > 0:
            rng = np.random.default_rng(9)
            spread = 180 + 700 * ramp(t, self.t_down - .55, 1.8)
            for _ in range(90):
                dx = rng.uniform(-1, 1)
                c.drawCircle(self.x + dx * spread, self.y - rng.uniform(0, 90) * (1 - abs(dx)) + 10, rng.uniform(24, 80),
                             paint((196, 196, 202), .26 * dust, blur=34))


class Tricolour(Item):
    z = 75

    def __init__(self, x, y, w, t_in):
        super().__init__(t_in)
        self.x, self.y, self.w = x, y, w

    def draw(self, c, res, t):
        for k, col in enumerate((SAFFRON, WHITE, GREEN)):
            u = ease_out_cubic(ramp(t, self.t_in + k * .09, .5))
            fill(c, skia.Rect.MakeXYWH(self.x - self.w / 2 + k * self.w / 3, self.y, self.w / 3 * u, 26), col, clamp(u * 3))


def build_film(doc):
    segs = doc.seg

    def T(i, word):
        """Measured time the caption word starting with `word` is spoken in line i."""
        cap = segs[i]["caption"].split()
        for w, tt in zip(cap, segs[i].get("words", [])):
            if re.sub(r"[^a-z0-9:]", "", w.lower()).startswith(word.lower()):
                return tt
        return doc.W(i, word)

    L = doc.L
    film = Film(doc.duration, fps=30, look="night")
    film.fade_in, film.fade_out = 0.25, 0.45
    film.add(Stars())

    def text(s, x, y, size, t_in, t_out=None, rgb=WHITE, **kw):
        kw.setdefault("grunge", False)
        return film.add(BigText(s, x, y, size, t_in, t_out, rgb=rgb, **kw))

    # A: 2019
    ax, ay = A
    crashed = T(1, "crashed")
    film.add(Ground(ax, ay + 330, 5))
    film.add(Crash(ax + 620, ay + 420, crashed))
    text("2019", ax - 870, ay - 260, 640, 0.15, rgb=WHITE, grunge=True)
    text("CHANDRAYAAN-2", ax - 870, ay - 80, 150, 0.45, rgb=DIM, track=0.12)
    film.add(Stamp("CRASHED", ax + 560, ay - 320, size=260, rot=-8, t_in=crashed + 0.05, rgb=(232, 70, 52)))

    # B: launch
    bx, by = B
    film.add(Earth(bx, by, 820))
    px, py, _ = ortho(13.72, 80.23)                                   # Sriharikota
    film.add(PoleMark(bx + px * 820, by + py * 820, 70, L(2) + 0.1))
    text("14 JULY 2023", bx - 1400, by - 110, 230, L(2) + 0.05, type_on=0.5)
    text("LIFT-OFF FROM SRIHARIKOTA", bx - 1400, by + 70, 100, L(2) + 0.35, rgb=DIM)
    text("CHANDRAYAAN-3", bx - 1400, by - 420, 170, T(2, "tried"), rgb=SAFFRON, track=0.1)

    # C: the Moon
    cx, cy = C
    tgt = L(3)
    film.add(Moon(cx, cy, 950))
    film.add(Flight(L(2) + 0.55, T(3, "south") + 0.35))
    pole = T(3, "south")
    film.add(PoleMark(cx, cy + 870, 150, pole - 0.1))
    text("SOUTH POLE", cx + 890, cy + 640, 270, pole, rgb=SAFFRON)
    text("NO ONE HAD LANDED HERE", cx + 890, cy + 800, 115, T(3, "where"), rgb=WHITE, track=0.08)

    # D: touchdown
    dx, dy = D
    down = T(4, "touched") + 0.22
    film.add(Ground(dx, dy + 340, 17))
    film.add(Earth(dx - 1500, dy - 700, 210))
    film.add(Descent(dx - 720, dy + 455, L(4) - 0.15, down, down + 0.75))
    tx = dx + 800
    four, first = T(5, "fourth") - 0.1, T(6, "first") - 0.1
    text("23 AUG 2023", tx, dy - 520, 150, T(4, "6:04") - 0.1, L(5) - 0.15, rgb=DIM, track=0.12)
    text("6:04 PM", tx, dy - 140, 440, T(4, "6:04"), L(5) - 0.15)
    text("TOUCHDOWN", tx, dy + 80, 180, down, L(5) - 0.15, rgb=SAFFRON, track=0.18, hit=0.45)
    text("4TH", tx, dy - 210, 560, four, L(6) - 0.2, rgb=SAFFRON, hit=0.4)
    text("COUNTRY TO SOFT-LAND", tx, dy - 30, 150, four + 0.25, L(6) - 0.2)
    text("ON THE MOON", tx, dy + 140, 150, four + 0.4, L(6) - 0.2)
    text("1ST", tx, dy - 210, 560, first, rgb=SAFFRON, hit=0.55)
    text("TO LAND NEAR THE", tx, dy - 30, 150, first + 0.2)
    text("MOON'S SOUTH POLE", tx, dy + 140, 150, T(6, "south") - 0.15)
    end = doc.E(6) - 0.55
    text("INDIA", tx, dy - 740, 300, end, track=0.35)
    film.add(Tricolour(tx, dy - 690, 900, end + 0.2))

    # camera
    s = film.shot
    s(0.0, ax - 60, ay - 40, 1.08, strength=.25)
    s(crashed, ax + 40, ay, 1.16, rot=0.4, strength=.3)
    s(L(2) - 0.55, ax + 140, ay + 10, 1.19, rot=0.6, strength=.3)
    s(L(2) + 0.25, bx - 620, by, 1.0, rot=-0.6, radius=2200, strength=.25)
    s(T(2, "again"), bx - 520, by - 40, 0.95, rot=0, radius=2200, strength=.25)
    s(L(3) + 0.25, (bx + cx) / 2, -500, 0.36, rot=0.8, radius=9000, strength=.12)
    s(T(3, "near") + 0.35, cx + 150, cy + 80, 0.82, radius=2100, strength=.3)
    s(pole + 0.55, cx + 430, cy + 560, 1.28, rot=-0.8, radius=1500, strength=.5)
    s(L(4) - 0.55, cx + 450, cy + 600, 1.36, rot=-1.0, radius=1400, strength=.5)
    s(L(4) + 0.3, dx - 40, dy - 250, 0.98, radius=2600, strength=.2)
    s(down, dx - 130, dy - 30, 1.08, rot=0.4, radius=2400, strength=.25)
    s(L(5) + 0.4, dx + 60, dy - 40, 1.04, rot=0, radius=2400, strength=.25)
    s(L(6) + 0.3, dx + 100, dy - 60, 1.08, rot=-0.3, radius=2400, strength=.25)
    s(end + 0.5, dx + 20, dy - 120, 0.98, radius=3200, strength=.12)
    s(doc.duration, dx, dy - 130, 0.95, radius=3200, strength=.12)
    return film
