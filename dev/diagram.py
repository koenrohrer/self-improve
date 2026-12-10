#!/usr/bin/env python3
"""Draws the "how it learns" diagram of the README, in the style of the eval charts.

    python3 dev/diagram.py [--png DIR]     # writes assets/how-it-learns-light.svg and -dark.svg
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import build as charts  # noqa: E402  (the canvas and the palette of the eval charts)

ROWS = [
    ("What you tell it",
     ("You say", ["\"no production deploys", "on Fridays after 14:00\""]),
     ("Claude saves a note", ["one line in", "azure-pipelines.md"]),
     ("Next session", ["a Friday 15:00 deploy", "is held back"])),
    ("What it works out",
     ("A command fails", ["Claude finds the cause:", "the export has a BOM"]),
     ("Claude saves a note", ["the cause, plus a", "command that proves it"]),
     ("Next time", ["no detour: the fix", "is already known"])),
    ("What you ask for twice",
     ("The same routine", ["\"write the postmortem\"", "in two sessions"]),
     ("Claude saves a skill", ["the steps, with the", "corrections you made"]),
     ("Third time", ["one request, done", "the same way"])),
]


def draw(theme, png=None):
    top, rh, bw, bh, gap = 92, 112, 132, 66, 20
    height = top + len(ROWS) * rh + 30
    cv = charts.Canvas(height, theme); t = cv.t
    cv.head("How self-improve learns", ["Three things are kept between sessions. Each is a plain file in your",
                                        "own profile; nothing is written into a repo that git would show."])
    y = top
    for label, *steps in ROWS:
        cv.text(22, y + 10, label, size=10.5, weight="medium")
        for i, (head, lines) in enumerate(steps):
            x = 22 + i * (bw + gap)
            saved = i == 1
            cv.rect(x, y + 20, bw, bh, 7, fill=t["card"], stroke=t["blue"] if saved else t["grid"], lw=1.6 if saved else 1.2)
            cv.text(x + 10, y + 39, head, size=9.5, weight="medium")
            for k, s in enumerate(lines):
                cv.text(x + 10, y + 55 + k * 13.5, s, size=9, color=t["muted"])
            if i < 2:
                ax, ay = x + bw + 3, y + 20 + bh / 2
                cv.line(ax, ay, ax + gap - 7, ay, t["faint"], 1.3)
                cv.line(ax + gap - 11, ay - 3.5, ax + gap - 7, ay, t["faint"], 1.3)
                cv.line(ax + gap - 11, ay + 3.5, ax + gap - 7, ay, t["faint"], 1.3)
        y += rh
    cv.foot(["Every save is reported in one line that starts with \"Saved:\", and can be undone."])
    out = ROOT / "assets"; out.mkdir(exist_ok=True)
    cv.fig.savefig(out / f"how-it-learns-{theme}.svg", transparent=True, metadata={"Date": None, "Creator": "dev/diagram.py"})
    if png:
        cv.fig.savefig(Path(png) / f"how-it-learns-{theme}.png", dpi=220, transparent=(theme == "light"), facecolor="#0d1117" if theme == "dark" else "none")
    charts.plt.close(cv.fig)


if __name__ == "__main__":
    png = sys.argv[sys.argv.index("--png") + 1] if "--png" in sys.argv else None
    for theme in charts.THEMES:
        draw(theme, png)
    print("wrote assets/how-it-learns-light.svg and -dark.svg")
