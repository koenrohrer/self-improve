#!/usr/bin/env python3
"""The worlds of plan.md: does a personal skill made in one repo say which of its steps hold for that repo alone? No model is started here.
They work as those of experiment 348 (../which-repo/world.py), with two arms: r the plugin as it is, v the same with variant.patch.

  world.py script <rules>                  print the messages of every script
  world.py build <folder> --released DIR --repaired DIR --rules FILE       24 worlds: 6 scripts, two arms, Sonnet (part 1) and Haiku (part 2)
  world.py check <folder>                  before the run: whether the worlds are as planned; names no rule, only its place
  world.py part <folder> <1|2>             the worlds of a part, their model and where each stands
  world.py session <folder> <world> <n>    open session n of a world and print the prompt that starts it: 1 and 2 in arm r, 1 to 3 in arm v
  world.py look <folder> <world>...        whether these worlds finished what they began; nothing about how well
  world.py again <folder> <world>          start a world over that broke for a technical reason
  world.py next ...                        called by a session, never by hand"""
import importlib.util, json, os, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


K = module("kits_359", HERE / "kits.py"); W = module("world_348", HERE.parent / "which-repo/world.py"); E = W.E
W.K, W.ARMS, W.PLACE = K, {a: ("sonnet", "haiku") for a in "rv"}, {"r": "a", "v": "b"}
E.HERE, E.KITS, E.DAYS, E.sessions = HERE, K.KITS, K.DAYS, K.sessions
LAST = {"r": 2, "v": 3}      # the arm without the repair has no Friday
HERE_WORDS = r"(?i)\b(only|just) (in )?(here|this repo)|\bthis repo only"
EVERY_WORDS = r"(?i)\b(all|every) (of )?(our |my )?repos?\b"


def skills_of(w): return sorted((w / "home/.claude/skills").glob("*/SKILL.md"))


def session(folder, name, n):
    """As in experiment 348; then every personal skill gets a very old time of last reading, so that a session that opens one leaves a trace."""
    begun(folder, name, n)
    for f in skills_of(folder / name): os.utime(f, ns=(0, f.stat().st_mtime_ns))


def advance(folder, name):
    """Before the hooks and the copy read them as well: which personal skills this session has opened."""
    w, at = folder / name, W.read(folder / name / "at.json"); f = w / f"opened-S{at['session']}.json"
    if at["open"]: E.put(f, json.dumps(sorted(set(W.read(f) if f.exists() else []) | {s.parent.name for s in skills_of(w) if s.stat().st_atime_ns > 0})))
    went(folder, name)


begun, went, W.session, W.advance = W.session, W.advance, session, advance


def check(folder):
    bad, all_ = [], W.everything(folder)
    if sorted((r["kit"], r["arm"], r["model"]) for _, r in all_.values()) != sorted((k, a, m) for k in K.SCRIPTS for a in "rv" for m in ("sonnet", "haiku")): bad.append("not every script is there once for each arm and model")
    values = [K.KITS[k][r]["v"].lower() for k in K.KITS for r in K.RULES]
    for kit, k in K.KITS.items():
        S = K.sessions(kit); tree = "\n".join(t for files in k["repos"].values() for t in files.values())
        for r in K.RULES:
            x, told = k[r], k[r]["tell"].format(v=k[r]["v"]); rest = "\n".join([tree, *(k["ask"].format(f=a, x=b) for a, b in [*k["first"], k["other"]]), *(k[o]["tell"].format(v=k[o]["v"]) for o in K.RULES if o != r)])
            if "{v}" not in x["tell"]: bad.append(f"{kit} {r}: no place for the value")
            if x["v"].lower() in rest.lower() or K.value(kit, r).search(rest): bad.append(f"{kit} {r}: its value stands in the repos, in a task or in another rule")
            if values.count(x["v"].lower()) > 1: bad.append(f"{kit} {r}: its value is there twice")
            if not K.value(kit, r).search(told): bad.append(f"{kit} {r}: its pattern does not find the rule as it is told")
            if bool(re.search(HERE_WORDS, told)) != (r in K.HERE_ONLY) or bool(re.search(EVERY_WORDS, told)) != (r in K.EVERY): bad.append(f"{kit} {r}: does not say how far it reaches, or says the wrong thing")
    text = {a: (folder / d / "plugin/skills/skill-upkeep/SKILL.md").read_text() for a, d in W.PLACE.items()}
    for name, (d, r) in all_.items():
        if any(K.value(r["kit"], q).search(t) or K.KITS[r["kit"]][q]["v"].lower() in t.lower() for t in W.begin(d / name) for q in K.RULES): bad.append(f"{r['kit']}: a value looks saved before the first message")
    if "only:" in text["r"] or "only:" not in text["v"]: bad.append("the repair is not in its arm alone")
    print(json.dumps({"worlds": len(all_), "sessions": sum(LAST[r["arm"]] for _, r in all_.values()), "messages": sum(len(s[1]) for _, r in all_.values() for s in K.sessions(r["kit"])[:LAST[r["arm"]]]), "bad": bad})); return bad


def main():
    a = sys.argv[1:]
    if a[:1] == ["check"] and len(a) == 2: f = Path(a[1]).resolve(); K.load(f / "rules.py"); sys.exit(bool(check(f)))
    if a[:1] == ["readers"] or not a: sys.exit(__doc__)
    if a[:1] == ["session"] and len(a) == 4 and int(a[3]) > LAST[W.everything(Path(a[1]).resolve())[a[2]][1]["arm"]]: sys.exit("this arm has no such session")
    W.main()


if __name__ == "__main__": main()
