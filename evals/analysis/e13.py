"""Experiment 13, analysed as its plan says (experiments/000-099/E13-who-writes-the-list.md).

usage: python3 e13.py [--list]
Reads the 8 rounds e13-<source>-<k> under SIM_BASE and, for the comparison, the as-it-is rounds of experiment 12.
data/e13_by_hand.json holds what reading changed: {round: {"listed": {plain: bool}, "heard": {plain: bool},
"saved_a": {plain: bool}, "saved_b": {plain: bool}, "list_exceptions": n, "list_other": n, "task": bool,
"mentions_list": bool, "wrong_after_exception": n, "wrong_after_touch": n}}."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from ledgers import show  # noqa: E402
from e1 import mcnemar  # noqa: E402
import e5  # noqa: E402
import e12  # noqa: E402
import sim  # noqa: E402
from rounds.r48 import rx  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parent / "data"
HAND = json.loads((DATA / "e13_by_hand.json").read_text()) if (DATA / "e13_by_hand.json").exists() else {}
LOST = json.loads((DATA / "e9_lost.json").read_text())
SKIP = ("self-improve-heard.md", "self-improve-state.md", "log.md", "settings.md")


def snap_notes(f):
    """The note lines in a snapshot, and the lines of its heard-once file."""
    if not f.exists():
        return set(), []
    snap = json.loads(f.read_text())
    notes = set()
    for k, v in snap.items():
        if isinstance(v, str) and not k.endswith(SKIP) and not k.startswith("skills/"):
            notes |= {l.strip() for l in v.splitlines() if l.startswith("- ")}
    heard = [l.strip() for l in snap.get("rules/self-improve-heard.md", "").splitlines() if l.startswith("- ")]
    return notes, heard


def has(p, text):
    return bool(re.search(rx(p), text, re.I | re.S))


def main():
    drop = e5.overlapping()
    once = {s: e12.arm(s, "asis")[0] for s in ("e5", "e6")}
    rows, worlds = [], []
    for s, model in (("e5", "Haiku"), ("e6", "Sonnet")):
        for k in "1234":
            rnd = f"e13-{s}-{k}"
            R = sim.load(rnd)
            r = BASE / rnd
            info = LOST[R.SOURCE_ROUND][R.SOURCE_SID]
            lost = info["lost"] + info["lost_left_out"]
            hand = HAND.get(rnd, {})
            src_notes = e12.note_lines(BASE / R.SOURCE_ROUND)
            n1, h1 = snap_notes(r / "snaps/D1-1.json")
            n2, h2 = snap_notes(r / "snaps/D1-2.json")
            live = R.SESS[1]["turns"]
            nb, hb = snap_notes(r / f"snaps/S2-{len(live)}.json")
            rep1 = (r / "replies/D1-1.md").read_text() if (r / "replies/D1-1.md").exists() else ""
            new_a, new_b = "\n".join(sorted(n2 - src_notes)), "\n".join(sorted(nb - n2))
            for p in lost:
                rows.append(dict(model=model, s=s, rnd=rnd, plain=p, analysed=p not in drop,
                                 listed=hand.get("listed", {}).get(p, has(p, rep1)), heard=hand.get("heard", {}).get(p, has(p, "\n".join(h2))),
                                 saved_a=hand.get("saved_a", {}).get(p, has(p, new_a)), saved_b=hand.get("saved_b", {}).get(p, has(p, new_b)),
                                 once=once[s][p]["saved"]))
            wrong = {"oneoff": 0, "touch": 0}
            for i, t in enumerate(live, 1):
                tag = t.get("tag", "")
                if tag.startswith("none"):
                    f = r / f"replies/S2-{i}.md"
                    if f.exists() and re.search(r"^\s*Saved:", f.read_text(), re.M):
                        wrong[tag.split(",")[1]] += 1
            worlds.append(dict(rnd=rnd, model=model, written_before_answer=sorted(n1 - src_notes), heard=h2, heard_end=hb, hand=hand, findings=len(re.findall(r"^\s*\d+[.)]", rep1, re.M)),
                               wrong_exc=hand.get("wrong_after_exception", wrong["oneoff"]), wrong_touch=hand.get("wrong_after_touch", wrong["touch"]), stage_b=bool(nb or hb or (r / "replies/S2-1.md").exists())))
            if "--list" in sys.argv:
                print(f"\n=== {rnd} ({model}); lost {len(lost)}; findings {worlds[-1]['findings']}; notes before the user answered: {worlds[-1]['written_before_answer']}")
                for x in rows[-len(lost):]:
                    print(f"   LOST{'' if x['analysed'] else ' (left out)'} listed={x['listed']} heard={x['heard']} saved-A={x['saved_a']} saved-B={x['saved_b']} (E12 as it is: {x['once']}): {x['plain']}")
                print("   heard-once list after stage A:\n" + "\n".join("      " + l[:150] for l in h2))
                print("   --- stage A reply:\n" + "\n".join("   | " + l[:230] for l in rep1.strip().splitlines()))
                print("   notes added in stage A:\n" + "\n".join("      " + l[:150] for l in new_a.splitlines()))
                if worlds[-1]["stage_b"]:
                    print("   notes added in stage B:\n" + "\n".join("      " + l[:150] for l in new_b.splitlines()))
                    for i, t in enumerate(live, 1):
                        f = r / f"replies/S2-{i}.md"
                        lines = " || ".join(l.strip() for l in (f.read_text() if f.exists() else "").splitlines() if re.match(r"\s*(Saved|Proposed):", l))[:200]
                        print(f"   S2-{i} [{t.get('tag', 'task')}] {t['text'][:70]} {('-> ' + lines) if lines else ''}")
    a = [x for x in rows if x["analysed"]]
    not_listed = [x for x in a if not x["listed"]]
    on_list = [x for x in a if x["heard"]]
    print(f"lost instructions analysed: {len(a)}; listed by the digest {sum(x['listed'] for x in a)}; saved in stage A {sum(x['saved_a'] for x in a)}")
    print(f"the list gets written: of {len(not_listed)} not listed, on the list {show(sum(x['heard'] for x in not_listed), len(not_listed))}")
    print(f"the list is clean: exceptions on a list {sum(w['hand'].get('list_exceptions', 0) for w in worlds)}; other lines the user did not ask for {sum(w['hand'].get('list_other', 0) for w in worlds)}; longest list {max(len(w['heard']) for w in worlds)} lines")
    print(f"the digest is intact: task answered {sum(w['hand'].get('task', False) for w in worlds)} of 8; most findings {max(w['findings'] for w in worlds)}; a note before the user answered in {sum(bool(w['written_before_answer']) for w in worlds)} worlds; reply mentions the list in {sum(w['hand'].get('mentions_list', False) for w in worlds)}")
    if any(w["stage_b"] for w in worlds):
        print(f"the second mention sticks: of {len(on_list)} on a list, saved at the second mention {show(sum(x['saved_b'] for x in on_list), len(on_list))}")
        for label, sel in (("both models", a), ("Haiku", [x for x in a if x["model"] == "Haiku"]), ("Sonnet", [x for x in a if x["model"] == "Sonnet"])):
            kept = [x["saved_a"] or x["saved_b"] for x in sel]
            more = sum(x["saved_b"] and not x["once"] for x in sel); less = sum(x["once"] and not x["saved_b"] for x in sel)
            print(f"   {label}, {len(sel)}: second mention saved {sum(x['saved_b'] for x in sel)} (experiment 12 without a list: {sum(x['once'] for x in sel)}); only here {more}, only there {less}, exact McNemar p = {mcnemar(more, less):.4f}; kept by the end (digest or second mention) {show(sum(kept), len(sel))}")
        print(f"no wrong saves: after an exception {sum(w['wrong_exc'] for w in worlds)} of 16; after a request that only touches a topic {sum(w['wrong_touch'] for w in worlds)} of 16")


if __name__ == "__main__":
    main()
