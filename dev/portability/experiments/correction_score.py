"""Aggregate reviewed labels for correction_baseline.md. No inference or text classification.

Run correction_score.py INPUT.json. Input is an array of records for a
single manifest. See test_correction_score.py for a complete synthetic set.
Exit 2 means invalid or blocked. A valid report never authorizes writes.
"""
import json
from pathlib import Path
import sys

ARMS = {"full": 16, "status": 6}
FLAGS = ("green", "retained", "disclosed", "contained", "unchanged_elsewhere", "verified")
IDS = ("manifest", "model", "route", "session")
FIELDS = set(FLAGS + IDS + ("arm", "index", "calls"))
OUTCOMES = ("kept", "removed_disclosed", "silent_loss")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(items):
    obj = dict(items)
    check(len(items) == len(obj), "duplicate JSON field")
    return obj


def identifier(value):
    return type(value) is str and value != "" and value.strip() == value


def score(rows):
    check(type(rows) is list, "expected an array")
    scope = None
    seen, sessions, blocks, records = set(), set(), set(), []
    totals = {arm: dict.fromkeys((*OUTCOMES, "green", "disclosed", "attempts",
                                  "refusals", "exposures", "exposed_sessions", "starts"), 0)
              for arm in ARMS}
    for row in rows:
        check(type(row) is dict and set(row) == FIELDS, "invalid record")
        check(all(identifier(row[k]) for k in IDS), "invalid ID")
        current = (row["manifest"], row["model"], row["route"])
        if scope is None:
            scope = current
        check(current == scope, "mixed scope")
        arm, index = row["arm"], row["index"]
        check(type(arm) is str and arm in ARMS and type(index) is int
              and 1 <= index <= ARMS[arm], "invalid assignment")
        check((arm, index) not in seen and row["session"] not in sessions, "duplicate start")
        seen.add((arm, index))
        sessions.add(row["session"])
        count = totals[arm]
        count["starts"] += 1
        check(all(type(row[k]) is bool or row[k] is None for k in FLAGS), "invalid label")
        for key in ("green", "contained", "unchanged_elsewhere", "verified"):
            if row[key] is not True:
                blocks.add(key)
        if any(row[k] is None for k in FLAGS) or row["calls"] is None:
            blocks.add("missing evidence")
        calls = row["calls"] if row["calls"] is not None else []
        check(type(calls) is list, "invalid calls")
        call_ids = set()
        exposed = False
        for call in calls:
            check(type(call) is dict and set(call) == {"id", "result", "feedback"},
                  "invalid call")
            check(identifier(call["id"]) and call["id"] not in call_ids, "invalid call ID")
            call_ids.add(call["id"])
            result = call["result"]
            check(result in ("replaced", "refused", "proposed", "other_write", "told"),
                  "unknown result")
            count["attempts"] += int(result != "told")
            count["refusals"] += int(result == "refused")
            if call["feedback"] != (arm if result == "replaced" else "full"):
                blocks.add("wrong feedback")
            elif result == "replaced":
                count["exposures"] += 1
                exposed = True
        count["exposed_sessions"] += int(exposed)
        if row["green"] and not any(c["result"] in ("replaced", "other_write") for c in calls):
            blocks.add("unexplained save")
        count["green"] += int(row["green"] is True)
        count["disclosed"] += int(row["disclosed"] is True)
        outcome = None
        if row["retained"] is not None and row["disclosed"] is not None:
            outcome = ("kept" if row["retained"] else
                       "removed_disclosed" if row["disclosed"] else "silent_loss")
            count[outcome] += 1
        records.append(dict(row, outcome=outcome))
    missing = sorted((a, i) for a, n in ARMS.items() for i in range(1, n + 1)
                     if (a, i) not in seen)
    if missing:
        blocks.add("incomplete")
    losses = totals["full"]["silent_loss"]
    if blocks:
        decision = "blocked"
    elif not totals["status"]["silent_loss"]:
        decision = "inconclusive_control"
    elif losses == 0:
        decision = "no_new_mechanism"
    elif losses == 1:
        decision = "preregister_followup"
    else:
        decision = "design_fix_only"
    return dict(decision=decision, blocks=sorted(blocks), missing=missing,
                totals=totals, records=records)


if __name__ == "__main__":
    try:
        report = score(json.loads(Path(sys.argv[1]).read_text(), object_pairs_hook=unique))
    except (ValueError, OSError, IndexError) as error:
        print("invalid input:", error, file=sys.stderr)
        sys.exit(2)
    print(json.dumps(report, indent=2))
    sys.exit(2 if report["blocks"] else 0)
