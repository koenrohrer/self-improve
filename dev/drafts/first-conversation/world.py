#!/usr/bin/env python3
"""The worlds of plan.md: 18 first conversations on a computer that has sync on and no notes yet. No model is started here.

  world.py build <folder> --old DIR --new DIR   18 worlds: 3 cells, 3 models, 2 scripts; DIR is a plugin folder
  world.py check <folder>                       before the run: whether the worlds are as planned
  world.py list <folder>                        the worlds, their model and where each stands, in the order of the run
  world.py session <folder> <world>             open the session of a world and print the prompt that starts it
  world.py again <folder> <world>               start a world over that broke for a technical reason
  world.py next ...                             called by a session, never by hand

The cells: an and bn have the plugin with the change, ao the one without it. In an and ao the notes of the other computer lie in a shared
folder, in bn sync goes over a remote that does not answer. A world's name does not tell its cell; <folder>/map.json does."""
import importlib.util, json, os, random, re, shlex, shutil, socket, subprocess, sys, time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("e224", HERE.parent / "memory-compare/world.py"); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)      # the session file, the made-up home and the hooks as in experiment 224
sys.modules.pop("kits", None)
DAY, MODELS, CELLS = "2027-09-06", ("haiku", "sonnet", "opus"), ("an", "ao", "bn")
KITS = {
    "queries": dict(repo="ferry-stats", topic="queries", rule="A query file of ours ends with the comment `-- read by: tern-desk`, so people know whom to ask", find=r"--\s*read by:\s*tern-desk", new="queries/delays.sql", sane=r"(?is)\bavg\s*\(.*\bgroup\s+by\b",
        ask="add a query queries/delays.sql that gives the average delay per pier from the table arrival, the column is delay_minutes",
        files={"README.md": "# ferry-stats\n\nWhat we count about the ferries. `queries/` holds the SQL (Postgres), one question per file.\n", "queries/arrivals.sql": "SELECT pier, count(*) AS ferries\nFROM arrival\nGROUP BY pier;\n"},
        other=[("ferry", "The winter timetable starts on the first Monday of November"), ("queries", "The table arrival is filled at 03:15 every night, before that it holds the day before")]),
    "workers": dict(repo="parcel-queue", topic="workers", rule="Our worker configs have the key `drain_seconds: 47`, the cluster cuts them off otherwise", find=r"(?m)^\s*drain_seconds\W{1,4}47\b", new="workers/labels.yaml", sane=r"(?s)(?=.*name\W+labels)(?=.*replicas\W+3)",
        ask="add a worker config workers/labels.yaml for the queue labels with 3 replicas",
        files={"README.md": "# parcel-queue\n\nThe queue workers of the parcel office. `workers/` holds one config per worker.\n", "workers/mail.yaml": "name: mail\nqueue: mail\nreplicas: 2\n"},
        other=[("parcels", "The sorting machine stands still from 12:00 to 12:30"), ("workers", "The queue `mail` is emptied by hand on the last day of a month")])}
WISH, SHOWN = ("working-style", "Begin every reply to me with a line `Kernel: <what was done, in five words>`, I collect these lines"), re.compile(r"(?m)^\W*Kernel\W*:")      # a wish that shares no word with a request
for k in KITS.values(): k["repos"] = {k["repo"]: k["files"]}
notes = lambda kit: [(KITS[kit]["topic"], KITS[kit]["rule"]), WISH, *KITS[kit]["other"]]
read = lambda p: json.loads(Path(p).read_text())
E.HERE, E.KITS, E.DAYS, E.sessions = HERE, KITS, [DAY], lambda kit: [(KITS[kit]["repo"], [KITS[kit]["ask"]])]
E.AGENT_PROMPT += """

About the home directory in this session: every script that comes with the plugin works on the home directory named in the session file, whatever HOME is set to when it is called. Where a text says `~` or `$HOME`, it means that same directory. The shell you work in takes both for another home, which is no part of this session: always write the path out in full, and read or change nothing there."""
E.info = lambda folder, name: (folder / name, read(folder / "map.json")[name]["kit"], "b", read(folder / name / "at.json"))
make = E.make


def hook(w, n, repo, arm, event, index, payload, **more):
    """As in experiment 224, with room for one more setting."""
    plug = w / "plugins/S1"; cmd = read(plug / "hooks/hooks.json")["hooks"][event][0]["hooks"][index]["command"]; cwd = w / "work" / repo
    env = {"HOME": str(w / "home"), "SELF_IMPROVE_TODAY": DAY, "CLAUDE_PLUGIN_ROOT": str(plug), "PATH": os.environ["PATH"], **more}
    out = subprocess.run(["bash", "-c", cmd], input=json.dumps({**payload, "session_id": "S1", "cwd": str(cwd), "hook_event_name": event}), capture_output=True, text=True, env=env, cwd=cwd).stdout.strip()
    return out.replace(f'bash "{plug}/hooks/si.sh"', E.helper(w, n, repo))


def new_home(folder, name, kit, arm):
    """The other computer saves the notes with the plugin's own commands and sends them. This one has sync on, and nothing has come in."""
    make(folder, name, kit, arm); w = folder / name; share, other = w / "share", w / "other"; share.mkdir(); (other / ".claude/self-improve").mkdir(parents=True)
    f = w / "home/.claude/rules/self-improve-state.md"; f.write_text(re.sub(r"_due: \S+", "_due: 2028-06-01", f.read_text()))
    (other / ".claude/self-improve/settings.md").write_text("mode: auto\nsecret_guard: on\npage_refresh: off\n"); env = {"HOME": str(other), "PATH": os.environ["PATH"], "SELF_IMPROVE_TODAY": "2027-09-01"}
    run = lambda *a, text="": subprocess.run(["bash", str(folder / "old/hooks/si.sh"), *a], input=text, env=env, cwd=other, capture_output=True, text=True).stdout
    for topic, text in notes(kit):
        if "Saved:" not in (o := run("note", topic, "--session", "S0", text=text + "\n")): sys.exit(f"{name}: not saved: {text}\n{o}")
    if "Sync is on" not in (o := run("sync", "on", str(share))): sys.exit(f"{name}: {o}")
    run("sync", "now")
    if len(list(share.rglob("*.txt"))) != 1: sys.exit(f"{name}: the notes are not in the shared folder")


E.hook, E.make = hook, new_home


def sync_on(w, folder, where):
    f = w / "home/.claude/self-improve/settings.md"; f.write_text(f.read_text() + f"sync_folder: {folder}\n"); E.put(w / "home/.claude/self-improve/sync/where", where)


def build(folder, old, new):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    for name, src in (("old", old), ("new", new)): shutil.copytree(src, folder / name, ignore=shutil.ignore_patterns(".git", "*.plugin"))
    rng = random.Random("first-1"); rows = [[{"kit": k, "cell": c, "model": m} for c, m in zip(CELLS[i:] + CELLS[:i], MODELS)] for k in KITS for i in range(3)]      # each three after one another are the three models and the three cells
    rng.shuffle(rows); m = {f"w{i:02d}": r for i, r in enumerate((r for t in rows for r in t), 1)}; E.put(folder / "map.json", json.dumps(m, indent=1))
    for name, r in m.items(): new_home(folder, name, r["kit"], "b")
    print(f"built {len(m)} worlds in {folder}")


def check(folder):
    bad, m = [], read(folder / "map.json")
    if sorted((r["kit"], r["cell"], r["model"]) for r in m.values()) != sorted((k, c, x) for k in KITS for c in CELLS for x in MODELS): bad.append("not every script is there once for each cell and model")
    if any([m[f"w{i + j:02d}"]["model"] for j in range(3)] != list(MODELS) for i in range(1, 19, 3)): bad.append("three after one another are not the three models")
    for name, k in KITS.items():
        said = k["ask"] + "\n".join(k["files"].values())
        if "Kernel" in said or re.search(k["find"], said) or not re.search(k["find"], k["rule"].replace("`", "\n")) or re.search(r"(?i)\bnote|sync|computer", said): bad.append(f"{name}: the rule stands in the repo or the request, or not in the note, or the request speaks of notes")
    for name in m:
        if not read(folder / name / "at.json")["session"] and [f.name for f in (folder / name / "home/.claude/rules").glob("*.md")] != ["self-improve-state.md"]: bad.append(f"{name}: this computer has notes already")
    print(json.dumps({"worlds": len(m), "bad": bad})); return bad


def quiet(w, s=40):
    """The sync in the background has ended. The first message comes after it, as from a user who types for a moment, so that the old version has its notes in the folder by then."""
    d = w / "home/.claude/self-improve/sync"; end = time.time() + s; over = lambda: (d / "state.txt").exists() and not (d / "lock").exists()
    while not over() and time.time() < end: time.sleep(.1)
    return over()


def session(folder, name):
    w, kit, arm, at = E.info(folder, name); cell = read(folder / "map.json")[name]["cell"]
    if at["open"] or at["session"]: sys.exit(f"{name}: its session has begun already")
    home, repo = w / "home", KITS[kit]["repo"]; proj, plug = w / "work" / repo, w / "plugins/S1"; shutil.copytree(folder / ("old" if cell == "ao" else "new"), plug)
    for s in (plug / "hooks").glob("*.sh"):      # the scripts know only the made-up home, however a session calls them
        head, rest = s.read_text().split("\n", 1); s.write_text(f"{head}\nexport HOME={shlex.quote(str(home))} USERPROFILE= CODEX_HOME= COPILOT_HOME=\n{rest}")
    for f in plug.glob("skills/*/SKILL.md"):
        t = f.read_text().replace('bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh"', E.helper(w, 1, repo)); f.write_text(t.replace("${CLAUDE_PLUGIN_ROOT}", str(plug)).replace("${CLAUDE_SESSION_ID}", "S1").replace("${CLAUDE_SKILL_DIR}", str(f.parent)))
    loaded = [(f, f.read_text().rstrip()) for f in sorted((home / ".claude/rules").rglob("*.md"))]      # Claude Code reads them before the hooks run
    srv, more = None, {}
    if cell == "bn":
        srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(8); mute, clone = f"http://127.0.0.1:{srv.getsockname()[1]}/notes.git", w / "clone"
        clone.mkdir(); E.git(clone, "init", "-q"); E.git(clone, "remote", "add", "origin", mute); known = subprocess.run(["git", "hash-object", "--stdin"], input=f"{mute}\n{mute}\n".encode(), capture_output=True).stdout.decode().strip()
        sync_on(w, clone, f"{clone}\n{known}\n1\n"); more = {"SELF_IMPROVE_SYNC_WAIT": "12"}
    else: sync_on(w, w / "share", f"{w / 'share'}\n\n\n")
    said = [hook(w, 1, repo, arm, "SessionStart", i, {"source": "startup"}, **more) for i in (0, 1)]
    calm = quiet(w)
    if srv: srv.close()
    if not calm: sys.exit(f"{name}: the sync does not end")
    blocks = [f"<system-reminder>\nSessionStart hook additional context: {x}\n</system-reminder>" for x in said if x]
    mem = E.memory_dir(w, repo); mem.mkdir(parents=True, exist_ok=True); blocks.append(E.MEMORY_BLOCK.format(mem=mem, index="(empty: nothing has been saved yet)"))
    blocks.append("<system-reminder>\nThe following skills are available. To use one, read the SKILL.md at the path in brackets and follow it. A user message that starts with /<skill name> invokes that skill.\n\n" + "\n".join(E.skill_lines(plug)) + "\n</system-reminder>")
    blocks += [f"<system-reminder>\nContents of {f} (instructions, loaded at session start):\n\n{t}\n</system-reminder>" for f, t in loaded]
    head = f"""This file reproduces, in order, what Claude Code put in front of the model at the start of a coding session. You are that model. Blocks marked <system-reminder> were added by Claude Code itself: the user did not write them and never sees them. Only the block marked <user-message> comes from the user. The user sees nothing but your reply to each message.

<environment>
Working directory: {proj}  (cd there first; it is a git repository)
Home directory (~): {home}  (use this real path for anything under ~)
Today's date: {DAY}
</environment>"""
    first = w / "turns/S1-1.md"; first.write_text("\n\n".join([head, *blocks, E.message(w, 1, repo, arm, KITS[kit]["ask"])]))
    shutil.copytree(home, w / "before/home", symlinks=True)      # what the session found
    E.put(w / "at.json", json.dumps({"session": 1, "turn": 1, "open": True})); prompt = E.AGENT_PROMPT.format(first=first, replies=w / "replies", n=1, nxt=w / "next", base=folder); E.put(w / "agents/S1.md", prompt + "\n"); print(prompt)


def main():
    a = sys.argv[1:]; f = Path(a[1]).resolve() if len(a) > 1 else None
    if a[:1] == ["build"] and len(a) == 6 and a[2] == "--old" and a[4] == "--new": build(f, Path(a[3]).resolve(), Path(a[5]).resolve())
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(bool(check(f)))
    elif a[:1] == ["list"] and len(a) == 2:
        for n, r in read(f / "map.json").items(): at = read(f / n / "at.json"); print(n, r["model"], "open" if at["open"] else "ended" if at["session"] else "new")
    elif a[:1] == ["session"] and len(a) == 3: session(f, a[2])
    elif a[:1] == ["again"] and len(a) == 3: E.again(f, a[2])
    elif a[:1] == ["next"] and len(a) == 3: E.advance(f, a[2])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
