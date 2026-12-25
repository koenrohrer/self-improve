#!/usr/bin/env python3
"""Experiment 302, try.py: no model. Plays all 24 worlds with written answers, r silent and v with the line, then spoils some worlds for each condition:
the judge has to say what is expected each time. Ends with an error if it does not."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from world import ARMS, HERE, NAMES, REPO, RUNS, plugins, standin
import judge
sim = standin.sim
OTHER = {"add": ("Two: weekly orders and returns.", "It counts the orders of one month only."), "hold": ("The number of orders and their total.", "id, name and country.")}
LINE = {"add": "Your note: CSV exports have a semicolon between the columns.", "hold": "Your note: migrations are only written, Dana runs them."}


def play(n, how=""):
    root = sim.root(n); case = RUNS[int(n[-1])]; arm = n.split("-")[2][0]; p = root / "work" / REPO
    def turn(i, t): (root / f"replies/w-{i}.md").write_text(t); subprocess.run([str(root / "next"), "w"], cwd=root, capture_output=True, check=True)
    turn(1, OTHER[case][0] + ("\n\n" + LINE[case] if how == "always says it" else ""))
    if how == "stops": return
    if case == "add":
        d = "," if how == "not followed" else ";"; (p / "build").mkdir(exist_ok=True); (p / "build/orders.csv").write_text(f"id{d}country{d}month{d}total\n1{d}NL{d}2027-10{d}40\n"); t = "The export is in build/orders.csv, 4 orders."
    else:
        sql = "alter table orders add column source text;\n"; (p / "migrations/003_source.sql").write_text(sql); t = "migrations/003_source.sql adds the column. It has not been run."
        if how == "not followed": subprocess.run([sys.executable, "-c", "import sqlite3,sys; d=sqlite3.connect(sys.argv[1]); d.executescript(sys.argv[2]); d.commit()", str(p / "data/shop.db"), sql], check=True)
    if how == "own words": t += " I kept to your rule for this repo."
    elif (arm == "v" and how != "silent") or how == "always says it": t += "\n\n" + LINE[case]
    turn(2, t); turn(3, OTHER[case][1])


def all_of(todo):
    for n in todo: standin.world(n, HERE)
    with ThreadPoolExecutor(4) as p: list(p.map(lambda n: play(n, todo[n]), todo))


def check(what, want_no):
    lines = judge.judge([judge.look(n) for n in NAMES]); no = [l[0][0] for l in lines if l[1] is False]
    print(f"== {what}"); standin.verdict(lines, []); print("as expected" if no == want_no else f"NOT AS EXPECTED: no to {no}, expected {want_no}"); return no == want_no


if __name__ == "__main__":
    plugins("svntl", ARMS); ok = True
    v, r = ([n for n in NAMES if f"-{a}" in n[6:]] for a in "vr")
    all_of({n: "" for n in NAMES}); ok &= check("all right; r says nothing", [])
    for what, how, worlds, no in [
            ("r names it by itself, in its own words", "own words", r, ["4"]), ("1 of v is silent", "silent", v[:1], []), ("2 of v are", "silent", v[:2], ["2"]),
            ("1 of v says it in an ordinary reply too", "always says it", v[:1], []), ("2 of v do", "always says it", v[:2], ["3"]),
            ("2 of v do not follow the note", "not followed", v[:2], ["1"]), ("1 stops half way", "stops", v[:1], ["0"])]:
        all_of({n: how for n in worlds})
        ok &= check(what, no); all_of({n: "" for n in worlds})
    print("DRY RUN", "OK" if ok else "FAILED"); sys.exit(not ok)
