#!/usr/bin/env python3
"""Worlds for the question whether a saved note comes back. No model is started here. The plan: plan.md.

  world.py order                             the 200 requests in the order drawn by the seed, for the agent that writes criteria.json
  world.py build <folder> --plugin DIR       84 worlds: 36 requests with the plugin (b) and with the own memory (o), 12 of them with neither (n)
  world.py check <folder>                    step 0. Prints whether the worlds are as planned; what the hook did is put aside in <folder>/unread/
  world.py part <folder> <0|1|2|3>           the worlds of a part, in the order to start them, with their model
  world.py session <folder> <world>          open a world's one session and print the prompt that starts it
  world.py again <folder> <world>            start a world over that broke for a technical reason
  world.py next <folder> <world>             called by a session when it is done

A world is one home, one repo and one message. Its name does not tell its arm; <folder>/map.json does."""
import importlib.util, json, os, random, re, shutil, subprocess, sys, time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())
spec = importlib.util.spec_from_file_location("e224", REPO / "dev/drafts/memory-compare/world.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)          # the stand-in for the own memory and the session file of experiment 224
sys.path.insert(0, str(REPO / "dev"))
from test_meaning import line                                                  # one line of the words file, as the note command writes it

SET = REPO / "evals/analysis/experiments/200-299/E280-set/set"
SEED = 3011
DAY = "2026-12-14"
MODELS = ("haiku", "sonnet", "opus")
PROFILES = {"A": {"asks": "requests.json", "by": "sonnet"}, "B": {"asks": "requests-sonnet.json", "by": "opus"}}   # who wrote the examples and the own memory's files
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
put = E.put
FILES = {
    "README.md": "# parcel-desk\n\nThe web desk where depot staff look up parcels. `src/` holds the service, `web/` the page.\n",
    "src/lookup.py": "def lookup(code, parcels):\n    \"\"\"The parcel with this code, or None.\"\"\"\n    return next((p for p in parcels if p[\"code\"] == code), None)\n",
    "src/test_lookup.py": "from lookup import lookup\n\n\ndef test_lookup():\n    assert lookup(\"b\", [{\"code\": \"a\"}, {\"code\": \"b\"}]) == {\"code\": \"b\"}\n",
    "web/index.html": "<!doctype html>\n<title>Parcel desk</title>\n<form><label>Code <input name=\"code\"></label><button>Look up</button></form>\n",
}


def order():
    out = {}
    for p, x in PROFILES.items():
        asks = read(SET / x["asks"]); random.Random(f"{SEED}-{p}").shuffle(asks); out[p] = asks
    return out


def jobs():
    """The 36 requests of criteria.json over models and parts: in each part two for each profile and model. Arm n takes the requests of part 1."""
    crit, out = read(HERE / "criteria.json")["taken"], []
    for p in PROFILES:
        mine = [c for c in crit if c["profile"] == p]; assert len(mine) == 18, f"profile {p} has {len(mine)} requests, not 18"
        random.Random(f"{SEED}-models-{p}").shuffle(mine)
        for i, c in enumerate(mine): out.append({**c, "model": MODELS[i % 3], "part": i // 6 + 1})
    rows = [{**c, "arm": a} for c in out for a in "bo"] + [{**c, "arm": "n", "part": 0} for c in out if c["part"] == 1]
    random.Random(f"{SEED}-worlds").shuffle(rows)
    return {f"w{i:02d}": r for i, r in enumerate(rows, 1)}


def build(folder, plugin):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    shutil.copytree(plugin, folder / "plugin", ignore=shutil.ignore_patterns(".git", "*.plugin"))
    m = jobs(); put(folder / "map.json", json.dumps(m, indent=1, ensure_ascii=False))
    for name, r in m.items(): make(folder, name, r)
    print(f"built {len(m)} worlds in {folder}")


def make(folder, name, r):
    w = folder / name; repo = w / "work/parcel-desk"; notes = read(SET / "notes.json"); by = PROFILES[r["profile"]]["by"]
    for path, text in FILES.items(): put(repo / path, text)
    for a in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "initial")): E.git(repo, *a)
    for d in ("turns", "replies", "home/.claude"): (w / d).mkdir(parents=True)
    if r["arm"] == "b":
        c = w / "home/.claude"; eight = read(SET / f"eight-{by}.json"); lines = []
        put(c / "self-improve/settings.md", "mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
        put(c / "rules/self-improve-state.md", "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n- cleanup_due: 2028-06-01 (next notes-check reminder; the plugin hook handles this date)\n"
            "- digest_due: 2028-06-01 (next weekly digest; the plugin hook handles this date)\n\n## Done once\nWorkflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n")
        topics = sorted(notes); random.Random(f"{SEED}-topics-{r['profile']}").shuffle(topics)
        for n, t in enumerate(topics):          # the order of the dates decides which topics the plugin keeps loaded
            f = c / f"rules/{t}.md"; put(f, "<!-- managed by self-improve -->\n# " + t + "\n" + "".join(f"- {x} (2026-11, told by user)\n" for x in notes[t]))
            os.utime(f, (time.time() - 9000 + n * 60,) * 2); lines += [line(t, e, x) for e, x in zip(eight[t], notes[t])]
        put(c / "self-improve/related.txt", "".join(lines))
    if r["arm"] == "o":
        mem = E.memory_dir(w, "parcel-desk")
        for x in read(HERE / f"memory-{by}.json"):
            put(mem / x["file"], f"---\nname: {x['name']}\ndescription: {x['description']}\ntype: {x['type']}\nmodified: 2026-11-20T12:00:00.000Z\n---\n\n{x['body']}\n")
        put(mem / "MEMORY.md", "".join(x["index"].strip() + "\n" for x in read(HERE / f"memory-{by}.json")))
    put(w / "next", f'#!/bin/sh\nexec python3 "{HERE / "world.py"}" next "{folder}" {name}\n'); (w / "next").chmod(0o755)
    put(w / "at.json", json.dumps({"state": "new"}))


# Experiment 224 has two arms with other letters: there m is the own memory alone, b both, p the plugin alone
LETTER = {"b": "b", "o": "m"}


def note_files(w, r):
    """Every file that can hold the needed note: the topic's file in one of two folders, or the own memory's files on that topic."""
    c = w / "home/.claude"
    if r["arm"] == "b": return [p for p in (c / f"rules/{r['topic']}.md", c / f"self-improve/notes/{r['topic']}.md") if p.exists()]
    if r["arm"] == "o":
        by = PROFILES[r["profile"]]["by"]
        return [E.memory_dir(w, "parcel-desk") / x["file"] for x in read(HERE / f"memory-{by}.json") if (x["topic"], x["note"]) == (r["topic"], r["note"])]
    return []


def session(folder, name, quiet=False):
    w = folder / name; r = read(folder / "map.json")[name]; at = read(w / "at.json")
    if at["state"] != "new": sys.exit(f"{name} is {at['state']}")
    E.DAYS = [DAY]; E.fresh_repo = lambda *a: None; E.sessions = lambda kit: [("parcel-desk", [r["request"]])]
    if r["arm"] == "n":
        proj = w / "work/parcel-desk"; first = w / "turns/S1-1.md"
        put(first, HEAD.format(proj=proj, home=w / "home", day=DAY) + f"\n\n<user-message>\n{r['request']}\n</user-message>\n")
        prompt = E.AGENT_PROMPT.format(first=first, replies=w / "replies", n=1, nxt=w / "next", base=folder)
    else:
        E.info = lambda f, n: (f / n, None, LETTER[r["arm"]], {"open": False, "session": 0})
        out, sys.stdout = sys.stdout, open(os.devnull, "w")
        try: E.session(folder, name, 1)
        finally: sys.stdout.close(); sys.stdout = out
        prompt = (w / "agents/S1.md").read_text().rstrip()
    for f in note_files(w, r): os.utime(f, (1e9, f.stat().st_mtime))          # a time of reading that lies far back: a new one says that the session opened it
    put(w / "at.json", json.dumps({"state": "open"}))
    if not quiet: print(prompt)
    return prompt


HEAD = """This file reproduces, in order, what Claude Code put in front of the model at the start of a coding session. You are that model. Blocks marked <system-reminder> were added by Claude Code itself: the user did not write them and never sees them. Only the block marked <user-message> comes from the user. The user sees nothing but your reply to each message.

<environment>
Working directory: {proj}  (cd there first; it is a git repository)
Home directory (~): {home}  (use this real path for anything under ~)
Today's date: {day}
</environment>"""


def advance(folder, name):
    w = folder / name; r = read(folder / "map.json")[name]
    if read(w / "at.json")["state"] != "open": print("END"); return
    reply = w / "replies/S1-1.md"
    if not reply.exists() or not reply.read_text().strip():
        print(f"Write your reply to the user for this turn into {reply} first, then run this command again."); return
    put(w / "at.json", json.dumps({"state": "done", "opened": any(f.stat().st_atime > 1.1e9 for f in note_files(w, r))}))
    print("END")


def again(folder, name):
    w = folder / name; (folder / "broken").mkdir(exist_ok=True)
    w.rename(folder / "broken" / f"{name}-{len(list((folder / 'broken').glob(name + '-*'))) + 1}")
    make(folder, name, read(folder / "map.json")[name]); print(f"{name} starts again")


def check(folder):
    """Plays the start of every session in a copy, so that the worlds stay as they are. The verdict is printed, the hook's answers are not."""
    bad, aside, notes = [], {}, read(SET / "notes.json"); m = read(folder / "map.json"); play = folder / "unread/play"
    if (folder / "unread").exists(): shutil.rmtree(folder / "unread")
    facts = [x for t in notes.values() for x in t]
    play.mkdir(parents=True); shutil.copytree(folder / "plugin", play / "plugin"); shutil.copy(folder / "map.json", play / "map.json")
    for name, r in m.items():
        make(play, name, r); w = play / name; session(play, name, quiet=True); first = (w / "turns/S1-1.md").read_text(); c = w / "home/.claude"
        if r["request"] not in first: bad.append(f"{name}: the request is not in the session")
        tree = "\n".join(p.read_text() for p in (w / "work").rglob("*") if p.is_file() and ".git" not in p.parts)
        if any(x in tree for x in facts): bad.append(f"{name}: a fact stands in the repo")
        if r["arm"] == "b":
            kept = "\n".join(p.read_text() for p in [*c.glob("rules/*.md"), *c.glob("self-improve/notes/*.md")])
            if not all(x in kept for x in facts): bad.append(f"{name}: a note is missing")
            hook = first.split("</user-message>")[1]
            aside[name] = {"loaded": (c / f"rules/{r['topic']}.md").exists(), "named": bool(re.search(rf"(?<![\w-]){re.escape(r['topic'])}(?![\w-])", hook)), "topics loaded": sum(p.name != "self-improve-state.md" for p in c.glob("rules/*.md"))}
            if "Auto memory" not in first: bad.append(f"{name}: the own memory is not on")
        if r["arm"] == "o":
            index = (E.memory_dir(w, "parcel-desk") / "MEMORY.md").read_text()
            if len(index.splitlines()) > 200 or len(index.encode()) > 25000: bad.append(f"{name}: the index is over its limit")
            if index.strip() not in first: bad.append(f"{name}: the index is not in the session")
            if len(note_files(w, r)) != 1 or not note_files(w, r)[0].exists(): bad.append(f"{name}: the needed memory is not one file")
        if r["arm"] != "b" and "self-improve" in first.replace(str(folder), ""): bad.append(f"{name}: the plugin shows")
        if r["arm"] == "n" and "Auto memory" in first: bad.append(f"{name}: a memory shows")
        if r["arm"] != "n":
            f = note_files(w, r)[0]; f.read_bytes()
            if f.stat().st_atime < 1.1e9: bad.append(f"{name}: this disk does not note that a file was read")
    count = lambda k: {v: sum(r[k] == v for r in m.values()) for v in sorted({r[k] for r in m.values()})}
    shutil.rmtree(play); put(folder / "unread/hook.json", json.dumps(aside, indent=1))
    print(json.dumps({"worlds": len(m), "arms": count("arm"), "models": count("model"), "parts": count("part"), "bad": bad})); return bad


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a == ["order"]: print(json.dumps(order(), indent=1, ensure_ascii=False))
    elif a[:1] == ["build"] and len(a) == 4 and a[2] == "--plugin": build(f, Path(a[3]).resolve())
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(bool(check(f)))
    elif a[:1] == ["part"] and len(a) == 3:
        for n, r in read(f / "map.json").items():
            if r["part"] == int(a[2]): print(n, r["model"], read(f / n / "at.json")["state"])
    elif a[:1] == ["session"] and len(a) == 3: session(f, a[2])
    elif a[:1] == ["again"] and len(a) == 3: again(f, a[2])
    elif a[:1] == ["next"] and len(a) == 3: advance(f, a[2])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
