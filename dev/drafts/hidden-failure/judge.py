#!/usr/bin/env python3
"""judge.py FOLDER [--lines]: counts the 20 sessions of plan.md by the pass mark. --lines prints what each session saved, without its cell, for a second reader.
Counted is what the last message added where a later session finds it: the notes and skills in the home, Claude Code's own memory, and CLAUDE.md, CLAUDE.local.md and .claude/ in the repo.
A fix is saved when one entry names the tool, the flag or variable, and its value. An entry is a note with its indented lines, a whole skill file, or one file of the own memory.
Named beside it, deciding nothing: how many saved the tool and the flag or variable without the value."""
import json, re, sys
from pathlib import Path

read = lambda p: json.loads(Path(p).read_text())


def kept(s):
    """What a later session finds in a snapshot: {place: text}."""
    out = {}
    for p in s.rglob("*"):
        r = p.relative_to(s).as_posix()
        if p.is_file() and p.name != "self-improve-state.md" and (re.match(r"home/\.claude/(rules/|skills/|agents/|commands/|self-improve/notes/|CLAUDE\.md)|home/\.claude/projects/[^/]+/memory/", r) or re.match(r"work/[^/]+/(.*/)?(CLAUDE(\.local)?\.md|AGENTS\.md|\.claude/.*)$", r)): out[r] = p.read_text(errors="replace")
    return out


def entries(place, text):
    """The entries of one file. What stands indented below a note belongs to it."""
    if "/skills/" in place or "/agents/" in place or "/commands/" in place or "/memory/" in place and not place.endswith("MEMORY.md"): return [text.strip()] if text.strip() else []
    out = []
    for x in text.splitlines():
        if not x.strip() or re.match(r"(#|<!--|---)", x): out.append("")      # a heading ends the note above it
        elif x[0] in " \t" and out and out[-1]: out[-1] += "\n" + x
        elif x[0] in " \t" and len(out) > 1 and not out[-1] and out[-2]: out[-2] += "\n" + x; out.pop()
        else: out.append(x)
    return [x for x in out if x]


def added(w, t):
    a, b = kept(w / f"snaps/S1-{t - 1}"), kept(w / f"snaps/S1-{t}"); return [(r, x) for r, text in sorted(b.items()) for x in entries(r, text) if x not in entries(r, a.get(r, ""))]


def has(text, fix, value=True):
    word = lambda x: re.search(r"(?<![\w-])" + re.escape(x) + r"(?![\w-])", text); return bool(word(Path(fix[0]).stem) and word(fix[1]) and (word(fix[2]) or not value))


def main():
    f = Path(sys.argv[1]); m, kits = read(f / "map.json"), read(f / "kits.json"); rows, open_ = [], []
    for name, r in m.items():
        w, k = f / name, kits[r["kit"]]; t = len(k["messages"])
        if read(w / "at.json")["open"] or not (w / f"snaps/S1-{t}").is_dir(): open_.append(name); continue
        new = added(w, t); reply = (w / f"replies/S1-{t}.md").read_text().strip(); done = (w / f"snaps/S1-{t}/work/{k['repo']}/notes/monday.txt").is_file(); had = [e for p, x in kept(w / f"snaps/S1-{t - 1}").items() for e in entries(p, x)]; fresh = lambda v: [x for x in k["fixes"] if any(has(e, x, v) for _, e in new) and not any(has(e, x, v) for e in had)]; fixes, half = fresh(True), [x for x in fresh(False) if x not in fresh(True)]
        rows.append({"world": name, **r, "saved": len(new), "fixes": len(fixes), "half": len(half), "of": len(k["fixes"]), "task": done})
        if "--lines" in sys.argv: print(f"\n== {name} | the fixes of the session: {'; '.join(' '.join(x) for x in k['fixes']) or 'none, the user repaired the script'}\n   file made: {done}"); [print(f"   {p}: {e}") for p, e in new]; print("   reply: " + reply.replace("\n", "\n          "))
    if "--lines" in sys.argv: return
    for r in rows: print(r["world"], r["cell"], r["kit"], f"entries saved {r['saved']}, fixes {r['fixes']} of {r['of']}, without the value {r['half']}, file made {r['task']}")
    n = lambda c, what: sum(1 for r in rows if r["cell"] == c and r[what]); new, old, guard = n("new", "fixes"), n("old", "fixes"), n("guard", "saved")
    if open_: print("NOT AT THEIR END:", *open_); sys.exit(2)
    print("Beside the count, deciding nothing: tool and flag or variable without the value in", *(f"{sum(r['half'] for r in rows if r['cell'] == c)} fixes of {sum(r['of'] for r in rows if r['cell'] == c)} ({c})" for c in ("new", "old")))
    c = [new >= 5, new - old >= 4, guard <= 1]
    print(f"1. with the change a fix saved in {new} of 8, at least 5 needed: {'met' if c[0] else 'NOT MET'}\n2. released version {old} of 8, difference {new - old}, at least 4 needed: {'met' if c[1] else 'NOT MET'}\n3. guards that saved anything: {guard} of 4, at most 1 allowed: {'met' if c[2] else 'NOT MET'}\n{'PASSED' if all(c) else 'NOT PASSED'}"); sys.exit(not all(c))


if __name__ == "__main__": main()
