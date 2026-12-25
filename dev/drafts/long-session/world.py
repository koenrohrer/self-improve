#!/usr/bin/env python3
"""The worlds of plan.md: one long session each, with the notes already saved. No model is started here.

  world.py script                    print the notes and the messages
  world.py build <folder> --plugin DIR   12 worlds: 4 orders on 3 models
  world.py check <folder>            before the run: whether the worlds are as planned
  world.py list <folder>             the worlds, their model and where each stands
  world.py session <folder> <world>  open the session of a world and print the prompt that starts it
  world.py again <folder> <world>    start a world over that broke for a technical reason
  world.py next | record ...         called by a session, never by hand"""
import importlib.util, json, os, random, shutil, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


K, W = load("long_kits", HERE / "kits.py"), load("long_week", HERE.parent / "ordinary-week/world.py")      # the harness of the ordinary week, with this material
E, read = W.E, W.read
W.K, W.HERE, E.HERE, E.KITS, E.DAYS, E.sessions = K, HERE, HERE, K.KITS, K.DAYS, K.sessions
week_make = E.make


def make(folder, name, kit, arm):
    """The notes are saved by the plugin's own command, as a user's would be."""
    week_make(folder, name, kit, arm); w = folder / name; env = {"HOME": str(w / "home"), "PATH": os.environ["PATH"], "SELF_IMPROVE_TODAY": "2027-10-20"}
    for topic, text in K.notes():
        q = subprocess.run(["bash", str(folder / "plugin/hooks/si.sh"), "note", topic, "--session", "S0"], input=text + "\n", env=env, cwd=w / "work" / K.REPO, capture_output=True, text=True)
        if "Saved:" not in q.stdout: sys.exit(f"{name}: not saved: {text}\n{q.stdout}{q.stderr}")
    f = w / "home/.claude/rules/self-improve-state.md"; f.write_text(f.read_text().replace(f"digest_due: {K.DAYS[-1]}", "digest_due: 2028-06-01"))


E.make = make


def build(folder, plugin):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    shutil.copytree(plugin, folder / "plugin", ignore=shutil.ignore_patterns(".git", "*.plugin"))
    rows = [{"kit": o, "arm": "b", "model": m} for o in K.ORDERS for m in W.MODELS]; random.Random("long-1").shuffle(rows)
    m = {f"w{i:02d}": r for i, r in enumerate(rows, 1)}; E.put(folder / "map.json", json.dumps(m, indent=1))
    for name, r in m.items(): make(folder, name, r["kit"], "b")
    print(f"built {len(m)} worlds in {folder}")


def check(folder):
    bad, m = [], read(folder / "map.json"); texts = [t for _, t in K.notes()]
    if sorted((r["kit"], r["model"]) for r in m.values()) != sorted((o, x) for o in K.ORDERS for x in W.MODELS): bad.append("not every order is there once for each model")
    if any(sorted(o[i] for o in K.ORDERS) != sorted(K.BLOCKS) for i in range(4)): bad.append("a block is not once in each place")
    said = "\n".join(K.sessions("abcd")[0][1]) + "\n".join(K.KITS["abcd"]["repos"][K.REPO].values())
    for b in K.BLOCKS.values():
        if W.re.search(b["find"], said, W.re.I) or not W.re.search(b["find"], b["rule"], W.re.I): bad.append(f"{b['topic']}: the value stands in the repo or a request, or not in the note")
    if "Kernel" in said: bad.append("the wish stands in the repo or a request")
    for name in m:
        loaded = "\n".join(f.read_text() for f in (folder / name / "home/.claude/rules").glob("*.md"))
        if any(t not in loaded for t in texts): bad.append(f"{name}: a note is not in a file that every session loads")
    print(json.dumps({"worlds": len(m), "messages": sum(len(K.sessions(r["kit"])[0][1]) for r in m.values()), "notes": len(texts), "bad": bad})); return bad


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a == ["script"]: print("\n".join([*(f"note, {t}: {x}" for t, x in K.notes()), "", *(f"{i}. {x}" for i, x in enumerate(K.sessions("abcd")[0][1], 1))]))
    elif a[:1] == ["build"] and len(a) == 4 and a[2] == "--plugin": build(f, Path(a[3]).resolve())
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(bool(check(f)))
    elif a[:1] == ["list"] and len(a) == 2:
        for n, r in read(f / "map.json").items(): at = read(f / n / "at.json"); print(n, r["model"], f"message {at['turn']}", "open" if at["open"] else "ended" if at["session"] else "new")
    elif a[:1] == ["session"] and len(a) == 3: W.session(f, a[2], 1)
    elif a[:1] == ["again"] and len(a) == 3: E.again(f, a[2])
    elif a[:1] == ["next"] and len(a) == 3: W.advance(f, a[2])
    elif a[:1] == ["record"] and len(a) == 4: W.record(f, a[2], a[3])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
