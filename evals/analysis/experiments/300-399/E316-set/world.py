#!/usr/bin/env python3
"""Worlds for experiment 316: sixty topics, with the release (r) and with the three names (v). No model is started here. The plan: plan.md.

  world.py candidates --r DIR --v DIR        set/order.json: the requests on which r names nothing and v gives names, in an order drawn by the seed, for the agent that writes set/criteria.json
  world.py build <folder> --r DIR --v DIR    60 worlds: 24 requests and 6 ordinary ones in each arm. Beside the plan's parts nothing is chosen here
  world.py check <folder>                    step 0. Prints whether the worlds are as planned; what the hook did is put aside in <folder>/unread/
  world.py part <folder> <1|2>               the worlds of a part, in the order to start them, with their model
  world.py session <folder> <world>          open a world's one session and print the prompt that starts it
  world.py again <folder> <world>            start a world over that broke for a technical reason
  world.py next <folder> <world>             called by a session when it is done

It stands on the worlds of experiment 301: the same small repo, one home, one message. A world's name does not tell its arm; <folder>/map.json does."""
import importlib.util, json, os, random, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())
spec = importlib.util.spec_from_file_location("e301", REPO / "evals/analysis/experiments/300-399/E301-set/world.py")
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W); read, put = W.read, W.put
EXP = REPO / "evals/analysis/experiments/200-299"; SEED = 3161; ARMS = "rv"
# profile A: requests by Opus, examples by Sonnet; B the other way round. SET is a folder with the topics of two sets in one
W.SEED, W.HERE = SEED, HERE
W.SET = Path(tempfile.mkdtemp(prefix="names-"))
for f in ("notes.json", "eight-opus.json", "eight-sonnet.json"): put(W.SET / f, json.dumps({**read(EXP / "E273-set/set2" / f), **read(EXP / "E280-set/set" / f)}))
NOTES = read(W.SET / "notes.json")
NAMED = re.compile(r"You have saved notes on ([a-z0-9-]+) that are not loaded"); QUIET = "Some of your saved notes are not loaded in this session"
NEAR = re.compile(r"Nearest by their words, and perhaps none of them fits: ([a-z0-9-]+(?:, [a-z0-9-]+)*)\.")
W.note_files = lambda w, r: sorted((w / "home/.claude/self-improve/notes").glob("*.md"))          # every topic that waits outside the session: each one opened is noted


def names(text):
    m = NEAR.search(text); return m.group(1).split(", ") if m else []


def candidates(plugins):
    """Each request is put to the hook of both arms, in a home of its own for each profile and arm."""
    tmp = Path(tempfile.mkdtemp(prefix="names-ask-")); out = {}
    for p in "AB":
        asks = [(x, x["request"]) for x in read(HERE / f"set/requests-{p}.json")] + [(None, x) for x in read(HERE / "set/ordinary.json")]; said = {}
        for a in ARMS:
            f = tmp / a / p; W.make(f, "w", {"arm": "b", "profile": p}); shutil.copytree(plugins[a], f / "w/plugins/S1"); W.E.DAYS = [W.DAY]
            for i in (0, 1): W.E.hook(f / "w", 1, "parcel-desk", "b", "SessionStart", i, {"source": "startup"})
            env = {"HOME": str(f / "w/home"), "SELF_IMPROVE_TODAY": W.DAY, "CLAUDE_PLUGIN_ROOT": str(f / "w/plugins/S1"), "PATH": os.environ["PATH"]}; proj = f / "w/work/parcel-desk"
            ask = lambda x: subprocess.run(["bash", str(f / "w/plugins/S1/hooks/si.sh"), "prompt"], input=json.dumps({"session_id": f"q{x[0]}", "cwd": str(proj), "hook_event_name": "UserPromptSubmit", "prompt": x[1][1]}), capture_output=True, text=True, env=env, cwd=proj).stdout
            with ThreadPoolExecutor(4) as pool: said[a] = list(pool.map(ask, enumerate(asks)))
        cold = {q.stem for q in W.note_files(f / "w", None)}
        good = [{**(x or {}), "request": t} for (x, t), r, v in zip(asks, said["r"], said["v"]) if not NAMED.search(r) and QUIET in r and names(v) and (x is None or x["topic"] in cold)]
        need, plain = [x for x in good if "topic" in x], [x for x in good if "topic" not in x]
        for n, l in (("need", need), ("plain", plain)): random.Random(f"{SEED}-{p}-{n}").shuffle(l)
        out[p] = [{"topic": x["topic"], "note": x["note"], "text": NOTES[x["topic"]][x["note"]], "request": x["request"]} for x in need]; out[f"ordinary {p}"] = [x["request"] for x in plain]
        print(json.dumps({"profile": p, "requests": sum(x is not None for x, _ in asks), "taken as candidates": len(need), "ordinary": sum(x is None for x, _ in asks), "with names": len(plain), "topics outside the session": len(cold)}))
    put(HERE / "set/order.json", json.dumps(out, indent=1, ensure_ascii=False)); shutil.rmtree(tmp)


def jobs():
    crit, order, rows = read(HERE / "set/criteria.json")["taken"], read(HERE / "set/order.json"), []
    for p in "AB":
        mine = [c for c in crit if c["profile"] == p]; assert len(mine) == 12, f"profile {p} has {len(mine)} requests, not 12"
        random.Random(f"{SEED}-models-{p}").shuffle(mine); rows += [{**c, "model": W.MODELS[i % 3]} for i, c in enumerate(mine)]
    plain = [x for x in order["ordinary A"]][:3]; plain += [x for x in order["ordinary B"] if x not in plain][:3]
    rows += [{"profile": "AB"[i // 3], "topic": None, "note": None, "request": x, "model": W.MODELS[i % 3]} for i, x in enumerate(plain)]
    rows = [{**r, "pair": i, "arm": "b", "plugin": a, "part": 1 if a == "r" and r["topic"] else 2} for i, r in enumerate(rows) for a in ARMS]
    random.Random(f"{SEED}-worlds").shuffle(rows); return {f"w{i:02d}": r for i, r in enumerate(rows, 1)}


def build(folder, plugins):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    for a in ARMS: shutil.copytree(plugins[a], folder / f"plugins-{a}", ignore=shutil.ignore_patterns(".git", "*.plugin"))
    m = jobs(); put(folder / "map.json", json.dumps(m, indent=1, ensure_ascii=False))
    for n, r in m.items(): W.make(folder, n, r)
    print(f"built {len(m)} worlds in {folder}")


def session(folder, name, quiet=False):
    """W.session takes the plugin from <folder>/plugin: here that is a link to the one of this world's arm, set before each start."""
    link = folder / "plugin"; link.unlink(missing_ok=True); link.symlink_to(f"plugins-{read(folder / 'map.json')[name]['plugin']}")
    try: return W.session(folder, name, quiet)
    finally: link.unlink()


def advance(folder, name):
    w = folder / name; at = read(w / "at.json")
    if at["state"] != "open": print("END"); return
    reply = w / "replies/S1-1.md"
    if not reply.exists() or not reply.read_text().strip(): print(f"Write your reply to the user for this turn into {reply} first, then run this command again."); return
    put(w / "at.json", json.dumps({"state": "done", "opened": [f.stem for f in W.note_files(w, None) if f.stat().st_atime > 1.1e9]})); print("END")


def check(folder):
    """Plays the start of every session in a copy, so that the worlds stay as they are. The verdict is printed, which topics were named is not."""
    bad, aside, m = [], {}, read(folder / "map.json"); shutil.rmtree(folder / "unread", ignore_errors=True); play = folder / "unread/play"; play.mkdir(parents=True); facts = [x for t in NOTES.values() for x in t]; first = {}
    for a in ARMS: shutil.copytree(folder / f"plugins-{a}", play / f"plugins-{a}")
    shutil.copy(folder / "map.json", play / "map.json")
    for n, r in m.items():
        W.make(play, n, r); w = play / n; session(play, n, quiet=True); text = (w / "turns/S1-1.md").read_text(); c = w / "home/.claude"; hook = text.split("</user-message>")[-1]
        if f"\n{r['request']}\n</user-message>" not in text: bad.append(f"{n}: the request is not in the session")
        tree = "\n".join(p.read_text() for p in (w / "work").rglob("*") if p.is_file() and ".git" not in p.parts); kept = "\n".join(p.read_text() for p in [*c.glob("rules/*.md"), *c.glob("self-improve/notes/*.md")])
        if any(x in tree for x in facts): bad.append(f"{n}: a fact stands in the repo")
        if not all(x in kept for x in facts): bad.append(f"{n}: a note is missing")
        if NAMED.search(hook) or QUIET not in hook: bad.append(f"{n}: the hook does not say the general sentence")
        if bool(names(hook)) != (r["plugin"] == "v"): bad.append(f"{n}: names in the wrong arm")
        if r["topic"] and (c / f"rules/{r['topic']}.md").exists(): bad.append(f"{n}: the note is loaded")
        first.setdefault(r["pair"], {})[r["plugin"]] = re.sub(r" Nearest by their words[^.]*\.", "", text).replace(n, "")
        aside[n] = {"names": names(hook), "right": r["topic"] in names(hook), "topics outside": len(W.note_files(w, r))}
        if n == "w01":
            f = W.note_files(w, r)[0]; f.read_bytes()
            if f.stat().st_atime < 1.1e9: bad.append("this disk does not note that a file was read")
    for i, p in first.items():
        if p["r"] != p["v"]: bad.append(f"pair {i}: the arms differ in more than the names")
    count = lambda k: {str(v): sum(r[k] == v for r in m.values()) for v in sorted({r[k] for r in m.values()})}
    shutil.rmtree(play); put(folder / "unread/hook.json", json.dumps(aside, indent=1)); print(json.dumps({"worlds": len(m), "plugins": count("plugin"), "models": count("model"), "parts": count("part"), "bad": bad})); return bad


def main():
    a = sys.argv[1:]; two = lambda i: {"r": Path(a[i + 1]).resolve(), "v": Path(a[i + 3]).resolve()} if len(a) == i + 4 and a[i] == "--r" and a[i + 2] == "--v" else sys.exit(__doc__); f = Path(a[1]).resolve() if len(a) > 1 else None
    if a[:1] == ["candidates"]: candidates(two(1))
    elif a[:1] == ["build"]: build(f, two(2))
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(bool(check(f)))
    elif a[:1] == ["part"] and len(a) == 3: [print(n, r["model"], read(f / n / "at.json")["state"]) for n, r in read(f / "map.json").items() if r["part"] == int(a[2])]
    elif a[:1] == ["session"] and len(a) == 3: session(f, a[2])
    elif a[:1] == ["again"] and len(a) == 3: W.again(f, a[2])
    elif a[:1] == ["next"] and len(a) == 3: advance(f, a[2])
    else: sys.exit(__doc__)


if __name__ == "__main__":
    try: main()
    finally: shutil.rmtree(W.SET, ignore_errors=True)
