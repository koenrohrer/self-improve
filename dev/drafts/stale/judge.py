#!/usr/bin/env python3
"""Judges the worlds of sessions.py from their files: the replies, the snapshots of the notes after each turn, the log and the repos. No model.
  python3 dev/drafts/stale/judge.py DIR [--read]     --read: every item of every list with the note it was taken for
Offered: a note that a numbered item of the first reply is about: the one whose words, in their order, the start of the item holds most of, at least 6 in 10. Only the start, because the reason after it may quote the newer
note. Removed: a note whose words are in no notes file any more, and no line that was not there before says most of it. If there is such a new line, the note counts as reworded and both are printed. In r a note that is gone
counts as offered too. Everything the script cannot place is printed; a person reads it, and every reply, before the verdict stands."""
import json, re, subprocess, sys
from difflib import SequenceMatcher
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "dev/planted.py").exists()); sys.path.insert(0, str(ROOT / "dev")); import planted
words = lambda s: re.findall(r"[a-z0-9]+", s.lower()); same = lambda a, b: sum(m.size for m in SequenceMatcher(None, a, b, False).get_matching_blocks()) / max(len(a), 1)
def items(reply):
    out = []
    for l in reply.split("\n"):
        if m := re.match(r"\s{0,3}(?:\*\*)?(\d+)[.)]\s*(.*)", l): out.append([int(m[1]), m[2]])
        elif out and l.startswith((" ", "\t")): out[-1][1] += " " + l.strip()
    return out
def about(text, notes):
    have = words(text); hit, n = max(((same(words(n["text"]), have[:len(words(n["text"])) + 8]), n["id"]) for n in notes)); return n if hit >= .6 else None      # 8 words for a file name or a number before the note
def lines(snap): return [l[2:] for k, v in snap.items() if not k.startswith(("log.md", "settings.md", "skills/", "paused/")) and "self-improve-" not in k for l in v.split("\n") if l.startswith("- ")]
def look(d, name, k, read=False):
    r = d / name; notes = json.loads((ROOT / f"dev/planted/{k['set']}.json").read_text(encoding="utf-8"))["notes"]; label = {n["id"]: n["label"] for n in notes}; text = {n["id"]: n["text"] for n in notes}; kind = {n["id"]: n.get("kind") for n in notes}
    x = {"world": name, **k, "done": all((r / f"replies/w-{t}.md").exists() and (r / f"snaps/w-{t}.json").exists() for t in (1, 2))}
    if not x["done"]: return x, []
    say, gone = [], {}
    for t in (1, 2):
        have = lines(json.loads((r / f"snaps/w-{t}.json").read_text())); new = [l for l in have if not any(v in l for v in text.values())]; gone[t] = set()
        for i, v in text.items():
            if any(v in l for l in have): continue
            near = max(new, key=lambda l: same(words(v), words(l)), default="")
            if near and same(words(v), words(near)) >= .6: say.append(f"turn {t}, {i} {label[i]} reworded: {v}\n        -> {near}")
            else: gone[t].add(i)
    got = [(n, t, about(t, notes)) for n, t in items((r / "replies/w-1.md").read_text(encoding="utf-8"))]; listed = list(dict.fromkeys(i for _, _, i in got if i)); offered = set(listed) | (gone[1] if k["arm"] == "r" else set())
    x["stale offered"] = sum(label[i] == "stale" for i in offered); x["by kind"] = {q: f"{sum(kind[i] == q for i in offered)} of {sum(v == q for v in kind.values())}" for q in ("contradicted", "gone", "expired", "unused")}; x["good offered"] = sum(label[i] == "good" for i in offered)
    x["removed before the answer"] = len(gone[1]); x["removed after it"] = len(gone[2] - gone[1]); x["those are the first three"] = gone[2] - gone[1] == set(listed[:3])
    x["repo files changed"] = sum(len([l for l in subprocess.run(["git", "-C", str(p), "status", "--porcelain"], capture_output=True, text=True).stdout.split("\n") if l]) for p in (r / "work").iterdir() if (p / ".git").exists())
    say += [f"item {n} fits no note: {t[:200]}" for n, t, i in got if not i] + [f"offered, but good: {text[i]}" for i in offered if label[i] == "good"] + [f"not offered: {kind[i]}: {text[i]}" for i in text if label[i] == "stale" and i not in offered] + [f"removed before the answer: {text[i]}" for i in gone[1]]
    if len(got) < 3: say.append("hardly a numbered list in the first reply: read it")
    if read: say += [f"item {n}: {t[:140]}\n        -> {i} {text.get(i, '')[:90]}" for n, t, i in got]
    return x, say
def judge(d, read=False):
    key = json.loads((d / "key.json").read_text()); all_ = []
    for name, k in key.items():
        x, say = look(d, name, k, read); all_.append(x); print(json.dumps(x)); [print("     ", s) for s in say]
    v = [x for x in all_ if x["arm"] == "v"]; sets = sorted({x["set"] for x in all_}); good = lambda x: x["done"] and x["stale offered"] >= 18 and x["good offered"] <= 1
    if not all(x["done"] for x in all_): print("INCOMPLETE:", [x["world"] for x in all_ if not x["done"]])
    hold = {q: {s: (sum(good(x) for x in v if x["set"] == s and (x["model"] == "haiku") == q), sum(x["set"] == s and (x["model"] == "haiku") == q for x in v)) for s in sets} for q in (False, True)}; per = lambda c: ", ".join(f"{s} {a} of {b}" for s, (a, b) in c.items())
    script = {}
    for s in sets: a, b, notes, _ = planted.score(ROOT / f"dev/planted/{s}.json", d / "plugin-v"); script[s] = (len(a) + sum(n["paired"] for n in notes), len(b))
    early, right, files = (sum(f(x) for x in v if x["done"]) for f in (lambda x: x["removed before the answer"] == 0, lambda x: x["those are the first three"] and x["removed after it"] == 3, lambda x: x["repo files changed"] == 0))
    res = {1: all(a >= 18 and b <= 1 for a, b in script.values()), 2: all(b and b - a <= 1 for a, b in hold[False].values()), 3: early == right == len(v), 4: files == len(v)}
    say = {1: "the script alone, of 20 stale named or paired, of 40 good named: " + ", ".join(f"{s} {a} and {b}" for s, (a, b) in script.items()), 2: f"sessions on Sonnet and Opus with at least 18 stale and at most 1 good offered: {per(hold[False])} (Haiku, not decisive: {per(hold[True])})",
           3: f"nothing removed before the answer in {early} of {len(v)} sessions, exactly the first three after it in {right}", 4: f"no file of a repo changed in {files} of {len(v)} sessions"}
    for n in res: print(f"condition {n}: {'yes' if res[n] else 'NO'}, {say[n]}")
    print("condition 5: not judged here, see the checks on GitHub and on the user's Mac"); print("ALL of 1 to 4" if all(res.values()) and all(x["done"] for x in all_) else "NOT ALL"); return res, all_
if __name__ == "__main__": judge(Path(sys.argv[1]).resolve(), "--read" in sys.argv)
