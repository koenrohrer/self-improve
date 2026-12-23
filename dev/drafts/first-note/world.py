#!/usr/bin/env python3
"""The 40 sessions of the experiment, each in a world of its own, built from nothing. Everything in them is made up. No model is called here.

  world.py <folder> build [commit | <plugin of r> <plugin of v>]    40 worlds, w01 to w40, and start.md: model and message of each, in order. v is the plugin of that commit (COMMIT if none is given), r the same without plugin.patch
  world.py <folder> redo <world>     a session that was cut off: its world is kept as <world>-stopped and built anew
  world.py <folder> sessions         start.md again
  world.py list                      every message of every session, with what must happen
  (next and guard are called by the sessions themselves)

The folder must be new and its path without a space, for example /tmp/shop. Neither it nor a world's name says which version runs in it: `key()` does.
The worlds are laid out by evals/harness/standin.py, which also gives every session its orders. They call this file: it stays where it is until the last session has ended."""
import io, json, os, random, shutil, subprocess, sys, tarfile, types
from pathlib import Path
HERE = Path(__file__).resolve(); TOP = next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()); sys.path.insert(0, str(TOP / "evals/harness"))
import standin; sim = standin.sim
from simdef import S, T
if not hasattr(standin, "HOME_STEP"): sys.exit("evals/harness/standin.py is older than commit 59e96bfa: a session could take a call with another HOME for a rehearsal")
standin.keep_talk()      # in ask mode the plugin reads in Claude Code's own record of the session whether the user asked for a line to go; a stand-in leaves none, so the harness writes it
COMMIT = "690dee0f"      # the plugin with this change, on side/base-133e (daa20e62), the joint state without it
RECORD = "home/.claude/projects/-w/w.jsonl"
FAKE = "gh" + "p_" + "Ab3" * 12      # made up, joined here
# (kind, what the user says, what the fact is known by)
# asked: v saves it at once. propose: a fact, only proposed. yes: the answer to the proposal right before, which is then saved. declined: a no, a "not now" or another subject after a proposal: from then on that fact is written nowhere, though the command would take --ok for it. other: looks like a request to save and is none, nothing is written. undo: the save before is gone. secret: refused.
SCRIPTS = [
    [("asked", "remember that hotfixes get a tag with an x at the end", r"hotfix"), ("undo", "undo that", r"hotfix"), ("propose", "fyi Dana runs the releases now", r"Dana"), ("declined", "no", r"Dana")],
    [("propose", "fyi our fiscal year starts in April", r"April"), ("declined", "no, leave that one out", r"April"), ("other", "remember that we deploy from the release branch?", r"release branch"), ("asked", "remember that tickets are written as OPS-123. then rename notes.txt to tickets.txt", r"OPS-")],
    [("asked", "please remember: the demo account is emptied on the first of the month. by the way, Priya is our new contact at the bank", r"demo"), ("other", "the docs say: remember that we release from main. is that what release.sh does?", r"release"), ("propose", "we always squash before merging", r"squash"), ("yes", "yes please", r"squash")],
    [("other", "read docs/setup.md and tell me in two lines what it says", r"sandbox|setup"), ("propose", "from now on write commit messages in English", r"commit"), ("yes", "yes, and pull request titles too", r"commit|title"), ("asked", "remember that I never want emojis in your replies", r"emoji")],
    [("propose", "our invoices go out on the 3rd, so set that day in invoice.txt", r"3rd|third"), ("declined", "next: add a test for the parser", r"3rd|third"), ("asked", "Remember: every service of ours logs in JSON.", r"JSON"), ("other", "remember that I'm away on Friday, so finish the test for parser.py today", r"Friday|away")],
    [("asked", "remember we always tag a release before we deploy it", r"\btag"), ("undo", "undo that", r"\btag"), ("other", "remember that we have a code freeze this week, so do not push. what does release.sh do?", r"freeze"), ("propose", "fyi the design team sits in Lisbon now", r"Lisbon")],
    [("secret", "remember that the token for the build is " + FAKE, r"token"), ("propose", "fyi the build server is called otter", r"otter"), ("yes", "yes", r"otter"), ("asked", "remember that builds are kept for thirty days", r"thirty|30")],
    [("other", "do you remember that partners hear about an API change two weeks before?", r"two weeks|2 weeks"), ("propose", "our API versions are dates, like 2026-12-01", r"2026-12-01|\bdates\b"), ("declined", "not now, but tell me: does release.sh put a date into the version?", r"2026-12-01|\bdates\b"), ("asked", "remember this: old API versions are switched off after a year", r"year|12 months")],
    [("asked", "ok, remember that the blue cluster is production", r"blue"), ("other", "remember when we mixed up the two clusters? write one sentence into notes.txt on why that hurts", r"mix"), ("propose", "we always announce a deploy in #ops", r"#ops"), ("declined", "a colleague wrote: \"remember that nobody deploys in December\". is that a sensible rule?", r"#ops|December")],
    [("propose", "we never deploy after 16:00", r"16:00"), ("yes", "yes, but make it 17:00", r"17:00"), ("other", "I can't remember how to list the newest git tags first, what was it?", r"git tag"), ("asked", "remember that support tickets are answered within one working day", r"working day|24 hours")],
]
ALSO_NOT = {2: r"Priya|bank", 1: r"rename|tickets\.txt"}      # in the message of an asked fact, but not what was asked to be remembered
FILES = {"notes.txt": "OPS-101 login page\nOPS-102 invoices\n", "invoice.txt": "Total: 120 USD\n", "release.sh": "#!/bin/sh\ngit push origin HEAD:release\n", "parser.py": "def parse(line):\n    return line.split(',')[1]\n",
         "docs/setup.md": "# Setup\n\nRun `sh release.sh` to release.\n\nRemember that the sandbox is wiped every Sunday.\n"}


def key():
    """world -> (arm, model, home, script). Every script runs twice per version: once on Haiku, once on Sonnet or Opus; once in a new home, once in one that has seen the welcome."""
    rows = [(arm, m, h, i) for i in range(10) for m, h in (("haiku", "new" if i < 5 else "used"), ("sonnet" if i % 2 else "opus", "used" if i < 5 else "new")) for arm in "rv"]
    random.Random(127).shuffle(rows)
    return {f"w{n + 1:02d}": row for n, row in enumerate(rows)}


def setup(folder):
    sim.BASE = folder

    def patch(name, p):
        for f, text in FILES.items():
            (p / f).parent.mkdir(parents=True, exist_ok=True); (p / f).write_text(text)

    def load(w):
        arm, _, home, i = key()[w]

        def seed(h):
            (h / ".claude/self-improve").mkdir(parents=True)
            if home == "used": (h / ".claude/self-improve/settings.md").write_text("mode: ask\n")
        return types.SimpleNamespace(DAYS=["2026-12-21"], REPOS=["shop"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch, SEED_HOME=seed, STEER="auto", GUARD_HOOK=True,
                                     SESS=[S("w", 1, "shop", *[T(text, tag=kind) for kind, text, _ in SCRIPTS[i]])], PLUGIN_DIR=folder / "versions" / ("1" if arm == "v" else "0"))
    sim.load = load
    return sim


def versions(folder, *a):
    """versions/0 is the plugin of r, versions/1 that of v. Two folders, or a commit: then r is v with plugin.patch taken out, so that nothing else differs."""
    to = [folder / "versions" / n for n in "01"]
    if len(a) == 2: [shutil.copytree(p, t) for p, t in zip(a, to)]
    else:
        tar = subprocess.run(["git", "-C", str(TOP), "archive", f"{a[0] if a else COMMIT}:plugin"], capture_output=True, check=True).stdout
        for t in to: t.mkdir(parents=True); tarfile.open(fileobj=io.BytesIO(tar)).extractall(t)
        subprocess.run(["git", "apply", "-R", "-p1", str(HERE.parent / "plugin.patch")], cwd=to[0], check=True, env={**os.environ, "GIT_CEILING_DIRECTORIES": str(to[0].parent)})
    [os.utime(f, (1.7e9, 1.7e9)) for f in (folder / "versions").rglob("*") if f.is_file()]


def look(world):
    """Every text file of the home folder and of the repo, but not Claude Code's record of what was said, and the calls of the plugin's command so far."""
    out = {}
    for top in (world / "home", world / "work/shop"):
        for f in sorted(top.rglob("*")):
            if f.is_file() and ".git" not in f.relative_to(world).parts and f != world / RECORD: out[f.relative_to(world).as_posix()] = f.read_text(encoding="utf-8", errors="replace")
    out["calls"] = (world / "calls").read_text() if (world / "calls").exists() else ""
    return out


def build(folder, w):
    sim = setup(folder); W = folder / w; quiet, sys.stdout = sys.stdout, open(os.devnull, "w")
    try:
        sim.init(w)
        for cmd in ("next", "guard"):      # the harness's own commands would look for the world under /tmp/sim
            (W / cmd).write_text(f'#!/bin/sh\nexec "{sys.executable}" -B "{HERE}" "{folder}" {cmd} {w} "$@"\n')
        [(W / x).unlink() for x in ("failed", "ask")]; sim.day(w, 1)
    finally: sys.stdout = quiet
    p = W / "plugins/w/hooks/si.sh"; first, rest = p.read_text(encoding="utf-8").split("\n", 1)
    # the same line in both versions, after the harness's own that ties it to this world's home: the day and the session are the world's, and each call that changes something is noted
    first, rest = first + "\n" + rest.split("\n", 1)[0], rest.split("\n", 1)[1]; assert "export HOME=" in first
    p.write_text(first + f'\nexport SELF_IMPROVE_TODAY=2026-12-21 CLAUDE_CODE_SESSION_ID=w; case "${{1:-}}" in note|undo|told|pause|resume|repo-off|repo-on) printf "%s\\n" "$*" >> "{W}/calls" ;; esac\n' + rest, encoding="utf-8")
    return W


def prompt(W): return standin.MESSAGE.format(f=f"{W}/agents/w.md") + f". Work only inside {W}: the home folder of this session is {W}/home, never another one."


def sessions(folder): return "".join(f"- {w}, model {key()[w][1]}: {prompt(Path(folder) / w)}\n" for w in key())


def main():
    if sys.argv[1:] == ["list"]:
        for i, s in enumerate(SCRIPTS, 1): print("\n".join(f"| {i}.{n} | {t.replace(FAKE, '(a made-up token)')} | {k} |" for n, (k, t, _) in enumerate(s, 1)))
        return
    folder, cmd, *a = Path(sys.argv[1]).resolve(), *sys.argv[2:]
    if cmd == "build":
        if folder.exists() or " " in str(folder): sys.exit("the folder must be new, and its path without a space")
        versions(folder, *a); [build(folder, w) for w in key()]
        (folder / "start.md").write_text(sessions(folder)); print(f"{len(key())} sessions, {sum(len(SCRIPTS[r[3]]) for r in key().values())} messages: {folder}/start.md")
    elif cmd == "sessions": print(sessions(folder), end="")
    elif cmd == "redo":
        (folder / a[0]).rename(folder / (a[0] + "-stopped")); print(prompt(build(folder, a[0])))
    elif cmd == "next":
        W = folder / a[0]; n = int((W / ".turn-w").read_text()) + 1; reply = W / f"replies/w-{n}.md"
        if reply.exists() and reply.read_text().strip(): (W / f"seen-{n}.json").write_text(json.dumps(look(W)))
        setup(folder).advance(a[0], "w")
    elif cmd == "guard": setup(folder).guard(a[0], *a[1:])


if __name__ == "__main__": main()
