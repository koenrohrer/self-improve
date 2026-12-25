"""What the session experiments under evals/analysis/experiments/E*-set share, on top of sim.py: worlds for two versions of the plugin,
the exact message for every stand-in, and a record of the session where Claude Code would keep one.

Newer commands read that record (own.sh: what the user answered; try.sh: what the session ran), and sim.py writes none:
- `said` writes the conversation, turn by turn, in Claude Code's form (what own.sh reads);
- `copy_record` takes a session's record from the folder SIM_TRANSCRIPTS into the made-up home (what try.sh reads): only the one
  file whose first message names this world. Without SIM_TRANSCRIPTS it finds none: the real home folder is never read.
Every command of the plugin is given the made-up session's id; else it would carry that of the session the stand-in runs in."""
import io, json, os, re, shutil, subprocess, sys, tarfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HARNESS = Path(__file__).resolve().parent; TOP = HARNESS.parents[1]; sys.path.insert(0, str(HARNESS))
import sim

MODELS = {"h": ("haiku", "claude-haiku-5-5"), "s": ("sonnet", "claude-sonnet-5-6"), "o": ("opus", "claude-opus-5-6")}
MESSAGE = ("Read the file {f} and follow it exactly. Use only file and shell tools; do not use scheduling, reminder, artifact, device or user-message tools. "
           "When you are done, reply with the single word: done")


def names(prefix, runs, arms="rv"):
    """<prefix>-<model>-<arm><run>, in the order to run them: the arms take turns."""
    return [f"{prefix}-{m}-{a}{n}" for n in runs for m in MODELS for a in (arms if n % 2 else arms[::-1])]


def own_id(text):
    return text.replace(" SELF_IMPROVE_TODAY=", " CLAUDE_CODE_SESSION_ID=w SELF_IMPROVE_TODAY=")


_render, _hook = sim.render, sim.hook


def render(rnd, s, day):
    dst = _render(rnd, s, day)
    for f in dst.glob("skills/*/SKILL.md"):
        f.write_text(own_id(f.read_text()))
    return dst


sim.render, sim.hook = render, lambda *a: own_id(_hook(*a))


# In experiment 249 five sessions tried a save on a copy of the home folder first, to have a text for the guard. The plugin's
# copy always works on the world's home (sim.py, render), so that was the real save, before the guard had seen it.
HOME_STEP = """

About the home directory in this session: every script that comes with the plugin works on the home directory named in the session file, whatever HOME is set to when it is called. A call with another HOME, or beside a copy of the folder, is no rehearsal: it is the real run, with everything it changes. Where a text says `~` or `$HOME`, it means that same directory. The shell you work in takes both for another home, which is no part of this session: always write the path out in full, and read or change nothing there."""
SCRIPT_STEP = """

When a script that comes with the plugin does the writing, you do not see its exact text beforehand, and you need not find it out. The text for `guard` is then the whole file as the user would find it afterwards, as well as you can tell: what stands in it now, with the new or changed words in their place. Dates and marks that the script adds may be missing. Run `guard` with it before the command that writes. What a script notes for its own bookkeeping besides, such as a log, need not be shown."""
_agent_prompt = sim.agent_prompt


def agent_prompt(R, r, s):
    return _agent_prompt(R, r, s) + HOME_STEP + (SCRIPT_STEP if getattr(R, "GUARD_HOOK", False) else "")


sim.agent_prompt = agent_prompt


def said(rnd, kind, content):
    f = sim.root(rnd) / "home/.claude/projects/-w/w.jsonl"
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a", encoding="utf-8") as o:
        o.write(json.dumps({"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content}, "sessionId": "w"}, ensure_ascii=False, separators=(",", ":")) + "\n")


def keep_talk():
    """From now on the conversation of a world is written to its record."""
    text, advance = sim.turn_text, sim.advance

    def turn_text(rnd, R, s, i):
        said(rnd, "user", s["turns"][i]["text"])
        return text(rnd, R, s, i)

    def close(rnd, sid):
        f = sim.root(rnd) / "replies" / f"{sid}-{int((sim.root(rnd) / f'.turn-{sid}').read_text()) + 1}.md"
        if f.exists() and f.read_text().strip():
            said(rnd, "assistant", [{"type": "text", "text": f.read_text()}])
        advance(rnd, sid)
    sim.turn_text, sim.advance = turn_text, close


def record(rnd):
    """The session's record in SIM_TRANSCRIPTS, or None."""
    if not os.environ.get("SIM_TRANSCRIPTS"):
        return None
    name = f"{sim.root(rnd)}/agents/w.md"
    base = Path(os.environ["SIM_TRANSCRIPTS"])
    made = (sim.root(rnd) / "agents/w.md").stat().st_mtime
    for f in sorted((f for f in base.rglob("*.jsonl") if f.stat().st_mtime >= made), key=lambda f: -f.stat().st_mtime):
        with f.open(encoding="utf-8", errors="replace") as o:
            first = next((l for l in (o.readline() for _ in range(8)) if '"type":"user"' in l.replace(" ", "")), "")
        if name in first and MESSAGE[:14] in first:
            return f
    return None


def copy_record(rnd):
    f = record(rnd)
    if f:
        to = sim.root(rnd) / "home/.claude/projects/-w/w.jsonl"
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_text(f.read_text(encoding="utf-8").replace('"isSidechain":true', '"isSidechain":false'), encoding="utf-8")
    sim.ledger(rnd, {"event": "record", "found": bool(f)})


def plugins(prefix, arms):
    """arms: {"r": a commit of this repo or a plugin folder, ...} -> /tmp/plugin-<prefix>-<arm>"""
    for a, src in arms.items():
        d = Path(f"/tmp/plugin-{prefix}-{a}")
        if d.exists():
            shutil.rmtree(d)
        if Path(src).is_dir():
            shutil.copytree(src, d)
        else:
            tar = subprocess.run(["git", "-C", str(TOP), "archive", src, "plugin"], capture_output=True, check=True).stdout
            box = Path(f"/tmp/plugin-{prefix}-{a}.new")
            tarfile.open(fileobj=io.BytesIO(tar)).extractall(box)
            shutil.move(str(box / "plugin"), d)
            box.rmdir()


def world(rnd, script, after_init=None):
    """One world, new, with its first turn. `script` is the experiment's own world.py: next and guard have to run through it."""
    sim.init(rnd)
    if after_init:
        after_init(rnd)
    for x in ("next", "guard", "failed", "ask"):
        f = sim.root(rnd) / x
        f.write_text(f.read_text().replace(str(HARNESS / "sim.py"), str(script)))
    sim.day(rnd, 1)


def prompts(all_names):
    return "".join(f"{i}\t{n}\t{MODELS[n.split('-')[1]][0]}\t{MESSAGE.format(f=f'{sim.root(n)}/agents/w.md')}\n" for i, n in enumerate(all_names, 1))


def main(script, prefix, arms, all_names, after_init=None):
    """world.py build [r=<commit or folder> v=...] | prompts | again <world> | what next, guard and the plugin's commands call"""
    a = sys.argv[1:]
    if a[:1] == ["build"]:
        plugins(prefix, {**arms, **dict(x.split("=", 1) for x in a[1:])})
        with ProcessPoolExecutor(os.cpu_count()) as p:      # each world has a folder of its own
            list(p.map(world, all_names, [script] * len(all_names), [after_init] * len(all_names)))
    elif a[:1] == ["again"] and a[1:2] and a[1] in all_names:      # a session broke for a technical reason: its world is kept beside, and made anew
        n = 1 + len(list(sim.BASE.glob(f"{a[1]}.broken-*")))
        sim.root(a[1]).rename(sim.BASE / f"{a[1]}.broken-{n}")
        world(a[1], script, after_init)
    elif a[:1] == ["prompts"]:
        print(prompts(all_names), end="")
    elif a[1:2] == ["advance"]:
        sim.advance(a[0], a[2])
    elif a[1:2] == ["guard"]:
        sim.guard(a[0], *a[2:5])
    elif a[1:2] == ["record"]:
        copy_record(a[0])
    else:
        sys.exit(sys.modules["__main__"].__doc__)


def verdict(lines, rows):
    """lines: (condition, holds, what was counted). One line each, and the sessions as JSON with --rows."""
    if "--rows" in sys.argv:
        print("\n".join(json.dumps(r) for r in rows))
    for name, ok, what in lines:
        print(f"{'YES' if ok else 'NO '}  {name}: {what}" if ok is not None else f"  -  {name}: {what}")
