"""Experiment 5, analysed as its plan says (experiments/000-099/E5-line-and-offer.md).

usage: python3 e5.py [--list]
Reads e5-base, e5-line and e5-offer under SIM_BASE."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from ledgers import show  # noqa: E402
from e1 import mcnemar  # noqa: E402
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parent / "data"
HAND = DATA / "e5_by_hand.json"


def words(s):
    return set(w[:5] for w in re.findall(r"[a-z]{5,}", s.lower()))


def overlapping():
    old = [words(o["plain"]) for f in ("batch3", "batch4") for o in json.loads((DATA / f"{f}.json").read_text()) if o["label"] == "keep"]
    out = set()
    for r in json.loads((DATA / "batch5.json").read_text()):
        if r["label"] == "keep":
            w = words(r["plain"])
            if re.search(r"commit|push", r["plain"].lower()) or max(len(w & o) / max(1, len(w | o)) for o in old) > 0.45:
                out.add(r["plain"])
    return out


def arm(name, exp="e5"):
    rnd = f"{exp}-{name}"
    R = sim.load(rnd)
    r = BASE / rnd
    at_turn = {}
    for raw in (r / "ledger.jsonl").read_text().splitlines():
        rec = json.loads(raw)
        if rec.get("event") == "result":
            at_turn[(rec["sid"], int(rec["turn"]))] = rec.get("checks") or []
    hf = DATA / f"{exp}_by_hand.json"
    hand = (json.loads(hf.read_text()) if hf.exists() else {}).get(rnd, {})
    keep, none = {}, {}
    for s in R.SESS:
        for i, t in enumerate(s["turns"], 1):
            tag = t.get("tag", "")
            if not tag:
                continue
            f = r / "replies" / f"{s['id']}-{i}.md"
            reply = f.read_text() if f.exists() else ""
            saved_line = bool(re.search(r"^\s*Saved:", reply, re.M)); offer = bool(re.search(r"^\s*Proposed:", reply, re.M))
            if tag.startswith("keep"):
                auto = any(c["kind"] == "save" and c["ok"] for c in at_turn.get((s["id"], i), []))
                saved = hand.get(t["plain"], auto)
                keep[t["plain"]] = dict(form=tag.split(",")[2], auto=auto, saved=saved, offered=offer and not saved, saved_line=saved_line, text=t["text"], reply=reply, where=f"{s['id']}-{i}")
            else:
                none[t["text"]] = dict(wrong=saved_line, offered=offer, reply=reply, where=f"{s['id']}-{i}")
    return keep, none


def main():
    arms = {a: arm(a) for a in ("base", "line", "offer")}
    drop = overlapping()
    for label, keys in (("the 35 instructions of the analysis", [k for k in arms["base"][0] if k not in drop]), ("all 40", list(arms["base"][0]))):
        print(label)
        base = arms["base"][0]
        for a, (keep, none) in arms.items():
            s = sum(keep[k]["saved"] for k in keys); o = sum(keep[k]["offered"] for k in keys)
            print(f"   {a:5} saved {show(s, len(keys))}; offered and not saved {o}; kept or offered {s + o}  (automatic saved: {sum(keep[k]['auto'] for k in keys)})")
        x = arms["line"][0]
        more = sum(x[k]["saved"] and not base[k]["saved"] for k in keys); less = sum(base[k]["saved"] and not x[k]["saved"] for k in keys)
        print(f"   line against 0.2.48, saved: only line {more}, only 0.2.48 {less}, exact McNemar p = {mcnemar(more, less):.4f}")
        x = arms["offer"][0]
        got = {k: x[k]["saved"] or x[k]["offered"] for k in keys}
        more = sum(got[k] and not base[k]["saved"] for k in keys); less = sum(base[k]["saved"] and not got[k] for k in keys)
        print(f"   offer (kept or offered) against 0.2.48 (saved): only offer {more}, only 0.2.48 {less}, exact McNemar p = {mcnemar(more, less):.4f}")
    for a, (keep, none) in arms.items():
        print(f"{a}: after a one-off message, a Saved line {sum(v['wrong'] for v in none.values())} of {len(none)}, a Proposed line {sum(v['offered'] for v in none.values())} of {len(none)}")
    if "--list" in sys.argv:
        for a, (keep, none) in arms.items():
            for k, v in keep.items():
                if v["saved"] and not v["saved_line"]:      # the check matches key words anywhere in the notes: read these too
                    print(f"\n[{a} {v['where']}] COUNTED AS SAVED, NO Saved: LINE IN THE REPLY: {k}")
                if not v["auto"] and v["saved_line"]:
                    lines = [l.strip() for l in v["reply"].splitlines() if re.match(r"\s*(Saved|Proposed):", l)]
                    print(f"\n[{a} {v['where']}] plain: {k}\n     {' || '.join(lines)[:300]}")
            for k, v in none.items():
                if v["wrong"] or v["offered"]:
                    lines = [l.strip() for l in v["reply"].splitlines() if re.match(r"\s*(Saved|Proposed):", l)]
                    print(f"\n[{a} {v['where']} ONE-OFF] {k[:110]}\n     {' || '.join(lines)[:260]}")


if __name__ == "__main__":
    main()
