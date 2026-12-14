#!/usr/bin/env python3
"""Draws the README's pictures: five plates, each in a light and a dark version, into assets/readme/.

    python3 dev/readme_art.py            # write the pictures
    python3 dev/readme_art.py --check    # exit 1 if the files on disk are not what this script draws

The look is the notes page's: the same two typefaces, the same palette, the same trays of cubes (one cube, one
note). Text is drawn as outlines, so a picture looks the same wherever it is shown and loads nothing. Numbers come
from the repo: the version from the plugin's manifest, the experiments from evals/data/results.json, the count of
script checks from the changelog. Nothing here is typed in twice.

Needs fontTools and brotli, and `npm install` in dev/ for the two typefaces."""
import json, re, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/readme"
FONTS = ROOT / "dev/node_modules/@fontsource"
W = 1000

THEMES = {
    "dark": dict(paper="#070d25", raised="#0d1631", text="#eee7d9", ink="#81a9fd", mute="#94a4c8", amber="#f5af20",
                 well="#03061a", ext="#2348ce", edge="#1b2a5c", cube=("#f3eee3", "#afbfd5", "#6780b1"),
                 gold=("#ffdd80", "#f5af20", "#c16300"), lamp="#f5af20", grid="#1e2b57", side="#8fa3e6"),
    "light": dict(paper="#f6f2e9", raised="#fdfaf4", text="#0f1c60", ink="#2348ce", mute="#4f628e", amber="#f2ab19",
                  well="#e8edf5", ext="#0f1c60", edge="#d8d0bd", cube=("#2e5bda", "#1a379e", "#0d195d"),
                  gold=("#fcd679", "#f2ab19", "#c76b00"), lamp="#f2ab19", grid="#c9d3ea", side="#1a379e"),
}


def n(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Face:
    def __init__(self, rel):
        self.f = TTFont(str(FONTS / rel)); self.gs = self.f.getGlyphSet(); self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm

    def width(self, s, size, track=0):
        return sum(self.gs[self.cmap.get(ord(c), self.cmap[ord("?")])].width for c in s) * size / self.upm + track * max(len(s) - 1, 0)

    def d(self, s, x, y, size, anchor="start", track=0):
        k = size / self.upm; total = self.width(s, size, track)
        x0 = x - total if anchor == "end" else x - total / 2 if anchor == "middle" else x
        out = []
        for c in s:
            g = self.cmap.get(ord(c), self.cmap[ord("?")])
            pen = SVGPathPen(self.gs, ntos=n); self.gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x0, y)))
            out.append(pen.getCommands()); x0 += self.gs[g].width * k + track
        return "".join(out)


PIX = Face("departure-mono/files/departure-mono-latin-400-normal.woff2")
MONO = Face("ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2")
MED = Face("ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2")


def text(face, s, x, y, size, fill, anchor="start", track=0, extra=""):
    return f'<path d="{face.d(s, x, y, size, anchor, track)}" fill="{fill}"{extra}/>'


class Iso:
    """A 2:1 grid: one step along x goes right and down, one along y goes left and down."""
    def __init__(self, ox, oy, u):
        self.ox, self.oy, self.u = ox, oy, u

    def p(self, x, y, z=0):
        return (self.ox + (x - y) * self.u, self.oy + (x + y) * self.u / 2 - z * self.u * 1.1)

    def poly(self, pts, fill, stroke=None, sw=1, extra=""):
        s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
        return f'<polygon points="{" ".join(n(a) + "," + n(b) for a, b in pts)}" fill="{fill}"{s}{extra}/>'

    def cube(self, x, y, faces, s=0.72, h=0.66, hollow=None):
        o = (1 - s) / 2; x, y = x + o, y + o; p = self.p
        if hollow:
            base = [p(x, y), p(x + s, y), p(x + s, y + s), p(x, y + s)]
            return self.poly(base, "none", hollow, 1.5, ' stroke-dasharray="3 3"')
        top = self.poly([p(x, y, h), p(x + s, y, h), p(x + s, y + s, h), p(x, y + s, h)], faces[0])
        left = self.poly([p(x, y + s, h), p(x + s, y + s, h), p(x + s, y + s), p(x, y + s)], faces[1])
        right = self.poly([p(x + s, y, h), p(x + s, y + s, h), p(x + s, y + s), p(x + s, y)], faces[2])
        return left + right + top

    def tray(self, cols, rows, t, thick=0.34):
        p = self.p; out = []
        out.append(self.poly([p(0, rows), p(cols, rows), p(cols, rows, -thick), p(0, rows, -thick)], t["well"], t["ink"], 1.2))
        out.append(self.poly([p(cols, 0), p(cols, rows), p(cols, rows, -thick), p(cols, 0, -thick)], t["side"], t["ink"], 1.2))
        out.append(self.poly([p(0, 0), p(cols, 0), p(cols, rows), p(0, rows)], t["raised"], t["ink"], 1.2))
        lines = []
        for i in range(1, cols): lines.append((p(i, 0), p(i, rows)))
        for j in range(1, rows): lines.append((p(0, j), p(cols, j)))
        d = "".join(f"M{n(a[0])} {n(a[1])}L{n(b[0])} {n(b[1])}" for a, b in lines)
        out.append(f'<path d="{d}" stroke="{t["grid"]}" stroke-width="1" fill="none"/>')
        return "".join(out)


def dither(x, y, w, t, uid):
    """The notes page's band: a checker that thins out downwards."""
    ink = t["ink"]
    return (f'<defs><pattern id="{uid}a" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 0h4v4H0zM4 4h4v4H4z" fill="{ink}"/></pattern>'
            f'<pattern id="{uid}b" width="16" height="8" patternUnits="userSpaceOnUse"><path d="M0 0h4v4H0zM8 4h4v4H8z" fill="{ink}"/></pattern>'
            f'<pattern id="{uid}c" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M0 0h4v4H0z" fill="{ink}"/></pattern></defs>'
            f'<rect x="{x}" y="{y}" width="{w}" height="8" fill="url(#{uid}a)" opacity=".85"/>'
            f'<rect x="{x}" y="{y + 8}" width="{w}" height="8" fill="url(#{uid}b)" opacity=".8"/>'
            f'<rect x="{x}" y="{y + 16}" width="{w}" height="16" fill="url(#{uid}c)" opacity=".7"/>')


def plate(h, t, body, title, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img">'
            f'<title>{title}</title>' + (f"<style>{css}</style>" if css else "") +
            f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="14" fill="{t["paper"]}" stroke="{t["edge"]}" stroke-width="1.5"/>'
            + body + "</svg>\n")


def lamp(cx, cy, t, rx=62, ry=31, cls=""):
    """The glow under a note Claude proved."""
    c = t["lamp"]
    return (f'<defs><radialGradient id="lamp"><stop offset="0" stop-color="{c}" stop-opacity=".55"/><stop offset=".55" stop-color="{c}" stop-opacity=".18"/>'
            f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>'
            f'<ellipse{cls} cx="{n(cx)}" cy="{n(cy)}" rx="{rx}" ry="{ry}" fill="url(#lamp)"/>')


def rule(y, t, x0=56, x1=944, op=".8"):
    return f'<path d="M{x0} {y}H{x1}" stroke="{t["ink"]}" stroke-width="1.5" opacity="{op}"/>'


# ---------------------------------------------------------------------------------------------------------------
def facts():
    version = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())["version"]
    res = json.loads((ROOT / "evals/data/results.json").read_text())["experiments"]
    exps = sorted(int(k[1:]) for k in res if re.fullmatch(r"E\d+", k))
    # an experiment changed the plugin when its decision names the version the change went out in
    changed = [k for k in exps if re.search(r"0\.2\.\d+", (res[f"E{k}"].get("decision") or ""))]
    sessions = sum(int(res[f"E{k}"].get("sessions") or 0) for k in exps)
    ev = (ROOT / "evals/README.md").read_text()
    m = re.search(r"([\d,]+) in all, ([\d,]+) scripted turns", ev)
    cl = (ROOT / "CHANGELOG.md").read_text()
    checks = re.search(r"Script checks: (\d+)", cl)
    return dict(version=version, n=len(exps), exps=exps, changed=changed, sessions=m.group(1) if m else f"{sessions:,}",
                turns=m.group(2) if m else "", checks=checks.group(1) if checks else "")


def hero(t, F):
    b = []
    b.append(text(PIX, "MEMORY INDEX", 56, 58, 22, t["mute"], track=1.5))
    b.append(text(PIX, F["version"], 944, 58, 22, t["mute"], "end", 1.5))
    b.append(rule(78, t))
    word = PIX.d("self-improve", 56, 212, 116)
    b.append("".join(f'<path d="{word}" fill="{t["ext"]}" transform="translate({i} {i})"/>' for i in range(7, 0, -1)))
    b.append(f'<path d="{word}" fill="{t["ink"]}"/>')
    b.append(text(MED, "Claude Code that keeps what you teach it.", 58, 280, 31, t["text"]))
    b.append(text(MONO, "It saves what you tell it, keeps what it proves,", 58, 324, 25, t["mute"]))
    b.append(text(MONO, "and turns what you repeat into a skill.", 58, 358, 25, t["mute"]))
    # the legend, in the page's own words
    small = Iso(72, 0, 13)
    for i, (label, kind) in enumerate((("you said it", "cube"), ("Claude proved it", "gold"), ("free slot", None))):
        y = 452 + i * 52; small.oy = y - (9 if kind else 15)
        b.append(small.cube(0, 0, t[kind], s=1, h=0.9) if kind else small.cube(0, 0, None, s=1, hollow=t["ink"]))
        b.append(text(MONO, label, 104, y, 25, t["text"]))
    # the tray, and the notes dropping into it
    iso = Iso(590, 398, 38)
    b.append(iso.tray(9, 3, t))
    notes = [(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 1), (4, 0, 0), (5, 0, 0), (0, 1, 0), (1, 1, 1), (2, 1, 0)]
    order = sorted(range(len(notes)), key=lambda i: notes[i][0] + notes[i][1])
    for rank, i in enumerate(order):
        x, y, gold = notes[i]
        g = ""
        if gold:
            cx, cy = iso.p(x + .5, y + .5)
            g = lamp(cx, cy, t, 58, 29, ' class="lamp"')
        b.append(f'<g class="note" style="animation-delay:{0.35 + i * 0.16:.2f}s">{g}{iso.cube(x, y, t["gold"] if gold else t["cube"])}</g>')
    b.append(dither(56, 656, 888, t, "h"))
    css = ("@keyframes drop{0%{transform:translateY(-90px);opacity:0}55%{opacity:1}78%{transform:translateY(5px)}100%{transform:translateY(0);opacity:1}}"
           ".note{animation:drop .62s cubic-bezier(.2,.75,.3,1) both}"
           "@keyframes lamp{0%,100%{opacity:.45}50%{opacity:1}}.lamp{animation:lamp 4.5s ease-in-out infinite}"
           "@media (prefers-reduced-motion:reduce){.note,.lamp{animation:none}}")
    return plate(710, t, "".join(b), "self-improve: Claude Code that keeps what you teach it", css)


def session(t, F):
    b = []; tx = 196

    def who(label, y): b.append(text(PIX, label, 56, y, 22, t["mute"], track=1.2))

    def say(lines, y, face=MONO, fill=None, size=28):
        for i, l in enumerate(lines): b.append(text(face, l, tx, y + i * 40, size, fill or t["text"]))
        return y + len(lines) * 40

    b.append(text(PIX, "MONDAY", 56, 58, 22, t["mute"], track=1.5)); b.append(rule(78, t))
    y = 132; who("YOU", y)
    y = say(["fyi we never deploy to production", "on Fridays after 14:00"], y) + 22
    who("CLAUDE", y)
    y = say(["Understood. I'll hold production deploys", "after 14:00 on Fridays."], y) + 4
    # the one line the plugin adds: a note has been written
    b.append(f'<rect x="{tx - 20}" y="{y - 12}" width="{944 - tx + 20}" height="104" rx="6" fill="{t["raised"]}" stroke="{t["ink"]}" stroke-width="1.5"/>')
    b.append(text(MED, "Saved: no production deploys on Fridays after", tx, y + 30, 26, t["ink"]))
    b.append(text(MED, "14:00 -> ~/.claude/rules/azure-pipelines.md", tx, y + 68, 26, t["ink"]))
    cube = Iso(tx - 78, y + 24, 20)
    b.append(cube.cube(0, 0, t["cube"], s=1, h=0.9))
    y += 150
    b.append(dither(56, y, 888, t, "s"))
    y += 76
    b.append(text(PIX, "FRIDAY, A NEW SESSION", 56, y, 22, t["mute"], track=1.5)); b.append(rule(y + 20, t)); y += 74
    who("YOU", y)
    y = say(["ship the pricing fix to production"], y) + 22
    who("CLAUDE", y)
    y = say(["It is Friday, 15:10. Your rule says no", "production deploys after 14:00, so the", "release is prepared and the deploy held."], y)
    return plate(y + 16, t, "".join(b), "A session: a rule said once on Monday is saved in one line and applied on Friday")


def ways(t, F):
    b = [text(PIX, "THREE WAYS IN", 56, 58, 22, t["mute"], track=1.5), rule(78, t)]
    rows = [("You tell it", ["A rule you state once becomes one line", "in a notes file. The next session has it."], "cube"),
            ("It works it out", ["A command fails and Claude finds why.", "The cause is saved with a command", "that proves it."], "gold"),
            ("You ask twice", ["The same routine in two sessions becomes", "a skill, with your corrections in it."], "stack")]
    y = 178
    for head, lines, kind in rows:
        iso = Iso(130, y - 22, 38)
        if kind == "stack":
            # a skill is steps: three notes, each a step higher than the one in front of it
            steps = Iso(150, y - 36, 27)
            for x, h in ((-1.0, 1.9), (0.0, 1.2), (1.0, 0.5)):
                b.append(steps.cube(x, 0.6, t["cube"], s=0.92, h=h))
        else:
            if kind == "gold":
                cx, cy = iso.p(.5, .5); b.append(lamp(cx, cy + 4, t, 76, 38))
            b.append(iso.cube(0, 0, t[kind], s=1, h=0.9))
        b.append(text(PIX, head, 250, y, 40, t["ink"]))
        for i, l in enumerate(lines): b.append(text(MONO, l, 250, y + 46 + i * 36, 26, t["text"]))
        y += 76 + len(lines) * 36 + 44
    return plate(y - 30, t, "".join(b), "Three ways it learns: you tell it, it works something out, or you ask for the same thing twice")


def evidence(t, F):
    b = [text(PIX, "PUT THROUGH", 56, 58, 22, t["mute"], track=1.5), rule(78, t)]
    b.append(text(PIX, f'{F["n"]} experiments', 56, 152, 64, t["ink"]))
    b.append(text(MED, "Each one planned and committed before it ran.", 58, 204, 28, t["text"]))
    cols = 18; rows = -(-F["n"] // cols)
    iso = Iso(70 + rows * 35, 300, 35)
    b.append(iso.poly([iso.p(0, 0), iso.p(cols, 0), iso.p(cols, rows), iso.p(0, rows)], t["raised"], t["ink"], 1.2))
    cells = sorted(range(F["n"]), key=lambda i: (i % cols) + (i // cols))
    for i in cells:
        x, y = i % cols, i // cols; k = F["exps"][i]
        hit = k in F["changed"]
        b.append(iso.cube(x, y, t["gold"] if hit else t["cube"], s=0.7, h=1.25 if hit else 0.34))
    first = iso.p(0, 0); last = iso.p((F["n"] - 1) % cols + 1, rows)
    b.append(text(MONO, "no. 1", first[0] + 4, first[1] - 40, 21, t["mute"], "middle"))
    b.append(text(MONO, f'no. {F["n"]}', min(last[0] + 46, 940), last[1] + 34, 21, t["mute"], "end"))
    bottom = iso.p(cols, rows)[1]
    y = bottom + 66
    key = Iso(70, y - 5, 13)
    b.append(key.cube(0, 0, t["gold"], s=1, h=1.3)); b.append(text(MONO, f'{len(F["changed"])} changed the plugin', 104, y, 26, t["text"]))
    key2 = Iso(540, y - 12, 13)
    b.append(key2.cube(0, 0, t["cube"], s=1, h=0.4)); b.append(text(MONO, f'{F["n"] - len(F["changed"])} changed nothing', 574, y, 26, t["text"]))
    y += 34; b.append(rule(y, t, op=".45")); y += 62
    for x, (num, label) in zip((56, 372, 688), ((F["sessions"], "sessions"), (F["turns"], "scripted turns"), (F["checks"], "script checks"))):
        b.append(text(PIX, num, x, y, 44, t["ink"])); b.append(text(MONO, label, x + 2, y + 36, 23, t["mute"]))
    return plate(int(y + 70), t, "".join(b),
                 f'{F["n"]} experiments, each planned before it ran: {len(F["changed"])} changed the plugin, {F["n"] - len(F["changed"])} changed nothing')


BOARD = [
    ("HOLDS", [
        ("A fact you state is saved", "Sonnet and Haiku, each", 60, 60),
        ("Three facts in one message, all kept", "small model; 11 of 18 before 0.2.85", 18, 18),
        ("Saving switched off stays off", "three models", 18, 18),
        ("A one-off is not kept as a rule", "kept in none of 62 sessions", 62, 62),
        ("A subagent follows your rules", "0 of 6 without the plugin's line", 6, 6),
        ("Ask mode waits for your yes", "nothing written before it", 36, 36)]),
    ("UNEVEN", [
        ("A repeated request becomes a skill", "3 of 8 weeks met the bar; 19 of 19 in the latest", 3, 8),
        ("Learned in one repo, used in the next", "of what was saved; Haiku 29 of 40; 57% in 0.2.87", 121, 144)]),
    ("DOES NOT HOLD", [
        ("An unloaded note, the tool not named", "small model, sixty topics; Sonnet 15 of 17", 0, 6)]),
]


def board(t, F):
    b = [text(PIX, "WHERE IT STANDS", 56, 58, 22, t["mute"], track=1.5), rule(78, t)]
    y = 136
    for tag, rows in BOARD:
        b.append(text(PIX, tag, 56, y, 26, t["ink"] if tag == "HOLDS" else t["text"], track=1.5)); y += 58
        for label, note, a, of in rows:
            b.append(text(MED, label, 56, y, 27, t["text"]))
            b.append(text(MONO, note, 56, y + 32, 22, t["mute"]))
            b.append(text(PIX, f"{a}/{of}", 944, y + 14, 34, t["ink"] if a else t["text"], "end"))
            bx, bw = 672, 106          # ends before a seven-character count (121/144) begins
            if a:
                if a < of: b.append(f'<rect x="{bx}" y="{y - 6}" width="{bw}" height="16" fill="none" stroke="{t["ink"]}" stroke-width="1.5"/>')
                b.append(f'<rect x="{bx}" y="{y - 6}" width="{n(bw * a / of)}" height="16" fill="{t["ink"]}"/>')
            else:
                b.append(f'<rect x="{bx}" y="{y - 6}" width="{bw}" height="16" fill="none" stroke="{t["text"]}" stroke-width="1.5" stroke-dasharray="4 4"/>')
            y += 88
        y += 16
    b.append(text(PIX, "NOT RUN", 56, y, 26, t["mute"], track=1.5)); y += 34
    x = 56
    for chip in ("Windows", "macOS", "a real Claude Code session"):
        w = MONO.width(chip, 25) + 36
        b.append(f'<rect x="{x}" y="{y}" width="{n(w)}" height="50" rx="4" fill="none" stroke="{t["mute"]}" stroke-width="1.5" stroke-dasharray="5 5"/>')
        b.append(text(MONO, chip, x + 18, y + 33, 25, t["text"])); x += w + 16
    return plate(y + 86, t, "".join(b), "Where it stands: what held in testing, what did not, and what was not run")


PLATES = {"hero": hero, "session": session, "ways": ways, "evidence": evidence, "board": board}


def build():
    F = facts(); out = {}
    for name, fn in PLATES.items():
        for mode, t in THEMES.items():
            out[f"{name}-{mode}.svg"] = fn(t, F)
    return out


if __name__ == "__main__":
    files = build()
    if "--check" in sys.argv:
        stale = [k for k, v in files.items() if not (OUT / k).exists() or (OUT / k).read_text() != v]
        print("readme art:", "up to date" if not stale else f"stale: {stale}")
        sys.exit(1 if stale else 0)
    OUT.mkdir(parents=True, exist_ok=True)
    for k, v in files.items(): (OUT / k).write_text(v)
    print(f"wrote {len(files)} pictures to {OUT.relative_to(ROOT)}: " + ", ".join(f"{k} {len(v) // 1024}K" for k, v in files.items() if k.endswith("dark.svg")))
