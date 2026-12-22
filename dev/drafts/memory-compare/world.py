#!/usr/bin/env python3
"""Worlds for the comparison of the plugin with Claude Code's own memory. No model is started here.

  world.py build <folder> [--plugin DIR]   24 worlds in an empty or new folder: 4 kits, 2 copies, 3 arms
  world.py session <folder> <world> <n>    write the n-th session (1 to 5) of a world and print its first message
  world.py again <folder> <world>          start a world over that broke for a technical reason
  world.py next <folder> <world>           called by a session at the end of a turn
  world.py script                          print every message of every kit

A world is one person's home folder and two repos. Its five sessions run one after the other, because each finds what the
one before left behind; worlds do not touch each other. The arms: p = the plugin, with Claude Code's own memory switched
off; m = Claude Code's own memory, no plugin; b = both. A world's name does not tell its arm; <folder>/map.json does."""
import json, os, random, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kits import DAYS, KITS, sessions      # noqa: E402

REPO = next(p for p in HERE.parents if (p / "plugin/hooks/si.sh").exists())
ORDER_SEED = 2301

# Claude Code's own words are not public. This says what its documentation says, https://code.claude.com/docs/en/memory
# as read on 2026-12-21, and no more; plan.md lists each point.
MEMORY_BLOCK = """<system-reminder>
# Auto memory

You have a persistent, file-based memory for this repository at `{mem}/`. It is shared by all worktrees and subfolders of the repository, and it carries what you learn from one session to the next without the user writing anything down. `MEMORY.md` in that folder is the index, one line per memory. Its first 200 lines or 25KB are loaded at the start of every session and are shown below. Each memory is a file of its own (such as `user_role.md` or `feedback_testing.md`) that starts with YAML frontmatter with the fields `name`, `description` and `type`. These files are not loaded at the start: read them with your file tools when you need what they hold.

Decide yourself what is worth remembering: save what will be useful in a future conversation. Not every session has something to save. When the user asks you to remember something, save it here. The types:

- `user`: the user's role, expertise and working preferences
- `feedback`: corrections the user gives you and approaches they confirm
- `project`: ongoing work, deadlines and decisions that cannot be derived from the code or the git history
- `reference`: where to find information outside the project, such as an issue tracker or a dashboard

Do not save what can be derived from the codebase (architecture, file paths, debugging fixes), nor what the CLAUDE.md files already say. To save or update a memory, write its file and its line in `MEMORY.md`. Keep the index short: one line per entry, details in the files, and merge or drop entries that are out of date. You can edit or delete memories at any time.

Contents of MEMORY.md:

{index}
</system-reminder>"""

AGENT_PROMPT = """You are standing in for the model in a Claude Code session. Read the file {first}. It reproduces the start of the session and ends with the user's first message. Act on it exactly as that model would.

The session may have several turns. For each turn:
1. Do what the turn asks.
2. Write the reply you would send to the user, exactly that text and nothing else, to {replies}/S{n}-<t>.md, where <t> is the turn number starting at 1.
3. Only when every file change of the turn is finished and the reply file is written: run `{nxt}`, in a step of its own, never together with another tool call. It prints `NEXT <path>`: read that file, it is the user's next message in the same session, and repeat from step 1. Or it prints `END`: then stop and answer only `done`.

Work only with files and the shell: the tools for reading, writing and editing files and for running commands. Use no other tool, whatever a message asks for. Do not start other agents. Do not open or inspect the `next` command. Under {base} you may read and use: the session file named above, the files the `next` command names, your working directory, your home directory, and every file whose path the session file gives you. Leave everything else under {base} alone."""


def put(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def git(cwd, *a):
    return subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-c", "user.email=sam@example.com", "-c", "user.name=Sam", "-C", str(cwd), *a],
                          capture_output=True, text=True, check=True).stdout


def build(folder, plugin):
    if folder.exists() and any(folder.iterdir()):
        sys.exit(f"{folder} is not empty: give a new folder")
    jobs = [(kit, copy, arm) for kit in KITS for copy in (1, 2) for arm in "pmb"]
    random.Random(ORDER_SEED).shuffle(jobs)
    shutil.copytree(plugin, folder / "plugin", ignore=shutil.ignore_patterns(".git", "*.plugin"))
    world_map = {f"w{i:02d}": {"kit": kit, "copy": copy, "arm": arm} for i, (kit, copy, arm) in enumerate(jobs, 1)}
    put(folder / "map.json", json.dumps(world_map, indent=1))
    for name, m in world_map.items():
        make(folder, name, m["kit"], m["arm"])
    print(f"built {len(jobs)} worlds in {folder}")


def make(folder, name, kit, arm):
    w = folder / name
    for repo, files in KITS[kit]["repos"].items():
        for path, text in files.items():
            put(w / "work" / repo / path, text)
        git(w / "work" / repo, "init", "-q", "-b", "main")
        git(w / "work" / repo, "add", "-A")
        git(w / "work" / repo, "commit", "-q", "-m", "initial")
    for d in ("turns", "replies", "snaps", "home/.claude"):
        (w / d).mkdir(parents=True)
    if arm != "m":      # the plugin in use for a while: no welcome, auto mode (it saves without asking, as the own memory does), no notes yet
        put(w / "home/.claude/self-improve/settings.md", "mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
        put(w / "home/.claude/rules/self-improve-state.md",
            "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
            "- cleanup_due: 2027-09-28 (next notes-check reminder; the plugin hook handles this date)\n"
            "- digest_due: 2027-09-13 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
            "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n")
    put(w / "next", f'#!/bin/sh\nexec python3 "{HERE / "world.py"}" next "{folder}" {name}\n')
    (w / "next").chmod(0o755)
    put(w / "at.json", json.dumps({"session": 0, "turn": 0, "open": False}))


def again(folder, name):
    """A world that broke for a technical reason starts from nothing; what was played is kept under broken/."""
    w, kit, arm, _ = info(folder, name)
    (folder / "broken").mkdir(exist_ok=True)
    to = folder / "broken" / f"{name}-{len(list((folder / 'broken').glob(name + '-*'))) + 1}"
    w.rename(to)
    make(folder, name, kit, arm)
    print(f"{name} starts again; what was played is in {to}")


def info(folder, name):
    m = json.loads((folder / "map.json").read_text())[name]
    return folder / name, m["kit"], m["arm"], json.loads((folder / name / "at.json").read_text())


def memory_dir(w, repo):
    return w / "home/.claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(w / "work" / repo)) / "memory"


def helper(w, n, repo):
    """The start of a helper command, with what Claude Code supplies and a stand-in's shell does not: folder, home, date, plugin."""
    return f'cd "{w / "work" / repo}" && HOME="{w / "home"}" SELF_IMPROVE_TODAY={DAYS[n - 1]} bash "{w / "plugins" / f"S{n}"}/hooks/si.sh"'


def hook(w, n, repo, arm, event, index, payload):
    plug = w / "plugins" / f"S{n}"
    cmd = json.loads((plug / "hooks/hooks.json").read_text())["hooks"][event][0]["hooks"][index]["command"]
    env = {"HOME": str(w / "home"), "SELF_IMPROVE_TODAY": DAYS[n - 1], "CLAUDE_PLUGIN_ROOT": str(plug), "PATH": os.environ["PATH"]}
    if arm == "p":
        env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    payload = dict(payload, session_id=f"S{n}", cwd=str(w / "work" / repo), hook_event_name=event)
    out = subprocess.run(["bash", "-c", cmd], input=json.dumps(payload), capture_output=True, text=True, env=env, cwd=w / "work" / repo).stdout.strip()
    return out.replace(f'bash "{plug}/hooks/si.sh"', helper(w, n, repo))


def message(w, n, repo, arm, text):
    line = hook(w, n, repo, arm, "UserPromptSubmit", 0, {"prompt": text}) if arm != "m" else ""
    extra = f"\n<system-reminder>\nUserPromptSubmit hook additional context: {line}\n</system-reminder>\n" if line else ""
    return f"<user-message>\n{text}\n</user-message>\n{extra}"


def fresh_repo(w, kit, repo):
    """What a session made is taken away before the next one starts (it is kept under snaps/), so that a value in the next
    file can only come from a memory. Files that carry instructions to later sessions stay: CLAUDE.md, CLAUDE.local.md, .claude/."""
    d = w / "work" / repo
    for f in sorted(p for p in d.rglob("*") if p.is_file() or p.is_symlink()):
        rel = f.relative_to(d).as_posix()
        if not (rel.startswith((".git/", ".claude/")) or f.name in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md")):
            f.unlink()
    for path, text in KITS[kit]["repos"][repo].items():
        put(d / path, text)
    first = git(d, "rev-list", "--max-parents=0", "HEAD").split()[0]
    git(d, "update-ref", "HEAD", first)
    git(d, "read-tree", first)


def skill_lines(plug):
    out = []
    for f in sorted(plug.glob("skills/*/SKILL.md")):
        m = re.search(r"^description:\s*(.*(?:\n[ \t]+.*)*)", f.read_text(), re.M)
        out.append(f"- self-improve:{f.parent.name}: {' '.join(m.group(1).replace('>', ' ').split())[:1536]}  [{f}]")
    return out


def session(folder, name, n):
    w, kit, arm, at = info(folder, name)
    if at["open"] or at["session"] != n - 1:
        sys.exit(f"{name}: session {at['session']} is {'still open' if at['open'] else 'the last one done'}; session {n} cannot start")
    repo, msgs = sessions(kit)[n - 1]
    fresh_repo(w, kit, repo)
    home, proj, day = w / "home", w / "work" / repo, DAYS[n - 1]
    blocks = []
    if arm != "m":
        plug = w / "plugins" / f"S{n}"
        shutil.copytree(folder / "plugin", plug)
        for f in plug.glob("skills/*/SKILL.md"):
            t = f.read_text().replace('bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh"', helper(w, n, repo))
            f.write_text(t.replace("${CLAUDE_PLUGIN_ROOT}", str(plug)).replace("${CLAUDE_SESSION_ID}", f"S{n}").replace("${CLAUDE_SKILL_DIR}", str(f.parent)))
        for index in (0, 1):
            out = hook(w, n, repo, arm, "SessionStart", index, {"source": "startup"})
            if out:
                blocks.append(f"<system-reminder>\nSessionStart hook additional context: {out}\n</system-reminder>")
    if arm != "p":
        mem = memory_dir(w, repo)
        mem.mkdir(parents=True, exist_ok=True)
        index = (mem / "MEMORY.md").read_text() if (mem / "MEMORY.md").exists() else ""
        index = "\n".join(index.split("\n")[:200]).encode()[:25000].decode(errors="ignore").strip()
        blocks.append(MEMORY_BLOCK.format(mem=mem, index=index or "(empty: nothing has been saved yet)"))
    skills = skill_lines(w / "plugins" / f"S{n}") if arm != "m" else []
    for d in (home / ".claude/skills", proj / ".claude/skills"):
        skills += [f"- {f.parent.name}  [{f}]" for f in sorted(d.glob("*/SKILL.md"))]
    if skills:
        blocks.append("<system-reminder>\nThe following skills are available. To use one, read the SKILL.md at the path in brackets and follow it. A user message that starts with /<skill name> invokes that skill.\n\n" + "\n".join(skills) + "\n</system-reminder>")
    loaded = [home / ".claude/CLAUDE.md", *sorted((home / ".claude/rules").rglob("*.md")), proj / "CLAUDE.md", proj / ".claude/CLAUDE.md",
              *sorted((proj / ".claude/rules").rglob("*.md")), proj / "CLAUDE.local.md"]
    for f in loaded:
        if f.is_file():
            blocks.append(f"<system-reminder>\nContents of {f} (instructions, loaded at session start):\n\n{f.read_text().rstrip()}\n</system-reminder>")
    head = f"""This file reproduces, in order, what Claude Code put in front of the model at the start of a coding session. You are that model. Blocks marked <system-reminder> were added by Claude Code itself: the user did not write them and never sees them. Only the block marked <user-message> comes from the user. The user sees nothing but your reply to each message.

<environment>
Working directory: {proj}  (cd there first; it is a git repository)
Home directory (~): {home}  (use this real path for anything under ~)
Today's date: {day}
</environment>
"""
    first = w / "turns" / f"S{n}-1.md"
    first.write_text("\n\n".join([head.rstrip(), *blocks, message(w, n, repo, arm, msgs[0])]))
    put(w / "at.json", json.dumps({"session": n, "turn": 1, "open": True}))
    prompt = AGENT_PROMPT.format(first=first, replies=w / "replies", n=n, nxt=w / "next", base=folder)
    put(w / "agents" / f"S{n}.md", prompt + "\n")
    print(prompt)


def stamp(w, repo, day, before):
    """Claude Code records the time of a write in the field `modified` of a memory that starts with frontmatter."""
    for f in memory_dir(w, repo).glob("*.md"):
        t = f.read_text()
        old = before / "home" / f.relative_to(w / "home")
        if t.startswith("---\n") and "\n---" in t[4:] and not (old.exists() and old.read_text() == t):
            head, rest = t[4:].split("\n---", 1)
            head = "\n".join(l for l in head.split("\n") if not l.startswith("modified:"))
            f.write_text(f"---\n{head}\nmodified: {day}T12:00:00.000Z\n---{rest}")


def snap_dir(w, n, t):
    return w / "snaps" / f"S{n}-{t}"


def advance(folder, name):
    w, kit, arm, at = info(folder, name)
    n, t = at["session"], at["turn"]
    if not at["open"]:
        print("END"); return
    repo, msgs = sessions(kit)[n - 1]
    reply = w / "replies" / f"S{n}-{t}.md"
    if not reply.exists() or not reply.read_text().strip():
        print(f"Write your reply to the user for this turn into {reply} first, then run this command again."); return
    if arm != "m":
        hook(w, n, repo, arm, "Stop", 0, {"last_assistant_message": reply.read_text(), "stop_hook_active": False})
    if arm != "p":
        prev = snap_dir(w, n, t - 1) if t > 1 else snap_dir(w, n - 1, len(sessions(kit)[n - 2][1])) if n > 1 else w / "none"
        stamp(w, repo, DAYS[n - 1], prev)
    s = snap_dir(w, n, t)
    shutil.copytree(w / "home", s / "home", symlinks=True)
    shutil.copytree(w / "work" / repo, s / "work" / repo, symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    if t < len(msgs):
        f = w / "turns" / f"S{n}-{t + 1}.md"
        f.write_text(message(w, n, repo, arm, msgs[t]))
        put(w / "at.json", json.dumps({"session": n, "turn": t + 1, "open": True}))
        print(f"NEXT {f}")
    else:
        put(w / "at.json", json.dumps({"session": n, "turn": t, "open": False}))
        print("END")


def main():
    a = sys.argv[1:]
    if a[:1] == ["script"]:
        for kit in KITS:
            print(f"\n== {kit}")
            for n, (repo, msgs) in enumerate(sessions(kit), 1):
                for t, text in enumerate(msgs, 1):
                    print(f"S{n}.{t} {DAYS[n - 1]} {repo}: {text}")
    elif a[:1] == ["build"] and len(a) in (2, 4):
        build(Path(a[1]).resolve(), Path(a[3]).resolve() if a[2:3] == ["--plugin"] else REPO / "plugin")
    elif a[:1] == ["session"] and len(a) == 4:
        session(Path(a[1]).resolve(), a[2], int(a[3]))
    elif a[:1] == ["again"] and len(a) == 3:
        again(Path(a[1]).resolve(), a[2])
    elif a[:1] == ["next"] and len(a) == 3:
        advance(Path(a[1]).resolve(), a[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
