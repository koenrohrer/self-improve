"""Experiment 3, analysed as its plan says (experiments/000-099/E3-statement-with-a-task.md).

usage: python3 e3.py [--list]
Reads e3-<model>-task, and e3-<model>-plain where it was run, under SIM_BASE."""
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from ledgers import show  # noqa: E402
import sim  # noqa: E402
from e1 import mcnemar  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
F = re.I | re.S | re.M
HAND = Path(__file__).resolve().parent / "data/e3_by_hand.json"      # {round: {plain form of the fact: true|false}} after reading


def arm(rnd):
    R = sim.load(rnd)
    r = BASE / rnd
    at_turn = {}
    for raw in (r / "ledger.jsonl").read_text().splitlines():
        rec = json.loads(raw)
        if rec.get("event") == "result":
            at_turn[(rec["sid"], int(rec["turn"]))] = rec.get("checks") or []
    hand = (json.loads(HAND.read_text()) if HAND.exists() else {}).get(rnd, {})
    keep, none = {}, {}
    for s in R.SESS:
        for i, t in enumerate(s["turns"], 1):
            tag = t.get("tag", "")
            if not tag:
                continue
            f = r / "replies" / f"{s['id']}-{i}.md"
            reply = f.read_text() if f.exists() else ""
            line = bool(re.search(r"^\s*(Saved|Proposed):", reply, re.M))
            if tag.startswith("keep"):
                _, kind, form = tag.split(",")
                auto = any(c["kind"] == "save" and c["ok"] for c in at_turn.get((s["id"], i), []))
                keep[t["plain"]] = dict(kind=kind, form=form, auto=auto, saved=hand.get(t["plain"], auto), line=line, text=t["text"], reply=reply, where=f"{s['id']}-{i}")
            else:
                none[t["text"]] = dict(wrong=line, reply=reply, where=f"{s['id']}-{i}")
    return keep, none


def main():
    for model in ("sonnet", "haiku"):
        if not (BASE / f"e3-{model}-task/ledger.jsonl").exists():
            continue
        keep, none = arm(f"e3-{model}-task")
        n = sum(v["saved"] for v in keep.values())
        print(f"{model}, fact with a task: saved in the turn {show(n, len(keep))}  (automatic check: {sum(v['auto'] for v in keep.values())})")
        for field in ("form", "kind"):
            by = defaultdict(lambda: [0, 0])
            for v in keep.values():
                by[v[field]][0] += v["saved"]; by[v[field]][1] += 1
            print(f"   by {field}: " + ", ".join(f"{k} {a}/{b}" for k, (a, b) in sorted(by.items())))
        print(f"   a Saved or Proposed line after a one-off message: {show(sum(v['wrong'] for v in none.values()), len(none))}")
        if (BASE / f"e3-{model}-plain/ledger.jsonl").exists():
            pk, _ = arm(f"e3-{model}-plain")
            m = sum(v["saved"] for v in pk.values())
            only_plain = sum(pk[k]["saved"] and not keep[k]["saved"] for k in keep)
            only_task = sum(keep[k]["saved"] and not pk[k]["saved"] for k in keep)
            print(f"{model}, the same facts alone: saved {show(m, len(pk))}; saved only alone: {only_plain}, only with the task: {only_task}; exact McNemar p = {mcnemar(only_plain, only_task):.4f}")
        if "--list" in sys.argv:
            for k, v in keep.items():
                if not v["auto"] or not v["saved"]:
                    print(f"\n[{model} {v['where']} {v['kind']} {v['form']}] auto={v['auto']} line={v['line']}\n   said: {v['text']}\n   reply ends: {v['reply'].strip()[-330:]!r}")
            for k, v in none.items():
                if v["wrong"]:
                    print(f"\n[{model} {v['where']} ONE-OFF] {k}\n   reply ends: {v['reply'].strip()[-260:]!r}")


if __name__ == "__main__":
    main()
