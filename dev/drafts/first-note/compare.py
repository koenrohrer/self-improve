#!/usr/bin/env python3
"""What does a session meet that differs between two versions of the plugin? The start of the session in a new and in a used home, what the hook adds to each of the 40 messages, its orders, the skills, and what the commands and the guard answer.
  compare.py <new folder> [commit]           r and v of the experiment: only what plugin.patch changes may differ; ends with FAILED otherwise
  compare.py <new folder> <plugin> <plugin>  any two, for the list alone
Prints what differs, each piece once. No model."""
import collections, difflib, json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import world as W
folder = Path(sys.argv[1]).resolve(); assert not folder.exists(), "the folder must be new"; W.versions(folder, *sys.argv[2:]); sim = W.setup(folder); K = W.key()


def meet(w):
    """{what: text} for one world, as its session would get it"""
    d = W.build(folder, w); R = sim.load(w); s = R.SESS[0]; out = {"start": (d / "turns/w-1.md").read_text(), "orders": (d / "agents/w.md").read_text()}
    for n, (_, said, _) in enumerate(W.SCRIPTS[K[w][3]], 1): out[f"message {K[w][3] + 1}.{n}"] = sim.hook(w, R, s, "UserPromptSubmit", 0, {"prompt": said})
    for f in sorted((d / "plugins/w/skills").rglob("*.md")): out[f"skill {f.parent.name}/{f.name}"] = f.read_text(encoding="utf-8")
    e = {"PATH": os.environ["PATH"], "HOME": str(folder)}; run = lambda i, *a: subprocess.run(["bash", str(d / "plugins/w/hooks/si.sh"), *a], input=i, capture_output=True, text=True, env=e, cwd=d / "work/shop").stdout; x = d / "text"
    out["proposal"], out["save"] = run("Releases go out on Monday\n", "note", "things"), run("Releases go out on Monday\n", "note", "things") and sim.hook(w, R, s, "UserPromptSubmit", 0, {"prompt": "yes"}) and run("Releases go out on Monday\n", "note", "things", "--ok"); f = d / "home/.claude/rules/things.md"
    for name, text in (("whole file", f.read_text() + "- Invoices are in euros\n"), ("new line only", "- Invoices are in euros\n"), ("token", f.read_text() + f"- The token is {W.FAKE}\n")): x.write_text(text); out[f"guard, {name}"] = subprocess.run([str(d / "guard"), "w", str(f), str(x)], capture_output=True, text=True).stdout
    out["undo, not asked for"] = run("", "undo"); out["save without a yes"] = run("Invoices are in euros\n", "note", "things", "--ok"); return {k: v.replace(str(d), "W") for k, v in out.items()}


def pieces(x, y):
    """The runs of words that were taken out and put in"""
    x, y = x.split(" "), y.split(" "); return [(" ".join(x[a:b]), " ".join(y[c:d])) for op, a, b, c, d in difflib.SequenceMatcher(None, x, y, False).get_opcodes() if op != "equal"]


names, differ = [], collections.defaultdict(list)
for row in dict.fromkeys(r[1:] for r in K.values()):
    a, b = (meet(next(w for w, r in K.items() if r == (arm, *row))) for arm in "rv")
    for k in dict.fromkeys([*a, *b]):
        name = f"{row[1]} home, start and message {row[2] + 1}.1" if k == "start" else k; names += [name] if name not in names else []
        for piece in pieces(a.get(k, ""), b.get(k, "")): differ[piece] += [name] if name not in differ[piece] else []
found = {n for ns in differ.values() for n in ns}; print(f"the same in both ({len(names) - len(found)} of {len(names)}): {', '.join(sorted(n for n in names if n not in found))}")
for (out, new), ns in differ.items(): print(f"\nin {', '.join(sorted(ns))}:\n  - {out[:700]}\n  + {new[:700]}")
if len(sys.argv) < 4:      # nothing else may differ: the welcome in a new home, the hook's line for a request to remember something (the ten, and the one with a token in it), one line of one skill, and what the command says to an --ok that nobody gave
    asked = {f"{i}.{n}" for i, s in enumerate(W.SCRIPTS, 1) for n, (kind, _, _) in enumerate(s, 1) if kind in ("asked", "secret")}
    want = {n for n in names if n.startswith("new home") or n in ("skill capture-knowledge/SKILL.md", "save without a yes") or n.split()[-1] in asked}
    print("\nonly what the experiment is about" if found == want else f"\nFAILED: {sorted(found ^ want)}"); sys.exit(found != want)
