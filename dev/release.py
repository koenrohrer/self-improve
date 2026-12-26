#!/usr/bin/env python3
"""Steps 12 and 14 to 18 of RELEASING.md in one command. Everything before them (the plan, the run, the docs) stays by hand.

  python3 dev/release.py check             every check at the same time, and a scan of what is about to be pushed
  python3 dev/release.py bump              the third version number goes up by one, in the manifest, the skills and results.json
  python3 dev/release.py push "..."        for everything that is not a release: check, commit, push to main; stops at the first miss
  python3 dev/release.py ship "0.2.N: ..." check, commit, audit that commit, push, prove the remote and an installed copy have it

`ship` stops at the first thing that is not right, and nothing is pushed until the audit of the commit itself has passed.
Needs what test_docs.py needs (fonttools and brotli, for the README's pictures)."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = "plugin/.claude-plugin/plugin.json"
TRAILER = "Co-Authored-By:"
MADE_UP = "sk-test-" "FAKEFAKEFAKE1234FAKE"        # the doctor's test value: public, and in every patch that touches its lines
SHAPES = re.compile(r"ghp_[A-Za-z0-9]{20}|github_pat_[A-Za-z0-9_]{20}|glpat-[\w-]{20}|sk-[A-Za-z0-9_-]{20}|sk_live_\w{16}|AKIA[0-9A-Z]{16}|xox[abp]-[\w-]{10}|AIza[\w-]{30}|-----BEGIN [A-Z ]*PRIVATE KEY|/(?:Users|home)/(?!kr\b|runner\b|you\b|me\b|user\b)[a-z]\w+/")

def sh(*a, env=None): return subprocess.run(a, capture_output=True, text=True, cwd=ROOT, env={**os.environ, **(env or {})})
def git(*a): return sh("git", *a).stdout.strip()
def stop(why): sys.exit("STOPPED: " + why)
def version(): return json.loads((ROOT / MANIFEST).read_text())["version"]

def scan():
    """Added lines since origin/main, the not yet committed ones too: token shapes, home folders, the committer's own address."""
    added = [l[1:] for l in git("diff", "origin/main").split("\n") if l.startswith("+")]
    added += [l for f in git("ls-files", "-o", "--exclude-standard").split("\n") if f for l in (ROOT / f).read_text(errors="replace").split("\n")]
    me = git("config", "user.email"); bad = [l for l in added if SHAPES.search(l.replace(MADE_UP, "")) or (me and me in l and TRAILER not in l)]
    return not bad, f"{len(added)} added lines, {len(bad)} to look at" + "".join("\n     " + re.sub(r"[A-Za-z0-9+/_-]{12,}", "...", l.strip())[:120] for l in bad[:5])

def page():
    if not re.search(r"skills/notes-page/scripts/|notes-page\.src|hooks/lib/page", git("diff", "--name-only", "origin/main")) and not find_spec("playwright"): return None, "the notes page did not change, and playwright is missing to test it here"
    rs = [sh(sys.executable, "dev/" + f) for f in ("test_page.py", "test_page_edit.py")]
    if all("playwright is not installed" in r.stdout + r.stderr for r in rs) and not git("status", "--porcelain"):        # then GitHub's run of exactly this commit counts, which has them in three browsers
        head = git("rev-parse", "HEAD"); r = sh("gh", "run", "list", "--commit", head, "--json", "databaseId,headSha,conclusion", "-q", f'[.[] | select(.headSha == "{head}" and .conclusion == "success") | .databaseId][0]')
        if r.stdout.strip().isdigit(): return True, "both page tests passed on GitHub on this commit or on an earlier one with the same code, run " + r.stdout.strip()
    return all(r.returncode == 0 and "passed" in r.stdout for r in rs), "\n     ".join("\n     ".join(re.findall(r"(?m)^ *FAIL .*\n?.*", r.stdout)[:5] or [(r.stdout + r.stderr).strip()[-300:]]) for r in rs)

def check():
    py = lambda f, *a, **env: (lambda: (lambda r: (r.returncode == 0, "\n     ".join((r.stdout + r.stderr).strip().split("\n")[-(1 if r.returncode == 0 else 8):])))(sh(sys.executable, "-B", "dev/" + f, *a, env=env)))
    cmd = lambda *a: (lambda: (lambda r: (r.returncode == 0, (r.stdout + r.stderr).strip().split("\n")[-1]))(sh(*a)))
    jobs = {"test_docs, and with it every section of test_si": py("test_docs.py"), "test_secret_guard": py("test_secret_guard.py"), "test_import": py("test_import.py"), "test_team": py("test_team.py"), "test_track": py("test_track.py"), "test_stale": py("test_stale.py"), "test_try": py("test_try.py"), "test_sync, 20 of its 100 series": py("test_sync.py", SYNC_SERIES="20"), "test_meaning": py("test_meaning.py"), "test_first_note": py("test_first_note.py"), "test_config_dir": py("test_config_dir.py"), "self-test": cmd("bash", "plugin/hooks/si.sh", "--self-test"),
            "test_hook_text": py("test_hook_text.py"), "test_real": py("test_real.py"), "audit of the newest release": py("release_audit.py"),
            "plugin validate": cmd("claude", "plugin", "validate", "plugin") if shutil.which("claude") else lambda: (False, "Claude Code is missing: the command claude is not found"), "secrets and personal data": scan, "notes page": page}
    def timed(f): t = time.time(); good, say = f(); return good, say, time.time() - t
    # in turns: the checks that time single calls must not wait for the others' programs, and the page's browser takes a whole core
    turns = [[k for k in jobs if k in ("test_secret_guard", "self-test", "plugin validate", "secrets and personal data")], [k for k in jobs if k.startswith("test_docs")]]; turns += [[k for k in jobs if k not in sum(turns, ["notes page"])], ["notes page"]]; out = {}
    for names in turns:
        with ThreadPoolExecutor(5) as ex: out.update(zip(names, ex.map(timed, [jobs[k] for k in names])))
    out["Windows and Copilot"] = (None, "GitHub runs these checks, on every pull request", 0)
    for name, (good, say, dt) in out.items(): print(f"{'left out' if good is None else 'ok  ' if good else 'FAIL'} {name} ({dt:.0f} s): {say}")
    said = [x[0] for x in out.values()]; print(f"{said.count(True)} passed, {said.count(False)} failed, {said.count(None)} left out")
    return False not in said

def bump():
    old = version(); new = ".".join(old.split(".")[:2] + [str(int(old.split(".")[2]) + 1)])
    for f, a in [(MANIFEST, f'"version": "{old}"'), ("plugin/plugin.json", f'"version": "{old}"'), ("evals/data/results.json", f'"plugin_version": "{old}"')] + [(str(p.relative_to(ROOT)), f'version: "{old}"') for p in sorted((ROOT / "plugin/skills").glob("*/SKILL.md"))]:
        t = (ROOT / f).read_text(encoding="utf-8")
        if t.count(a) != 1: stop(f"{f} has {t.count(a)} times {a}")
        (ROOT / f).write_text(t.replace(a, a.replace(old, new)), encoding="utf-8")
    print(f"{old} -> {new}")

def restore_charts():        # matplotlib on a Mac draws the same charts with other numbers in the file
    if sys.platform == "darwin": sh("git", "restore", *[f"evals/charts/{n}-{m}.svg" for n in ("criteria-by-week", "scenario-rounds", "two-models", "worked-out-facts") for m in ("dark", "light")])

def push(message, trailer):
    if git("branch", "--show-current") != "main": stop("not on main")
    if sh("git", "fetch", "-q", "origin").returncode or git("log", "--oneline", "HEAD..origin/main"): stop("origin/main is ahead or out of reach")
    if version() != json.loads(git("show", "origin/main:" + MANIFEST))["version"] or git("diff", "--name-only", "origin/main", "--", "plugin"): stop("plugin/ or the version changed: that is a release, use ship")
    if not check(): stop("a check failed; nothing was committed or pushed")
    restore_charts(); sh("git", "add", "-A")
    r = sh("git", "commit", "-q", "-m", message + ("" if TRAILER in message else f"\n\n{TRAILER} {trailer}"))
    if r.returncode: stop("commit: " + (r.stderr or r.stdout)[-300:])
    r = sh("git", "push", "-q", "origin", "main")
    if r.returncode: stop("push: " + r.stderr[-400:])
    print(f"pushed {git('rev-parse', '--short', 'HEAD')} to main")

def ship(message, trailer):
    t0 = time.time(); v = version(); subject = message.split("\n")[0]
    if git("branch", "--show-current") != "main": stop("not on main")
    if not subject.startswith(v + ": "): stop(f"the message must start with '{v}: '")
    if sh("git", "fetch", "-q", "origin").returncode or git("log", "--oneline", "HEAD..origin/main"): stop("origin/main is ahead or out of reach")
    if json.loads(git("show", "origin/main:" + MANIFEST))["version"] == v: stop(f"{v} is already released; run bump")
    if git("log", "-1", "--format=%H", "origin/main") not in git("log", "--first-parent", "--format=%H").split(): stop("main's own line of history does not go through origin/main: merge the branch into main, not main into the branch")
    if git("ls-files", "-o", "--exclude-standard"): stop("files that git does not know: add or remove them first")
    made = git("log", "-1", "--format=%s").startswith(v + ": ")        # then no commit is made below: what is checked has to be that commit
    if made and git("status", "--porcelain"): stop("the release commit is made and the tree differs from it: git commit --amend, or restore the files, then ship again")
    with tempfile.TemporaryDirectory(prefix="release-") as d:
        env = {"CLAUDE_CONFIG_DIR": d}; plug = lambda *a: sh("claude", "plugin", *a, env=env)
        with ThreadPoolExecutor(1) as ex:             # the version before, installed the way a user has it, while the checks run
            had = ex.submit(lambda: [plug("marketplace", "add", "koenrohrer/self-improve"), plug("install", "self-improve@koenrohrer")])
            if not check(): stop("a check failed; nothing was committed")
            if any(r.returncode for r in had.result()): stop("the scratch profile could not install the version before: " + had.result()[-1].stderr[-200:])
        restore_charts()
        if not made:
            r = sh("git", "commit", "-q", "-a", "-m", message + ("" if TRAILER in message else f"\n\n{TRAILER} {trailer}"))
            if r.returncode: stop("commit: " + r.stderr[-300:])
        a = sh(sys.executable, "dev/release_audit.py")
        if a.returncode or f"newest release: {v} ok" not in a.stdout: stop("the audit of the commit; it is not pushed. Correct it, git commit --amend, ship again\n" + "\n".join(l for l in a.stdout.split("\n") if v in l))
        r = sh("git", "push", "-q", "origin", "main")
        if r.returncode: stop("push: " + r.stderr[-400:])
        sh("git", "fetch", "-q", "origin")
        if git("rev-parse", "HEAD") != git("rev-parse", "origin/main") or git("status", "--short"): stop("local and remote differ, or the tree is not clean")
        up = [plug("marketplace", "update", "koenrohrer"), plug("update", "self-improve@koenrohrer")]; copy = Path(d) / "plugins/cache/koenrohrer/self-improve" / v
        if not copy.exists() or [l for l in sh("diff", "-r", "plugin", str(copy)).stdout.split("\n") if l and "in_use" not in l]: stop("pushed, but the installed copy is not what is in plugin/: " + up[-1].stdout[-200:] + up[-1].stderr[-200:])
    print(f"released {v}: {git('rev-parse', '--short', 'HEAD')} on main, audit ok, an installed copy updated to it, {time.time() - t0:.0f} s")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["check"]: sys.exit(0 if check() else 1)
    if a == ["bump"]: sys.exit(bump())
    if len(a) in (2, 3) and a[0] in ("ship", "push"): sys.exit((ship if a[0] == "ship" else push)(a[1], a[2] if len(a) == 3 else "Claude Opus 5.6 <noreply@anthropic.com>"))
    sys.exit(__doc__)
