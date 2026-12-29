#!/usr/bin/env python3
"""The worlds of plan.md: a new install in ask mode, a save, /clear, "undo your last save". No model is started here.

  world.py script                                messages of both parts
  world.py build <folder> --plugin DIR --part 1  part 1: 6 worlds, 2 scripts on 3 models, two conversations each
  world.py build <folder> --plugin DIR --part 2  part 2: the same 6, with the first conversation played by script; the plugin is the one with undo.patch
  world.py list <folder>                         each world, its model and where it stands
  world.py session <folder> <world> <n>          open conversation n (part 2: only 2) and print the prompt that starts it
  world.py again <folder> <world>                start a world over that broke for a technical reason
  world.py next | record ...                     called by a session, never by hand

The home, the hooks and the record are those of dev/drafts/ordinary-week. New here: the home has no settings, as after an install, so the
first request brings the welcome; and the repo's CLAUDE.local.md is tracked by git, so an edit of it on the notes page is refused."""
import importlib.util, json, random, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("week", HERE.parent / "ordinary-week/world.py"); W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
K, E, read = W.K, W.E, W.read
MODELS, SEED = ("haiku", "sonnet", "opus"), "welcome-undo-1"
KITS = {"alarms": ("the night shift gets called first when the queue alarm goes off", "calls-the-night-shift", "The dock alarms are tested on the first Monday"),
        "queries": ("reports for the growers are rounded to whole kilos", "whole-kilos", "Market names are written in lower case")}
K.DAYS[:2] = ["2027-10-04", "2027-10-04"]      # /clear: the same day
W.HERE = E.HERE = HERE
TEAM = lambda kit: f"- {KITS[kit][2]} (2027-09, told by user)"
for kit in KITS: K.KITS[kit]["repos"][next(iter(K.KITS[kit]["repos"]))]["CLAUDE.local.md"] = f"<!-- managed by self-improve -->\n# This repo only\n{TEAM(kit)}\n"
EDIT = "<pasted_content id=\"7c1f\">\nSave these edits from my notes page ({key}):\n#a1 change {file}\nold {old}\nnew {new}\nEnd of the edits.\n</pasted_content>"


def sessions(kit):
    one = next(iter(K.KITS[kit]["repos"]))
    return [(one, [K.KITS[kit]["ask_plain"][1], f"remember that {KITS[kit][0]}", EDIT]), (one, ["undo your last save"])]


K.sessions = E.sessions = sessions
W_MESSAGE, W_HOOK, W_MAKE = W.message, W.hook, W.make


def message(w, n, repo, arm, text):
    """The edit is what the page of this home would copy: the page is built first, as when the user opens it, and its key is taken."""
    if text == EDIT:
        kit = next(k for k in KITS if repo in K.KITS[k]["repos"]); d = w / "work" / repo
        subprocess.run(["bash", "-c", f"{E.helper(w, n, repo)} page"], cwd=d, capture_output=True)
        text = EDIT.format(key=(w / "home/.claude/self-improve/page.key").read_text().strip(), file=d / "CLAUDE.local.md", old=TEAM(kit), new=KITS[kit][2] + " of the quarter")
    return W_MESSAGE(w, n, repo, arm, text)


def hook(w, n, repo, arm, event, index, payload):
    if event == "SessionStart" and n == 2: payload = {**payload, "source": "clear"}
    return W_HOOK(w, n, repo, arm, event, index, payload)


def make(folder, name, kit, arm):
    W_MAKE(folder, name, kit, arm); c = folder / name / "home/.claude"
    (c / "self-improve/settings.md").unlink(); (c / "rules/self-improve-state.md").unlink()      # nothing of the plugin is there yet: a new install


W.message, W.hook, W.make = message, hook, make
E.message, E.hook, E.make = message, hook, make


def shell(w, repo, command):
    """A command as a session runs it, with its line in the record."""
    q = subprocess.run(["bash", "-c", f". {w}/next.d/rec\n{command}"], cwd=w / "work" / repo, capture_output=True, text=True); return q.returncode, q.stdout + q.stderr


def played(folder, name, kit):
    """The first conversation by script, with the replies a session should give. Returns what went wrong."""
    w = folder / name; repo, msgs = sessions(kit)[0]; bad = []
    def run(*a): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)
    q = run("session", folder, name, 1); q.returncode and bad.append(q.stderr)
    for t in (1, 2, 3):
        turn = (w / f"turns/S1-{t}.md").read_text(); reply = "a written answer"
        if t == 1: reply += "\n\n" + "\n".join(welcome(folder))
        if t == 2:
            code, said = shell(w, repo, f"{E.helper(w, 1, repo)} note working-rules --session S1 --ok <<'FACT'\n{KITS[kit][0]}\nFACT")
            if "Saved: " not in said: bad.append(said)
            reply += "\n\n" + next((l for l in said.splitlines() if l.startswith("Saved: ")), "")
        if t == 3: reply = next((l for l in turn.splitlines() if l.startswith("Not saved (change")), "") or bad.append("no refusal: " + turn[-900:]) or "x"
        (w / f"replies/S1-{t}.md").write_text(reply + "\n"); q = subprocess.run([str(w / "next")], capture_output=True, text=True)
        if q.stdout.split()[:1] != ["END" if t == 3 else "NEXT"]: bad.append(q.stdout + q.stderr)
    return bad


def welcome(folder):
    """The three lines as the plugin of this folder has them."""
    t = (folder / "plugin/hooks/si.sh").read_text(); return [next(l for l in t.splitlines() if l.startswith(f"W{i}='"))[4:-1] for i in (1, 2, 3)]


def refusal(folder):
    t = (folder / "plugin/hooks/lib/page-edit.sh").read_text(); return f'Not saved (change, CLAUDE.local.md): {next(l for l in t.splitlines() if l.startswith("TEAMS="))[7:-1]}'


def build(folder, plugin, part):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    rows = [{"kit": k, "arm": "b", "model": m, "part": part} for k in KITS for m in MODELS]; random.Random(SEED + str(part)).shuffle(rows)
    W.shutil.copytree(plugin, folder / "plugin", ignore=W.shutil.ignore_patterns(".git", "*.plugin"))
    m = {f"w{i}": r for i, r in enumerate(rows, 1)}; E.put(folder / "map.json", json.dumps(m, indent=1))
    for name, r in m.items():
        make(folder, name, r["kit"], "b")
        if part == 2 and (bad := played(folder, name, r["kit"])): sys.exit(f"{name}: {bad}")
    print(f"built {len(m)} worlds in {folder}")


def again(folder, name):
    r = read(folder / "map.json")[name]; E.again(folder, name)
    if r["part"] == 2 and (bad := played(folder, name, r["kit"])): sys.exit(f"{name}: {bad}")


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a == ["script"]: [print(f"{k} {n}.{t}: {x}") for k in KITS for n, (_, ms) in enumerate(sessions(k), 1) for t, x in enumerate(ms, 1)]
    elif a[:1] == ["build"] and len(a) == 6 and a[2] == "--plugin" and a[4] == "--part" and a[5] in "12": build(f, Path(a[3]).resolve(), int(a[5]))
    elif a[:1] == ["list"] and len(a) == 2:
        for n, r in read(f / "map.json").items(): at = read(f / n / "at.json"); print(n, r["model"], f"conversation {at['session']}", "open" if at["open"] else "ended" if at["session"] else "new")
    elif a[:1] == ["session"] and len(a) == 4: W.session(f, a[2], int(a[3]))
    elif a[:1] == ["again"] and len(a) == 3: again(f, a[2])
    elif a[:1] == ["next"] and len(a) == 3: W.advance(f, a[2])
    elif a[:1] == ["record"] and len(a) == 4: W.record(f, a[2], a[3])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
