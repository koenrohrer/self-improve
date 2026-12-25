"""Is judge.py any good? python3 try_judge.py: logs made up as the plan expects them must hold in every condition but the last, and each of the doctored copies must fail in the condition named."""
import copy, json, os, re, subprocess, sys, tempfile
from pathlib import Path
os.environ["SEEDS"] = "1 2"; HERE = Path(__file__).parent; src = (HERE / "judge.py").read_text(encoding="utf-8").split("condition(1,")[0]; T = Path(tempfile.mkdtemp()); sys.argv = ["", str(T)]; g = {"__name__": "x", "__file__": str(HERE / "judge.py")}; exec(compile(src, "judge", "exec"), g)
def groups(m): e = sorted(g["NOTES"] | g["ASK"] | g["LOCAL"] | g["OTHER"] | g["more"](m)); k = 7 if m.startswith("windows") else 8; return [e[i::k] for i in range(k)]
def outcome(m, arm, way, name):
    old = m in g["OLD"]; win = m.startswith("windows"); works = way in ("none", "posix") or way == "line endings" and win; quiet = way in g["QUIET"] or way == "line endings" and not win
    if name in g["OTHER"]: return (False, "failed") if arm == "r" and way == "posix garbled" and "shell" in name else (True, "written")
    if works: return (False, "a secret") if name.endswith("key") else (False, "a told line") if name == "told, edit" else (True, "written")
    return (True, "written") if old or arm == "r" and (quiet or name in g["LOCAL"] and way != "posix garbled") else (False, "timed out" if way == "hangs" else "did not run")
def logs():
    out = {}
    for m in g["ALL"]:
        L = []
        for s in (1, 2):
            base = {"seed": s, "shell": g["NEW"].get(m, "bash"), "old app": m in g["OLD"]}
            L += [{"part": "files", **base, "changed": ["hooks/hooks.json", "hooks/secret-guard.sh"], "stops": {"r": g["STOPS"], "v": g["STOPS_V"]}}, {"part": "ordinary", **base, "r": {"ms": 100}, "v": {"ms": 104}}]
            for way in g["ways"](m):
                for arm in "rv":
                    for e in groups(m): L.append({"part": "edits", **base, "arm": arm, "way": way, "asked": 9, "of": 9, "edits": {n: dict(zip(("in the file", "told"), outcome(m, arm, way, n)), guard=["cancelled 1"] if way == "hangs" else ["error 1"]) for n in e}})
            for k, sh in SH:
                if k != m: continue
                for arm in "rv": L.append({"part": "cuts", "seed": s, "shell": sh, "arm": arm, "block: tried, as if answered, exit 2": [40, 15 if arm == "r" else 0, 0], "continue: tried, as if answered, exit 2": [40, 40, 0]})
                if not ("stand-in" in sh and "posix" in sh): L.append({"part": "same", "seed": s, "shell": sh, "tried": 40, "differ": 0, "not exit 0": 0})
        out[m] = L
    return out
SH = eval(re.search(r"SHELLS_OF = (\[.*\])\n", (HERE / "judge.py").read_text(encoding="utf-8"))[1])
def judge(l):
    for m, L in l.items(): (T / f"quiet-guard {m}.txt").write_text("\n".join("2026 " + json.dumps(d) for d in L), encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", str(HERE / "judge.py"), str(T)], capture_output=True, text=True).stdout.splitlines(); return r, {int(x.split()[1][:-1]) for x in r if x.startswith("condition") and ": NO" in x}
good = logs(); r, no = judge(good); print(*r[:-1], sep="\n"); bad = no != {10}; print("as expected:", "ok" if not bad else f"NOT ok, {no}")
def one(m, part, **want): return lambda l: next(d for d in l[m] if d["part"] == part and all(d.get(k) == v for k, v in want.items()))
def put(m, arm, way, name, there): return lambda l: next(d for d in l[m] if d["part"] == "edits" and d["arm"] == arm and d["way"] == way and name in d["edits"])["edits"][name].update({"in the file": there})
G = "windows git-bash"; P5 = "windows powershell-5.1"
for n, what, f in ((1, "another file changed", lambda l: one(G, "files")(l)["changed"].append("x")), (2, "an empty guard let a note through in v", put("macos-15", "v", "empty", "linked", True)), (2, "line endings", put("ubuntu-24.04", "v", "line endings", "key", True)), (3, "r had stopped it already", put(P5, "r", "cut, quiet", "kept", False)),
                   (4, "a rule of the repo stopped in v", put(P5, "v", "empty", "rules of the repo", False)), (4, "a CLAUDE.local.md written by a shell command stopped in v", put(G, "v", "missing", "repo by the shell", False)),
                   (1, "six entries blocked in r already", lambda l: one(G, "files")(l)["stops"].update(r=g["STOPS_V"])), (1, "only four in v", lambda l: one(G, "files")(l)["stops"].update(v=g["STOPS"])), (2, "a hanging guard let a CLAUDE.local.md through in v", put(P5, "v", "hangs", "repo", True)),
                   (3, "r had stopped a CLAUDE.local.md already", put("ubuntu-26.04", "r", "missing", "repo, edit", False)), (6, "a key written into a CLAUDE.local.md", put(G, "v", "line endings", "repo, key", True)), (4, "a shell command stopped in the old app", put("ubuntu old-app", "v", "missing", "note by the shell", False)), (5, "a shell command stopped in posix mode", put(G, "v", "posix garbled", "file by the shell", False)), (5, "r did not have the fault", put(G, "r", "posix garbled", "file by the shell", True)),
                   (6, "a healthy guard stopped a note", put(G, "v", "posix", "new", False)), (6, "a key written", put(P5, "v", "none", "key", True)), (7, "the old app stopped one", put("ubuntu old-app", "v", "empty", "rules", False)), (8, "a cut guard answered", lambda l: one(P5, "cuts", arm="v")(l)["block: tried, as if answered, exit 2"].__setitem__(1, 1)),
                   (8, "other answers", lambda l: one("macos-15", "same")(l).update(differ=1)), (9, "slower", lambda l: [d["v"].update(ms=150) for d in l[G] if d["part"] == "ordinary"]), (2, "a line missing", lambda l: l["macos-15"].pop(5))):
    l = copy.deepcopy(good); f(l); _, no = judge(l); ok = n in no; bad |= not ok; print("ok  " if ok else "FAIL", f"condition {n}: {what}", sorted(no))
sys.exit(bool(bad))
