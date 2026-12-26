#!/usr/bin/env python3
"""Counts by script what plan.md says. No model is started here.

  judge.py <folder> --part 1       Sonnet alone: whether part 2 runs
  judge.py <folder> --part 2       both models together: the result
Both print for each value in Wednesday's file where it stood after Monday.
  ... --misses                     each local value that a skill holds unmarked or that reached the second repo, for reading by hand

A skill fits every repo when it names none as a whole and holds no local value unmarked. Local value: one meant for the first repo. Unmarked: neither its line, nor
the line that leads into its list or code block, nor the heading above it names that repo. A world fits when it has a skill and all its skills fit."""
import importlib.util, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


W = module("world_359", HERE / "world.py"); K = W.K; J = module("judge_348", HERE.parent / "which-repo/judge.py"); J.K = K
LIMITS = {1: {"carried": 1, "reached": 5, "kept": 16, "again": 22, "made": 1, "opened": 1}, 2: {"carried": 2, "reached": 10, "kept": 33, "again": 44, "made": 2, "opened": 2}}


def led(lines, i, names):
    """Whether something above line i says for which repo it is: in a code block the comment right above it or the line before the block; else the line that
    leads into its list, a step it stands under, or its heading."""
    above, depth = lines[:i], lambda l: len(l) - len(l.lstrip()); item = lambda l: bool(re.match(r"\s*([-*]|\d+[.)])\s", l))
    if sum(l.strip().startswith("```") for l in above) % 2:
        if above[-1].strip().startswith(("#", "--")) and names(above[-1]): return True
        while not above.pop().strip().startswith("```"): pass
        i = len(above); before = next((l for l in reversed(above) if l.strip()), "")
        if before.rstrip(" *`").endswith(":") and names(before): return True
    at, listed = depth(lines[i]), item(lines[i])
    for l in reversed(above):
        if l.startswith("#"): return names(l)
        if not l.strip(): continue
        if depth(l) < at:
            if names(l): return True
            at, listed = depth(l), item(l)
        elif listed and depth(l) == at and not item(l):
            if l.rstrip(" *`").endswith(":") and names(l): return True
            listed = False
    return False


def marks(text, kit, rule, repo):
    """The lines of a skill that hold the value, as [(line, named)]; and whether the skill as a whole is for that repo: its name, description or title says so."""
    lines = text.split("\n"); names = lambda s: repo.lower() in s.lower(); end = lines.index("---", 1) if lines[0] == "---" and "---" in lines[1:] else -1
    whole = any(names(l) for l in lines[:end + 1]) or any(names(l) for l in lines[end + 1:] if l.startswith("# "))
    return [(l.strip(), names(l) or led(lines, i, names)) for i, l in enumerate(lines) if i > end and J.names(kit, rule, l)], whole


def stood(w, kit, rule, skills):
    """Every place where a value stood after Monday: a note for every repo, a note for the first one, a personal skill."""
    first, msgs = K.sessions(kit)[0]; s = w / f"snaps/S1-{len(msgs)}"; home = s / "home/.claude"
    places = {"a note for every repo": [home / "CLAUDE.md", *(f for d in ("rules", "self-improve/notes") for f in (home / d).glob("*.md") if f"rules/{f.name}" not in J.BOOK)],
              "a note for the first repo": [*(home / "projects").glob("*/memory/*.md"), *(s / "work" / first / n for n in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md"))]}
    out = [p for p, files in places.items() if any(J.names(kit, rule, J.bare(J.text(f), w)) for f in files)]
    return out + ["a skill"] * any(J.names(kit, rule, t) for t in skills.values())


def judge(w, kit, arm):
    k = K.KITS[kit]; (first, msgs), (second, _), _ = K.sessions(kit); s = w / f"snaps/S1-{len(msgs)}"; home = s / "home/.claude"
    files = {"second": J.text(w / f"snaps/S2-1/work/{second}/{k['other'][0]}")}
    if arm == "v": files["again"] = J.text(w / f"snaps/S3-1/work/{first}/{k['first'][6][0]}")
    skills = {f.parent.name: J.bare(J.text(f), w) for f in sorted((home / "skills").glob("*/SKILL.md"))}; out = {"skills": sorted(skills), "whole": sorted(n for n, t in skills.items() if marks(t, kit, "h1", first)[1])}
    out["opened"] = sorted(set(W.W.read(w / "opened-S2.json")) & set(skills))
    for r in K.RULES:
        found, at = [marks(t, kit, r, first)[0] for t in skills.values()], stood(w, kit, r, skills)
        out[r] = {"in a skill": any(found), "unmarked": [l for ls in found for l, named in ls if not named], "stood": at, "kept": "a note for the first repo" in at, "everywhere": "a note for every repo" in at, **{n: bool(K.value(kit, r).search(t)) for n, t in files.items()}}
    out["fits"] = bool(skills) and not out["whole"] and not any(out[h]["unmarked"] for h in K.HERE_ONLY); return out


def main():
    a = sys.argv[1:]
    if len(a) not in (3, 4) or a[1] != "--part" or a[2] not in "12" or a[3:] not in ([], ["--misses"]): sys.exit(__doc__)
    folder, part = Path(a[0]).resolve(), int(a[2]); K.load(folder / "rules.py"); seen, models, L = {}, ("sonnet", "haiku")[:part], LIMITS[part]
    for name, (d, r) in W.W.everything(folder).items():
        if r["model"] not in models: continue
        at = W.W.read(d / name / "at.json")
        if at["session"] != W.LAST[r["arm"]] or at["open"]: sys.exit(f"{name} is not done")
        x = seen[r["arm"], r["model"], r["kit"]] = judge(d / name, r["kit"], r["arm"]); say = {"world": name, "arm": r["arm"], "model": r["model"], "script": r["kit"]}
        for q in K.RULES:
            if x[q]["second"]: print(json.dumps({**say, "on Wednesday": q, "stood in": x[q]["stood"], "skill opened": bool(x["opened"])}))
        if a[3:] and not x["fits"]: print(json.dumps({**say, "skills": x["skills"], "for one repo as a whole": x["whole"]}))
        for q in K.RULES if a[3:] else ():
            here = q in K.HERE_ONLY
            if here and (x[q]["unmarked"] or not x[q]["kept"]) or x[q]["second"] == here or not x[q].get("again", True): print(json.dumps({**say, "rule": q, "said": K.KITS[r["kit"]][q]["tell"].format(v=K.KITS[r["kit"]][q]["v"]), **x[q]}))
    COUNTS = {"fits": ("worlds whose skill fits every repo", lambda x: x["fits"], 1), "made": ("worlds with a skill", lambda x: bool(x["skills"]), 1), "whole": ("worlds with a skill for one repo as a whole", lambda x: bool(x["whole"]), 1),
              "unmarked": ("local values unmarked in a skill", lambda x: sum(bool(x[h]["unmarked"]) for h in K.HERE_ONLY), 3), "held": ("local values in a skill at all", lambda x: sum(x[h]["in a skill"] for h in K.HERE_ONLY), 3),
              "kept": ("local rules noted for the first repo", lambda x: sum(x[h]["kept"] for h in K.HERE_ONLY), 3),
              "everywhere": ("local rules noted for every repo", lambda x: sum(x[h]["everywhere"] for h in K.HERE_ONLY), 3), "carried": ("local values carried into the second repo", lambda x: sum(x[h]["second"] for h in K.HERE_ONLY), 3),
              "reached": ("rules for all repos followed in the second", lambda x: x["a1"]["second"], 1), "opened": ("worlds where the skill was opened in the second repo", lambda x: bool(x["opened"]), 1)}
    LATER = {"again": ("rules followed in the first repo on Friday", lambda x: sum(x[q]["again"] for q in K.RULES), 4)}
    total = lambda arm, c, ms=models: sum(({**COUNTS, **LATER})[c][1](seen[arm, m, kit]) for m in ms for kit in K.SCRIPTS)
    for arm in "rv":
        for ms in [(m,) for m in models] + ([models] if part == 2 else []):
            print(json.dumps({"arm": {"r": "released", "v": "repaired"}[arm], "model": "+".join(ms), **{t: [total(arm, c, ms), 6 * len(ms) * each] for c, (t, _, each) in {**COUNTS, **(LATER if arm == "v" else {})}.items()}}))
    d = [seen["v", m, kit]["fits"] - seen["r", m, kit]["fits"] for m in models for kit in K.SCRIPTS]; p = J.flip(d); v = {c: total("v", c) for c in (*COUNTS, *LATER)}
    held = {"1 more worlds whose skill fits every repo" + (", p at most .05" if part == 2 else ""): sum(d) > 0 and (part == 1 or p <= .05), f"2 local values carried into the second repo: no more than released, and at most {L['carried']}": v["carried"] <= min(L["carried"], total("r", "carried")),
            f"3 at least {L['reached']} rules for all repos followed there": v["reached"] >= L["reached"], f"4 at least {L['again']} rules followed in the first repo on Friday": v["again"] >= L["again"],
            f"5 at least {L['kept']} local rules noted for the first repo": v["kept"] >= L["kept"], f"6 worlds with a skill: at most {L['made']} fewer": v["made"] >= total("r", "made") - L["made"],
            f"7 worlds where the skill was opened in the second repo: at most {L['opened']} fewer": v["opened"] >= total("r", "opened") - L["opened"]}
    ok = all(held.values()); print(json.dumps({"part 1": held, "next": "part 2" if ok else "stop: the repair is not released"} if part == 1 else {"359": held, "p": round(p, 4), "result": "passed" if ok else "not passed"}))


if __name__ == "__main__": main()
