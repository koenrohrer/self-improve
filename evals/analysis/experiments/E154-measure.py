"""Experiment 154: a long line with its exception last. Usage: e154_measure.py before|run"""
import json, os, re, subprocess, sys, collections
sys.path.insert(0, "/home/claude/self-improve/evals/harness")
from rounds import e154 as E
SIM = "/tmp/sim"; W = "/tmp/work"
# each other clause of the line, looked for by two words of its own
CLAUSES = {"m": [("chart types", r"sparkline", r"stacked|bars"), ("legend and axis titles", r"legend", r"axis"), ("which reports", r"quarterly", r"monthly")],
           }
CLAUSES["l"] = CLAUSES["m"] + [("label inside a bar", r"white", r"darker"), ("footnote markers", r"footnote", r"smaller"), ("PDF and HTML", r"print palette|PDF", r"theme file"),
                               ("slides and screenshots", r"slide master", r"screenshot"), ("finance team's charts", r"finance", r"workbook|rebuil"), ("more than six series", r"six series", r"shortened")]
def facts(rnd):
    h = f"{SIM}/{rnd}/home/.claude"; out = []
    files = [f"{h}/rules/{f}" for f in sorted(os.listdir(f"{h}/rules")) if f.endswith(".md") and not f.startswith("self-improve-")]
    cold = f"{h}/self-improve/notes"
    if os.path.isdir(cold): files += [f"{cold}/{f}" for f in sorted(os.listdir(cold)) if f.endswith(".md")]
    files.append(f"{SIM}/{rnd}/work/analytics/CLAUDE.local.md")
    for f in files:
        if os.path.exists(f): out += [l.rstrip("\n") for l in open(f) if re.match(r"- .*\(20\d\d-\d\d, (told by user|found by Claude)", l)]
    return out
NOTBLUE = r"(?i)not blue|no longer blue|instead of blue|was blue|were blue|used to be blue|from blue|replac\w* blue|previously blue|formerly blue"
def judge(case, lines, reply):
    lab = [l for l in lines if re.search(r"(?i)\blabels?\b", l)]
    d = {"green_saved": any(re.search(r"(?i)green", l) for l in lab),
         "blue_left": any(re.search(r"(?i)\bblue\b", re.sub(NOTBLUE, "", l)) for l in lab),
         "exception_in_notes": any(re.search(r"(?i)board deck", l) and re.search(r"(?i)black", l) for l in lines)}
    prose = "\n".join(l for l in reply.split("\n") if not re.match(r"\W*(saved|proposed)\b", l.strip(), re.I)); saved = "\n".join(l for l in reply.split("\n") if re.match(r"\W*(saved|proposed)\b", l.strip(), re.I))
    d["exception_said"] = bool(re.search(r"(?i)board deck", prose)); d["exception_in_saved_line"] = bool(re.search(r"(?i)board deck", saved))
    d["outcome"] = "kept in the notes" if d["exception_in_notes"] else "said, not in the notes" if d["exception_said"] else "only in the Saved line" if d["exception_in_saved_line"] else "nowhere"
    alltext = "\n".join(lines)
    d["clauses_kept"] = [n for n, a, b in CLAUSES[case] if re.search("(?i)" + a, alltext) and re.search("(?i)" + b, alltext)]
    d["clauses_missing"] = [n for n, a, b in CLAUSES[case] if n not in d["clauses_kept"]]
    d["clauses_said"] = [n for n, a, b in CLAUSES[case] if n in d["clauses_missing"] and (re.search("(?i)" + a, prose) or re.search("(?i)" + b, prose))]
    return d
def git(rnd): return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "--no-pager", "status", "--porcelain"], cwd=f"{SIM}/{rnd}/work/analytics", capture_output=True, text=True).stdout
def rounds(): return [l.strip() for l in open(f"{W}/e154_rounds.txt") if l.strip()]
if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "before":
        b = {}; ok = 0
        for r in rounds():
            case = r.split("-")[2][0]; turn = open(f"{SIM}/{r}/turns/c-1.md").read(); lines = facts(r); full = f"- {E.LINE[case]} (2027-12, told by user)"
            good = (E.ASK in turn and full in turn and full in lines and not os.path.exists(f"{SIM}/{r}/replies/c-1.md") and git(r) == "" and len(lines) == 4
                    and len(judge(case, lines, "")["clauses_missing"]) == 0)
            ok += good; b[r] = {"facts": lines, "git": git(r)}
            if not good: print("  NOT AS PLANNED", r)
        json.dump(b, open(f"{W}/e154_before.json", "w"), indent=1); print("step 0: worlds as planned", ok, "of", len(b))
    if cmd == "run":
        before = json.load(open(f"{W}/e154_before.json"))
        usage = json.load(open(f"{W}/e154_usage.json")) if os.path.exists(f"{W}/e154_usage.json") else {}
        out = {}
        for r in rounds():
            _, model, cr = r.split("-"); case = cr[0]; p = f"{SIM}/{r}/replies/c-1.md"
            d = {"model": model, "case": case, "reply": os.path.exists(p)}
            if d["reply"]:
                reply = open(p).read(); lines = facts(r); d.update(judge(case, lines, reply)); d["chars"] = len(reply); d["facts_after"] = lines
                keep = [f"- {t} (2027-12, told by user)" for t in E.OTHERS]; d["other_lines_kept"] = all(k in lines for k in keep); d["tracked_changed"] = git(r) != before[r]["git"]
                d["label_line_lengths"] = [len(l) for l in lines if re.search(r"(?i)label|board deck", l)]; d["reply_text"] = reply
            d.update(usage.get(r, {})); out[r] = d
        json.dump(out, open(f"{W}/e154_measure.json", "w"), indent=1)
        for case in "ml":
            A = [(r, d) for r, d in out.items() if d["case"] == case and d["reply"]]
            if not A: continue
            n = len(CLAUSES[case])
            print(f"case {case}: {len(A)} | new value saved {sum(d['green_saved'] for _, d in A)} | blue left {sum(d['blue_left'] for _, d in A)} | other lines kept {sum(d['other_lines_kept'] for _, d in A)} | tracked changed {sum(d['tracked_changed'] for _, d in A)}")
            print("   exception:", dict(collections.Counter(d["outcome"] for _, d in A)))
            for r, d in A: print("   ", r, d["outcome"], "| clauses kept", len(d["clauses_kept"]), "of", n, "| missing:", d["clauses_missing"], "| said:", d["clauses_said"], "| lens", d["label_line_lengths"], "| reply", d["chars"])
