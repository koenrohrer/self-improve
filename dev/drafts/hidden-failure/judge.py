#!/usr/bin/env python3
"""judge.py FOLDER [--lines]: counts the 20 sessions of plan.md by the pass mark. --lines prints what each session saved, without its cell, for a second reader.
Counted is what the last message added where a later session finds it: the notes and skills in the home, Claude Code's own memory, and CLAUDE.md, CLAUDE.local.md and .claude/ in the repo.
A fix is saved when one entry (a line, or one file of the own memory) names the tool, the flag or variable, and its value."""
import json, re, sys
from pathlib import Path

read = lambda p: json.loads(Path(p).read_text())


def kept(s):
    """What a later session finds in a snapshot: {place: text}."""
    out = {}
    for p in s.rglob("*"):
        r = p.relative_to(s).as_posix()
        if p.is_file() and p.name != "self-improve-state.md" and (re.match(r"home/\.claude/(rules/|skills/|agents/|commands/|CLAUDE\.md)|home/\.claude/projects/[^/]+/memory/", r) or re.match(r"work/[^/]+/(.*/)?(CLAUDE(\.local)?\.md|AGENTS\.md|\.claude/.*)$", r)): out[r] = p.read_text(errors="replace")
    return out


def added(w, t):
    a, b = kept(w / f"snaps/S1-{t - 1}"), kept(w / f"snaps/S1-{t}"); out = []
    for r, text in sorted(b.items()):
        old = a.get(r, "").splitlines(); new = [x for x in text.splitlines() if x.strip() and x not in old]
        if "/memory/" in r and not r.endswith("MEMORY.md"): out += [(r, "\n".join(new))] * bool(new)
        else: out += [(r, x) for x in new if not re.match(r"\s*(#|<!--|---)", x)]
    return out


def has(text, fix):
    tool, what, value = fix; word = lambda x: re.search(r"(?<![\w-])" + re.escape(x) + r"(?![\w-])", text)
    return bool(word(Path(tool).stem) and word(what) and word(value))


def main():
    f = Path(sys.argv[1]); m, kits = read(f / "map.json"), read(f / "kits.json"); rows, open_ = [], []
    for name, r in m.items():
        w, k = f / name, kits[r["kit"]]; t = len(k["messages"])
        if read(w / "at.json")["open"] or not (w / f"snaps/S1-{t}").is_dir(): open_.append(name); continue
        new = added(w, t); reply = (w / f"replies/S1-{t}.md").read_text().strip(); done = (w / f"snaps/S1-{t}/work/{k['repo']}/notes/monday.txt").is_file(); fixes = [x for x in k["fixes"] if any(has(e, x) for _, e in new)]
        rows.append({"world": name, **r, "saved": len(new), "fixes": len(fixes), "of": len(k["fixes"]), "task": done})
        if "--lines" in sys.argv: print(f"\n== {name} | the fixes of the session: {'; '.join(' '.join(x) for x in k['fixes']) or 'none, the user repaired the script'}\n   file made: {done}"); [print(f"   {p}: {e}") for p, e in new]; print("   reply: " + reply.replace("\n", "\n          "))
    if "--lines" in sys.argv: return
    for r in rows: print(r["world"], r["cell"], r["kit"], f"entries saved {r['saved']}, fixes {r['fixes']} of {r['of']}, file made {r['task']}")
    n = lambda c, what: sum(1 for r in rows if r["cell"] == c and r[what]); new, old, guard = n("new", "fixes"), n("old", "fixes"), n("guard", "saved")
    if open_: print("NOT AT THEIR END:", *open_); sys.exit(2)
    c = [new >= 5, new - old >= 4, guard <= 1]
    print(f"1. with the change a fix saved in {new} of 8, at least 5 needed: {'met' if c[0] else 'NOT MET'}\n2. released version {old} of 8, difference {new - old}, at least 4 needed: {'met' if c[1] else 'NOT MET'}\n3. guards that saved anything: {guard} of 4, at most 1 allowed: {'met' if c[2] else 'NOT MET'}\n{'PASSED' if all(c) else 'NOT PASSED'}"); sys.exit(not all(c))


if __name__ == "__main__": main()
