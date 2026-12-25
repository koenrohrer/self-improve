"""Is judge.py any good? python3 try_judge.py: logs made up as the plan expects them must hold in every condition but the last, and each of the doctored copies must fail in the condition named."""
import copy, json, os, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).parent; T = Path(tempfile.mkdtemp()); os.environ["SEEDS"] = "1 2"; sys.argv = ["", str(T)]; g = {"__file__": str(HERE / "judge.py")}; exec(compile((HERE / "judge.py").read_text(encoding="utf-8").split("for n, f in enumerate(")[0], "judge", "exec"), g)
def logs():
    out = {}
    for m, shells in g["SHELLS"].items():
        L = out[m] = []
        for s in (1, 2):
            add = lambda part, **k: L.append({"part": part, "seed": s, **k}); add("files", changed=g["CHANGED"])
            for c in g["CORES"][m]:
                for a in "rv":
                    for k in g["TWO"] if c in g["PS"] else g["ALL"]:
                        n = 0 if a == "v" or c in g["PS"] and k.startswith("note") else 6; add("saves", shell=c, arm=a, save=k, **{"tried": 12, "saved": n, "said why": 12 - n, "keys tried": 12, "keys saved": n})
                for a in "rv": add("key back", shell=c, arm=a, **{"tried": 3, "saved": 3 if a == "r" else 0, "said why": 0 if a == "r" else 3})
                add("same", shell=c, tried=48, differ=0, wrong=0); add("time", shell=c, **{"note": {"r": 200, "v": 205}, "undo of a removal": {"r": 200, "v": 260}, "prompt": {"r": 40, "v": 41}})
            for c in shells:
                for a in "rv": add("hooks", shell=c, arm=a, **{"tried": 100, "exit 2": 50 if a == "r" and "posix" in c else 0, "other than 0": 50 if a == "r" and "posix" in c or c in g["PS"] else 0})
                if c != g["UNIX"][-1]: add("hooks same", shell=c, tried=7, differ=0)
    return out
def judge(l):
    for m, L in l.items(): (T / f"quiet-saves {m}.txt").write_text("\n".join("2026 " + json.dumps(d) for d in L), encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", str(HERE / "judge.py"), str(T)], capture_output=True, text=True).stdout.splitlines(); return r, {int(x.split()[1][:-1]) for x in r if x.startswith("condition") and ": NO" in x}
good = logs(); r, no = judge(good); print(*[x[:300] for x in r[:-1]], sep="\n"); bad = no != {8}; print("as expected:", "ok" if not bad else f"NOT ok, {no}")
def put(m, part, want, **new): return lambda l: next(d for d in l[m] if d["part"] == part and all(d.get(k) == v for k, v in want.items())).update(new)
G, P, M = "windows git-bash", "windows powershell", "macos-15"; PS5 = "PowerShell 5.1"
def every(want, **new): return lambda l: [d.update(new) for L in l.values() for d in L if all(d.get(k) == v for k, v in want.items())]
for n, what, f in ((1, "another file changed", put(G, "files", {}, changed=["x"])), (2, "a note saved without an answer", put(M, "saves", {"arm": "v", "save": "note"}, saved=1)), (2, "a key saved", put(P, "saves", {"arm": "v", "save": "undo of a change"}, **{"keys saved": 1})),
                   (2, "a key in the list of an import", put(G, "saves", {"arm": "v", "save": "import"}, **{"keys saved": 1})), (2, "the reply does not say why", put(M, "saves", {"arm": "v", "save": "page"}, **{"said why": 11})), (2, "nor in PowerShell", put(P, "saves", {"arm": "v", "save": "note"}, **{"said why": 11})),
                   (3, "r saved no note either", every({"arm": "r", "save": "note", "shell": "bash"}, **{"saved": 0, "keys saved": 0})), (3, "nor an undo in PowerShell", every({"arm": "r", "save": "undo of a change", "shell": PS5}, **{"saved": 0, "keys saved": 0})),
                   (4, "a whole check: other words", put(G, "same", {"shell": PS5}, differ=1)), (4, "a whole check: a harmless note refused", put(M, "same", {}, wrong=1)), (4, "undo brings a key back", put(G, "key back", {"arm": "v", "shell": PS5}, saved=1)), (5, "a hook ends with 2", put(G, "hooks", {"arm": "v", "shell": "Git Bash, posix"}, **{"exit 2": 1})),
                   (5, "a hook ends with 1", put(M, "hooks", {"arm": "v", "shell": "sh"}, **{"other than 0": 1})), (5, "r never ends with 2", every({"arm": "r", "shell": "Git Bash, posix"}, **{"exit 2": 0})), (6, "a hook says something else", put(M, "hooks same", {}, differ=1)),
                   (7, "a slower note", every({"part": "time", "shell": "bash"}, note={"r": 200, "v": 230})), (7, "a much slower undo", every({"part": "time", "shell": PS5}, **{"undo of a removal": {"r": 200, "v": 330}})), (2, "a line missing", lambda l: l[M].remove(next(d for d in l[M] if d["part"] == "saves" and d["arm"] == "v")))):
    l = copy.deepcopy(good); f(l); _, no = judge(l); ok = n in no; bad |= not ok; print("ok  " if ok else "FAIL", f"condition {n}: {what}", sorted(no))
sys.exit(bool(bad))
