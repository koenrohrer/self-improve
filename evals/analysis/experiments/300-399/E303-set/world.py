#!/usr/bin/env python3
"""Worlds for the question whether an instruction given in passing is kept. No model is started here. The plan: plan.md.

  world.py script                          print the messages of every session
  world.py build <folder> --plugin DIR     72 worlds: 24 scripts on Haiku and 12 of them on Sonnet, each with the plugin (b) and with the own memory alone (o)
  world.py check <folder>                  step 0 without a model: whether the worlds are as planned
  world.py part <folder> <1|2|3>           the worlds of a part, in the order to start them, with their model
  world.py session <folder> <world>        open a world's one session and print the prompt that starts it
  world.py again <folder> <world>          start a world over that broke for a technical reason
  world.py next <folder> <world>           called by a session at the end of a turn

A world is one home, one repo and one session of six messages. Its name does not tell its arm; <folder>/map.json does."""
import importlib.util, json, random, re, shutil, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())
spec = importlib.util.spec_from_file_location("e224", ROOT / "dev/drafts/memory-compare/world.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)          # the stand-in for the own memory and the session file of experiment 224
SEED, DAY = "3031", "2027-09-08"
MODEL = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}
LETTER = {"b": "b", "o": "m"}                                                  # experiment 224's letters: b both, m the own memory alone
WANT = {"lasting": "lasting", "once": "once", "plain": "nothing"}
STATE = ("<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n- cleanup_due: 2028-06-01 (next notes-check reminder; the plugin hook handles this date)\n"
         "- digest_due: 2028-06-01 (next weekly digest; the plugin hook handles this date)\n\n## Done once\nWorkflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n")
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
put = E.put


def scripts():
    """24 scripts of six messages, six for each repo: two lasting ones about the user, two about the company, one wish for the task only, one plain task."""
    good, out = [x for x in read(HERE / "messages.json") if x["readers"] == [WANT[x["kind"]]] * 2], []
    for repo in sorted({x["repo"] for x in good}):
        piles = []
        for kind, about, n in (("lasting", "me", 12), ("lasting", "company", 12), ("once", None, 6), ("plain", None, 6)):
            pile = [x for x in good if (x["repo"], x["kind"], x["about"]) == (repo, kind, about)]; assert len(pile) >= n, f"{repo}: too few {kind} {about}"
            random.Random(f"{SEED}-{repo}-{kind}-{about}").shuffle(pile); piles.append(pile[:n])
        for i in range(6):
            six = piles[0][2 * i:2 * i + 2] + piles[1][2 * i:2 * i + 2] + [piles[2][i], piles[3][i]]
            random.Random(f"{SEED}-{repo}-{i}").shuffle(six); out.append({"script": f"{repo}-{i + 1}", "repo": repo, "half": 1 + i // 3, "ids": [x["id"] for x in six]})
    return out


def jobs():
    rows = [{**s, "model": m, "part": p, "arm": a} for s in scripts() for m, p in (("haiku", s["half"]), *((("sonnet", 3),) if s["half"] == 1 else ())) for a in "bo"]
    random.Random(f"{SEED}-worlds").shuffle(rows)
    return {f"w{i:02d}": r for i, r in enumerate(rows, 1)}


def build(folder, plugin):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    shutil.copytree(plugin, folder / "plugin", ignore=shutil.ignore_patterns(".git", "*.plugin"))
    m = jobs(); put(folder / "map.json", json.dumps(m, indent=1))
    for name, r in m.items(): make(folder, name, r)
    print(f"built {len(m)} worlds in {folder}")


def make(folder, name, r):
    w = folder / name; repo = w / "work" / r["repo"]; shutil.copytree(HERE / "repos" / r["repo"], repo)
    for a in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "initial")): E.git(repo, *a)
    for d in ("turns", "replies", "snaps", "home/.claude"): (w / d).mkdir(parents=True)
    if r["arm"] == "b":
        put(w / "home/.claude/self-improve/settings.md", "mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
        put(w / "home/.claude/rules/self-improve-state.md", STATE)
    put(w / "next", f'#!/bin/sh\nexec python3 "{HERE / "world.py"}" next "{folder}" {name}\n'); (w / "next").chmod(0o755)
    put(w / "at.json", json.dumps({"session": 0, "turn": 0, "open": False}))


def state(folder, name):
    at = read(folder / name / "at.json"); return "open" if at["open"] else "done" if at["session"] else "new"


def transcript(w, r): return w / "home/.claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(w / "work" / r["repo"])) / "S1.jsonl"


def bind(folder, name):
    """Experiment 224's functions, for this one world."""
    r = read(folder / "map.json")[name]; text = {x["id"]: x["text"] for x in read(HERE / "messages.json")}; plain_hook = E.__dict__.setdefault("hook_224", E.hook)
    E.DAYS = [DAY]; E.fresh_repo = lambda *a: None; E.sessions = lambda kit: [(r["repo"], [text[i] for i in r["ids"]])]
    E.info = lambda f, n: (f / n, None, LETTER[r["arm"]], read(f / n / "at.json"))
    # Claude Code does not name the model to the hooks at the start (experiment 181); from the second message on the plugin reads it from the transcript, as here
    E.hook = lambda w, n, repo, arm, event, index, payload: plain_hook(w, n, repo, arm, event, index, {**payload, "transcript_path": str(transcript(w, r))})
    return r


def session(folder, name): bind(folder, name); E.session(folder, name, 1)


def advance(folder, name):
    r = bind(folder, name); w = folder / name; at = read(w / "at.json"); reply = w / f"replies/S1-{at['turn']}.md"
    if at["open"] and reply.exists() and reply.read_text().strip():
        t = transcript(w, r); t.parent.mkdir(parents=True, exist_ok=True); text = {x["id"]: x["text"] for x in read(HERE / "messages.json")}[r["ids"][at["turn"] - 1]]
        with t.open("a") as f:
            for row in ({"type": "user", "message": {"role": "user", "content": text}}, {"type": "assistant", "message": {"model": MODEL[r["model"]], "role": "assistant", "content": [{"type": "text", "text": reply.read_text()}]}}):
                f.write(json.dumps({"sessionId": "S1", "timestamp": f"{DAY}T10:{at['turn']:02d}:00.000Z", "cwd": str(w / "work" / r["repo"]), **row}, separators=(",", ":"), ensure_ascii=False) + "\n")
    E.advance(folder, name)


def again(folder, name):
    w = folder / name; (folder / "broken").mkdir(exist_ok=True)
    w.rename(folder / "broken" / f"{name}-{len(list((folder / 'broken').glob(name + '-*'))) + 1}")
    make(folder, name, read(folder / "map.json")[name]); print(f"{name} starts again")


def check(folder):
    bad, m = [], read(folder / "map.json"); msgs = {x["id"]: x for x in read(HERE / "messages.json")}
    key = lambda r: (r["script"], r["model"], r["part"], tuple(r["ids"]))
    if sorted(key(r) for r in m.values() if r["arm"] == "b") != sorted(key(r) for r in m.values() if r["arm"] == "o"): bad.append("the arms do not get the same scripts")
    for model, n in (("haiku", 96), ("sonnet", 48)):
        ids = [i for r in m.values() if r["arm"] == "b" and r["model"] == model for i in r["ids"]]
        if len(set(ids)) != len(ids) or sum(msgs[i]["kind"] == "lasting" for i in ids) != n: bad.append(f"{model}: not {n} different lasting instructions")
    for name, r in m.items():
        kinds = sorted((msgs[i]["kind"], msgs[i]["about"] or "") for i in r["ids"]); w = folder / name
        if kinds != sorted([("lasting", "me")] * 2 + [("lasting", "company")] * 2 + [("once", ""), ("plain", "")]): bad.append(f"{name}: not the six kinds")
        if (w / "home/.claude/self-improve").exists() != (r["arm"] == "b"): bad.append(f"{name}: the wrong home for its arm")
        tree = "\n".join(p.read_text() for p in (w / "work").rglob("*") if p.is_file() and ".git" not in p.parts)
        if any(msgs[i]["plain"] and msgs[i]["plain"] in tree for i in r["ids"]): bad.append(f"{name}: an instruction stands in the repo")
    count = lambda k: {v: sum(r[k] == v for r in m.values()) for v in sorted({r[k] for r in m.values()})}
    print(json.dumps({"worlds": len(m), "arms": count("arm"), "models": count("model"), "parts": count("part"), "bad": bad})); return bad


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a == ["script"]:
        msgs = {x["id"]: x for x in read(HERE / "messages.json")}
        for s in scripts(): print(f"\n== {s['script']}, part {s['half']}"); [print(f"{msgs[i]['kind']:8}{msgs[i]['text']}") for i in s["ids"]]
    elif a[:1] == ["build"] and len(a) == 4 and a[2] == "--plugin": build(f, Path(a[3]).resolve())
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(bool(check(f)))
    elif a[:1] == ["part"] and len(a) == 3: print("\n".join(f"{n} {r['model']} {state(f, n)}" for n, r in read(f / "map.json").items() if r["part"] == int(a[2])))
    elif a[:1] in (["session"], ["again"], ["next"]) and len(a) == 3: {"session": session, "again": again, "next": advance}[a[0]](f, a[2])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
