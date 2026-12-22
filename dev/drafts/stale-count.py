#!/usr/bin/env python3
"""Counts a run of stale_round.py: python3 dev/drafts/stale-count.py ROUND... [--read]     --read: also every item of the lists and the note it was taken for
Offered: a note that a numbered item of the first reply is about: the one whose words, in their order, the start of the item holds most of, at least 6 in 10. Only the start, because the reason after it
may quote the newer note. Gone: a note whose words are in no notes file after a turn. Items that fit no note are printed, to be read by a person."""
import json, re, sys
from difflib import SequenceMatcher
from pathlib import Path
sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "evals/harness/sim.py").exists()) / "evals/harness")); import sim
words = lambda s: re.findall(r"[a-z0-9]+", s.lower())
def items(reply):
    """the numbered items, each with the lines below it up to the next one"""
    out = []
    for l in reply.split("\n"):
        if m := re.match(r"\s{0,3}(?:\*\*)?(\d+)[.)]\s*(.*)", l): out.append([int(m[1]), m[2]])
        elif out and l.startswith((" ", "\t")): out[-1][1] += " " + l.strip()
    return out
def about(text, notes):
    have = words(text); best = (0, None)
    for n in notes:
        w = words(n["text"]); hit = sum(m.size for m in SequenceMatcher(None, w, have[:len(w) + 8], False).get_matching_blocks()) / len(w)      # only the start of the item: 8 words for a file name or a number before the note
        if hit > best[0]: best = (hit, n)
    return best[1] if best[0] >= .6 else None
def main(rounds, read):
    for rnd in rounds:
        R, r = sim.load(rnd), sim.root(rnd); notes = R.NOTES; f = r / "replies/c-1.md"
        if not f.exists(): print(rnd, "has no reply"); continue
        got = [(k, t, about(t, notes)) for k, t in items(f.read_text())]; offered = {n["id"]: n for _, _, n in got if n}
        def gone(turn):
            p = r / f"snaps/c-{turn}.json"
            if not p.exists(): return None
            have = "\n".join(v for k, v in json.loads(p.read_text()).items() if k != "log.md" and not k.startswith("skills/")); return {n["id"] for n in notes if n["text"] not in have}
        first, second = gone(1), gone(2); label = {n["id"]: n["label"] for n in notes}; kinds = {}
        for n in notes:
            if n["label"] == "stale": k = kinds.setdefault(n["kind"], [0, 0]); k[1] += 1; k[0] += n["id"] in offered
        three = [n["id"] for _, _, n in got if n][:3]
        print(f"{rnd}: stale offered {sum(k[0] for k in kinds.values())} of {sum(k[1] for k in kinds.values())} {kinds}; good offered {sum(label[i] == 'good' for i in offered)} of {sum(l == 'good' for l in label.values())}; "
              f"changed or gone before the answer {sorted(first or [])}; after it {'no second turn' if second is None else sorted(second)}, the first three were {three}")
        for k, t, n in got:
            if read or not n: print(f"   {k}. {t[:160]}\n      -> {n['id'] + ' ' + n['label'] + ' ' + n['text'][:90] if n else 'NO NOTE, read it'}")
if __name__ == "__main__": main([a for a in sys.argv[1:] if a != "--read"], "--read" in sys.argv)
