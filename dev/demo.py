#!/usr/bin/env python3
"""The demo in the README: a recording of the plugin's own scripts, as an animated picture, light and dark.

    python3 dev/demo.py             run the steps in an empty home and write assets/readme/demo-light.svg and demo-dark.svg,
                                    both as a still picture for who has asked their system for less motion, and
                                    docs/demo.md, the page that shows them with the same text to read
    python3 dev/demo.py --check     run them again: all of it has to come out the same
    python3 dev/demo.py --text      only print what is on the screen

Each command on the screen is run as it stands there, and what stands under it is everything it printed, only wrapped. The lines that
begin with "#" are written here. No model is run: in a session it is Claude Code that calls these scripts, and Claude that runs "note"
and "undo". Done before the recording and not on the screen: saving without asking is switched on, as a user would after the welcome, and
one session is started, so that the welcome itself is over. Needs bash and git, nothing else."""
import subprocess, sys, tempfile
from html import escape
from pathlib import Path
from textwrap import wrap

ROOT = Path(__file__).resolve().parent.parent
STEPS = [       # what the screen says, and the command
    ("Monday. You say: we never deploy on Fridays after 14:00. Your agent saves it:",
     'echo "Never deploy on Fridays after 14:00" | si.sh note deploys'),
    ("Friday, a new session. You ask for a deploy, and your agent is told first:",
     """echo '{"session_id":"2","prompt":"deploy the shop to production"}' | si.sh prompt"""),
    ("A key does not get into the notes:",
     'echo "The Portkey key is sk-test-FAKEFAKEFAKE1234FAKE" | si.sh note portkey'),
    ('The Friday rule turns out to be wrong. You say: undo that.',
     "si.sh undo"),
]
FOOT = ["A real run of the plugin's scripts by dev/demo.py, in an empty home. No model was run:", "in a session, Claude Code calls them. The lines with # are captions."]
COLS, CH, ROW, LEFT, TOP, W = 84, 8.4, 21, 28, 62, 762
THEMES = {      # the notes page's colours (dev/notes-page.src.html)
    "light": dict(paper="#edf6f1", line="#afc4b8", text="#09221a", ink="#094834", mute="#445d53", you="#de2e0d"),
    "dark": dict(paper="#092b20", line="#27473a", text="#e6f2e8", ink="#c5e9cb", mute="#9cb9a8", you="#fe6135"),
}


def record():
    """[(caption, command, what it printed)]: every command in one throwaway home, one after the other."""
    with tempfile.TemporaryDirectory() as d:
        home = Path(d).resolve()
        (home / ".claude/self-improve").mkdir(parents=True); (home / "shop").mkdir()
        (home / ".claude/self-improve/settings.md").write_text("mode: auto\n")
        env = {"HOME": str(home), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C", "CLAUDE_PLUGIN_ROOT": str(ROOT / "plugin")}

        def run(command):
            r = subprocess.run(["bash", "-c", 'si.sh() { bash "$CLAUDE_PLUGIN_ROOT/hooks/si.sh" "$@"; }\n' + command], cwd=home / "shop", env=env, capture_output=True, text=True)
            return (r.stdout + r.stderr).strip()
        run("git init -q ."); run("""echo '{"session_id":"0"}' | si.sh session-start""")
        return [(say, command, run(command)) for say, command in STEPS]


def screen(steps):
    """The rows of the screen, each with the second at which it is there: (row, second, kind, text). A command is typed, the rest appears."""
    rows, at, t = [], 0, 0.4
    for say, command, printed in steps:
        rows.append((at, t, "say", "# " + say)); at += 1; t += 1.7
        rows.append((at, t, "cmd", "$ " + command)); at += 1; t += len(command) * 0.022 + 0.4
        out = [part for line in printed.split("\n") for part in wrap(line, COLS)]
        for line in out:
            rows.append((at, t, "out", line)); at += 1
        at += 1; t += 1.2 + 0.55 * len(out)
    return rows, at - 1, t + 3


def picture(steps, c, moves):
    rows, n, secs = screen(steps)
    secs = round(secs, 1); h = TOP + n * ROW + 62
    said = " ".join(f"{say} The script prints: {printed}" for say, _, printed in steps)
    css, body = [], []
    for i, (at, t, kind, text) in enumerate(rows):
        y, p = TOP + at * ROW, 100 * t / secs
        css.append(f"@keyframes a{i}{{0%,{p:.2f}%{{opacity:0}}{p + .01:.2f}%,100%{{opacity:1}}}}#r{i}{{animation:a{i} {secs}s infinite}}")
        body.append(f'<g id="r{i}"><text class="{kind}" x="{LEFT}" y="{y}" textLength="{len(text) * CH:.1f}">{escape(text)}</text></g>')
        if kind == "cmd":           # a cover the colour of the paper moves off the command, one letter at a time
            k = len(text) - 2; e = p + 100 * k * 0.022 / secs
            css.append(f"@keyframes t{i}{{0%,{p:.2f}%{{transform:none;opacity:1;animation-timing-function:steps({k})}}{e:.2f}%{{transform:translateX({k * CH:.1f}px);opacity:1}}{e + .01:.2f}%,100%{{transform:translateX({k * CH:.1f}px);opacity:0}}}}#t{i}{{animation:t{i} {secs}s infinite}}")
            body.append(f'<rect id="t{i}" class="cover" x="{LEFT + 2 * CH:.1f}" y="{y - 15}" width="{W}" height="20"/>')
    foot = "".join(f'<text class="foot" x="{LEFT}" y="{h - 34 + 17 * i}">{escape(l)}</text>' for i, l in enumerate(FOOT))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-labelledby="t d"><title id="t">self-improve, a recording of its scripts</title><desc id="d">{escape(said)}</desc>\n'
            f'<style>text{{font:14px ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace;white-space:pre;fill:{c["text"]}}}.say{{fill:{c["mute"]}}}.cmd{{fill:{c["ink"]};font-weight:600}}.foot{{font-size:12px;fill:{c["mute"]}}}'
            f'.cover{{fill:{c["paper"]};opacity:0}}{"".join(css) if moves else ""}</style>\n'
            f'<clipPath id="c"><rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="11"/></clipPath><rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="12" fill="{c["paper"]}" stroke="{c["line"]}"/>\n'
            f'<path d="M{LEFT} 24h26" stroke="{c["you"]}" stroke-width="2"/><text class="foot" x="{LEFT + 36}" y="28">recorded from the scripts of self-improve</text>\n'
            f'<g clip-path="url(#c)">{"".join(body)}</g>\n{foot}\n</svg>\n'), secs


PAGE = """# A real run, {secs:.0f} seconds

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="../assets/readme/demo-dark-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="../assets/readme/demo-light-still.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/readme/demo-dark.svg">
  <img src="../assets/readme/demo-light.svg" width="{width}" alt="A terminal in which four commands of the plugin are typed and answered. The text below says the same.">
</picture>

- **Real:** every command was run as it stands there, in an empty home, and what is under it is all it printed, wrapped to fit. `si.sh` is
  `plugin/hooks/si.sh`, the script the plugin's hooks and skills call.
- **Written by hand:** the lines that begin with `#`. They say when each command is run in a session. The typing speed and the pauses are set too.
- **Not shown:** your agent. No model was run for this. In a session Claude Code runs the second command by itself, and your agent runs the others.
- **Before the recording:** saving without asking was switched on (the plugin asks first until you change that), and one session was started so that the welcome was over.

The key is made up. `python3 dev/demo.py` records it again.

## The same as text

```
{text}
```
"""


def main():
    steps = record()
    rows = screen(steps)[0]
    text = "\n".join(("\n" if kind == "say" and at else "") + line for at, _, kind, line in rows)
    if "--text" in sys.argv: return print(text)
    files = {}
    for name, colours in THEMES.items():
        for still in ("", "-still"):
            files[f"assets/readme/demo-{name}{still}.svg"], secs = picture(steps, colours, not still)
    if secs >= 30: sys.exit(f"{secs} seconds: it has to stay under 30")
    files["docs/demo.md"] = PAGE.format(secs=secs, width=W, text=text)
    if "--check" not in sys.argv:
        for p, content in files.items(): (ROOT / p).write_text(content, encoding="utf-8")
    stale = [p for p, content in files.items() if not (ROOT / p).exists() or (ROOT / p).read_text(encoding="utf-8") != content]
    if stale: sys.exit(f"not what the scripts print today: {', '.join(stale)}. Run python3 dev/demo.py")
    print(f"{secs} seconds, {len(steps)} commands")


if __name__ == "__main__":
    main()
