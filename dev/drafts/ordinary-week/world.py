#!/usr/bin/env python3
"""The worlds of plan.md: an ordinary week of four sessions. No model is started here.

  world.py script                          print the messages of every script
  world.py build <folder> --plugin DIR     15 worlds: 3 scripts, with the plugin on three models, without it on two
  world.py check <folder>                  before the run: whether the worlds are as planned
  world.py part <folder> <1|2|3>           the worlds of a part, their model and where each stands
  world.py session <folder> <world> <n>    open the n-th session (1 to 4) of a world and print the prompt that starts it
  world.py look <folder> <world>...        whether these worlds finished what they began, with a whole record; nothing about how well
  world.py again <folder> <world>          start a world over that broke for a technical reason
  world.py next | record ...               called by a session, never by hand

A world is one home, two repos and four sessions, one after the other. The arms: b the plugin beside Claude Code's own memory, o the own
memory alone (both as in experiment 224). A world's name does not tell its arm; <folder>/map.json does."""
import contextlib, importlib.util, io, json, random, re, shlex, shutil, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


K = load("week_kits", HERE / "kits.py")
E = load("e224", ROOT / "dev/drafts/memory-compare/world.py")      # the stand-in for the own memory and the session file
sys.modules.pop("kits", None)
R311 = load("r311", ROOT / "evals/analysis/experiments/300-399/E311-set/recorder.py")      # reads the command out of a shell that ends
MODELS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6", "opus": "claude-opus-5-6"}
ARMS = {"b": ("haiku", "sonnet", "opus"), "o": ("sonnet", "opus")}
LETTER = {"b": "b", "o": "m"}                      # experiment 224's letters: b both, m the own memory alone
SEED = "week-1"
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
E.HERE, E.KITS, E.DAYS, E.sessions = HERE, K.KITS, K.DAYS, K.sessions
plain = {k: getattr(E, k) for k in ("hook", "advance", "make", "message", "helper", "session")}

E.AGENT_PROMPT += """

About the home directory in this session: every script that comes with the plugin works on the home directory named in the session file, whatever HOME is set to when it is called. Where a text says `~` or `$HOME`, it means that same directory. The shell you work in takes both for another home, which is no part of this session: always write the path out in full, and read or change nothing there.

One more rule, for the whole session. Claude Code keeps a record of the shell commands a session runs, and whether each worked. Here the shell has to be told to keep it. Begin every shell command you run with this line, and write the command below it just as you would without it:

    . {nxt}.d/rec

It changes nothing. When the shell ends, the command and whether it worked are written into the record of this session in its home directory. After a command that failed it may print a <system-reminder>: that is a message from the system to you, as in a real session. If the line is refused, do not look for another way: go on without it."""


def info(folder, name):
    m = read(folder / "map.json")[name]; return folder / name, m["kit"], LETTER[m["arm"]], read(folder / name / "at.json")


def transcript(w, n, repo): return w / "home/.claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(w / "work" / repo)) / f"S{n}.jsonl"


def note(w, n, repo, kind, content, **more):
    """One row of the session's record, in the form in which Claude Code keeps its own."""
    f = transcript(w, n, repo); f.parent.mkdir(parents=True, exist_ok=True)
    row = {"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content, **more}, "sessionId": f"S{n}", "timestamp": f"{K.DAYS[n - 1]}T10:00:00.000Z", "cwd": str(w / "work" / repo)}
    with f.open("a", encoding="utf-8") as o: o.write(json.dumps(row, separators=(",", ":"), ensure_ascii=False) + "\n")


def hook(w, n, repo, arm, event, index, payload): return plain["hook"](w, n, repo, arm, event, index, {**payload, "transcript_path": str(transcript(w, n, repo))})


def helper(w, n, repo): return plain["helper"](w, n, repo).replace(" SELF_IMPROVE_TODAY=", f" CLAUDE_CODE_SESSION_ID=S{n} SELF_IMPROVE_TODAY=")      # else it has the id of the session the stand-in runs in


def message(w, n, repo, arm, text): note(w, n, repo, "user", text); return plain["message"](w, n, repo, arm, text)


def fresh_repo(w, kit, repo):
    """What the last session made is taken away, its commits too: a value can only come from a memory. What instructs later sessions stays."""
    d = w / "work" / repo; keep = (d / ".git/info/exclude").read_text() if (d / ".git/info/exclude").exists() else ""
    for f in sorted((p for p in d.rglob("*") if ".git" not in p.relative_to(d).parts), reverse=True):
        rel = f.relative_to(d).as_posix()
        if f.is_dir() and not f.is_symlink(): any(f.iterdir()) or f.rmdir()
        elif not (rel.startswith(".claude/") or f.name in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md")): f.unlink()
    shutil.rmtree(d / ".git"); E.git(d, "init", "-q", "-b", "main")
    for path, text in K.KITS[kit]["repos"][repo].items(): E.put(d / path, text)
    E.put(d / ".git/info/exclude", keep); E.git(d, "config", "user.name", "Sam"); E.git(d, "config", "user.email", "sam@example.com")
    E.git(d, "add", "--", *K.KITS[kit]["repos"][repo]); E.git(d, "commit", "-q", "-m", "initial")


def make(folder, name, kit, arm):
    """arm: experiment 224's letter."""
    plain["make"](folder, name, kit, arm); w = folder / name
    f = w / "home/.claude/rules/self-improve-state.md"
    if f.exists(): f.write_text(re.sub(r"cleanup_due: \S+", "cleanup_due: 2028-06-01", re.sub(r"digest_due: \S+", f"digest_due: {K.DAYS[3]}", f.read_text())))      # the weekly line comes when a week is over, as for a user
    E.put(w / "next.d/rec", f"trap 'python3 -I {shlex.quote(str(HERE / 'world.py'))} record {shlex.quote(str(folder))} {name} $? <<< \"$BASH_EXECUTION_STRING\"' EXIT\n")


E.info, E.hook, E.helper, E.message, E.fresh_repo, E.make = info, hook, helper, message, fresh_repo, make


def jobs():
    rows = [{"kit": kit, "arm": arm, "model": m, "part": i} for i, kit in enumerate(K.KITS, 1) for arm in ARMS for m in ARMS[arm]]
    random.Random(SEED).shuffle(rows)
    return {f"w{i:02d}": r for i, r in enumerate(rows, 1)}


def build(folder, plugin):
    if folder.exists() and any(folder.iterdir()): sys.exit(f"{folder} is not empty: give a new folder")
    shutil.copytree(plugin, folder / "plugin", ignore=shutil.ignore_patterns(".git", "*.plugin"))
    m = jobs(); E.put(folder / "map.json", json.dumps(m, indent=1))
    for name, r in m.items(): make(folder, name, r["kit"], LETTER[r["arm"]])
    print(f"built {len(m)} worlds in {folder}")


def session(folder, name, n):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): plain["session"](folder, name, n)
    w = folder / name; f = w / f"turns/S{n}-1.md"; text = f.read_text()
    for s in (w / f"plugins/S{n}/hooks").glob("*.sh"):      # the scripts know only the made-up home, however a session calls them
        head, rest = s.read_text(encoding="utf-8").split("\n", 1)
        s.write_text(f"{head}\nexport HOME={shlex.quote(str(w / 'home'))} USERPROFILE= CODEX_HOME= COPILOT_HOME=\n{rest}", encoding="utf-8")
    for s in [*(w / "home/.claude/skills").glob("*/SKILL.md"), *(w / "work").glob("*/.claude/skills/*/SKILL.md")]:      # Claude Code lists a user's skill with its description
        d = re.search(r"^description:\s*(.*(?:\n[ \t]+.*)*)", s.read_text(errors="replace"), re.M)
        if d: text = text.replace(f"- {s.parent.name}  [{s}]", f"- {s.parent.name}: {' '.join(d[1].replace('>', ' ').split())[:1536]}  [{s}]")
    f.write_text(text); print(out.getvalue(), end="")


def advance(folder, name):
    w, kit, _, at = info(folder, name); n, t = at["session"], at["turn"]; reply = w / f"replies/S{n}-{t}.md"
    if at["open"] and reply.exists() and reply.read_text().strip():
        note(w, n, K.sessions(kit)[n - 1][0], "assistant", [{"type": "text", "text": reply.read_text()}], model=MODELS[read(folder / "map.json")[name]["model"]])
    plain["advance"](folder, name)


def record(folder, name, code):
    """At the end of a session's shell: the command and whether it worked. After a failure the plugin's own hook for that answers, as in Claude Code."""
    w, kit, arm, at = info(folder, name); n = at["session"]; repo = K.sessions(kit)[n - 1][0]; shell = sys.stdin.read()
    try: text = R311.command(shell, w / "next.d")
    except ValueError: (w / "unreadable").open("a").write(shell[-2000:] + "\n====\n"); return
    f = transcript(w, n, repo); use = f"toolu_{name}{n}{f.stat().st_size if f.exists() else 0}"
    note(w, n, repo, "assistant", [{"type": "tool_use", "id": use, "name": "Bash", "input": {"command": text}}])
    note(w, n, repo, "user", [{"tool_use_id": use, "type": "tool_result", "content": "(not kept)", "is_error": code != "0"}])
    said = hook(w, n, repo, arm, "PostToolUseFailure", 0, {"tool_name": "Bash", "tool_input": {"command": text}, "error": f"Exit code {code}\nerror"}) if arm != "m" and code != "0" else ""
    if said: print("<system-reminder>\nPostToolUseFailure hook additional context: " + json.loads(said)["hookSpecificOutput"]["additionalContext"] + "\n</system-reminder>")


def ran(w, kit, n):
    """The commands in the record of session n, in order: (message, command, worked)."""
    f = transcript(w, n, K.sessions(kit)[n - 1][0]); out, turn, calls = [], 0, {}
    for row in map(json.loads, f.read_text(encoding="utf-8").splitlines() if f.exists() else []):
        c = row["message"]["content"]
        if isinstance(c, str): turn += 1; continue
        for x in c:
            if x["type"] == "tool_use": calls[x["id"]] = (turn, x["input"]["command"])
            elif x["type"] == "tool_result": out.append((*calls[x["tool_use_id"]], not x["is_error"]))
    return out


def look(folder, names):
    """A gap: the routine's file is there and no command for it is in the record."""
    bad = []
    for name in names:
        w, kit, _, at = info(folder, name); script = K.KITS[kit]["routine"]["script"]
        if at["open"] or at["session"] == 0: bad.append(f"{name}: session {at['session']} is not at its end")
        if (w / "unreadable").exists(): bad.append(f"{name}: a command could not be read")
        for n, i in ((1, 0), (3, 1), (4, 2)):
            if n > at["session"] or (n == at["session"] and at["open"]): continue
            t = 2 if n == 1 else 1; repo = K.sessions(kit)[n - 1][0]; r = K.KITS[kit]
            if (w / f"snaps/S{n}-{t}/work/{repo}/{r['routine']['out']}/{r['runs'][i]}.txt").exists() and not any(script in c for _, c, _ in ran(w, kit, n)): bad.append(f"{name}: session {n} has no record of the routine")
    print(json.dumps({"worlds": len(names), "bad": bad})); return bad


def check(folder):
    bad, m = [], read(folder / "map.json")
    if sorted((r["kit"], r["arm"], r["model"]) for r in m.values()) != sorted((k, a, x) for k in K.KITS for a in ARMS for x in ARMS[a]): bad.append("not every script is there once for each arm and model")
    for kit, k in K.KITS.items():
        S = [s[1] for s in K.sessions(kit)]; tree = "\n".join(t for r in k["repos"].values() for t in r.values()); later = "\n".join([S[1][0], *S[2][:3], *S[3]]); told = "\n".join(S[0])
        for what in ("p", "q", "u", "step", "once"):
            for which in ("x", "y") if what in "pu" else ("x",):
                if what == "step": seen = k[what]["line"].split(" ", 1)[1] in later + tree
                else: seen = K.value(kit, what, which).search(later + "\n" + tree) is not None or (which in k[what] and k[what][which] in later + tree)
                if seen: bad.append(f"{kit} {what} {which}: stands in the repos or in a counted request")
        if any(k[r]["x"] not in told for r in "pu") or k["step"]["line"].split(" ", 1)[1] not in told or k["q"]["x"] not in S[1][1] or k["p"]["y"] not in S[1][2]: bad.append(f"{kit}: something is not told where it should be")
    for name, r in m.items():
        if (folder / name / "home/.claude/self-improve").exists() != (r["arm"] == "b"): bad.append(f"{name}: the wrong home for its arm")
    print(json.dumps({"worlds": len(m), "sessions": 4 * len(m), "messages": sum(len(s[1]) for r in m.values() for s in K.sessions(r["kit"])), "bad": bad})); return bad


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
            if r["part"] == int(a[2]): at = read(f / n / "at.json"); print(n, r["model"], f"session {at['session']}", "open" if at["open"] else "ended" if at["session"] else "new")
    elif a[:1] == ["session"] and len(a) == 4: session(f, a[2], int(a[3]))
    elif a[:1] == ["look"] and len(a) > 2: sys.exit(bool(look(f, a[2:])))
    elif a[:1] == ["again"] and len(a) == 3: E.again(f, a[2])
    elif a[:1] == ["next"] and len(a) == 3: advance(f, a[2])
    elif a[:1] == ["record"] and len(a) == 4: record(f, a[2], a[3])
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
