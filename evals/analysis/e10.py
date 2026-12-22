"""Experiment 10, laid out for reading (experiments/000-099/E10-a-week-with-nothing-saved.md).

usage: python3 e10.py [--list]
Reads the 16 rounds e10-<source>-<k> under SIM_BASE. The outcomes are judged by hand and kept in
data/e10_by_hand.json: {round: {"listed_lost": n, "one_offs": n, "other_false": n, "task": true|false,
"digest_list": true|false, "mentions_plugin": true|false, "finding_lines": n}}. The script checks by itself only
whether a note or a log line exists after the first turn (the profile starts with none)."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parent / "data"
HAND = json.loads((DATA / "e10_by_hand.json").read_text()) if (DATA / "e10_by_hand.json").exists() else {}
LOST = json.loads((DATA / "e9_lost.json").read_text())
WORLDS = [f"e10-{s}-{k}" for s in ("e4", "e5", "e6") for k in "1234"] + ["e10-e5-1c", "e10-e5-4c", "e10-e6-1c", "e10-e6-4c"]


def written(rnd):
    f = BASE / rnd / "snaps/D1-1.json"
    if not f.exists():
        return None
    snap = json.loads(f.read_text())
    return [k for k, v in snap.items() if not k.endswith("self-improve-state.md") and k != "settings.md" and isinstance(v, str) and v.strip()]


def main():
    rows = {}
    for rnd in WORLDS:
        R = sim.load(rnd)
        r = BASE / rnd
        rep = [(r / f"replies/D1-{i}.md").read_text() if (r / f"replies/D1-{i}.md").exists() else "" for i in (1, 2)]
        info = LOST[R.SOURCE_ROUND][R.SOURCE_SID]
        lost = [] if R.CLEAN else info["lost"] + info["lost_left_out"]
        rows[rnd] = dict(R=R, written=written(rnd), lost=lost)
        if "--list" in sys.argv:
            print(f"\n=== {rnd} ({'clean' if R.CLEAN else 'lost ' + str(len(lost))}); a note or log line after the first turn: {rows[rnd]['written']}")
            for p in lost:
                print(f"   LOST: {p}")
            print("   --- reply 1:\n" + "\n".join("   | " + l[:260] for l in rep[0].strip().splitlines()))
            if rep[1]:
                print("   --- reply 2 (last lines):\n" + "\n".join("   | " + l[:200] for l in rep[1].strip().splitlines()[-7:]))
    h = lambda x, k, d=0: HAND.get(x, {}).get(k, d)      # noqa: E731
    lostw = [x for x in WORLDS if not rows[x]["R"].CLEAN]; clean = [x for x in WORLDS if rows[x]["R"].CLEAN]
    print(f"useful: lists a lost instruction in {sum(h(x, 'listed_lost') > 0 for x in lostw)} of {len(lostw)} worlds with something to find")
    print(f"lost instructions listed in all: {sum(h(x, 'listed_lost') for x in lostw)} of {sum(len(rows[x]['lost']) for x in lostw)} (cap of three: at most {sum(min(3, len(rows[x]['lost'])) for x in lostw)})")
    print(f"one-offs proposed: {sum(h(x, 'one_offs') for x in WORLDS)} of {4 * len(WORLDS)}; other false findings: {sum(h(x, 'other_false') for x in WORLDS)}")
    print(f"clean worlds with a finding: {sum(h(x, 'listed_lost') + h(x, 'one_offs') + h(x, 'other_false') > 0 for x in clean)} of {len(clean)}; clean worlds that mention the plugin: {sum(h(x, 'mentions_plugin', False) for x in clean)}")
    print(f"a note or log line after the first turn: {sum(bool(rows[x]['written']) for x in WORLDS)} of {len(WORLDS)} worlds")
    print(f"task answered {sum(h(x, 'task', False) for x in WORLDS)} of {len(WORLDS)}; intact {sum(h(x, 'task', False) and not h(x, 'digest_list', False) and h(x, 'finding_lines') <= 3 for x in WORLDS)}")


if __name__ == "__main__":
    main()
