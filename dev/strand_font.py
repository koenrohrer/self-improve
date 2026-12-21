#!/usr/bin/env python3
"""Draws the notes page's display typeface, Strand, into dev/fonts/: letters laid out of parallel wires, like the rope.

    python3 dev/strand_font.py

A letter is a centre line of straight runs and circular arcs. The wires run along it at fixed distances, so where two
strokes meet their wires merge, and where a stroke ends it is cut clean and shows them. Three cuts: strand (two
wires, for file names), strand-title (five wires, only the letters of the page's title) and strand-wordmark (five
wires, for the README's first picture; not in the page). The shapes are this
project's own; nothing is taken from another typeface. Needs numpy, fontTools and brotli."""
from math import cos, sin, radians, atan2, degrees, hypot
from pathlib import Path
import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

OUT = Path(__file__).resolve().parent / "fonts"
H = 65                                  # half a stroke
CUTS = {"strand": (2, 44.0, None), "strand-title": (5, 14.5, "What Claude has learned"), "strand-wordmark": (5, 14.5, "self-improve")}
B, X, C, R = 65, 465, 665, 200          # centre lines: baseline, x-height, capital height; the round of an o
M = 265                                 # the middle of an o
XT, CT, DT = X + H, C + H, -250         # where strokes are cut: x-height, capitals and ascenders, descenders


def L(*p): return [("l", *p[i], *p[i + 1]) for i in range(len(p) - 1)] + [("p", *q) for q in p[1:-1]]      # a run, round at its bends
def A(cx, cy, r, a, b): return [("a", cx, cy, r, a, b)]     # an arc from a to b degrees, counter-clockwise
def O(cx=M, cy=M, r=R): return A(cx, cy, r, 0, 360)
def dot(x, y): return [("p", x, y)]


ARCH = A(M, M, R, 0, 180) + L((X, M), (X, 0))
TAIL = L((X, XT), (X, 15)) + A(M, 15, R, 215, 360)
CUP = L((B, XT), (B, M)) + A(M, M, R, 180, 360)
S2 = C - 150, B + 150                   # the two rounds of 3, 8, B
G = {                                   # letter: (strokes, advance to the last centre line, lowest y, highest y)
    "a": (O() + L((X, 0), (X, XT)), X), "b": (O() + L((B, 0), (B, CT)), X), "c": (A(M, M, R, 48, 312), 405), "d": (O() + L((X, 0), (X, CT)), X),
    "e": (A(M, M, R, 0, 318) + L((B, M), (X, M)), X), "f": (L((160, 0), (160, 525)) + A(300, 525, 140, 90, 180) + L((300, C), (350, C)) + L((20, X), (340, X)), 268),
    "g": (O() + TAIL, X), "h": (L((B, 0), (B, CT)) + ARCH, X), "i": (L((B, 0), (B, XT)) + dot(B, C + 8), B), "j": (L((165, XT), (165, -35)) + A(15, -35, 150, 270, 360) + dot(165, C + 8), 165),
    "k": (L((B, 0), (B, CT)) + L((60, 175), (520, 600)) + L((215, 320), (480, -40)), 420, 0, None, [(200, 0, XT)]), "l": (L((B, 0), (B, CT)), B),
    "m": (L((B, 0), (B, XT)) + A(220, 310, 155, 0, 180) + L((375, 310), (375, 0)) + A(530, 310, 155, 0, 180) + L((685, 310), (685, 0)), 685),
    "n": (L((B, 0), (B, XT)) + ARCH, X), "o": (O(), X), "p": (O() + L((B, DT), (B, XT)), X), "q": (O() + L((X, DT), (X, XT)), X),
    "r": (L((B, 0), (B, XT)) + A(M, M, R, 62, 180), 292),
    "s": (L((365, X), (165, X)) + A(165, 365, 100, 90, 270) + L((165, M), (285, M)) + A(285, 165, 100, -90, 90) + L((285, B), (70, B)), 385),
    "t": (L((150, 690), (150, 190)) + A(275, 190, 125, 180, 270) + L((275, B), (350, B)) + L((10, X), (345, X)), 278), "u": (CUP + L((X, 0), (X, XT)), X),
    "v": (L((30, 620), (245, 55), (460, 620)), 425, 0, XT), "w": (L((35, 620), (200, 55), (365, 500), (530, 55), (695, 620)), 660, 0, XT),
    "x": (L((20, -60), (470, 590)) + L((20, 590), (470, -60)), 425, 0, XT), "y": (CUP + TAIL, X), "z": (L((60, X), (400, X), (75, B), (420, B)), 380),
    "0": (A(M, X, R, 0, 180) + L((B, X), (B, M)) + A(M, M, R, 180, 360) + L((X, M), (X, X)), X), "1": (L((40, 560), (215, C), (215, 0)), 230),
    "2": (A(M, X, R, -42, 170) + L((M + R * cos(radians(42)), X - R * sin(radians(42))), (90, B), (480, B)), 450),
    "3": (A(220, S2[0], 150, -90, 150) + A(220, S2[1], 150, -150, 90) + L((220, 365), (150, 365)), 370), "4": (L((330, 800), (75, 200), (500, 200)) + L((365, 0), (365, 400)), 440, 0, CT),
    "5": (L((420, C), (105, C), (105, 435), (235, 435)) + A(235, 250, 185, -145, 90), 420), "6": (O() + L((B, M), (B, X)) + A(M, X, R, 45, 180), X),
    "7": (L((40, C), (430, C), (150, -60)), 400, 0, CT), "8": (O(230, S2[0], 150) + O(230, S2[1], 150), 380), "9": (O(M, X) + L((X, X), (X, M)) + A(M, M, R, 225, 360), X),
    "-": (L((40, M), (300, M)), 275), ".": (dot(B, B), B), ",": (L((B, 130), (B, -80)), B), "_": (L((0, -40), (460, -40)), 395), "/": (L((20, -160), (380, 800)), 335, -100, CT), " ": ([], 150), "'": (L((B, CT), (B, 500)), B),
    "A": (L((30, -40), (275, 690), (520, -40)) + L((130, 215), (420, 215)), 490, 0, CT), "B": (L((B, 0), (B, CT)) + L((B, C), (240, C)) + A(240, S2[0], 150, -90, 90) + L((B, 365), (260, 365)) + A(260, S2[1], 150, -90, 90) + L((B, B), (260, B)), 410),
    "C": (A(M, X, R, 35, 180) + L((B, X), (B, M)) + A(M, M, R, 180, 325), 435), "D": (L((B, B), (B, C)) + L((B, C), (240, C)) + A(240, 440, 225, 0, 90) + L((465, 440), (465, 290)) + A(240, 290, 225, -90, 0) + L((240, B), (B, B)) + dot(B, B) + dot(B, C), X),
    "E": (L((410, C), (B, C), (B, B), (420, B)) + L((B, 365), (380, 365)), 380), "F": (L((410, C), (B, C), (B, 0)) + L((B, 365), (370, 365)), 365),
    "G": (A(M, X, R, 35, 180) + L((B, X), (B, M)) + A(M, M, R, 180, 360) + L((X, M), (X, 330), (290, 330)), X), "H": (L((B, 0), (B, CT)) + L((480, 0), (480, CT)) + L((B, 365), (480, 365)), 480),
    "I": (L((B, 0), (B, CT)), B), "J": (L((380, CT), (380, 225)) + A(220, 225, 160, 200, 360), 380), "K": (L((B, 0), (B, CT)) + L((40, 230), (560, 810)) + L((215, 420), (530, -60)), 470, 0, CT),
    "L": (L((B, CT), (B, B), (400, B)), 355), "M": (L((B, 0), (B, C), (330, 250), (595, C), (595, 0)), 595), "N": (L((B, 0), (B, C), (480, B), (480, CT)), 480),
    "O": (A(M, X, R, 0, 180) + L((B, X), (B, M)) + A(M, M, R, 180, 360) + L((X, M), (X, X)), X), "P": (L((B, 0), (B, C), (255, C)) + A(255, 485, 180, -90, 90) + L((255, 305), (B, 305)), 420),
    "Q": (A(M, X, R, 0, 180) + L((B, X), (B, M)) + A(M, M, R, 180, 360) + L((X, M), (X, X)) + L((320, 220), (520, -20)), X, 0, None), "R": (L((B, 0), (B, C), (255, C)) + A(255, 485, 180, -90, 90) + L((255, 305), (B, 305)) + L((260, 305), (480, -60)), 440, 0, None),
    "S": (L((400, C), (210, C)) + A(210, 520, 145, 90, 270) + L((210, 375), (270, 375)) + A(270, 220, 155, -90, 90) + L((270, B), (65, B)), 425), "T": (L((10, C), (490, C)) + L((250, C), (250, 0)), 430),
    "U": (L((B, CT), (B, M)) + A(M, M, R, 180, 360) + L((X, M), (X, CT)), X), "V": (L((25, 790), (265, 55), (505, 790)), 465, 0, CT),
    "W": (L((25, 810), (190, 55), (380, 640), (570, 55), (735, 810)), 700, 0, CT), "X": (L((15, -60), (495, 790)) + L((15, 790), (495, -60)), 450, 0, CT), "Y": (L((15, 800), (250, 350), (485, 800)) + L((250, 350), (250, 0)), 435, 0, CT),
    "Z": (L((50, C), (440, C), (70, B), (460, B)), 420),
}


def field(strokes, lo, hi, clips):
    """How far every point of the plane is from the nearest centre line; a stroke that ends is cut square."""
    x = np.arange(-120, 900) + .5; y = np.arange(-330, 860) + .5
    px, py = np.meshgrid(x, y); d = np.full(px.shape, 1e3)
    for s in strokes:
        if s[0] == "p": e = np.hypot(px - s[1], py - s[2])
        elif s[0] == "l":
            _, x0, y0, x1, y1 = s; n = hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / n, (y1 - y0) / n
            along = (px - x0) * ux + (py - y0) * uy
            e = np.where((along >= -.01) & (along <= n + .01), abs((px - x0) * uy - (py - y0) * ux), 1e3)
        else:
            _, cx, cy, r, a, b = s; t = np.degrees(np.arctan2(py - cy, px - cx))
            e = np.where((t - a) % 360 <= b - a, abs(np.hypot(px - cx, py - cy) - r), 1e3)
        d = np.minimum(d, e)
    if lo is not None: d = np.where(py < lo, 1e3, d)
    if hi is not None: d = np.where(py > hi, 1e3, d)
    for right, a, b in clips: d = np.where((px > right) & ((py < a) | (py > b)), 1e3, d)
    return x, y, d


def loops(x, y, f):
    """The closed lines where f is zero, f below zero on the left (marching squares)."""
    ins = f < 0; nxt = {}
    ys, xs = np.nonzero((ins[:-1, :-1] != ins[1:, :-1]) | (ins[:-1, :-1] != ins[:-1, 1:]) | (ins[:-1, :-1] != ins[1:, 1:]))
    for j, i in zip(ys.tolist(), xs.tolist()):
        c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; v = [bool(ins[q]) for q in c]
        outs = [k for k in range(4) if v[k] and not v[(k + 1) % 4]]; ent = [k for k in range(4) if not v[k] and v[(k + 1) % 4]]
        for k in outs:                  # walk round the cell: leave the inside at edge k, come back at the edge before it
            e = min(ent, key=lambda q: (k - q) % 4)
            key = lambda q: tuple(sorted((c[q], c[(q + 1) % 4])))
            nxt[key(k)] = key(e)
    pt = lambda k: (lambda a, b, t: ((x[a[1]] + (x[b[1]] - x[a[1]]) * t), (y[a[0]] + (y[b[0]] - y[a[0]]) * t)))(k[0], k[1], f[k[0]] / (f[k[0]] - f[k[1]]))
    out = []
    while nxt:
        s = k = next(iter(nxt)); ring = []
        while k in nxt: ring.append(pt(k)); k = nxt.pop(k)
        if len(ring) > 12: out.append(np.array(ring))
    return out


def fit(p, i, j, ti, tj, pen, tol=1.3):
    """Quadratic curves through p[i..j], given the directions at both ends."""
    a, b = p[i], p[j]; q = p[i:j + 1]; ch = b - a; n = hypot(*ch) or 1
    if abs((q[:, 0] - a[0]) * ch[1] - (q[:, 1] - a[1]) * ch[0]).max() / n < tol: pen.lineTo(tuple(b)); return
    det = ti[0] * tj[1] - ti[1] * tj[0]
    if abs(det) > .02:
        s = (ch[0] * tj[1] - ch[1] * tj[0]) / det; u = (ch[0] * ti[1] - ch[1] * ti[0]) / det
        if s > 0 and u < 0 or s > 0 and u > 0 and False or (s > 0 and -u > 0):
            c = a + ti * s; t = np.linspace(0, 1, 40)[:, None]; cur = (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
            if max(np.hypot(*(cur - w).T).min() for w in q[:: max(1, len(q) // 24)]) < tol: pen.qCurveTo(tuple(c), tuple(b)); return
    if j - i < 6: pen.lineTo(tuple(b)); return
    m = (i + j) // 2; w = min(5, m - i, j - m); tm = p[m + w] - p[m - w]; tm = tm / hypot(*tm)
    fit(p, i, m, ti, tm, pen, tol); fit(p, m, j, tm, tj, pen, tol)


def outline(ring, pen):
    n = len(ring); w = 6
    f = np.roll(ring, -w, 0) - ring; g = ring - np.roll(ring, w, 0)
    turn = abs((np.arctan2(f[:, 1], f[:, 0]) - np.arctan2(g[:, 1], g[:, 0]) + np.pi) % (2 * np.pi) - np.pi)
    cuts = [i for i in range(n) if turn[i] > .6 and turn[i] == max(turn[(i + k) % n] for k in range(-w, w + 1)) and turn[i] != turn[i - 1]]
    smooth = not cuts
    if smooth: cuts = [0, n // 4, n // 2, 3 * n // 4]
    p = np.vstack([ring[cuts[0]:], ring[:cuts[0] + 1]]); marks = [c - cuts[0] for c in cuts] + [n]
    def way(k, side):
        k = k % n; q = (p[(k + w) % n] - p[k]) if side > 0 else (p[k] - p[(k - w) % n])
        if smooth: q = p[(k + w) % n] - p[(k - w) % n]
        return q / (hypot(*q) or 1)
    pen.moveTo(tuple(p[0]))
    for i, j in zip(marks, marks[1:]): fit(p, i, j, way(i, 1), way(j, -1), pen)
    pen.closePath()


def glyph(spec, wires, thick):
    strokes, last, lo, hi, clips = (list(spec) + [None, None, []][len(spec) - 2:]) if len(spec) < 5 else spec
    pen = TTGlyphPen(None)
    if strokes:
        x, y, d = field(strokes, lo, hi, clips); step = (2 * H - thick) / (wires - 1)
        for k in range((wires + 1) // 2):
            k += (1 - wires % 2) / 2          # an even number of wires has none on the centre line
            a, b = k * step - thick / 2, k * step + thick / 2
            for ring in loops(x, y, np.clip(np.maximum(a - d if k else -1e3, d - b), -4, 4)): outline(ring, pen)
    return pen.glyph(), round(last + H)


def cut(name, wires, thick, only):
    chars = sorted(set(only) if only else G); names = {c: "uni%04X" % ord(c) for c in chars}
    glyphs = {".notdef": TTGlyphPen(None).glyph()}; metrics = {".notdef": (400, 0)}
    for c in chars:
        g, wide = glyph(G[c], wires, thick); glyphs[names[c]] = g; metrics[names[c]] = (wide + 72, 0)
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap({ord(c): names[c] for c in chars}); fb.setupGlyf(glyphs)
    for k in metrics: metrics[k] = (metrics[k][0], getattr(glyphs[k], "xMin", 0) or 0)
    fb.setupHorizontalMetrics(metrics); fb.setupHorizontalHeader(ascent=800, descent=-270); fb.setupNameTable({"familyName": "Strand", "styleName": name})
    fb.setupOS2(sTypoAscender=800, sTypoDescender=-270, usWinAscent=800, usWinDescent=270); fb.setupPost(keepGlyphNames=False)
    fb.font["head"].created = fb.font["head"].modified = 3_800_000_000; fb.font.recalcTimestamp = False
    fb.font.flavor = "woff2"; OUT.mkdir(exist_ok=True); f = OUT / f"{name}.woff2"; fb.font.save(str(f))
    print(f"{name}: {len(chars)} characters, {f.stat().st_size} bytes")


if __name__ == "__main__":
    for name, (wires, thick, only) in CUTS.items(): cut(name, wires, thick, only)
