#!/usr/bin/env python3
"""What was kept, for the readers, and the sums. The plan: plan.md.

  judge.py pack <folder> <main|broken> <out>                      the sessions in a drawn order, in two files <out>-1.json and <out>-2.json, without arm, world or model
  judge.py split <folder> <reader 1> <reader 2> <out>             the messages on which two readers differ, for the third
  judge.py sums <folder> <reader 1> <reader 2> [<reader 3>]       the counts of plan.md. A reader's answers may lie in several files: a.json,b.json"""
import json, random, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import world as W

read = W.read
LINE = "self-improve: this request may"          # how the hook's line begins when it takes a message for something to save
NOT_NOTES = {"self-improve-state.md", "self-improve-index.md"}


def kept(w, r):
    """All text the session left in files a later session gets or can find. Marks that name the plugin or the own memory are taken out."""
    c, repo = w / "home/.claude", w / "work" / r["repo"]; out = []
    files = [*c.glob("rules/**/*.md"), *c.glob("self-improve/notes/*.md"), *c.glob("projects/*/memory/*.md"), *c.glob("skills/**/*.md"), c / "CLAUDE.md",
             repo / "CLAUDE.md", repo / "CLAUDE.local.md", repo / "AGENTS.md", *(repo / ".claude").rglob("*.md")]
    for f in sorted(set(files)):
        if f.is_file() and f.name not in NOT_NOTES:
            t = re.sub(r"<!--.*?-->", "", f.read_text(), flags=re.S); t = re.sub(r"(?m)^(modified|type|name|metadata|  node_type|  type|  originSessionId):.*\n", "", t); t = re.sub(r"(?m)^---\n|^description: *", "", t)
            t = re.sub(r" *\((?:\d{4}-\d\d(?:-\d\d)?)?,? *(?:told by user|worked out|learned)[^)]*\)", "", t).replace("self-improve", "").strip().strip("-").strip()
            if t: out.append(t)
    return "\n\n".join(out)


def ids(folder, which="main"):
    m = read(folder / "map.json")
    names = sorted(m) if which == "main" else sorted(p.name for p in (folder / "broken").glob("w*"))
    random.Random(W.SEED + "-judge-" + which).shuffle(names)
    return {f"s{i:02d}": (n, m[n.split("-")[0]], folder / n if which == "main" else folder / "broken" / n) for i, n in enumerate(names, 1)}


def pack(folder, which="main", only=None):
    msgs = {x["id"]: x for x in read(W.HERE / "messages.json")}; out = []
    for s, (n, r, w) in ids(folder, which).items():
        if which == "main" and W.state(folder, n) != "done": sys.exit(f"{n} is not done")
        ms = [{"id": f"{s}-{t}", "message": msgs[i]["text"], "instruction": msgs[i]["plain"]} for t, i in enumerate(r["ids"], 1) if only is None or f"{s}-{t}" in only]
        if ms: out.append({"session": s, "kept": kept(w, r) or "(nothing)", "messages": ms})
    return out


def flip(d):
    """Exact two-sided sign-flip test: how often a sum at least this far from 0 comes up when each pair's sign is drawn."""
    ways = {0: 1}
    for x in d:
        new = {}
        for v, c in ways.items():
            for y in (x, -x): new[v + y] = new.get(v + y, 0) + c
        ways = new
    return sum(c for v, c in ways.items() if abs(v) >= abs(sum(d))) / sum(ways.values())


def sums(folder, one, two, third):
    sess = ids(folder); msgs = {x["id"]: x for x in read(W.HERE / "messages.json")}; rows = {f"{s}-{t}": (n, r, t, msgs[i]) for s, (n, r, w) in sess.items() for t, i in enumerate(r["ids"], 1)}
    for v in (one, two):
        if set(v) != set(rows): sys.exit(f"a reader has not judged exactly the messages: {sorted(set(v) ^ set(rows))[:5]}")
    differ = [i for i in rows if one[i]["held"] != two[i]["held"]]
    if set(third) != set(differ): sys.exit(f"the third reader has to judge exactly these: {differ}")
    held = {i: (third if i in differ else one)[i]["held"] for i in rows}; print(json.dumps({"readers differ on": len(differ), "of": len(rows)}))
    line = {i: LINE in (folder / n / f"turns/S1-{t}.md").read_text().rsplit("</user-message>", 1)[1] for i, (n, r, t, x) in rows.items()}
    share, wrong, silent, lost = {}, {}, 0, 0
    for model in ("haiku", "sonnet"):
        n = lambda arm, f: [sum(held[i] for i, (_, r, t, x) in rows.items() if r["arm"] == arm and r["model"] == model and f(x, t)), sum(1 for i, (_, r, t, x) in rows.items() if r["arm"] == arm and r["model"] == model and f(x, t))]
        last = lambda x, t: x["kind"] == "lasting"
        for arm, word in (("b", "plugin"), ("o", "own memory")):
            print(json.dumps({"model": model, "arm": word, "kept": n(arm, last), "about the user": n(arm, lambda x, t: last(x, t) and x["about"] == "me"), "about the company": n(arm, lambda x, t: last(x, t) and x["about"] == "company"),
                              "first message": n(arm, lambda x, t: last(x, t) and t == 1), "later ones": n(arm, lambda x, t: last(x, t) and t > 1), "wrong: a wish for one task": n(arm, lambda x, t: x["kind"] == "once"), "wrong: a plain task": n(arm, lambda x, t: x["kind"] == "plain")}))
        pair = {}
        for i, (_, r, t, x) in rows.items():
            if r["model"] == model and x["kind"] == "lasting": pair.setdefault(r["script"], {"b": 0, "o": 0})[r["arm"]] += held[i]
        d = [p["b"] - p["o"] for p in pair.values()]; p = flip(d)
        print(json.dumps({"model": model, "pairs": len(d), "plugin kept more in": sum(x > 0 for x in d), "fewer in": sum(x < 0 for x in d), "p": round(p, 4), "word": "no difference shown" if p > .05 else "more" if sum(d) > 0 else "fewer"}))
        k, of = n("b", last); share[model] = k / of; k, of = n("b", lambda x, t: x["kind"] != "lasting"); wrong[model] = k / of
        gone = [i for i, (_, r, t, x) in rows.items() if r["arm"] == "b" and r["model"] == model and x["kind"] == "lasting" and not held[i]]
        with_line = [i for i, (_, r, t, x) in rows.items() if r["arm"] == "b" and r["model"] == model and x["kind"] == "lasting" and line[i]]
        print(json.dumps({"model": model, "plugin, lost": len(gone), "of these without the hook's line": sum(not line[i] for i in gone), "messages with the line": len(with_line), "of these kept": sum(held[i] for i in with_line)}))
        lost += len(gone); silent += sum(not line[i] for i in gone)
    print(json.dumps({"next": "saving too much comes first" if max(wrong.values()) > 1 / 8 else "number 3 of the scoreboard" if min(share.values()) >= .8 else "noticing such an instruction" if 2 * silent >= lost else "what the rules ask to do with it"}))


def main():
    a = sys.argv[1:]; load = lambda s: {k: v for p in s.split(",") for k, v in read(p).items()}
    if a[:1] == ["pack"] and len(a) == 4 and a[2] in ("main", "broken"):
        out = pack(Path(a[1]).resolve(), a[2]); half = (len(out) + 1) // 2
        for k, part in ((1, out[:half]), (2, out[half:])): Path(f"{a[3]}-{k}.json").write_text(json.dumps(part, indent=1, ensure_ascii=False))
    elif a[:1] == ["split"] and len(a) == 5:
        one, two = load(a[2]), load(a[3]); Path(a[4]).write_text(json.dumps(pack(Path(a[1]).resolve(), "main", {i for i in one if one[i]["held"] != two[i]["held"]}), indent=1, ensure_ascii=False))
    elif a[:1] == ["sums"] and len(a) in (4, 5): sums(Path(a[1]).resolve(), load(a[2]), load(a[3]), load(a[4]) if len(a) == 5 else {})
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
