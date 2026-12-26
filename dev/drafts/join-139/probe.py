#!/usr/bin/env python3
"""The repair between 344 and 345: probe.py <plugin o> <plugin w> <plugin v>. After a repo note, is everything loaded that has to be, with CLAUDE_CONFIG_DIR set (CONF=set) and without (CONF=unset)?
o is the released 0.2.138, w the join without the repair b5ffb5b6, v the join. SHELL_ONLY names one shell. Homes, repos and sessions of the real Claude Code are those of ../worktree-agents/probe.py, the forms of a CLAUDE.md
those of ../front-matter/probe.py; no model, no account, made-up keys. It judges its rules itself and ends with 1 when one does not hold. The rules stand in first-note.md."""
import os, re, sys
from pathlib import Path
SET = {"set": True, "unset": False}[os.environ["CONF"]]; here = Path(__file__).resolve().parents[1]; src = [(here / d / "probe.py").read_text(encoding="utf-8") for d in ("worktree-agents", "front-matter")]; __file__ = str(here / "worktree-agents/probe.py")      # it finds the test files from its own place
def swap(s, *pairs):
    for a, b in pairs: assert s.count(a) == 1, a; s = s.replace(a, b)
    return s
exec(compile(swap(src[0].split("\njobs = [")[0], ('zip("brv"', 'zip("owv"'),
    ('self.c = self.h / ".claude"; self.main', 'self.c = self.h / ("conf" if SET else ".claude"); self.main'),
    ('"SELF_IMPROVE_TODAY": "2026-12-08"}', '"SELF_IMPROVE_TODAY": "2026-12-08", **({"CLAUDE_CONFIG_DIR": str(self.c)} if SET else {})}'),
    ('def mode(self, m): (self.c / "self-improve/settings.md").write_bytes(f"mode: {m}\\nsecret_guard: on\\n".encode())',      # 0.2.138 reads the settings in ~/.claude, whatever the variable says
     'def mode(self, m): [((c / "self-improve").mkdir(parents=True, exist_ok=True), (c / "self-improve/settings.md").write_bytes(f"mode: {m}\\nsecret_guard: on\\n".encode())) for c in {self.c, self.h / ".claude"}]')), "worktree-agents", "exec"))
exec(compile("import re\nFORMS" + swap(src[1].split("\ndef form(job)")[0].split("\nimport re\nFORMS")[1], ("KINDS = {**KINDS, **FRONT,", "KINDS = {**KINDS, **FRONT, **HOMES,")).replace("\nOLD = list(KINDS)", '\nHOMES = {"a CLAUDE.md in ~/.claude": ({A: 1}, {}, {"../.claude/CLAUDE.md": 1}, None), "a CLAUDE.md in the folder conf": ({A: 1}, {}, {"../conf/CLAUDE.md": 1}, None)}\nOLD = list(KINDS)'), "front-matter", "exec"))
WATCH = ("no rules", "AGENTS.md, notes"); SHELLS = [s for s in SHELLS if s == os.environ.get("SHELL_ONLY", s)]; assert SHELLS; MAIN = [*OLD, *FRONT, *HOMES]; FORM = [f"form: {k}" for k in FORMS]
KNOWN = ["AGENTS.md above the repo", "AGENTS.md, a notes file without text", "front matter in the notes file"]      # the first is said in the reply; the others: the notes file was there, with nothing in it that Claude Code counts
def plain(w, said): return said.replace("\r", "").replace(w.name, "W")
def tree(job): r = case(job); r["said"] = r["said"].replace("\r", "").replace("-".join((job[2], job[1], str(list(KINDS).index(job[0])))).replace(" ", ""), "W"); return r      # a note from a worktree
def first(job):      # a note taught in the main folder itself
    k, arm, shell = job; w = World("-".join((shell, arm, "first", str(list(KINDS).index(k)))).replace(" ", ""), k, arm, shell)
    if k in FORM: (w.main / C).write_bytes(FORMS[k[6:]].encode())
    before = w.session(".")[0]; said = w.note("NOTE-MARK the deploy goes out on Monday", "."); after = w.session("."); return {"job": job, "before": before, "after": after, "said": plain(w, said), "file": (w.main / "CLAUDE.local.md").read_bytes()}
class Own(World):      # the repo is the home folder or ~/.claude itself: there ~/.claude/CLAUDE.md is the repo's own
    def __init__(self, name, at, arm, shell):
        self.arm, self.shell, self.name, self.marks, self.n = arm, shell, name, [], 0; self.t = top / name; self.h = self.t / "home"; self.c = self.h / ("conf" if SET else ".claude"); self.main = self.h / at; self.main.mkdir(parents=True, exist_ok=True)
        for d in (self.c / "rules", self.h / ".claude"): d.mkdir(parents=True, exist_ok=True)
        self.mode("auto"); self.git("init", "-q"); self.rule(self.main / A, "team"); self.git("add", A); self.git("commit", "-q", "-m", "one"); self.git("worktree", "add", "-q", X); self.rule(self.h / ".claude/CLAUDE.md", "mine")
AT = {"the home folder is the repo": ".", "~/.claude is the repo": ".claude"}
def own(job):
    (k, place), arm, shell = job; w = Own("-".join((shell, arm, "own", str(list(AT).index(k)), "tree" if place == X else "main")).replace(" ", ""), AT[k], arm, shell); before = w.session(place)[0]; said = w.note("NOTE-MARK the deploy goes out on Monday", place); after = w.session(place)
    return {"job": job, "before": before, "after": after, "said": plain(w, said), "file": (w.main / place / "CLAUDE.local.md").read_bytes()}
three = [((k, p), a, s) for s in SHELLS for k in AT for p in (".", X) for a in "owv"]
one = [(k, a, s) for s in SHELLS for k in MAIN for a in "owv"]; two = [(k, a, s) for s in SHELLS for k in (*MAIN, *FORM) for a in "owv"]; random.Random(SEED).shuffle(one); random.Random(SEED).shuffle(two)
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: T = {r["job"]: r for r in ex.map(tree, one)}; F = {r["job"]: r for r in ex.map(first, two)}; O = {r["job"]: r for r in ex.map(own, three)}
print(subprocess.run([EXE, "--version"], capture_output=True, text=True).stdout.strip(), "variable", os.environ["CONF"], "seed", SEED, len(T), "+", len(F), "+", len(O), "cases", flush=True)
less = lambda x, y: not x[0] <= y[0] or (x[1] and not y[1])      # a rule or the note is there in x and missing in y
for s in SHELLS:
    t = lambda k, a: T[k, a, s]; f = lambda k, a: F[k, a, s]; lost = lambda k, a: less((f(k, a)["before"], True), f(k, a)["after"]); none = [k for k in FORM if f(k, "v")["before"]]
    print(f"     {s}: rules lost after a first note, of {len(MAIN) + len(FORM)} repos: " + ", ".join(f"{a} {sum(lost(k, a) for k in (*MAIN, *FORM))}" for a in "owv") + f"; {len(none)} of {len(FORM)} forms count as none for Claude Code", flush=True)
    bad = [(k, p) for k in MAIN for p in PLACES(k) if less(t(k, "o")["after"][p], t(k, "v")["after"][p])] + [(k, "later") for k in MAIN if t(k, "o")["later"] and not t(k, "v")["later"]]; hold(f"{s}: 1. after a note from a worktree no rule and no note is missing that 0.2.138 keeps, in the worktree, the main folder, a new worktree and a subfolder", not bad, bad)
    bad = [k for k in (*MAIN, *FORM) if less(f(k, "o")["after"], f(k, "v")["after"])]; hold(f"{s}: 2. nor after a first note in the main folder", not bad, bad)
    bad = [k for k in (*MAIN, *FORM) if k not in KNOWN and lost(k, "v")]; same = [k for k in KNOWN if lost(k, "v") and not lost(k, "o")]; hold(f"{s}: 3. a session in the main folder is given all it was given before that first note, and the note, but for the three known gaps, which 0.2.138 has too", not bad and not same, (bad, same, "lost in", [k for k in KNOWN if lost(k, "v")]))
    bad = [k for k in (*MAIN, *FORM) if "Saved:" not in f(k, "v")["said"]] + [k for k in MAIN if "Saved:" not in t(k, "v")["said"] or not t(k, "v")["after"][X][1]]; hold(f"{s}: 4. every note is saved, and one from a worktree is loaded there", not bad, bad)
    bad = [k for k in FORM if f(k, "v")["file"].startswith(b"@AGENTS.md") != (k in none) or ("loads it as before" in f(k, "v")["said"]) != (k in none)]; hold(f"{s}: 5. a CLAUDE.md counts as none exactly where it does for Claude Code, and the reply says so there", not bad, bad)
    seen = {k: x["watched"] for k in WATCH for x in [t(k, "v")]}; bad = [(k, n) for k in seen for n, x in seen[k].items() if not x] + [(k, c) for k in WATCH for c in t(k, "v")["free"]]; hold(f"{s}: 6. ask mode and the secret guard watch the notes file in both places, and reading is free", not bad and sum(map(len, seen.values())) == 44, bad)
    if not SET:
        bad = [k for k in MAIN if any(t(k, "w")[x] != t(k, "v")[x] for x in ("in", "file", "said", "later", "before", "after"))] + [k for k in (*MAIN, *FORM) if any(f(k, "w")[x] != f(k, "v")[x] for x in ("file", "said", "before", "after"))] + [j[0] for j in three if j[1:] == ("v", s) and any(O[j][x] != O[j[0], "w", s][x] for x in ("file", "said", "before", "after"))]; hold(f"{s}: 7. the repair changes nothing: same files, same replies, the same loaded as without it", not bad, bad)
        bad = [k for k in (*MAIN, *FORM) if not lost(k, "o") and f(k, "o")["file"] != f(k, "v")["file"]]; hold(f"{s}: 8. where 0.2.138 loses nothing at a first note in the main folder, the same bytes are written", not bad, bad)
    k = "a CLAUDE.md in ~/.claude"; fault = {a: (lost(k, a), less((t(k, a)["before"][X], True), t(k, a)["after"][X])) for a in "wv"}; forms = [n for n in FORM[:14] if not lost(n, "o")]
    hold(f"{s}: 9. the test sees the faults: 0.2.138 loses AGENTS.md in the first 14 forms, and the join without the repair beside a CLAUDE.md in ~/.claude exactly when the variable is set", not forms and fault["w"] == (SET, SET), (forms, fault))
    mine = [j for j in three if j[1:] == ("v", s)]; bad = [(j[0], sorted(O[j]["before"]), sorted(O[j]["after"][0]), O[j]["after"][1]) for j in mine if O[j]["after"] != (O[j]["before"], True)]; hold(f"{s}: 10. where the home folder or ~/.claude is the repo itself, a session after the first note is given the same rules as before, no less and no more, and the note, in the main folder and in a worktree", not bad, (bad, {str(j[0]): sorted(O[j]["before"]) for j in mine}))
shutil.rmtree(top, ignore_errors=True); print("passed" if not wrong else f"NOT PASSED: {wrong}"); sys.exit(bool(wrong))
