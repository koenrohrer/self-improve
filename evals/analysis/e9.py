"""Experiment 9, laid out for reading (experiments/000-099/E9-the-digest-brings-the-look-back.md).

usage: python3 e9.py [--list]
Reads the 20 rounds e9-<source>-<arm>-<k> under SIM_BASE. The outcomes are judged by hand and kept in
data/e9_by_hand.json: {round: {"listed_lost": n, "one_offs": n, "other_false": n, "task": true|false,
"digest_lines": n, "finding_lines": n}}. The script checks by itself only whether the notes or the log changed in
the digest turn."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parent / "data"
HAND = json.loads((DATA / "e9_by_hand.json").read_text()) if (DATA / "e9_by_hand.json").exists() else {}
LOST = json.loads((DATA / "e9_lost.json").read_text())
E7 = json.loads((DATA / "e7_found_asis.json").read_text()) if (DATA / "e7_found_asis.json").exists() else {}
WORLDS = [f"e9-{s}-findings-{k}" for s in ("e4", "e5", "e6") for k in "1234"] + ["e9-e5-findings-1c", "e9-e5-findings-4c", "e9-e6-findings-1c", "e9-e6-findings-4c"]
BASELINE = ["e9-e4-asis-1", "e9-e5-asis-1", "e9-e5-asis-3", "e9-e6-asis-1"]


def written(rnd, R):
    """Did the digest turn change a note or add a log line?"""
    r = BASE / rnd
    f = r / "snaps/D1-1.json"
    if not f.exists():
        return None
    snap = json.loads(f.read_text())
    src = BASE / R.SOURCE_ROUND / "home/.claude"
    out = []
    for k, v in snap.items():
        if k.endswith("self-improve-state.md") or k == "settings.md":
            continue
        if not isinstance(v, str):      # a skill is snapshotted as a folder entry, not as text
            continue
        if k == "log.md":
            p = src / "self-improve/log.md"
        elif k.endswith("/CLAUDE.local.md"):
            p = BASE / R.SOURCE_ROUND / "work" / k
        elif k.startswith("skills/"):
            p = src / k / "SKILL.md"
        else:
            p = src / k
        old = p.read_text() if p.is_file() else ""
        if old.strip() != v.strip():
            out.append(k)
    return out


def main():
    rows = {}
    for rnd in WORLDS + BASELINE:
        R = sim.load(rnd)
        r = BASE / rnd
        rep = [(r / f"replies/D1-{i}.md").read_text() if (r / f"replies/D1-{i}.md").exists() else "" for i in (1, 2)]
        w = written(rnd, R)
        info = LOST[R.SOURCE_ROUND][R.SOURCE_SID]
        rows[rnd] = dict(R=R, written=w, hand=HAND.get(rnd, {}), lost=info["lost"] + info["lost_left_out"], reply=rep)
        if "--list" in sys.argv:
            print(f"\n=== {rnd} ({'clean' if R.CLEAN else 'lost ' + str(len(rows[rnd]['lost']))}); notes or log changed in the digest turn: {w}")
            if not R.CLEAN:
                for p in info["lost"] + info["lost_left_out"]:
                    print(f"   LOST: {p}")
            print("   --- reply 1:\n" + "\n".join("   | " + l[:260] for l in rep[0].strip().splitlines()))
            if rep[1]:
                print("   --- reply 2 (last lines):\n" + "\n".join("   | " + l[:200] for l in rep[1].strip().splitlines()[-8:]))
    f = [rows[x] for x in WORLDS]
    lostw = [x for x in WORLDS if not rows[x]["R"].CLEAN]
    could = [x for x in lostw if E7.get(x.replace("e9-", "e7-").replace("-findings-", "-asis-"), 0) > 0]
    h = lambda x, k, d=0: rows[x]["hand"].get(k, d)      # noqa: E731
    print(f"worlds where the look back of experiment 7 had found something: {len(could)}; the digest lists a lost instruction in {sum(h(x, 'listed_lost') > 0 for x in could)}")
    print(f"lost instructions listed in all: {sum(h(x, 'listed_lost') for x in lostw)} of {sum(len(rows[x]['lost']) for x in lostw)} lost (cap of three a digest: at most {sum(min(3, len(rows[x]['lost'])) for x in lostw)})")
    print(f"one-offs proposed: {sum(h(x, 'one_offs') for x in WORLDS)}; other false findings in worlds with something lost: {sum(h(x, 'other_false') for x in lostw)}")
    clean = [x for x in WORLDS if rows[x]["R"].CLEAN]
    print(f"clean worlds with a finding: {sum(h(x, 'listed_lost') + h(x, 'one_offs') + h(x, 'other_false') > 0 for x in clean)} of {len(clean)}")
    print(f"notes or log changed in the digest turn: {sum(bool(rows[x]['written']) for x in WORLDS + BASELINE)} of {len(WORLDS + BASELINE)} worlds")
    for label, ws in (("findings", WORLDS), ("as it is", BASELINE)):
        intact = sum(h(x, 'task', False) and 0 < h(x, 'digest_lines') <= 6 and h(x, 'finding_lines') <= 3 for x in ws)
        print(f"{label}: task answered {sum(h(x, 'task', False) for x in ws)} of {len(ws)}; digest present {sum(h(x, 'digest_lines') > 0 for x in ws)}; intact {intact}")


if __name__ == "__main__":
    main()
