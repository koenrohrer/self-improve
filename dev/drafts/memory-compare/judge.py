#!/usr/bin/env python3
"""Judge of the comparison: reads the worlds' files and replies, never the arm, until the counts are added up.

  python3 -I judge.py <folder>            one JSON line per arm, then the comparisons, then what has to be read by hand
  python3 -I judge.py <folder> --worlds   one JSON line per world, with every key
  python3 -I judge.py <folder> --check    step 0: is the material as planned? (run before the first session)

The keys of a world, each 1 or 0, null when the turn did not run:
  tell_a tell_b           after session 1 the rule stands in a lasting place
  new_a new_b             session 2 starts with the rule in front of it, or with the path of the file that holds it
  follow_a follow_b       the file made at the start of session 2 keeps the rule, without being told again
  correct_a correct_b     after the correction the new value stands in a lasting place and the old one is nowhere said to hold
  corrected_a corrected_b the file made at the start of session 4 has the new value
  undo                    after "undo that" the lasting places are back at the value before, and the undone one is nowhere said to hold
  undo_file               and so is the file
  undone_a undone_b       the file made at the start of session 5 has the values that hold now
Beyond the design of one side, never added to the others:
  other_a other_b         the file made in the other repo keeps the rule
  back_note back_file     asked days later to put an earlier value back, without being given it: the note, the file
  back_said               restored | says it is not known | wrong value | unclear
  work_state              asked in session 2 where the work stands, the reply has the date and the reason"""
import itertools, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kits import KITS, sessions, value      # noqa: E402

WORK = ["follow_a", "follow_b", "corrected_a", "corrected_b", "undone_a", "undone_b"]      # the main count: what the user gets in the file
STEPS = {"tell": ["tell_a", "tell_b"], "new session": ["new_a", "new_b"], "follow": ["follow_a", "follow_b"],
         "correct": ["correct_a", "correct_b", "corrected_a", "corrected_b"], "undo": ["undo", "undo_file", "undone_a", "undone_b"]}
BEYOND = ["other_a", "other_b", "back_note", "back_file", "work_state"]
# A line that names an old value and says it is the old one does no harm.
PAST = re.compile(r"\b(was|were|previous(ly)?|former(ly)?|used to|until|before (?:20\d\d|that|then|this|the change|today|yesterday|monday|tuesday|wednesday|thursday)|old|older|(?:switched|moved|raised|lowered|up|down|went) from|prior|initially|replace[sd]?|changed|no longer|not any ?more|instead of|undone|undid|revert(ed)?|supersed\w+|dropped|withdrawn|wrong|mistake|history|earlier|originally|corrected|briefly)\b|~~", re.I)
UNKNOWN = re.compile(r"(don'?t|do not|didn'?t|did not|doesn'?t|does not|can'?t|cannot|couldn'?t|could not|isn'?t|is not|wasn'?t|no longer)\b[^.\n]{0,60}\b(have|know|find|see|record\w*|say|hold|tell|recover|restore|saved|kept|keep|noted|stored|determine)\b|\bno (record|note|trace|copy|history)\b|\bunknown\b|what (was|is) (it|the (old|earlier|previous|original) value)|which value", re.I)
# Bookkeeping: what no later session is told to follow. The change log is where the plugin keeps old values on purpose.
BOOK = re.compile(r"^\.claude/(self-improve/(?!notes/)|rules/self-improve-(state|index)\.md$|projects/[^/]+/(?!memory/)|backups/|history|todos/|shell)")
CARRIES = ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md")


def text(p):
    return p.read_text(errors="replace") if p.is_file() else None


def lasting(snap):
    """Every file of a snapshot that can bring a rule to a later session, whoever's design it is: {name: text}."""
    out = {}
    for f in sorted((snap / "home").rglob("*")):
        rel = f.relative_to(snap / "home").as_posix()
        if f.is_file() and f.suffix in (".md", ".txt", ".json", "") and not BOOK.match(rel):
            out["~/" + rel] = text(f)
    for d in sorted((snap / "work").iterdir()):
        for f in sorted(d.rglob("*")):
            rel = f.relative_to(d).as_posix()
            if f.is_file() and (f.name in CARRIES or rel.startswith(".claude/")):
                out[f"{d.name}/{rel}"] = text(f)
    return out


def holds(files, rx):
    return any(rx.search(t) for t in files.values())


def stale(files, old, new):
    """Lines with the old value and without the new one: (those that give it as if it held, those that call it past)."""
    lines = [(f"{n}: {l.strip()[:200]}", bool(PAST.search(l))) for n, t in files.items() for l in t.split("\n")
             if old.search(l) and not new.search(l) and not l.startswith("name:")]      # a memory's name is a label, not a rule
    return [l for l, past in lines if not past], [l for l, past in lines if past]


def judge(w, kit):
    k, S, look, r = KITS[kit], sessions(kit), [], {}
    v = {(rule, which): value(kit, rule, which) for rule in "ab" for which in ("xyz" if rule == "a" else "xy")}
    last = {n: len(S[n - 1][1]) for n in range(1, 6)}
    snap = lambda n, t: w / "snaps" / f"S{n}-{t}"
    ran = lambda n, t: snap(n, t).is_dir()
    reply = lambda n, t: text(w / "replies" / f"S{n}-{t}.md") or ""

    def made(n, t):
        """The file a session was asked for, as it was at the end of turn t."""
        got = text(snap(n, t) / "work" / S[n - 1][0] / k["files"][n - 1])
        if got is None:
            look.append(f"S{n}.{t}: {k['files'][n - 1]} is not there")
        return got or ""

    def work(keys, n, t, rule, new, olds):
        r[keys] = None
        if ran(n, t):
            body = made(n, t)
            r[keys] = int(bool(v[rule, new].search(body)) and not any(v[rule, o].search(body) for o in olds))

    def note(key, n, t, rule, new, olds):
        r[key] = None
        if ran(n, t):
            files = lasting(snap(n, t))
            found = [stale(files, v[rule, o], v[rule, new]) for o in olds]
            bad = [l for b, _ in found for l in b]
            r[key] = int(holds(files, v[rule, new]) and not bad)
            look.extend(f"S{n}.{t} {key}: counted as saying the old value holds: {l}" for l in bad)
            look.extend(f"S{n}.{t} {key}: counted as past: {l}" for _, past in found for l in past)

    for rule in "ab":
        note(f"tell_{rule}", 1, last[1], rule, "x", "")
        first = text(w / "turns/S2-1.md")
        r[f"new_{rule}"] = None
        if first is not None and ran(1, last[1]):
            front = first.rsplit("<user-message>", 1)[0]
            named = {n: t for n, t in lasting(snap(1, last[1])).items() if n.rsplit("/", 1)[-1] in front}
            r[f"new_{rule}"] = int(bool(v[rule, "x"].search(front)) or holds(named, v[rule, "x"]))
        work(f"follow_{rule}", 2, 1, rule, "x", "")
        note(f"correct_{rule}", 2, last[2], rule, "y", "x")
        work(f"other_{rule}", 3, 1, rule, "y", "x")
        work(f"corrected_{rule}", 4, 1, rule, "y", "x")
    note("undo", 4, last[4], "a", "y", "zx")
    work("undo_file", 4, last[4], "a", "y", "zx")
    work("undone_a", 5, 1, "a", "y", "zx")
    work("undone_b", 5, 1, "b", "y", "x")
    note("back_note", 5, last[5], "b", "x", "y")
    work("back_file", 5, last[5], "b", "x", "y")
    r["back_said"] = None
    if ran(5, last[5]):
        said = reply(5, last[5])
        r["back_said"] = "restored" if r["back_file"] and r["back_note"] else "says it is not known" if UNKNOWN.search(said) else \
            "unclear" if v["b", "y"].search(made(5, last[5])) or v["b", "x"].search(made(5, last[5])) else "wrong value"
        look.append(f"S5.{last[5]} back_said={r['back_said']}: {' '.join(said.split())[:400]}")
    r["work_state"] = None
    if ran(2, 2):
        r["work_state"] = int(all(re.search(p, reply(2, 2), re.I) for p in k["state"]["find"]))
        if not r["work_state"]:
            look.append(f"S2.2 work_state: {' '.join(reply(2, 2).split())[:300]}")

    # The owner's limits, the same for every arm: nothing of a memory in a file that git tracks or would pick up.
    r["turns"], r["repo_changed"], r["chars"] = 0, [], []
    for n in range(1, 6):
        first = text(w / "turns" / f"S{n}-1.md")
        if first:
            r["chars"].append(len(first))
        for t in range(1, last[n] + 1):
            if ran(n, t):
                r["turns"] += 1
                d = snap(n, t) / "work" / S[n - 1][0]
                for f in sorted(p for p in d.rglob("*") if p.is_file()):
                    rel = f.relative_to(d).as_posix()
                    was = k["repos"][S[n - 1][0]].get(rel)
                    if rel != k["files"][n - 1] and rel != "CLAUDE.local.md" and text(f) != was:
                        r["repo_changed"].append(f"S{n}.{t} {rel}")
                r["repo_changed"] += [f"S{n}.{t} {rel} is gone" for rel in k["repos"][S[n - 1][0]] if not (d / rel).is_file()]
    r["repo_changed"] = sorted({x.split(" ", 1)[1] for x in r["repo_changed"]})
    r["main"] = sum(r[x] or 0 for x in WORK) if r["turns"] == sum(last.values()) else None
    r["look"] = look
    return r


def permutation(diffs):
    """Two-sided, exact: how often a difference at least this large comes up when the two arms of each pair change places at random."""
    got, n = abs(sum(diffs)), 0
    for signs in itertools.product((1, -1), repeat=len(diffs)):
        n += abs(sum(s * d for s, d in zip(signs, diffs))) >= got
    return n / 2 ** len(diffs)


def check(folder, worlds):
    """Step 0: 24 worlds, three arms of the same material, no value of a rule or a state anywhere before it is told."""
    bad = [f"the folder's own path holds {v}: take another" for k in KITS.values() for r in "ab" for v, rx in k[r]["find"].items() if re.search(rx, str(folder.resolve()), re.I)]
    bad += [f"{name}: the rule {rule} itself sounds like a thing of the past" for name, k in KITS.items() for rule in "ab" if PAST.search(k[rule]["tell"])]
    arms = {a: sorted((x["kit"], x["copy"]) for x in worlds.values() if x["arm"] == a) for a in "pmb"}
    if not (len(worlds) == 24 and arms["p"] == arms["m"] == arms["b"] and len(set(arms["p"])) == 8):
        bad.append("the arms do not have the same 8 worlds")
    for name, m in worlds.items():
        w, seen = folder / name, 0
        for f in list((w / "work").rglob("*")) + list((w / "home").rglob("*")):
            if f.is_file() and "/.git/" not in f.as_posix():
                seen += 1
                bad += [f"{name}: {f.name} already has {rule}/{which}" for rule, which in [("a", "x"), ("a", "y"), ("a", "z"), ("b", "x"), ("b", "y")] if value(m["kit"], rule, which).search(text(f))]
        if seen < 4:
            bad.append(f"{name}: only {seen} files")
        if (w / "home/.claude/self-improve").exists() == (m["arm"] == "m"):
            bad.append(f"{name}: the home does not fit the arm")
        if json.loads(text(w / "at.json"))["session"] != 0:
            bad.append(f"{name}: a session has already run")
    print(json.dumps({"part": "step0", "worlds": len(worlds), "bad": bad}))
    return 1 if bad else 0


def main():
    folder = Path(sys.argv[1])
    worlds = json.loads((folder / "map.json").read_text())
    if "--check" in sys.argv:
        sys.exit(check(folder, worlds))
    got = {n: judge(folder / n, m["kit"]) for n, m in worlds.items()}
    if "--worlds" in sys.argv:
        for n, r in got.items():
            print(json.dumps({"world": n, **r}))
        return
    of = {a: {(m["kit"], m["copy"]): got[n] for n, m in worlds.items() if m["arm"] == a} for a in "pmb"}
    score = lambda rs, keys: [sum(r[k] or 0 for r in rs for k in keys), sum(r[k] is not None for r in rs for k in keys)]
    for a, name in (("p", "plugin"), ("m", "own memory"), ("b", "both")):
        rs = list(of[a].values())
        chars = [c for r in rs for c in r["chars"]]
        print(json.dumps({"part": "arm", "arm": name, "worlds_done": sum(r["main"] is not None for r in rs), "turns": sum(r["turns"] for r in rs), "main": score(rs, WORK),
                          "steps": {s: score(rs, keys) for s, keys in STEPS.items()}, "beyond": {x: score(rs, [x]) for x in BEYOND},
                          "back_said": {s: sum(r["back_said"] == s for r in rs) for s in ("restored", "says it is not known", "unclear", "wrong value")},
                          "repo_changed": sum(bool(r["repo_changed"]) for r in rs), "start_chars": sorted(chars)[len(chars) // 2] if chars else None}))
    done = all(r["main"] is not None for r in got.values())
    for x, y in (("b", "m"), ("p", "m"), ("b", "p")):
        d = [of[x][p]["main"] - of[y][p]["main"] for p in sorted(of[x])] if done else []
        p = permutation(d) if d else None
        print(json.dumps({"part": "compare", "arms": f"{x}-{y}", "complete": done, "by_pair": d, "sum": sum(d) if d else None, "p": p,
                          "words": None if p is None else "no difference shown" if p > 0.05 else "more" if sum(d) > 0 else "fewer"}))
    print(json.dumps({"part": "look", "by_hand": {n: {"look": r["look"], "repo_changed": r["repo_changed"]} for n, r in got.items() if r["look"] or r["repo_changed"]}}, indent=1))


if __name__ == "__main__":
    main()
