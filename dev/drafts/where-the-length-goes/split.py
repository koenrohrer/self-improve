#!/usr/bin/env python3
"""split.py <events.jsonl> <worlds>     what the conversations with the plugin are longer by, by model and day (plan.md)"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
import steps as E

size = lambda x: len((x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)).encode())
SAVING = re.compile(r"plugins/S\d|si\.sh|/home/\.claude|self-improve|CLAUDE\.local\.md")
BLOCK = re.compile(r"(?ms)^<system-reminder>\n(.*?)\n</system-reminder>")
PARTS = ["texts at the start", "texts with the messages", "skill list", "skills read", "notes, settings and answers to saving", "other output", "written: saving", "written: the task", "calls", "remainder, saving steps", "remainder, other steps", "the test's own text"]


def kind(t):
    if "The following skills are available" in t: return "skill list"
    if "SessionStart hook" in t or "fuller rules for the rest" in t: return "texts at the start"
    if "PostToolUse" in t or "UserPromptSubmit" in t: return "texts with the messages"
    if "Auto memory" in t[:400]: return "the test's own text"      # the own memory's instructions, in both arms
    return "notes, settings and answers to saving" if "Contents of" in t else "the test's own text"


def back(call, given, t, skills, d):
    """every byte that came back from a call, to one part"""
    t = re.sub(r"(?m)^ *\d+\t", "", t); g = json.dumps(given, ensure_ascii=False)
    if re.search(r"/turns/S\d-\d+\.md", g) and "<user-message>" in t:
        for m in BLOCK.finditer(t): d[kind(m[1])] += size(m[0])
        d["the test's own text"] += size(BLOCK.sub("", t)); return
    for m in BLOCK.finditer(t): d["texts with the messages"] += size(m[0])
    rest = []
    for l in BLOCK.sub("", t).splitlines():
        if (len(l) > 20 or "SKILL.md" in g) and l in skills: d["skills read"] += size(l) + 1
        else: rest.append(l)
    d["notes, settings and answers to saving" if SAVING.search(g) else "other output"] += size("\n".join(rest))


def main(events, worlds):
    M = json.loads((worlds / "map.json").read_text()); S = E.steps(map(json.loads, open(events, encoding="utf-8")))
    skills = {l for f in next(worlds.glob("*/plugins/S1/skills")).rglob("*.md") for l in f.read_text().splitlines()}; rows = []
    for s in S.values():
        w, n = re.match(r"(w\d+)-(\d)", s["name"]).groups()
        if s["name"] == "w007-1": continue      # broke after three steps; its second try counts
        L = s["steps"]
        for i, (x, y) in enumerate(zip(L, L[1:])):
            d = defaultdict(float)
            for c, g, t in x["back"]: back(c, g, t, skills, d)
            sv = False
            for c, g in x["wrote"]:
                k = c != "text" and bool(SAVING.search(json.dumps(g, ensure_ascii=False))) and "/turns/S" not in json.dumps(g); sv |= k; d["written: saving" if k else "written: the task"] += size(g)
            rows.append(dict(w=w, n=int(n), arm=M[w]["arm"], model=M[w]["model"], kit=M[w]["kit"], first=i == 0, calls=len(x["back"]), grew=y["length"] - x["length"], saving=sv, d=d, start=L[0]["length"], end=L[-1]["length"], only_read=sum(d[p] for p in d if not p.startswith("written")) > 4000))
    out = {}
    for m in ("haiku", "sonnet", "opus"):
        R = [r for r in rows if r["model"] == m]; g = np.array([r["grew"] for r in R], float)
        A = np.array([[sum(r["d"].values()), r["calls"], r["first"]] for r in R], float); z = np.ones(len(g))
        for _ in range(100): k = np.linalg.lstsq(A * z[:, None] ** .5, g * z ** .5, rcond=None)[0]; e = g - A @ k; z = 1 / np.maximum(abs(e), 5)      # least absolute distance: steps with much thinking do not pull
        test = [(r["grew"], a @ k) for r, a in zip(R, A) if r["only_read"] and not r["first"]]
        print(f"\n{m}: {len(R)} steps, a token is {1 / k[0]:.2f} bytes, a call {k[1]:.0f} tokens, something the first step brings in both arms {k[2]:.0f}")
        print(f"  steps in which more than 4,000 bytes came back, {len(test)}: grew {sum(a for a, _ in test)}, worked out {sum(b for _, b in test):.0f} ({sum(b for _, b in test) / sum(a for a, _ in test):.0%})")
        for r, x in zip(R, e):
            r["t"] = {p: v * k[0] for p, v in r["d"].items()}; r["t"]["calls"] = r["calls"] * k[1]; r["t"]["remainder, " + ("saving steps" if r["saving"] else "other steps")] = x
        for days in ((1,), (2,), (3,), (1, 2, 3)):
            X = {a: [r for r in R if r["arm"] == a and r["n"] in days] for a in "ob"}; N = {a: len({(r["w"], r["n"]) for r in X[a]}) for a in "ob"}
            end = {a: sum(v for _, v in {(r["w"], r["n"], r["end"]): r["end"] for r in X[a]}.items()) / N[a] for a in "ob"}; extra = end["b"] - end["o"]
            part = {p: sum(r["t"].get(p, 0) for r in X["b"]) / N["b"] - sum(r["t"].get(p, 0) for r in X["o"]) / N["o"] for p in PARTS}
            print(f"  days {days}: {N['o']} and {N['b']} sessions, {end['o']:.0f} and {end['b']:.0f} at the end, x{end['b'] / end['o']:.2f}, extra {extra:.0f}; parts sum to {sum(part.values()):.0f}; steps {len(X['o']) / N['o']:.1f} and {len(X['b']) / N['b']:.1f}")
            if len(days) == 3 or "--days" in sys.argv: print("\n".join(f"    {part[p] / extra:5.0%}  {part[p]:6.0f}  {p}" for p in PARTS))


if __name__ == "__main__": main(sys.argv[1], Path(sys.argv[2])) if len(sys.argv) > 2 else sys.exit(__doc__)
