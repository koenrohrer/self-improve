#!/usr/bin/env python3
"""Draws the README's pictures: five plates, each in a light and a dark version, into assets/readme/.

    python3 dev/readme_art.py            # write the pictures
    python3 dev/readme_art.py --check    # exit 1 if the files on disk are not what this script draws

The look is the notes page's: the same two typefaces, the same palette, the same rope (a ring is a
file, a wire is a note). Text is drawn as outlines, so a picture looks the same wherever it is shown and loads nothing. Numbers come
from the repo: the version from the plugin's manifest, the experiments from evals/data/results.json, the count of
script checks from the changelog. Nothing here is typed in twice.

Needs fontTools and brotli, and `npm install` in dev/ for IBM Plex Mono; Strand is drawn by dev/strand_font.py."""
import json, re, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/readme"
FONTS = ROOT / "dev/node_modules/@fontsource"
W = 1000

# the notes page's palette (dev/build.py prints it): the page, and the dark case its rope hangs in
CASE = dict(deep="#003324", core1="#94b8a6", corem="#5e796d", core2="#304940", shine="#def0e6", ctext="#e6f2e8", cmute="#9cb9a8",
            cyou="#fe6135", cclaude="#e9ebc5")
THEMES = {
    "light": dict(CASE, paper="#ddeae2", raised="#edf6f1", text="#09221a", ink="#094834", mute="#445d53", you="#de2e0d", claude="#04281e",
                  edge="#afc4b8", near=("#2a3934", "#2a3934"), far=("#111e19", "#111e19")),
    "dark": dict(CASE, paper="#011c13", raised="#092a1f", text="#e6f2e8", ink="#c5e9cb", mute="#9cb9a8", you="#fe6135", claude="#e9ebc5",
                 edge="#27473a", near=("#94b8a6", "#5e796d"), far=("#5e796d", "#304940")),
}


def n(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Face:
    def __init__(self, rel):
        self.f = TTFont(str(FONTS / rel)); self.gs = self.f.getGlyphSet(); self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm

    def width(self, s, size, track=0):
        return sum(self.gs[(self.cmap.get(ord(c)) or self.cmap[ord("?")])].width for c in s) * size / self.upm + track * max(len(s) - 1, 0)

    def d(self, s, x, y, size, anchor="start", track=0):
        k = size / self.upm; total = self.width(s, size, track)
        x0 = x - total if anchor == "end" else x - total / 2 if anchor == "middle" else x
        out = []
        for c in s:
            g = (self.cmap.get(ord(c)) or self.cmap[ord("?")])
            pen = SVGPathPen(self.gs, ntos=n); self.gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x0, y)))
            out.append(pen.getCommands()); x0 += self.gs[g].width * k + track
        return "".join(out)


STRAND = Face(ROOT / "dev/fonts/strand.woff2"); WORDMARK = Face(ROOT / "dev/fonts/strand-wordmark.woff2")
MONO = Face("ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2")
MED = Face("ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2")


def text(face, s, x, y, size, fill, anchor="start", track=0, extra=""):
    return f'<path d="{face.d(s, x, y, size, anchor, track)}" fill="{fill}"{extra}/>'


def wire(d, t, kind, w, case=False, gap=0, run=None):
    """One wire, as the notes page draws it: enamelled red for what you said, a twisted pair for what Claude proved."""
    ground = t["deep"] if case else t["paper"]
    col = t["cyou" if case else "you"] if kind == "you" else t["cclaude" if case else "claude"]
    a = f' class="run" pathLength="1" style="animation-delay:{run:.2f}s"' if run is not None else ""
    late = f' class="twist" style="animation-delay:{run + 1.05:.2f}s"' if run is not None else ""
    out = f'<path d="{d}" fill="none" stroke="{ground}" stroke-width="{n(w + gap)}"{a}/>' if gap else ""
    out += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{n(w * (1 if kind == "you" else 1.35))}"{a}/>'
    if kind != "you":
        out += f'<path d="{d}" fill="none" stroke="{ground}" stroke-width="{n(w * .5)}" stroke-dasharray="{n(w * 3)} {n(w * 1.6)}"{late}/>'
    return out


def ring(cx, cy, rx, ry, rim, t, uid, case=False):
    """A ring as its far half and its near half: whatever is drawn between the two goes through it."""
    near = (t["core1"], t["corem"]) if case else t["near"]; far = (t["corem"], t["core2"]) if case else t["far"]
    grad = "".join(f'<linearGradient id="{uid}{k}"><stop offset="0" stop-color="{c[0]}"/><stop offset="1" stop-color="{c[1]}"/></linearGradient>' for k, c in (("n", near), ("f", far)))

    def half(k, sweep):
        return f'<path d="M{n(cx)} {n(cy - ry)}A{n(rx)} {n(ry)} 0 0 {sweep} {n(cx)} {n(cy + ry)}" fill="none" stroke="url(#{uid}{k})" stroke-width="{n(rim)}"/>'
    shine = (f'<path d="M{n(cx - rx * .86)} {n(cy - ry * .6)}Q{n(cx - rx - rim * .2)} {n(cy - ry * .2)} {n(cx - rx - rim * .2)} {n(cy + ry * .1)}" fill="none" stroke="{t["shine"]}"'
             f' stroke-width="{n(max(1, rim * .13))}" stroke-linecap="round"/>') if case or t["near"][0] != t["near"][1] else ""
    return f"<defs>{grad}</defs>" + half("f", 1), half("n", 0) + shine


def swing(points, flat):
    """A curve through (x, y, how long it stays level there)."""
    (x, y, _), rest = points[0], points[1:]
    d = f"M{n(x)} {n(y)}"
    for nx, ny, fl in rest:
        a = nx - fl; c = (x + a) / 2
        d += f"C{n(c)} {n(y)} {n(c)} {n(ny)} {n(a)} {n(ny)}"
        if fl: d += f"H{n(nx + fl)}"
        x, y = nx + fl, ny
    return d


def rope(files, cy, t, A, uid):
    """The notes page's rope: a ring per file, a wire per note, through its own ring and around the others."""
    m = len(files); gap = W / m; rim = A * .24; rx = A * .42; s = 6.4; ls = 5; w = 3.3
    notes = [(k, kind) for k, f in enumerate(files) for kind in f]; X = [gap * (k + .5) for k in range(m)]
    rings = [ring(X[k], cy, rx, A + rim / 2, rim, t, f"{uid}{k}", True) for k in range(m)]
    lanes = []
    for j in range(m):
        inn = [i for i, (k, _) in enumerate(notes) if k == j]; ys = {}
        up = [i for i, (k, _) in enumerate(notes) if k != j and ((j + k * 17 // 10) // (1 + k % 3) + k) % 2 == 0]
        down = [i for i, (k, _) in enumerate(notes) if k != j and i not in up]
        for q, i in enumerate(inn): ys[i] = (q - (len(inn) - 1) / 2) * s
        for q, i in enumerate(up): ys[i] = -(A + rim * 1.5 + 9 + (len(up) - 1 - q) * ls)
        for q, i in enumerate(down): ys[i] = A + rim * 1.5 + 9 + q * ls
        lanes.append(ys)
    out = [r[0] for r in rings]
    for i, (k, kind) in enumerate(notes):
        y0 = cy + (i - (len(notes) - 1) / 2) * s
        pts = [(-12, y0, 0)] + [(X[j], cy + lanes[j][i], rx + rim * .5 if j == k else 3) for j in range(m)] + [(W + 12, y0, 0)]
        out.append(wire(swing(pts, 0), t, kind, w, True, 1.7, .2 + i * .05))
    return "".join(out) + "".join(r[1] for r in rings)


def sample(x, y, t, kind, w=66):
    return wire(f"M{x} {y}h{w}", t, kind, 5)


def coil(cx, cy, t, r=34, w=6):
    return "".join(wire(f"M{cx - q} {cy}a{q} {q} 0 1 1 {2 * q} 0a{q} {q} 0 1 1 {-2 * q} 0", t, "you", w) for q in (r, r - 12, r - 24))


def plate(h, t, body, title, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img">'
            f'<title>{title}</title>' + (f"<style>{css}</style>" if css else "") +
            f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="14" fill="{t["paper"]}" stroke="{t["edge"]}" stroke-width="1.5"/>'
            + body + "</svg>\n")


def case(y, h, t):
    """The dark case, from edge to edge of the plate."""
    return f'<rect x="1.75" y="{y}" width="{W - 3.5}" height="{h}" fill="{t["deep"]}"/>'


def rule(y, t, x0=56, x1=944, op="1"):
    return f'<path d="M{x0} {y}H{x1}" stroke="{t["edge"]}" stroke-width="1.5" opacity="{op}"/>'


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


DRAW = ("@keyframes run{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}.run{stroke-dasharray:1;animation:run 1.1s cubic-bezier(.45,.05,.25,1) both}"
        "@keyframes come{from{opacity:0}to{opacity:1}}.twist{animation:come .15s linear both}"
        "@media (prefers-reduced-motion:reduce){.run,.twist{animation:none}}")


def hero(t, F):
    y, c = "you", "claude"
    b = [text(MONO, "a plugin for Claude Code", 56, 60, 23, t["mute"]), text(MONO, F["version"], 944, 60, 23, t["mute"], "end")]
    b.append(text(WORDMARK, "self-improve", 54, 186, 888 / WORDMARK.width("self-improve", 1), t["ink"]))
    b.append(text(MED, "Claude Code that keeps what you teach it.", 56, 256, 31, t["text"]))
    b.append(text(MONO, "It saves what you tell it, keeps what it proves,", 56, 300, 25, t["mute"]))
    b.append(text(MONO, "and turns what you repeat into a skill.", 56, 334, 25, t["mute"]))
    b.append(case(376, 306, t))
    b.append(rope([[y, y, c, y], [y, y, y], [y, c, y], [y, y], [c, y, y]], 529, t, 56, "h"))
    for x, kind, label in ((56, y, "a note you stated"), (512, c, "a note Claude proved")):
        b.append(sample(x, 730, t, kind)); b.append(text(MONO, label, x + 84, 738, 25, t["text"]))
    return plate(778, t, "".join(b), "self-improve: Claude Code that keeps what you teach it", DRAW)


def session(t, F):
    b = []; tx = 196

    def who(label, y): b.append(text(MONO, label, 56, y, 24, t["mute"]))

    def say(lines, y, face=MONO, fill=None, size=28):
        for i, l in enumerate(lines): b.append(text(face, l, tx, y + i * 40, size, fill or t["text"]))
        return y + len(lines) * 40

    b.append(text(STRAND, "Monday", 56, 70, 52, t["ink"])); b.append(rule(94, t))
    y = 150; who("you", y)
    y = say(["fyi we never deploy to production", "on Fridays after 14:00"], y) + 22
    who("claude", y)
    y = say(["Understood. I'll hold production deploys", "after 14:00 on Fridays."], y) + 4
    # the one line the plugin adds: a note has been written
    b.append(f'<rect x="{tx - 20}" y="{y - 12}" width="{944 - tx + 20}" height="104" rx="4" fill="{t["raised"]}"/>')
    b.append(text(MED, "Saved: no production deploys on Fridays after", tx, y + 30, 26, t["ink"]))
    b.append(text(MED, "14:00 -> ~/.claude/rules/azure-pipelines.md", tx, y + 68, 26, t["ink"]))
    top = y + 40; y += 200
    b.append(text(STRAND, "Friday, a new session", 196, y, 52, t["ink"])); b.append(rule(y + 26, t, 196)); hoop = y - 14; y += 84
    who("you", y)
    y = say(["ship the pricing fix to production"], y) + 22
    who("claude", y); end = y - 9
    y = say(["It is Friday, 15:10. Your rule says no", "production deploys after 14:00, so the", "release is prepared and the deploy held."], y)
    # the note's wire: out of the saved line, through the ring of its file, to the answer that uses it
    lie = lambda k, sweep: f'<path d="M116 {hoop}A46 15 0 0 {sweep} 208 {hoop}" transform="translate(-46 0)" fill="none" stroke="{t[k][0]}" stroke-width="10"/>'
    x = 116 + 46 - 46
    b.append(lie("far", 1))
    b.append(wire(f"M176 {top}H{x + 18}Q{x} {top} {x} {top + 18}V{end - 70}C{x} {end - 30} {x + 44} {end - 60} {x + 44} {end - 20}Q{x + 44} {end} {x + 58} {end}H182", t, "you", 4.5))
    b.append(lie("near", 0))
    b.append(f'<circle cx="182" cy="{end}" r="6" fill="{t["you"]}"/>')
    return plate(y + 16, t, "".join(b), "A session: a rule said once on Monday is saved in one line and applied on Friday")


def ways(t, F):
    b = [text(STRAND, "Three ways in", 56, 70, 52, t["ink"]), rule(94, t)]
    rows = [("You tell it", ["A rule you state once becomes one line", "in a notes file. The next session has it."], "you"),
            ("It works it out", ["A command fails and Claude finds why.", "The cause is saved with a command", "that proves it."], "claude"),
            ("You ask twice", ["The same routine in two sessions becomes", "a skill, with your corrections in it."], "coil")]
    y = 180
    for i, (head, lines, kind) in enumerate(rows):
        cy = y + 22
        if kind == "coil": b.append(coil(136, cy, t, 40, 7))
        else:
            far, near = ring(136, cy, 20, 46, 11, t, f"w{i}")
            b.append(far + wire(f"M2 {cy}H224", t, kind, 7) + near)
        b.append(text(STRAND, head, 270, y, 52, t["ink"]))
        for k, l in enumerate(lines): b.append(text(MONO, l, 271, y + 46 + k * 36, 26, t["text"]))
        y += 76 + len(lines) * 36 + 44
    return plate(y - 30, t, "".join(b), "Three ways it learns: you tell it, it works something out, or you ask for the same thing twice")


def evidence(t, F):
    b = [text(STRAND, f'{F["n"]} experiments', 52, 118, 96, t["ink"])]
    b.append(text(MED, "Each one planned and committed before it ran.", 56, 172, 28, t["text"]))
    # core rope, read left to right: the wire goes through the ring of an experiment that changed the plugin and around the others
    cols = 20; rows = -(-F["n"] // cols); step = 888 / cols; rh = 50; y0 = 212
    b.append(case(y0, rows * rh + 40, t))
    far, near, wires = [], [], []
    for r in range(rows):
        cy = y0 + 20 + rh * (r + .5); pts = [(2, cy, 0)]
        for c in range(cols):
            i = r * cols + c
            if i >= F["n"]: break
            x = 56 + step * (c + .5); hit = F["exps"][i] in F["changed"]
            far.append(f"M{n(x)} {n(cy - 14)}A6 14 0 0 1 {n(x)} {n(cy + 14)}"); near.append(f"M{n(x)} {n(cy - 14)}A6 14 0 0 0 {n(x)} {n(cy + 14)}")
            pts.append((x, cy if hit else cy + (-21 if (c + r) % 2 else 21), 9 if hit else 2))
        pts.append((pts[-1][0] + step if r == rows - 1 and F["n"] % cols else 998, cy, 0))
        wires.append(wire(swing(pts, 0), t, "you", 3, True))
    b.append(f'<path d="{"".join(far)}" fill="none" stroke="{t["core2"]}" stroke-width="4.5"/>' + "".join(wires))
    b.append(f'<path d="{"".join(near)}" fill="none" stroke="{t["core1"]}" stroke-width="4.5"/>')
    y = y0 + rows * rh + 40 + 62
    for x, through, label in ((56, True, f'{len(F["changed"])} changed the plugin'), (512, False, f'{F["n"] - len(F["changed"])} changed nothing')):
        f1, n1 = ring(x + 33, y - 8, 8, 18, 5.5, t, f"k{x}")
        d = f"M{x} {y - 8}h66" if through else f"M{x} {y - 8}C{x + 18} {y - 8} {x + 14} {y - 34} {x + 33} {y - 34}S{x + 48} {y - 8} {x + 66} {y - 8}"
        b.append(f1 + wire(d, t, "you", 4) + n1); b.append(text(MONO, label, x + 84, y, 26, t["text"]))
    y += 38; b.append(rule(y, t)); y += 66
    for x, (num, label) in zip((56, 372, 688), ((F["sessions"], "sessions"), (F["turns"], "scripted turns"), (F["checks"], "script checks"))):
        b.append(text(STRAND, num, x, y, 54, t["ink"])); b.append(text(MONO, label, x + 2, y + 36, 23, t["mute"]))
    return plate(int(y + 70), t, "".join(b),
                 f'{F["n"]} experiments, each planned before it ran: {len(F["changed"])} changed the plugin, {F["n"] - len(F["changed"])} changed nothing')


BOARD = [
    ("Holds", [
        ("A fact you state is saved", "Sonnet and Haiku, each", 60, 60),
        ("Three facts in one message, all kept", "small model; 11 of 18 before 0.2.85", 18, 18),
        ("Saving switched off stays off", "three models", 18, 18),
        ("A one-off is not kept as a rule", "kept in none of 62 sessions", 62, 62),
        ("A subagent follows your rules", "0 of 6 without the plugin's line", 6, 6),
        ("Ask mode waits for your yes", "nothing written before it", 36, 36)]),
    ("Uneven", [
        ("A repeated request becomes a skill", "3 of 8 weeks met the bar; 19 of 19 in the latest", 3, 8),
        ("Learned in one repo, used in the next", "of what was saved; Haiku 29 of 40; 57% in 0.2.87", 121, 144)]),
    ("Does not hold", [
        ("An unloaded note, the tool not named", "small model, sixty topics; Sonnet 15 of 17", 0, 6)]),
]


def board(t, F):
    b = [text(STRAND, "Where it stands", 56, 70, 52, t["ink"]), rule(94, t)]
    y = 150
    for tag, rows in BOARD:
        b.append(text(STRAND, tag, 56, y, 36, t["ink"])); y += 58
        for label, note, a, of in rows:
            b.append(text(MED, label, 56, y, 27, t["text"]))
            b.append(text(MONO, note, 56, y + 32, 22, t["mute"]))
            b.append(text(MED, f"{a}/{of}", 944, y + 12, 30, t["ink"] if a else t["text"], "end"))
            bx, bw = 672, 106          # ends before a seven-character count (121/144) begins
            if a:
                if a < of: b.append(f'<rect x="{bx}" y="{y - 6}" width="{bw}" height="16" fill="none" stroke="{t["ink"]}" stroke-width="1.5"/>')
                b.append(f'<rect x="{bx}" y="{y - 6}" width="{n(bw * a / of)}" height="16" fill="{t["ink"]}"/>')
            else:
                b.append(f'<rect x="{bx}" y="{y - 6}" width="{bw}" height="16" fill="none" stroke="{t["text"]}" stroke-width="1.5" stroke-dasharray="4 4"/>')
            y += 88
        y += 16
    b.append(text(STRAND, "Not run", 56, y, 36, t["mute"])); y += 34
    x = 56
    for chip in ("Windows", "a real Claude Code session"):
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
