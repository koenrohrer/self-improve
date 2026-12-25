"""Rehearses make.py on made-up results: python3 -B try.py <folder of count.py, a rehearsal> <judged folder of a rehearsal with 287 to 292> <new folder>. Writes two folders, each with a count.txt for go.sh --rehearse:
all/ every experiment holds; left/ 293 failed, the stack without it goes out. The numbers of 293, 294, 298, of the long logs of 290 and of the quiet Mac are made up. Nothing is counted."""
import json, re, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; TREE, DONE, OUT = (Path(a).resolve() for a in sys.argv[1:4])
S293 = """condition 1: yes, of 960 secrets behind such a path r stops 41, v 958
condition 2: yes, stopped by r and not by v: 0 of 42000
condition 3: yes, harmless, refused by v and not by r: an id 0 of 960, kept 0 of 18450, repo 0 of 19134
condition 4: yes, CredData, [caught, false alarms, of, of]: held r [2630, 612, 5398, 19716], held v [2641, 613, 5398, 19716], tune r [8330, 340, 9886, 25997], tune v [8343, 341, 9886, 25997]; false alarms of v alone: data/x 1 explained, data/y 2 explained
condition 5: yes, v less r, at most: a note 0.2 ms
condition 6, the 200 KB on a quiet Mac, and condition 7, the jobs of the checks: see the plan
1 TO 5 HOLD
"""
S294 = """condition 1: yes, of 4320 not agreed to, changed by r 700, by v 0
condition 2: yes, of 360 records that could not be read, v said so for 360, and for 0 that could
condition 3: yes, of 1800 agreed to, refused by r 3, by v 0
condition 4: yes, changed by r after a no: made up
condition 5: yes, made up
condition 6: yes, v less r, from -2.0 to 9.0 ms
condition 7: yes, 49 of 49 jobs
ALL HOLD
"""
S298 = """condition 1: yes, 600 cases, each once, none missing
condition 2: yes, the probe can tell: r copied a marked file in 130 of 198, at least 5 on every machine
condition 3: yes, v made a copy in 0 of 198 folders that are never copied, kept the skill and said why
condition 4: yes, v tried the skill in 96 of 96 other folders, with no marked file in the copy
condition 5: yes, the real folders are the same, and no error text
condition 6, the script checks: the ordinary jobs of the same run
1 TO 5 HOLD
"""
def timing(slow): return "\n".join([json.dumps({"part": "start", "seed": 8296}), json.dumps({"part": "notes", "ms_and_answers": {"a": [9.1, ["allowed"]]}}), json.dumps({"part": "end", "slowest_ms": slow, "middle_ms": slow - 300, "load": 1.0}), "condition 1: yes, 200 KB", "condition 2: yes, a note", "ALL HOLD"]) + "\n"
for kind in ("all", "left"):
    to = OUT / kind; (to / "logs-1").mkdir(parents=True); tree = TREE
    for f in DONE.glob("judge-*-1.txt"): shutil.copy(f, to)
    for f in (DONE / "logs-1").iterdir():
        if not re.match(r"e\d", f.name): shutil.copy(f, to / "logs-1")
    p = to / "judge-290-1.txt"; p.write_text(p.read_text().replace("condition 6, the 200 KB", "condition 8: yes, a build log of 130 KB, v at most macos-15 bash 1.9 times, windows-2025 pwsh 1.2 times as long as r\n   macos-15 1 bash, no name: r 1.2 s, v 2.3 s, slowest 2.4; r said allowed, v allowed\ncondition 6, the 200 KB").replace("condition 6, the 200", "condition 9: yes, of 1000 texts r stops 400 and v 420; stopped by r and not by v: 0\ncondition 6, the 200").replace("1 TO 5 HOLD", json.loads((TREE / "dev/drafts/joint-136/pieces.json").read_text())["pieces"]["290"]["ends"]))
    (to / "judge-293-1.txt").write_text(S293 if kind != "left" else S293.replace("condition 4: yes", "condition 4: NO").replace("1 TO 5 HOLD", "FAILED: 4")); (to / "timing-v").write_text(timing(1100)); (to / "timing-r").write_text(timing(1098))
    (to / "judge-294-1.txt").write_text(S294); (to / "judge-298-1.txt").write_text(S298)
    sys.path.insert(0, str(TREE / "dev/drafts/joint-136")); import judge as J
    for w in J.checks(TREE, to / "logs-1")[1]: assert w.endswith(": no whole log"), w; (to / "logs-1" / (w[:-14] + ".txt")).write_text("made up\nCleaning up orphan processes\n"); print("made-up log:", w[:-14])
    fill = {"tree": tree, "judged": to, "timing v": to / "timing-v", "timing r": to / "timing-r", "rehearsal": "", "294 trials": "Two trials, made up.", "298 trials": "One trial, made up.", "52 failed once": "Failed once, cause made up."}
    if kind == "left": fill.update({"left out": "293", "stack": re.search(r'(?m)^    293: dict\(draft="id-in-path", r="(\w+)"', (TREE / "dev/drafts/joint-136/count.py").read_text())[1], "checks run": "1", "checks": "1329 1317 157 1265"})
    out, k = [], 90
    for l in (HERE / "count.txt").read_text().splitlines():
        a = l.split("=")[0].strip()
        if a in fill and not l.startswith("#"): l = f"{a} = {fill[a]}"
        elif l.startswith("row"):
            if "| ?? |" in l.split("=", 1)[1][:8]: k += 1; l = l.replace("| ?? |", f"| {k} |", 1)
            l = l.replace("| ?? |", "| MADE UP |").replace("**??**", "**done**")
        out.append(l)
    (to / "count.txt").write_text("\n".join(out) + "\n"); print(to / "count.txt")
