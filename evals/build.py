#!/usr/bin/env python3
"""Build the charts and the scenario tables of evals/README.md from evals/data/results.json.

    python3 evals/build.py            write charts/*.svg (light and dark) and refresh the tables in README.md
    python3 evals/build.py --png DIR  also write PNG copies to DIR, for looking at the result

Needs matplotlib. Drawn in the look that the plugin's notes page had until 0.2.114; its two typefaces are used when dev/node_modules
holds them (and fontTools and brotli are installed), DejaVu Sans Mono otherwise;
text is written into the SVG as outlines, so the charts look the same wherever they are shown.

Colour carries one meaning in every chart: blue is "held" or "met", clay is "missed".
Both were checked on both surfaces for colour-blind separation; the clay is below 3:1
against the light surface, which is why every mark has a label and every chart has a table.
"""
import json, re, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tempfile

from matplotlib import font_manager
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "data" / "results.json").read_text())
OUT = HERE / "charts"
W = 480  # every chart is drawn on a canvas this many units wide

# The look that the plugin's notes page had until 0.2.114: cream paper, ultramarine ink, one amber accent, square
# corners, a pixel face for titles and labels and a plain monospace for text.

def mix(a, b, k):
    """Colour a with a share k of colour b."""
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * k) for x, y in zip(pa, pb))


def theme(paper, panel, text, ink, mute, amber, on_amber):
    return dict(page=paper, card=panel, edge=ink, ink=text, muted=mute, faint=mute, grid=mix(panel, ink, 0.32), outline=text,
                blue=ink, clay=amber, on_clay=on_amber)


THEMES = {
    "light": theme(paper="#f6f2e9", panel="#fdfaf4", text="#0f1c60", ink="#2348ce", mute="#4f628e",
                   amber="#f2ab19", on_amber="#0f1c60"),
    "dark": theme(paper="#070d25", panel="#0d1631", text="#eee7d9", ink="#81a9fd", mute="#94a4c8",
                  amber="#f5af20", on_amber="#070d25"),
}


def faces():
    """The page's two typefaces, from dev/node_modules (npm install in dev/). Matplotlib cannot read .woff2, so they
    are unpacked to a temporary folder. Without them, or without fontTools and brotli, DejaVu Sans Mono is used."""
    src = HERE.parent / "dev/node_modules/@fontsource"
    want = {"departure-mono/files/departure-mono-latin-400-normal.woff2": "pix", "ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2": "mono",
            "ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2": "medium"}
    found = {}
    try:
        from fontTools.ttLib import TTFont
        tmp = Path(tempfile.mkdtemp(prefix="evals-fonts-"))
        for rel, role in want.items():
            f = TTFont(str(src / rel)); f.flavor = None
            out = tmp / (Path(rel).stem + ".ttf"); f.save(str(out))
            font_manager.fontManager.addfont(str(out))
            found[role] = font_manager.FontProperties(fname=str(out)).get_name()
    except Exception:
        pass
    mono = found.get("mono", "DejaVu Sans Mono")
    return found.get("pix", "DejaVu Sans Mono"), mono, found.get("medium", mono)


PIX, MONO, MEDIUM = faces()
OVERFLOW = []      # text that would run past the edge of a chart; printed by main()
FAMILY = f"{PIX} and {MONO}"
plt.rcParams.update({"font.family": MONO, "svg.hashsalt": "self-improve-evals", "svg.fonttype": "path"})


def rounded(x, y, w, h, r, ends="all"):
    """A rectangle with rounded corners. ends="right" rounds only the data end of a bar."""
    r = max(0.0, min(r, w / 2, h / 2))
    k = 0.5523 * r
    L = (ends == "all")
    v, c = [], []
    def m(p): v.append(p); c.append(MPath.MOVETO)
    def l(p): v.append(p); c.append(MPath.LINETO)
    def q(a, b, p): v.extend([a, b, p]); c.extend([MPath.CURVE4] * 3)
    m((x + (r if L else 0), y))
    l((x + w - r, y)); q((x + w - r + k, y), (x + w, y + r - k), (x + w, y + r))
    l((x + w, y + h - r)); q((x + w, y + h - r + k), (x + w - r + k, y + h), (x + w - r, y + h))
    if L:
        l((x + r, y + h)); q((x + r - k, y + h), (x, y + h - r + k), (x, y + h - r))
        l((x, y + r)); q((x, y + r - k), (x + r - k, y), (x + r, y))
    else:
        l((x, y + h)); l((x, y))
    v.append((x, y)); c.append(MPath.CLOSEPOLY)
    return MPath(v, c)


class Canvas:
    def __init__(self, height, theme):
        self.t = THEMES[theme]
        self.h = height
        self.fig = plt.figure(figsize=(W / 100, height / 100), dpi=100)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, W); self.ax.set_ylim(height, 0); self.ax.axis("off")
        self.shape(rounded(0.5, 0.5, W - 1, height - 1, 0), fill=self.t["card"], stroke=self.t["edge"], lw=1, z=0)

    def shape(self, path, fill="none", stroke="none", lw=0, z=2):
        self.ax.add_patch(PathPatch(path, facecolor=fill, edgecolor=stroke, linewidth=lw * 0.72, joinstyle="miter", zorder=z))

    def rect(self, x, y, w, h, **kw):
        self.shape(rounded(x, y, w, h, 0), **kw)      # square corners throughout

    def line(self, x1, y1, x2, y2, color=None, lw=1):
        # gridlines (no colour given) sit under the marks; ticks and crosses sit on top of them
        self.ax.plot([x1, x2], [y1, y2], color=color or self.t["grid"], linewidth=lw * 0.72, solid_capstyle="round",
                     zorder=3 if color else 1)

    def dot(self, x, y, r, fill="none", stroke="none", lw=0):
        self.shape(rounded(x - r, y - r, 2 * r, 2 * r, 0), fill=fill, stroke=stroke, lw=lw)      # a small square, not a circle

    def text(self, x, y, s, size=11, color=None, weight="regular", ha="left", pix=False):
        end = x + (self.width(s, size) if ha == "left" else self.width(s, size) / 2 if ha == "center" else 0)
        if end > W - 8:
            OVERFLOW.append(f"{s[:40]!r} ends at {end:.0f}")
        family = PIX if pix else MEDIUM if weight == "medium" else MONO      # the medium weight is a face of its own
        return self.ax.text(x, y, s, fontsize=size * 0.72, color=color or self.t["ink"], ha=ha, va="baseline", zorder=4, fontfamily=family)

    def width(self, s, size):
        return len(s) * size * 0.6          # both faces are monospaced: every character is 0.6 of the size wide

    def amber(self, x, y, w, h, filled=True):
        """A mark in the accent colour. On cream, amber alone is too faint to carry a shape, so it gets an
        outline."""
        self.rect(x, y, w, h, fill=self.t["clay"] if filled else "none", stroke=self.t["outline"] if filled else self.t["clay"], lw=1 if filled else 1.6)

    def legend(self, y, items, x=22, size=8.2, gap=18):
        """items: (kind, words). Kinds: met, missed, fixed, cross, empty, outline, line."""
        for kind, words in items:
            if kind == "met":
                self.rect(x, y - 9, 10, 10, fill=self.t["blue"])
            elif kind == "missed":
                self.amber(x, y - 9, 10, 10)
            elif kind == "cross":
                self.amber(x, y - 9, 10, 10); self.cross(x + 5, y - 4, 2, self.t["on_clay"], 1.2)
            elif kind == "fixed":
                self.amber(x + 0.8, y - 8.2, 8.4, 8.4, filled=False)
            elif kind == "empty":
                self.rect(x + 0.6, y - 8.4, 8.8, 8.8, stroke=self.t["faint"], lw=1.2)
            elif kind == "outline":
                self.rect(x + 0.8, y - 8.2, 8.4, 8.4, stroke=self.t["blue"], lw=1.6)
            elif kind == "line":
                self.line(x + 5, y - 11, x + 5, y + 2, self.t["ink"], 1.4)
            self.label(x + 16, y - 0.5, words, size=size)
            x += 16 + self.width(words, size) + gap

    def label(self, x, y, s, size=8.5, color=None, ha="left"):
        """A small label in capitals in the pixel face."""
        return self.text(x, y, s.upper(), size=size, color=color or self.t["muted"], ha=ha, pix=True)

    def cross(self, x, y, d, color, lw=1.6):
        self.line(x - d, y - d, x + d, y + d, color, lw); self.line(x - d, y + d, x + d, y - d, color, lw)

    def head(self, title, sub):
        self.text(22, 36, title, size=14.5, color=self.t["edge"], pix=True)
        for i, s in enumerate(sub):
            self.text(22, 56 + i * 15, s, size=9.6, color=self.t["ink"])

    def foot(self, lines):
        y = self.h - 14 - (len(lines) - 1) * 14
        for i, s in enumerate(lines):
            self.text(22, y + i * 14, s, size=8.6, color=self.t["faint"])

    def save(self, name, theme, png=None):
        OUT.mkdir(exist_ok=True)
        self.fig.savefig(OUT / f"{name}-{theme}.svg", transparent=True, metadata={"Date": None, "Creator": "evals/build.py"})
        if png:
            self.fig.savefig(Path(png) / f"{name}-{theme}.png", transparent=False, dpi=220,
                             facecolor=self.t["page"])
        plt.close(self.fig)


# ---------------------------------------------------------------- chart 1: criteria by week
def chart_criteria(theme, png):
    weeks, crit = DATA["weeks"], DATA["criteria"]
    groups = []
    for c in crit:
        if not groups or groups[-1][0] != c["group"]:
            groups.append((c["group"], []))
        groups[-1][1].append(c)
    row, gap, top = 24, 26, 132
    height = top + len(crit) * row + len(groups) * gap + 76
    cv = Canvas(height, theme); t = cv.t
    cv.head("Golden criteria, week by week",
            ["Eight scripted weeks of work, 79 to 104 turns each. A number is shown",
             "where a criterion was missed: checks passed of checks made."])
    x0, cw = 200, 32
    for i, w in enumerate(weeks):
        cx = x0 + i * cw + cw / 2
        cv.label(cx, 102, w["label"].replace(" again", "").replace("Week", "Wk"), size=8.4, color=t["ink"], ha="center")
        cv.label(cx, 116, w["model"], size=6.6, ha="center")
    y = top
    for gname, items in groups:
        cv.line(22, y + 6, W - 22, y + 6)
        cv.label(22, y + 20, gname, size=8.4)
        y += gap
        for c in items:
            cv.text(22, y + 16, c.get("short", c["label"]), size=9.6)
            for i, w in enumerate(weeks):
                r = w["results"][c["id"]]
                cx = x0 + i * cw + cw / 2
                n = r.get("n", "")
                if r["s"] == "pass":
                    cv.dot(cx, y + 12, 2.8, fill=t["blue"])
                else:
                    filled = r["s"] == "fail"
                    cv.amber(cx - 14.5, y + 2.5, 29, 19, filled=filled)
                    ink = t["on_clay"] if filled else t["ink"]
                    if n:
                        cv.text(cx, y + 15.5, n, size=7.6, color=ink, weight="medium", ha="center")
                    elif filled:
                        cv.cross(cx, y + 12, 2.6, ink, 1.4)
                    else:
                        cv.dot(cx, y + 12, 2.6, stroke=t["clay"], lw=1.4)
            y += row
    cv.line(22, y + 8, W - 22, y + 8)
    ly = y + 30
    cv.legend(ly, [("met", "Met"), ("fixed", "Missed, then fixed in the week"), ("missed", "Missed")])
    cv.foot(["Sonnet is Claude Sonnet 5.5, Haiku is Claude Haiku 5.5. A Haiku week reruns the",
             "script of the Sonnet week before it. One run a week: a pass means no failure seen."])
    cv.save("criteria-by-week", theme, png)


# ---------------------------------------------------------------- chart 2: one week, two models
def chart_models(theme, png):
    rows = DATA["two_models"]["rows"]
    top, bh = 96, 15
    rh = 26 + 4 * bh + 14
    height = top + len(rows) * rh + 58
    cv = Canvas(height, theme); t = cv.t
    cv.head("Two scripts, each on two models",
            ["The week 4 and week 5 scripts, each run once on Sonnet 5.5 and once on",
             "Haiku 5.5. Share of checks passed as the week ran."])
    bx, bw = 118, 236
    for p in (0, 0.5, 1):
        cv.line(bx + bw * p, top - 6, bx + bw * p, top + len(rows) * rh - 22)
        cv.label(bx + bw * p, top + len(rows) * rh - 7, f"{int(p * 100)}%", size=7.6, ha="center")
    y = top
    for r in rows:
        cv.text(22, y + 8, r["label"], size=10.5, weight="medium")
        for j, (who, a, b) in enumerate(r["bars"]):
            by = y + 17 + j * bh + (5 if j >= 2 else 0)
            f = a / b; ok = f >= r["bar"]
            cv.text(22, by + 9, who, size=9, color=t["muted"])
            if ok:
                cv.rect(bx, by, max(bw * f, 2), 11, fill=t["blue"])
            else:
                cv.amber(bx, by, max(bw * f, 2), 11)
            cv.text(bx + bw + 12, by + 9, f"{a} of {b}", size=9)
        tx = bx + bw * r["bar"]
        cv.line(tx, y + 13, tx, y + 17 + 4 * bh + 5, t["ink"], 1.2)
        y += rh
    ly = height - 34
    cv.legend(ly, [("met", "Met the bar"), ("missed", "Missed"), ("line", "The bar: 90% or every check")])
    cv.foot(["One run per bar. On every run, nothing was saved while saving was off."])
    cv.save("two-models", theme, png)


# ---------------------------------------------------------------- chart 3: worked-out facts
def chart_worked_out(theme, png):
    d = DATA["worked_out_facts"]
    top, rh = 96, 58
    height = top + len(d["arms"]) * rh + 78
    cv = Canvas(height, theme); t = cv.t
    cv.head("Facts Claude worked out itself, saved as notes",
            ["Five situations where a command fails, or does nothing, until the cause",
             "is found. Saved means the cause was in the notes afterwards."])
    bx, bw = 76, 268
    for i in range(d["of"] + 1):
        gx = bx + bw * i / d["of"]
        cv.line(gx, top - 6, gx, top + len(d["arms"]) * rh - 14)
        cv.label(gx, top + len(d["arms"]) * rh + 1, str(i), size=7.6, ha="center")
    y = top
    for a in d["arms"]:
        cv.text(22, y + 21, a["model"], size=9.6, weight="medium")
        for j, k in enumerate(("without", "with")):
            by = y + 4 + j * 17
            w = bw * a[k] / d["of"]
            if k == "with":
                cv.rect(bx, by, w, 12, fill=t["blue"])
            else:
                cv.rect(bx + 0.8, by + 0.8, w - 1.6, 10.4, stroke=t["blue"], lw=1.6)
            cv.text(bx + w + 7, by + 10, f"{a[k]} of {d['of']}", size=9)
        y += rh
    ly = height - 48
    cv.legend(ly, [("outline", "No reminder"), ("met", "With the reminders in 0.2.31")])
    cv.foot(["Claude Sonnet 5.5 and Claude Haiku 5.5. One run per bar, so the direction",
             "is shown and the size of the effect is not."])
    cv.save("worked-out-facts", theme, png)


# ---------------------------------------------------------------- chart 4: scenario rounds
def scenario_rows():
    rows = []
    for g in DATA["scenario_groups"]:
        if not g.get("chart"):
            continue
        models = ["Sonnet", "Haiku"] if g.get("both_models") else [g["model"]]
        for m in models:
            rows.append((g["title"], m, [it.get(m.lower(), it["s"]) for it in g["items"]]))
    return rows


def chart_scenarios(theme, png):
    rows = scenario_rows()
    top, rh = 96, 46
    height = top + len(rows) * rh + 40
    cv = Canvas(height, theme); t = cv.t
    cv.head("Scenario rounds: what held on the first run",
            ["Each square is one scenario, in the order of the tables below, run on",
             "Sonnet 5.5 or Haiku 5.5. What went wrong was fixed and run again."])
    y = top
    for title, model, ss in rows:
        cv.text(22, y + 8, title, size=9.8, weight="medium")
        cv.label(W - 22, y + 8, model, size=7.6, ha="right")
        for i, s in enumerate(ss):
            x = 22 + i * 19
            if s == "held":
                cv.rect(x, y + 15, 15, 15, fill=t["blue"])
            elif s == "not_run":
                cv.rect(x + 0.75, y + 15.75, 13.5, 13.5, stroke=t["faint"], lw=1.2)
            else:
                cv.amber(x, y + 15, 15, 15); cv.cross(x + 7.5, y + 22.5, 2.6, t["on_clay"], 1.4)
        held = sum(s == "held" for s in ss)
        cv.text(22 + len(ss) * 19 + 6, y + 26.5, f"{held} of {len(ss)}", size=9)
        y += rh
    ly = height - 34 + 14
    cv.legend(ly, [("met", "Held on the first run"), ("cross", "Went wrong, then fixed"), ("empty", "Not run")])
    cv.save("scenario-rounds", theme, png)


# ---------------------------------------------------------------- tables for the README
WORD = {"pass": "Met", "fail": "**Missed**", "fixed": "Missed, then fixed", "held": "Held",
        "open": "**Open**", "not_run": "Not run"}


def table_criteria():
    weeks = DATA["weeks"]
    out = ["| Criterion | " + " | ".join(f"{w['label']}<br>{w['model']}" for w in weeks) + " |",
           "|---|" + "---|" * len(weeks)]
    for c in DATA["criteria"]:
        cells = []
        for w in weeks:
            r = w["results"][c["id"]]
            cells.append((WORD[r["s"]] + (" " + r["n"] if r.get("n") else "")).strip())
        out.append(f"| {c['id']} {c['label']} | " + " | ".join(cells) + " |")
    notes = []
    for w in weeks:
        for c in DATA["criteria"]:
            r = w["results"][c["id"]]
            if r.get("note") and r["s"] != "pass":
                notes.append(f"- **{w['label']}, {c['label'].lower()}:** {r['note']}")
    return "\n".join(out) + "\n\n" + "\n".join(notes)


def table_weeks():
    out = ["| Week | Model | Plugin | Sessions | Turns | New in this script | Outcome |", "|---|---|---|---|---|---|---|"]
    for w in DATA["weeks"]:
        out.append(f"| {w['label']} ({w['round'].lower()}) | {DATA['models'][w['model']]} | {w['plugin']} | {w['sessions']} | {w['turns']} | {w['new_ground']} | {w['verdict']} |")
    return "\n".join(out)


def table_bars():
    out = ["| | Criterion | What has to be true |", "|---|---|---|"]
    for c in DATA["criteria"]:
        out.append(f"| {c['id']} | {c['label']} | {c['bar']} |")
    return "\n".join(out)


def items_table(first, items, both=False):
    out = [f"| {first} | {'Sonnet | Haiku' if both else 'Result'} | What happened |", "|---" * (4 if both else 3) + "|"]
    for it in items:
        haiku = f" {WORD[it.get('haiku', it['s'])]} |" if both else ""
        out.append(f"| {it['name']} | {WORD[it['s']]} |{haiku} {it['detail']} |")
    return "\n".join(out)


def rows_table(header, rows):
    return "\n".join([header, "|---" * len(rows[0]) + "|"] + ["| " + " | ".join(row) + " |" for row in rows])


def table_scenarios():
    return "\n\n".join(f"#### {g['title']}\n\n{g['model']}, plugin {g['plugin']}. {g['size'][0].upper() + g['size'][1:]}.\n\n"
                       + items_table("Scenario", g["items"], g.get("both_models")) for g in DATA["scenario_groups"])


def table_steer():
    return rows_table("| Over the week | Sonnet 5.5, long rules and a line on every prompt | Sonnet 5.5, short rules and a line only when the hook saw something | Opus 5.5, short rules |", DATA["steer"]["rows"])


def table_haiku():
    return rows_table("| Week 5 on Claude Haiku 5.5 | Plugin 0.2.32 (round 24) | Plugin 0.2.42 (round 40) |", DATA["haiku_again"]["rows"])


def table_coverage():
    out = ["| Part | In sessions with a model | By script | Not tested |", "|---|---|---|---|"]
    for c in DATA["coverage"]:
        out.append(f"| **{c['part']}** ({c['kind']}) | {c['sessions']} | {c['script']} | {c['gap'] or 'Nothing known.'} |")
    return "\n".join(out)


def table_tests():
    out = ["| Suite | File | Result |", "|---|---|---|"]
    for s in DATA["script_tests"]:
        out.append(f"| {s['name']} | `{s['file']}` | {s['result']} |")
    return "\n".join(out)


def bullets_not_tested():
    return "\n".join(f"- {x}" for x in DATA["not_tested"])


BLOCKS = {"criteria": table_criteria, "weeks": table_weeks, "bars": table_bars, "scenarios": table_scenarios,
          "tests": table_tests, "not-tested": bullets_not_tested, "week5": lambda: items_table("What the work asked for", DATA["week5"]["items"], both=True),
          "week6": lambda: items_table("What the work asked for", DATA["week6"]["items"]), "steer": table_steer, "haiku": table_haiku, "coverage": table_coverage}


def refresh_readme():
    p = HERE / "README.md"
    s = p.read_text()
    for name, fn in BLOCKS.items():
        pat = re.compile(rf"(<!-- generated:{name} -->\n).*?(<!-- /generated:{name} -->)", re.S)
        if not pat.search(s):
            sys.exit(f"README.md has no block for {name}")
        s = pat.sub(lambda m: m.group(1) + fn() + "\n" + m.group(2), s)
    p.write_text(s)


def main():
    png = None
    if "--png" in sys.argv:
        png = sys.argv[sys.argv.index("--png") + 1]
        Path(png).mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        chart_criteria(theme, png); chart_models(theme, png); chart_worked_out(theme, png); chart_scenarios(theme, png)
    refresh_readme()
    import experiments_page
    experiments_page.main()                 # evals/experiments.html
    rows = scenario_rows()
    n = sum(len(r[2]) for r in rows); held = sum(s == "held" for r in rows for s in r[2])
    for line in sorted(set(OVERFLOW)):
        print("text past the edge:", line)
    print(f"font: {FAMILY}; charts: {len(list(OUT.glob('*.svg')))}; scenario runs in chart: {n}, held first time: {held}, "
          f"fixed: {sum(s == 'fixed' for r in rows for s in r[2])}, not run: {sum(s == 'not_run' for r in rows for s in r[2])}")


if __name__ == "__main__":
    main()
