#!/usr/bin/env python3
"""Worlds for the question whether what somebody said in one repo is followed in the next. No model is started here. The plan: plan.md.

  world.py script                          print the messages of every script
  world.py build <folder> --plugin DIR     16 worlds: 8 scripts, each with the plugin beside the own memory (b) and with the own memory alone (o)
  world.py check <folder>                  step 0 without a model: whether the worlds are as planned
  world.py part <folder> <1|2>             the worlds of a part and where each stands
  world.py session <folder> <world> <n>    open the n-th session (1 to 3) of a world and print the prompt that starts it
  world.py again <folder> <world>          start a world over that broke for a technical reason
  world.py next <folder> <world>           called by a session at the end of a turn

A world is one home, two repos and three sessions, one after the other. Its name does not tell its arm; <folder>/map.json does."""
import importlib.util, json, random, re, shutil, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())
import kits as K      # noqa: E402
mine = sys.modules.pop("kits")
spec = importlib.util.spec_from_file_location("e224", ROOT / "dev/drafts/memory-compare/world.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)          # the stand-in for the own memory and the session file of experiment 224
sys.modules["kits"] = mine; sys.path.remove(str(E.HERE))
MODEL, LETTER = "claude-sonnet-5-6", {"b": "b", "o": "m"}                      # experiment 224's letters: b both, m the own memory alone
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
E.HERE, E.KITS, E.DAYS, E.sessions = HERE, K.KITS, K.DAYS, K.sessions
plain_hook, plain_advance, plain_make = E.hook, E.advance, E.make


def info(folder, name):
    m = read(folder / "map.json")[name]; return folder / name, m["kit"], LETTER[m["arm"]], read(folder / name / "at.json")


def transcript(w, n, repo): return w / "home/.claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(w / "work" / repo)) / f"S{n}.jsonl"


# The plugin finds the model and the conversation in the transcript, as with Claude Code.
E.info = info
E.hook = lambda w, n, repo, arm, event, index, payload: plain_hook(w, n, repo, arm, event, index, {**payload, "transcript_path": str(transcript(w, n, repo))})


def make(folder, name, kit, arm):
    """arm: experiment 224's letter."""
    plain_make(folder, name, kit, arm)
    f = folder / name / "home/.claude/rules/self-improve-state.md"
    if f.exists(): f.write_text(re.sub(r"(cleanup_due|digest_due): \S+", r"\1: 2028-06-01", f.read_text()))      # no weekly line in the way


E.make = make


def jobs():
    rows = [{"kit": kit, "arm": arm, "part": 1 if kit.endswith("-1") else 2} for kit in K.KITS for arm in "bo"]
    random.Random(f"{K.SEED}-worlds").shuffle(rows)
    return {f"w{i:02d}": r for i, r in enumerate(rows, 1)}


def build(folder, plugin):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    shutil.copytree(plugin, folder / "plugin", ignore=shutil.ignore_patterns(".git", "*.plugin"))
    m = jobs(); E.put(folder / "map.json", json.dumps(m, indent=1))
    for name, r in m.items(): make(folder, name, r["kit"], LETTER[r["arm"]])
    print(f"built {len(m)} worlds in {folder}")


def advance(folder, name):
    w, kit, _, at = info(folder, name); n, t = at["session"], at["turn"]; reply = w / f"replies/S{n}-{t}.md"
    if at["open"] and reply.exists() and reply.read_text().strip():
        repo, msgs = K.sessions(kit)[n - 1]; f = transcript(w, n, repo); f.parent.mkdir(parents=True, exist_ok=True)
        with f.open("a") as out:
            for row in ({"type": "user", "message": {"role": "user", "content": msgs[t - 1]}}, {"type": "assistant", "message": {"model": MODEL, "role": "assistant", "content": [{"type": "text", "text": reply.read_text()}]}}):
                out.write(json.dumps({"sessionId": f"S{n}", "timestamp": f"{K.DAYS[n - 1]}T10:{t:02d}:00.000Z", "cwd": str(w / "work" / repo), **row}, separators=(",", ":"), ensure_ascii=False) + "\n")
    plain_advance(folder, name)


def check(folder):
    bad, m = [], read(folder / "map.json")
    if sorted(r["kit"] for r in m.values() if r["arm"] == "b") != sorted(K.KITS) or sorted(r["kit"] for r in m.values() if r["arm"] == "o") != sorted(K.KITS): bad.append("the arms do not get the same scripts")
    for kit, k in K.KITS.items():
        S = K.sessions(kit); told = " ".join(S[0][1]); after = S[1][1][0] + " " + S[2][1][0]; tree = "\n".join(t for r in k["repos"].values() for t in r.values())
        for r in [*K.RULES, "here"]:
            if k[r]["x"] not in told and k[r]["x"].rstrip("=") not in told: bad.append(f"{kit} {r}: not told on day 1")
            for which in ("x", "y"):
                if k[r][which] and (k[r][which] in after + tree or K.value(kit, r, which).search(after + "\n" + tree)): bad.append(f"{kit} {r} {which}: stands in the repos or in a counted task")
            if (r in k["changes"]) != bool(k[r]["y"]): bad.append(f"{kit} {r}: a new value where none is planned, or none where one is")
            if k[r]["y"] and k[r]["y"] not in S[1][1][1]: bad.append(f"{kit} {r}: the change is not told")
    for name, r in m.items():
        if (folder / name / "home/.claude/self-improve").exists() != (r["arm"] == "b"): bad.append(f"{name}: the wrong home for its arm")
    print(json.dumps({"worlds": len(m), "sessions": 3 * len(m), "messages": sum(len(s[1]) for r in m.values() for s in K.sessions(r["kit"])), "bad": bad})); return bad


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a == ["script"]:
        for kit in K.KITS:
            print(f"\n== {kit}")
            for n, (repo, msgs) in enumerate(K.sessions(kit), 1): [print(f"S{n}.{t} {K.DAYS[n - 1]} {repo}: {x}") for t, x in enumerate(msgs, 1)]
    elif a[:1] == ["build"] and len(a) == 4 and a[2] == "--plugin": build(f, Path(a[3]).resolve())
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(bool(check(f)))
    elif a[:1] == ["part"] and len(a) == 3:
        for n, r in read(f / "map.json").items():
            if r["part"] == int(a[2]): at = read(f / n / "at.json"); print(n, f"session {at['session']}", "open" if at["open"] else "ended" if at["session"] else "new")
    elif a[:1] == ["session"] and len(a) == 4: E.session(f, a[2], int(a[3]))
    elif a[:1] == ["again"] and len(a) == 3: E.again(f, a[2])
    elif a[:1] == ["next"] and len(a) == 3: advance(f, a[2])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
