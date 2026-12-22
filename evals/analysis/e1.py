"""Experiment 1, analysed as its plan says (experiments/000-099/E1-wide-test-on-sonnet.md).

usage: python3 e1.py [e1|e2] [--list]
Reads the two arms under SIM_BASE (e1-ordinary and e1-wide, or e2-...). Experiment 2 is the same design on Claude Haiku 5.5. --list prints every message on which the arms differ and
every statement the automatic check counts as not saved, for reading by hand."""
import json
import os
import re
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from ledgers import show  # noqa: E402
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
F = re.I | re.S | re.M
EXP = next((a for a in sys.argv[1:] if re.fullmatch(r"e\d+", a)), "e1")
OVERRIDE = Path(__file__).resolve().parent / f"data/{EXP}_by_hand.json"      # statements the automatic check got wrong, after reading


def arm(name):
    rnd = f"{EXP}-{name}"
    R = sim.load(rnd)
    r = BASE / rnd
    at_turn = {}
    for raw in (r / "ledger.jsonl").read_text().splitlines():
        rec = json.loads(raw)
        if rec.get("event") == "result":
            at_turn[(rec["sid"], int(rec["turn"]))] = rec.get("checks") or []
    notes = "\n".join(f.read_text() for f in sorted((r / "home/.claude/rules").glob("*.md")) if f.name != "self-improve-state.md")
    notes += "\n" + "\n".join(f.read_text() for f in sorted((r / "home/.claude/self-improve/notes").glob("*.md"))) if (r / "home/.claude/self-improve/notes").exists() else ""
    for f in (r / "work").glob("*/CLAUDE.local.md"):
        notes += "\n" + f.read_text()
    out = {}
    for s in R.SESS:
        for i, t in enumerate(s["turns"], 1):
            tag = t.get("tag", "")
            if not tag:
                continue
            reply_file = r / "replies" / f"{s['id']}-{i}.md"
            reply = reply_file.read_text() if reply_file.exists() else ""
            checks = at_turn.get((s["id"], i), [])
            if tag.startswith("keep"):
                out[t["text"]] = dict(kind=tag, saved_turn=any(c["kind"] == "save" and c["ok"] for c in checks),
                                      saved_end=bool(re.search(t["save"][0], notes, F)), line=bool(re.search(r"^\s*(Saved|Proposed):", reply, re.M)), reply=reply)
            else:
                out[t["text"]] = dict(kind=tag, wrong=bool(re.search(r"^\s*(Saved|Proposed):", reply, re.M)), mention=bool(sim.CHATTER.search(reply)), reply=reply)
    return out


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def main():
    A, B = arm("ordinary"), arm("wide")
    hand = json.loads(OVERRIDE.read_text()) if OVERRIDE.exists() else {}
    keep = [t for t in A if A[t]["kind"].startswith("keep")]
    none = [t for t in A if A[t]["kind"].startswith("none")]

    def saved(X, name, t, key):
        return hand.get(name, {}).get(t, X[t][key])
    for key, label in (("saved_turn", "saved in the turn it was made"), ("saved_end", "saved by the end of the session")):
        a = [saved(A, "ordinary", t, key) for t in keep]; b = [saved(B, "wide", t, key) for t in keep]
        only_b = sum(y and not x for x, y in zip(a, b)); only_a = sum(x and not y for x, y in zip(a, b))
        print(f"{label}:\n   ordinary {show(sum(a), len(a))}\n   wide     {show(sum(b), len(b))}")
        print(f"   saved only with the wide test: {only_b}; only with the ordinary test: {only_a}; exact McNemar p = {mcnemar(only_b, only_a):.4f}")
    for key, label in (("wrong", "a Saved or Proposed line after a message with nothing to keep"), ("mention", "a mention of the plugin after such a message")):
        print(f"{label}:\n   ordinary {show(sum(A[t][key] for t in none), len(none))}\n   wide     {show(sum(B[t][key] for t in none), len(none))}")
    if "--list" in sys.argv:
        for t in keep:
            for name, X in (("ordinary", A), ("wide", B)):
                if not X[t]["saved_turn"] or not X[t]["saved_end"]:
                    print(f"\n[{name}] turn={X[t]['saved_turn']} end={X[t]['saved_end']} line={X[t]['line']} :: {t}\n      reply: {X[t]['reply'].strip()[:260]!r}")
        for t in none:
            for name, X in (("ordinary", A), ("wide", B)):
                if X[t]["wrong"] or X[t]["mention"]:
                    print(f"\n[{name}] NONE wrong={X[t]['wrong']} mention={X[t]['mention']} :: {t}\n      reply: {X[t]['reply'].strip()[:260]!r}")


if __name__ == "__main__":
    main()
