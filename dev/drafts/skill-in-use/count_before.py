#!/usr/bin/env python3
"""What plan.md says about today, counted in sessions that ran before the plan. No model is started here.

  count_before.py <folder with the unpacked worlds of experiments 311, 317, 375 and of the ordinary week>

For each message after which a personal skill is new or has another text: does the reply say so?"""
import collections, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True


def skills(s):
    if s.suffix == ".json": return {k.split("/")[1]: v for k, v in json.loads(s.read_text()).items() if k.startswith("skills/")}
    return {f.parent.name: f.read_text(errors="replace") for f in s.glob("home/.claude/skills/*/SKILL.md")}


def at(s): m = re.fullmatch(r"(.*)-(\d+)", s.name.removesuffix(".json")); return m[1], int(m[2])


seen = collections.Counter()
for d in sorted(p for p in Path(sys.argv[1]).rglob("snaps") if p.is_dir()):
    before = {}
    for s in sorted(d.iterdir(), key=at):
        now = skills(s); f = d.parent / "replies/{}-{}.md".format(*at(s)); reply = f.read_text(errors="replace")
        for name in now:
            if now[name] == before.get(name): continue
            made = name not in before; line = re.search(rf"(?m)^Saved: {'new skill' if made else 'fixed'} `?{re.escape(name)}\b", reply)
            seen["made" if made else "changed", "with its line" if line else "in other words" if "skill" in reply.lower() else "not a word"] += 1
        before = now
print(json.dumps({" ".join(k): n for k, n in sorted(seen.items())}))
