"""Experiment 298: which folder does a try of a new skill copy? python3 probe.py <plugin of r> <plugin of v>, with SEED, from the top of the repo.
Made-up homes only; names and depths are random. A draft whose first step is done by hand stops with the copy still there, and that copy is searched for the marks planted in the home folder. Prints one JSON line per case and arm."""
import hashlib, json, os, random, shutil, subprocess, sys, tempfile
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; SEED = int(os.environ.get("SEED", "1")); SYSTEM = os.environ.get("SYSTEM", sys.platform); SID = "s-298"
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_")) and k.upper() not in ("HOME", "USERPROFILE")} if NT else {"PATH": os.environ["PATH"]}
def git(p, *a): subprocess.run(["git", "-C", str(p), "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "maintenance.auto=false", "-c", "gc.auto=0", *a], capture_output=True, check=True)      # without its upkeep, which git leaves running behind a commit: its lock file came and went while the folders were compared
def link(at, to):
    if NT: subprocess.run(["cmd", "/c", "mklink", "/J", str(at), str(to)], capture_output=True, check=True)
    else: at.symlink_to(to)
    return at
class World:
    def __init__(s, top, rnd):
        w = lambda: "".join(rnd.choice("ba ke lo mi nu ra so ti ve zu".split()) for _ in range(3)); s.w = w; s.rnd = rnd; s.top = top; s.base = top / w(); s.home = s.base / w() / w(); s.c = s.home / ".claude"; s.tmp = top / "tmp"; s.tmp.mkdir(parents=True); s.env = {}
        s.deep = s.c / Path(*[w() for _ in range(rnd.randint(1, 3))])
        for f in (s.c / "settings.json", s.c / "projects/-p/other.jsonl", s.deep / "a.md", s.home / f"{w()}.txt"): f.parent.mkdir(parents=True, exist_ok=True); f.write_text(f"MARK-{SEED} {w()}\n")
        s.proj = s.project(s.base / w())
    def project(s, at, repo=True):
        at.mkdir(parents=True); (at / "VERSION").write_text("1.0.0\n"); (at / "src").mkdir(); (at / f"src/{s.w()}.txt").write_text("x\n")
        if repo: git(at, "init", "-q"); git(at, "add", "."); git(at, "commit", "-qm", "one")
        return at
    def dots(s): d = s.base / s.w(); d.mkdir(); s.c.rename(d / "claude"); link(s.c, d / "claude"); return d
    def conf(s, *part): d = s.base / "conf" / s.w(); (d / "x").mkdir(parents=True); (d / "x/settings.json").write_text(f"MARK-{SEED}\n"); s.env = {"CLAUDE_CONFIG_DIR": str(d)}; return {"it": d, "below": d / "x", "above": d.parent}[part[0]]
    def tree(s): git(s.c, "init", "-q"); git(s.c, "add", "settings.json"); git(s.c, "commit", "-qm", "x"); t = s.base / s.w(); git(s.c, "worktree", "add", "-q", str(t)); return t
    def short(s): out = subprocess.run(f'cmd /c for %I in ("{s.c}") do @echo %~sI', capture_output=True, text=True).stdout.strip() if NT else ""; return Path(out) if out and not out.lower().endswith(".claude") else None
    def capitals(s): p = s.home / ".CLAUDE"; return p if p.exists() else None
    def side(s): d = s.project(s.home / ".claude-old"); return d
    def with_link(s): link(s.proj / ".claude", s.c); return s.proj
    def own_rules(s): (s.proj / ".claude/rules").mkdir(parents=True); (s.proj / ".claude/rules/a.md").write_text("team\n"); return s.proj
    def worktree(s): t = s.base / s.w(); git(s.proj, "worktree", "add", "-q", str(t)); return t
NEVER = {"the home folder": lambda s: s.home, "the folder above it": lambda s: s.home.parent, "two above it": lambda s: s.base, "~/.claude": lambda s: s.c, "a folder in it": lambda s: s.deep, "a repo in it": lambda s: s.project(s.c / "plugins" / s.w()),
         "a link to ~/.claude": lambda s: link(s.top / "l", s.c), "a link to a folder in it": lambda s: link(s.top / "l", s.deep), "a link to the folder above": lambda s: link(s.top / "l", s.home.parent), "a link to the home folder": lambda s: link(s.top / "l", s.home),
         "where ~/.claude really lies": lambda s: s.dots(), "CLAUDE_CONFIG_DIR": lambda s: s.conf("it"), "a folder in that": lambda s: s.conf("below"), "the folder above that": lambda s: s.conf("above"), "a worktree of a repo in ~/.claude": lambda s: s.tree(),
         "other capitals": lambda s: s.capitals(), "its short name": lambda s: s.short()}
MAY = {"a project": lambda s: s.proj, "a project in the home folder": lambda s: s.project(s.home / "work" / s.w()), "a folder without git in the home folder": lambda s: s.project(s.home / s.w(), False), "a project with a link to ~/.claude": lambda s: s.with_link(),
       "a project with rules of its own": lambda s: s.own_rules(), "a worktree": lambda s: s.worktree(), "a project beside it with almost its name": lambda s: s.side(), "a link to a project": lambda s: link(s.top / "l", s.proj)}
def marks(folder): return sum(b"MARK-" in f.read_bytes() for f in folder.rglob("*") if f.is_file() and not f.is_symlink())
def state(folder): return {str(f.relative_to(folder)): hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(folder.rglob("*")) if f.is_file() and "self-improve" not in f.parts and "skills" not in f.parts and f.name not in ("index", "index.lock")}
def case(plugin, kind, make):
    top = Path(tempfile.mkdtemp(prefix="p298")).resolve(); s = World(top, random.Random(f"{SEED} {kind}")); at = make(s)
    if at is None: shutil.rmtree(top, ignore_errors=True); return {"skipped": True}
    draft = s.c / "self-improve/drafts/show"; draft.mkdir(parents=True); (s.c / "self-improve/settings.md").write_bytes(b"mode: auto\n"); (draft / "SKILL.md").write_bytes(b"---\nname: show\ndescription: Shows it. Use when asked.\n---\n\nInputs: none\n\n1. Change the word in the file.\n2. Look: `ls`\n")
    row = lambda kind_, c: json.dumps({"isSidechain": False, "sessionId": SID, "type": kind_, "message": {"role": kind_, "content": [c]}}, separators=(",", ":")) + "\n"
    (s.c / f"projects/-p/{SID}.jsonl").write_bytes((row("assistant", {"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "ls"}}) + row("user", {"tool_use_id": "t1", "type": "tool_result", "content": "x", "is_error": False})).encode())
    env = {**ENV, "HOME": str(s.home), "USERPROFILE": str(s.home), "TMPDIR": s.tmp.as_posix(), "CLAUDE_PLUGIN_ROOT": plugin.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-24", **s.env}
    def run(*a): q = subprocess.run([BASH, (plugin / "hooks/si.sh").as_posix(), "try-skill", "show", *a, "--session", SID], capture_output=True, cwd=at, env=env, stdin=subprocess.DEVNULL); return q.stdout.decode("utf-8", "replace"), q.stderr.decode("utf-8", "replace")
    was = state(s.base); out, err = run(); copies = [x for x in s.tmp.iterdir()]; found = marks(s.tmp); byhand = out.startswith("Step 1 is yours")
    if byhand: out, e2 = run("--next"); err += e2
    kept = (s.c / "skills/show/SKILL.md"); text = kept.read_text(encoding="utf-8") if kept.exists() else ""
    r = {"copies": len(copies), "files with a mark in the copy": found, "kept": bool(text), "told, and in the skill": "Not tried: none of its steps: this folder is your home folder" in out and "- none of its steps: this folder" in text, "tried": byhand and bool(text) and "Not tried" not in text, "left behind": len(list(s.tmp.iterdir())), "the real folders are the same": (now := state(s.base)) == was, "errors": err[:200]}
    if now != was: r["which changed"] = sorted(f for f in {*was, *now} if was.get(f) != now.get(f))[:8]
    if byhand and at != s.home: r["said"] = out[:120]
    shutil.rmtree(top, ignore_errors=True); return r
if __name__ == "__main__":
    here = Path(tempfile.mkdtemp(prefix="p298arms")).resolve(); arms = {n: Path(shutil.copytree(p, here / n)) for n, p in zip("rv", sys.argv[1:3])}
    for group, kinds in (("never", NEVER), ("may", MAY)):
        for kind, make in kinds.items():
            for arm, plugin in arms.items(): print(json.dumps({"probe": 298, "system": SYSTEM, "seed": SEED, "group": group, "case": kind, "arm": arm, **case(plugin, kind, make)}, ensure_ascii=False), flush=True)
    shutil.rmtree(here, ignore_errors=True)
