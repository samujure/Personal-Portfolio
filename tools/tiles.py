"""Draw the chalk-on-black card pictures in img/tiles/.

Every picture is drawn here in code: lines are hand-wobbled, lettering uses the
single-stroke Hershey fonts, and an SVG filter breaks the strokes up like chalk.
Nothing is traced or copied from an existing image.

    pip install Hershey-Fonts numpy
    python3 tools/tiles.py            # writes every tile
    python3 tools/tiles.py inktex     # writes one

Tiles are 800 x 500 (8:5, the card shape). Only the "Selected work" cards on the
home page get a picture; everything else on the site is text.
"""
import math
import pathlib
import random
import sys

import numpy as np
from HersheyFonts import HersheyFonts

OUT = pathlib.Path(__file__).resolve().parent.parent / "img" / "tiles"

BOARD = "#1c1d1c"      # the slate
CHALK = "#efede6"      # white chalk
CHALK_DIM = 0.55       # opacity for secondary lines


# --------------------------------------------------------------------------- fonts
_fonts = {}


def font(name):
    if name not in _fonts:
        f = HersheyFonts()
        f.load_default_font(name)
        f.normalize_rendering(100)
        _fonts[name] = f
    return _fonts[name]


# --------------------------------------------------------------------------- drawing
class Tile:
    def __init__(self, name, alt, w=800, h=500, seed=1):
        self.name, self.alt, self.w, self.h = name, alt, w, h
        self.rng = random.Random(seed)
        self.seed = seed
        self.strokes = []  # (d, width, opacity)

    # ---- low level
    def _wobble(self, pts, amp=0.9):
        """Resample a polyline and push it sideways with smooth noise, like a hand."""
        if len(pts) < 2:
            return pts
        out = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            seg = math.hypot(x1 - x0, y1 - y0)
            n = max(1, int(seg / 14))
            for i in range(1, n + 1):
                t = i / n
                out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        ph = [self.rng.uniform(0, 6.28) for _ in range(3)]
        fr = [self.rng.uniform(0.008, 0.02), self.rng.uniform(0.03, 0.06), self.rng.uniform(0.1, 0.16)]
        res, dist = [], 0.0
        for i, (x, y) in enumerate(out):
            if i:
                dist += math.hypot(x - out[i - 1][0], y - out[i - 1][1])
            j = i if i < len(out) - 1 else i - 1
            dx, dy = out[j + 1][0] - out[j][0], out[j + 1][1] - out[j][1]
            ln = math.hypot(dx, dy) or 1
            nx, ny = -dy / ln, dx / ln
            off = amp * (math.sin(dist * fr[0] + ph[0]) + 0.5 * math.sin(dist * fr[1] + ph[1]) + 0.25 * math.sin(dist * fr[2] + ph[2]))
            res.append((x + nx * off, y + ny * off))
        return res

    def _add(self, pts, w=4.0, op=0.92, wob=0.9, closed=False, passes=1):
        if closed:
            pts = list(pts) + [pts[0]]
        for k in range(passes):
            p = self._wobble(pts, wob) if wob else pts
            d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in p)
            self.strokes.append((d, w if k == 0 else w * 0.7, op if k == 0 else op * 0.45))

    # ---- primitives
    def line(self, x1, y1, x2, y2, w=4.0, op=0.92, dash=None, passes=1):
        if dash:
            L = math.hypot(x2 - x1, y2 - y1)
            n = max(1, int(L / (dash * 2)))
            for i in range(n):
                t0, t1 = (2 * i) / (2 * n), (2 * i + 1) / (2 * n)
                self._add([(x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0), (x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1)], w, op, 0.4)
            return
        self._add([(x1, y1), (x2, y2)], w, op, passes=passes)

    def poly(self, pts, w=4.0, op=0.92, closed=False, wob=0.9, passes=1):
        self._add(pts, w, op, wob, closed, passes)

    def rect(self, x, y, w, h, sw=4.0, op=0.92, passes=1):
        # four separate strokes that overshoot a little at the corners, like chalk
        o = 3
        self.line(x - o, y, x + w + o, y, sw, op, passes=passes)
        self.line(x + w, y - o, x + w, y + h + o, sw, op, passes=passes)
        self.line(x + w + o, y + h, x - o, y + h, sw, op, passes=passes)
        self.line(x, y + h + o, x, y - o, sw, op, passes=passes)

    def arc(self, cx, cy, r, a0, a1, w=4.0, op=0.92, ry=None, n=None):
        ry = r if ry is None else ry
        n = n or max(12, int(abs(a1 - a0) * r / 8))
        pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
        self._add(pts, w, op)

    def circle(self, cx, cy, r, w=4.0, op=0.92, ry=None):
        start = self.rng.uniform(0, 6.28)
        self.arc(cx, cy, r, start, start + 2 * math.pi + 0.25, w, op, ry)

    def bez(self, p0, p1, p2, p3, w=4.0, op=0.92, n=40):
        pts = []
        for i in range(n + 1):
            t = i / n
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
        self._add(pts, w, op)
        return pts

    def head(self, x, y, ang, size=15, w=4.0, op=0.92):
        for s in (-1, 1):
            a = ang + math.pi - s * 0.45
            self._add([(x + size * math.cos(a), y + size * math.sin(a)), (x, y)], w, op, 0.3)

    def arrow(self, x1, y1, x2, y2, w=4.0, op=0.92, size=15, dash=None):
        self.line(x1, y1, x2, y2, w, op, dash=dash)
        self.head(x2, y2, math.atan2(y2 - y1, x2 - x1), size, w, op)

    def curve_arrow(self, p0, p1, p2, p3, w=4.0, op=0.92, size=15):
        pts = self.bez(p0, p1, p2, p3, w, op)
        (ax, ay), (bx, by) = pts[-3], pts[-1]
        self.head(bx, by, math.atan2(by - ay, bx - ax), size, w, op)

    def hatch(self, x, y, w, h, gap=11, op=0.4, sw=2.4, ang=-0.9):
        """Diagonal chalk shading inside a box."""
        c, s = math.cos(ang), math.sin(ang)
        diag = w + h
        k = -diag
        while k < diag:
            # line x*s - y*c = k, clipped to the box (sampled)
            pts = []
            for t in np.linspace(-diag, diag, 200):
                px, py = x + w / 2 + k * s + t * c, y + h / 2 - k * c + t * s
                if x <= px <= x + w and y <= py <= y + h:
                    pts.append((px, py))
            if len(pts) > 1:
                self._add([pts[0], pts[-1]], sw, op, 0.5)
            k += gap

    def dim(self, x1, y1, x2, y2, label, size=13, off=0):
        """Blueprint dimension line with end ticks and a label."""
        self.line(x1, y1, x2, y2, 2.2, CHALK_DIM)
        ang = math.atan2(y2 - y1, x2 - x1)
        for (x, y) in ((x1, y1), (x2, y2)):
            self.line(x - 6 * math.sin(ang), y + 6 * math.cos(ang), x + 6 * math.sin(ang), y - 6 * math.cos(ang), 2.2, CHALK_DIM)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        self.text(label, mx, my - 14 + off, size, anchor="middle", op=0.75, w=2.0)

    def text(self, s, x, y, size=24, anchor="start", fname="futural", w=2.8, op=0.92, slant=0.0, rot=0.0):
        """Single-stroke lettering. (x, y) is the baseline; size is roughly the cap height."""
        f = font(fname)
        strokes = list(f.strokes_for_text(s))
        if not strokes:
            return 0
        k = size / 72.0  # Hershey glyphs run wide; this keeps "size" close to the visual cap height
        xs = [p[0] for st in strokes for p in st]
        width = (max(xs) - min(xs)) * k
        x0 = x - (width / 2 if anchor == "middle" else width if anchor == "end" else 0) - min(xs) * k
        base = 31  # baseline in normalised units
        for st in strokes:
            pts = []
            for (px, py) in st:
                yy = y - (py - base) * k
                xx = x0 + px * k + (y - yy) * slant
                if rot:
                    dx, dy = xx - x, yy - y
                    xx, yy = x + dx * math.cos(rot) - dy * math.sin(rot), y + dx * math.sin(rot) + dy * math.cos(rot)
                pts.append((xx, yy))
            self._add(pts, w, op, wob=0.25)
        return width

    # ---- output
    def svg(self):
        r = random.Random(self.seed)
        smudges = []
        for _ in range(5):
            cx, cy = r.uniform(0, self.w), r.uniform(0, self.h)
            rx, ry = r.uniform(80, 220), r.uniform(30, 90)
            rot = r.uniform(-30, 30)
            smudges.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" transform="rotate({rot:.0f} {cx:.0f} {cy:.0f})" fill="#fff" opacity="{r.uniform(0.018, 0.04):.3f}"/>')
        paths = "\n".join(
            f'<path d="{d}" stroke-width="{w:.1f}" opacity="{op:.2f}"/>' for d, w, op in self.strokes
        )
        W, H = self.w, self.h
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{self.alt}">
<title>{self.alt}</title>
<defs>
<filter id="smear" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="28"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%">
<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="{self.seed}"/>
<feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 -1.6 1.05"/>
</filter>
<filter id="chalk" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">
<feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="2" seed="{self.seed + 3}" result="wob"/>
<feDisplacementMap in="SourceGraphic" in2="wob" scale="2.6" xChannelSelector="R" yChannelSelector="G" result="moved"/>
<feTurbulence type="fractalNoise" baseFrequency="1.35" numOctaves="1" seed="{self.seed + 7}" result="dust"/>
<feColorMatrix in="dust" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  4.2 0 0 0 -1.25" result="mask"/>
<feComposite in="moved" in2="mask" operator="in"/>
</filter>
</defs>
<rect width="{W}" height="{H}" fill="{BOARD}"/>
<g filter="url(#smear)">{"".join(smudges)}</g>
<rect width="{W}" height="{H}" filter="url(#grain)" opacity="0.05"/>
<g filter="url(#chalk)" fill="none" stroke="{CHALK}" stroke-linecap="round" stroke-linejoin="round">
{paths}
</g>
</svg>
'''


# --------------------------------------------------------------------------- helpers
def bez_pts(p0, p1, p2, p3, n=30):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def curve(t, segs, w=4.0, op=0.92):
    """One continuous stroke through several cubic segments [(p0,p1,p2,p3), ...]."""
    pts = []
    for sg in segs:
        pts += bez_pts(*sg)[(1 if pts else 0):]
    t.poly(pts, w, op)
    return pts


def caption(t, s, x=36, y=466, anchor="start"):
    t.text(s, x, y, 17, anchor=anchor, op=0.6, w=2.0)


# --------------------------------------------------------------------------- tiles
def tile_cot():
    t = Tile("cot", "Chalk sketch: a question, four reasoning steps and an answer in a chain. A corrupted run above patches step three, and a note asks whether the answer changes", seed=11)
    t.circle(76, 236, 36)
    t.text("Q", 76, 251, 36, anchor="middle", w=3.4)
    t.circle(716, 236, 38)
    t.text("A", 716, 251, 36, anchor="middle", w=3.4)
    xs = [146, 276, 406, 536]
    for i, x in enumerate(xs):
        t.rect(x, 208, 98, 58)
        if i == 2:
            t.hatch(x + 6, 214, 86, 46, gap=12, op=0.35)
        else:
            t.text(str(i + 1), x + 49, 251, 30, anchor="middle", w=3.2)
    t.arrow(114, 236, 140, 236, size=12)
    for a, b in zip(xs, xs[1:]):
        t.arrow(a + 102, 236, b - 6, 236, size=12)
    t.arrow(638, 236, 672, 236, size=12)
    # corrupted run above
    for i, x in enumerate(xs):
        t.rect(x + 12, 72, 74, 40, sw=2.6, op=0.5)
    t.text("corrupted run", 158, 56, 18, op=0.6, w=2.0)
    t.curve_arrow((455, 116), (462, 150), (436, 160), (452, 200), w=4.2)
    t.text("patch", 478, 168, 22, w=2.6)
    # brace under the chain
    curve(t, [((150, 290), (150, 306), (320, 296), (390, 314)), ((390, 314), (460, 296), (630, 306), (630, 290))], 3.0, 0.7)
    t.text("chain of thought", 390, 348, 20, anchor="middle", op=0.75, w=2.2)
    t.text("does the answer move?", 400, 432, 30, anchor="middle", w=3.2)
    return t


def tile_inktex():
    t = Tile("inktex", "Chalk sketch: a handwritten integral of x squared from 0 to 1, an arrow, and the same expression typed out as LaTeX", seed=21)
    # handwritten integral sign
    curve(t, [((88, 352), (92, 384), (124, 386), (134, 336)),
              ((134, 336), (146, 270), (146, 200), (158, 142)),
              ((158, 142), (168, 96), (204, 96), (208, 126))], 4.6)
    t.text("1", 214, 104, 30, fname="scripts", w=3.0)
    t.text("0", 112, 420, 30, fname="scripts", w=3.0)
    t.text("x", 196, 290, 78, fname="scripts", w=4.2)
    t.text("2", 254, 222, 40, fname="scripts", w=3.4)
    t.text("dx", 282, 290, 78, fname="scripts", w=4.2)
    t.line(80, 330, 380, 330, 2.0, 0.35, dash=8)
    t.text("pen strokes", 60, 470, 18, op=0.6, w=2.0)
    # arrow
    t.arrow(420, 236, 492, 236, w=4.4)
    # typed LaTeX
    t.rect(512, 186, 252, 96)
    x = 532 + t.text("\\int", 532, 228, 26, w=2.8)
    t.line(x + 4, 230, x + 18, 230, 2.6)
    t.text("0^1", x + 22, 228, 26, w=2.8)
    t.text("x^2 \\, dx", 532, 266, 26, w=2.8)
    t.text("LaTeX", 764, 318, 18, anchor="end", op=0.6, w=2.0)
    t.dim(512, 370, 764, 370, "72 symbol classes", size=18)
    t.text("runs in the browser", 764, 470, 18, anchor="end", op=0.6, w=2.0)
    return t


def tile_thrift():
    t = Tile("thriftlm", "Chalk sketch: an agent's plan tree is stored in a plan cache, and on a later run the same plan comes back out with fresh slots filled in, skipping the planner", seed=31)

    def tree(ox, oy, slots=False, op=0.92):
        t.circle(ox, oy, 30, op=op)
        t.text("plan", ox, oy + 6, 16, anchor="middle", w=2.2, op=op)
        for dx in (-70, 0, 70):
            t.line(ox + dx * 0.3, oy + 24, ox + dx, oy + 78, 3.0, op)
            if slots:
                t.line(ox + dx - 24, oy + 82, ox + dx + 24, oy + 82, 3.0, op, dash=5)
                t.line(ox + dx - 24, oy + 118, ox + dx + 24, oy + 118, 3.0, op, dash=5)
                t.line(ox + dx - 24, oy + 82, ox + dx - 24, oy + 118, 3.0, op, dash=5)
                t.line(ox + dx + 24, oy + 82, ox + dx + 24, oy + 118, 3.0, op, dash=5)
                t.text("{ }", ox + dx, oy + 108, 18, anchor="middle", w=2.2, op=op)
            else:
                t.rect(ox + dx - 24, oy + 82, 48, 36, sw=3.0, op=op)
    tree(130, 150)
    t.text("run 1", 130, 92, 20, anchor="middle", w=2.4)
    t.text("planner writes it", 130, 330, 17, anchor="middle", op=0.65, w=2.0)
    # cache cabinet
    t.rect(330, 120, 140, 210)
    for k in (1, 2):
        t.line(330, 120 + 70 * k, 470, 120 + 70 * k, 3.2, 0.9)
    for k in range(3):
        t.line(384, 155 + 70 * k, 416, 155 + 70 * k, 4.4, 0.9)
    t.text("plan cache", 400, 370, 22, anchor="middle", w=2.6)
    t.curve_arrow((232, 200), (270, 170), (296, 180), (322, 190), w=3.6)
    t.text("store", 276, 160, 16, anchor="middle", op=0.65, w=1.9)
    t.curve_arrow((478, 190), (510, 180), (540, 170), (570, 200), w=3.6)
    t.text("hit", 524, 160, 16, anchor="middle", op=0.65, w=1.9)
    tree(670, 150, slots=True)
    t.text("run 2", 670, 92, 20, anchor="middle", w=2.4)
    t.text("no planner call", 670, 330, 17, anchor="middle", op=0.6, w=2.0)
    caption(t, "pip install thriftlm", x=36)
    return t


def tile_doomsday():
    t = Tile("doomsday", "Chalk sketch: a half-circle gauge labelled P of catastrophe, fed by five risk domains, above the formula P of catastrophe equals P of danger times P of catastrophe given danger", seed=41)
    cx, cy, r = 400, 330, 180
    t.arc(cx, cy, r, math.pi, 2 * math.pi, 4.4)
    t.arc(cx, cy, r - 26, math.pi, 2 * math.pi, 2.2, 0.5)
    for k in range(11):
        a = math.pi + math.pi * k / 10
        r0 = r - (18 if k % 5 == 0 else 10)
        t.line(cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r * math.cos(a), cy + r * math.sin(a), 2.6, 0.85)
    t.text("0", cx - r - 4, cy + 30, 20, anchor="middle", w=2.4)
    t.text("1", cx + r + 4, cy + 30, 20, anchor="middle", w=2.4)
    t.line(cx, cy, cx + 120 * math.cos(math.pi * 1.32), cy + 120 * math.sin(math.pi * 1.32), 4.6, 0.95)
    t.circle(cx, cy, 9, 3.4)
    t.text("P(catastrophe)", cx, cy + 34, 18, anchor="middle", op=0.7, w=2.0)
    names = ["nuclear", "climate", "bio", "AI", "geopolitics"]
    for k, nm in enumerate(names):
        a = math.pi + math.pi * (k + 0.5) / 5
        x0, y0 = cx + (r + 16) * math.cos(a), cy + (r + 16) * math.sin(a)
        x1, y1 = cx + (r + 52) * math.cos(a), cy + (r + 52) * math.sin(a)
        t.line(x1, y1, x0, y0, 2.4, 0.7)
        anchor = "end" if math.cos(a) < -0.3 else "start" if math.cos(a) > 0.3 else "middle"
        t.text(nm, x1 + (6 if anchor == "start" else -6 if anchor == "end" else 0), y1 - 8 if anchor == "middle" else y1 + 6, 19, anchor=anchor, w=2.3)
    # P(cat) = P(danger) x P(cat | danger)
    y = 432
    x = 110
    x += t.text("P(cat) = P(danger)", x, y, 22, w=2.6) + 14
    t.line(x, y - 18, x + 14, y - 4, 2.6)
    t.line(x + 14, y - 18, x, y - 4, 2.6)
    x += 28
    t.text("P(cat | danger)", x, y, 22, w=2.6)
    return t


TILES = {f.__name__[5:]: f for f in [tile_cot, tile_inktex, tile_thrift, tile_doomsday]}

def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    for n in names or TILES:
        t = TILES[n]()
        (OUT / f"{t.name}.svg").write_text(t.svg())
        print(f"img/tiles/{t.name}.svg  {len(t.strokes)} strokes")


if __name__ == "__main__":
    main(sys.argv[1:])
