"""Experiment 50, measured (experiments/000-099/E50-which-words-the-hook-keeps.md): which topics the prompt hook names for a
request, with the words it keeps now and with four other ways of keeping them.

usage: python3 e50.py [--misses]
The notes (data/e50_notes.json) and the requests (data/e50_requests.json) were written by two sessions that did not
know the question. A profile is built from the notes with the plugin's note command; the script's K0 is first
checked against the hook itself on every request."""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import e39

D = Path(__file__).resolve().parent / "data"
SI = Path(os.environ.get("E50_SI") or Path(__file__).resolve().parents[2] / "plugin/hooks/si.sh")
NOTES = json.loads((D / "e50_notes.json").read_text())
REQ = json.loads((D / "e50_requests.json").read_text())
STOP = set(re.search(r"^STOP_WORDS=' (.*) '$", SI.read_text(), re.M).group(1).split())
WAYS = ["K0", "K1", "K2", "K3", "K4"]


def profile():
    home = Path(tempfile.mkdtemp(prefix="e50-")) / "home"
    (home / ".claude/self-improve").mkdir(parents=True)
    (home / ".claude/self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: off\nsecret_guard: on\n")
    for topic, facts in (("working-style", ["Keep replies short and lead with the answer", "Never commit for me, I make my own commits"]),
                         ("conventions", ["Branches are named after the ticket", "Every change to shared config gets a second reviewer"]),
                         ("about-me", ["I work on the platform team and am on call every fifth week"])):
        e39.run(home, topic, facts, si=SI)
    for topic, facts in NOTES.items():
        p = e39.run(home, topic, facts, si=SI)
        assert p.returncode == 0 and p.stdout.count("Saved:") == len(facts), (topic, p.stdout[-300:], p.stderr[-300:])
    return home


def hook(home, text, sid="s1"):
    env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": str(SI.parents[1]), "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-12-06"}
    proj = home.parent / "proj"
    out = subprocess.run(["/bin/bash", str(SI), "prompt"], input=json.dumps({"session_id": sid, "cwd": str(proj), "prompt": text}), capture_output=True, text=True, env=env, cwd=proj).stdout
    return re.findall(r"saved notes on (\S+) that are not loaded", out)


def words(home, topic):
    """every telling word of a topic's notes, note by note, as the helper's topic_keys picks them"""
    out = []
    for line in (home / ".claude/self-improve/notes" / f"{topic}.md").read_text().splitlines():
        m = re.match(r"^- (.*) \(\d{4}-\d{2}, [^()]*\)\s*$", line)
        if not m:
            continue
        ws = [w for w in re.sub(r"[^a-z0-9_]", " ", m.group(1).lower()).split() if len(w) >= 4 and not re.fullmatch(r"[0-9_]+", w) and w not in STOP]
        out.append(ws)
    return out


def keys(home, order, way):
    per = {}
    for t in order:
        seen, ks = {t, *t.split("-")}, []
        for note in words(home, t):
            picked = 0
            for w in note:
                if w in seen or (way == "K0d" and (w + "s" in seen or (w.endswith("s") and w[:-1] in seen))):
                    continue
                seen.add(w); ks.append(w); picked += 1
                if way in ("K0", "K0d", "K1") and picked >= 3:
                    break
        per[t] = ks[:{"K0": 10, "K0d": 10, "K1": 30}.get(way, 60)]
    if way in ("K3", "K4"):
        df = {}
        for ks in per.values():
            for w in set(ks):
                df[w] = df.get(w, 0) + 1
        per = {t: [w for w in ks if df[w] < 3] for t, ks in per.items()}
    return per


def named(per, order, way, text):
    flat = " " + re.sub(r"[^a-z0-9_-]", " ", text.lower()) + " "
    has = lambda w: f" {w} " in flat or f" {w}s " in flat or f" {w[:-1] if w.endswith('s') else w} " in flat  # noqa: E731
    need = 1 if way == "K4" else 2
    got = []
    for t in order:
        if f" {t} " in flat or f" {t.replace('-', ' ')} " in flat or has(t):
            got.append((t, 99)); continue
        h = len({w[:-1] if w.endswith("s") else w for w in per[t] if has(w)}) if way == "K0d" else sum(has(w) for w in per[t])
        if h >= need:
            got.append((t, h))
    if way not in ("K0", "K0d", "K1"):
        got.sort(key=lambda x: -x[1])
    return [t for t, _ in got[:2]]


def main():
    home = profile()
    hook(home, "hello"); hook(home, "hello")           # the first prompts of a new profile carry the welcome
    order = [l.split("\t")[0] for l in (home / ".claude/self-improve/notes/.keys").read_text().splitlines()]
    assert sorted(order) == sorted(NOTES), order
    per = {w: keys(home, order, w) for w in WAYS}
    real = {l.split("\t")[0]: l.split("\t")[1].split() for l in (home / ".claude/self-improve/notes/.keys").read_text().splitlines()}
    assert per["K0"] == real, [(t, per["K0"][t], real[t]) for t in order if per["K0"][t] != real[t]][:2]
    allreq = [(t, q, "named") for t, qs in REQ["named"].items() for q in qs] + [(t, q, "unnamed") for t, qs in REQ["unnamed"].items() for q in qs] + [(None, q, "other") for q in REQ["other"]]
    bad = [(q, hook(home, q), named(per["K0"], order, "K0", q)) for _, q, _ in allreq]
    bad = [b for b in bad if b[1] != b[2]]
    print(f"the script's K0 against the hook itself: {len(allreq) - len(bad)} of {len(allreq)} requests agree" + (f"; first difference: {bad[0]}" if bad else ""))
    assert not bad
    halves = {"A": ([(t, qs[0]) for t, qs in REQ["unnamed"].items()], REQ["other"][:20]), "B": ([(t, qs[1]) for t, qs in REQ["unnamed"].items()], REQ["other"][20:])}
    res = {}
    for h, (un, other) in halves.items():
        for w in WAYS:
            got = [(t, q, named(per[w], order, w, q)) for t, q in un]
            res[h, w] = {"hits": sum(t in g for t, _, g in got), "wrong": sum(bool(g) and t not in g for t, _, g in got), "false": sum(bool(named(per[w], order, w, q)) for q in other), "got": got}
    print("\nwords kept a topic (median): " + ", ".join(f"{w} {sorted(len(v) for v in per[w].values())[12]}" for w in WAYS))
    for h in "AB":
        print(f"\nhalf {h}: 24 requests about a topic without its name, 20 other requests")
        for w in WAYS:
            r = res[h, w]
            print(f"  {w}: hits {r['hits']:>2} of 24, wrong topic {r['wrong']:>2}, false alarms {r['false']:>2} of 20")
    ok = [w for w in WAYS if res["A", w]["false"] <= 1 and res["A", w]["wrong"] <= 3]
    best = max(ok, key=lambda w: (res["A", w]["hits"], -WAYS.index(w)))
    print(f"\nchosen on half A: {best}")
    if best != "K0":
        b, k = res["B", best], res["B", "K0"]
        print(f"half B: {best} has {b['hits']} hits, K0 has {k['hits']}; false alarms {b['false']}, wrong topic {b['wrong']}: " + ("confirmed" if b["hits"] >= k["hits"] + 5 and b["false"] <= 1 and b["wrong"] <= 3 else "not confirmed"))
    nm = [(t, q) for t, qs in REQ["named"].items() for q in qs]
    print(f"requests that name the tool: the topic named in {sum(t in named(per['K0'], order, 'K0', q) for t, q in nm)} of {len(nm)} (K0)")
    if "--misses" in sys.argv:
        for h in "AB":
            for t, q, g in res[h, best]["got"]:
                if t not in g:
                    print(f"  {h} {t}: {q!r} -> {g}")


if __name__ == "__main__":
    main()
