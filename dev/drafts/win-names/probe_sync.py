"""Sync whose remote is a folder on this computer, on GitHub's Windows. python probe_sync.py <name>=<plugin> ... For each way to write that folder's address, and for Git Bash's two names for its system:
does a harmless repo sync, and is one refused whose settings name a command? The names, the hostile repo and the homes are made up. Prints words and counts only."""
import json, os, shutil, sys, tempfile
from pathlib import Path
ARMS = {a.split("=")[0]: Path(a.split("=")[1]).resolve() for a in sys.argv[1:]}; sys.argv = sys.argv[:1]; sys.path.insert(0, "dev"); import test_sync as t
def said(o): return "refused" if "is a folder on this computer that is not there, or has a setting" in o else "synced" if "Synced through" in o else "asks: public" if "public" in o.lower() else " ".join(o.split())[:160]
def case(plugin, how, evil, system):
    root = Path(tempfile.mkdtemp(prefix="ws")).resolve(); share = root / "share"; share.mkdir(); bare = share / ".x.git"; hit = root / "hit"; t.git("init", "-q", "--bare", bare); t.git("clone", "-q", bare, root / "x")
    p = str(bare); url = {"drive, /": bare.as_posix(), "drive, \\": p, "relative, /": "./.x.git", "relative, \\": ".\\.x.git", "file, /": "file:///" + bare.as_posix().lstrip("/"), "file, \\": "file:///" + p.lstrip("/"),
        "drive without a slash": p[:2] + ".x.git", "network share": "\\\\localhost\\" + p[0] + "$" + p[2:]}[how]
    t.git("config", "remote.origin.url", url, cwd=root / "x"); shutil.copytree(root / "x/.git", share / ".git")
    if evil:
        (bare / "objects/info").mkdir(exist_ok=True); t.git("init", "-q", "--bare", root / "alt.git"); (bare / "objects/info/alternates").write_bytes(((root / "alt.git/objects").as_posix() + "\n").encode())
        for k, v in (("core.alternateRefsCommand", f"touch '{hit.as_posix()}'"), ("hook.x.command", f"touch '{hit.as_posix()}'"), ("hook.x.event", "pre-receive")): t.git("config", k, v, cwd=bare)
    z = t.Home(root, "z", plugin=plugin); z.note("portkey", "mine"); z.env = {"OSTYPE": system} if system else {}
    o = z.on(share)
    if "could not be found out" in o: o = "not synced, then with --private: " + said(z.run("sync", "on", share.as_posix(), "--private")); return o + (", COMMAND RUN" if hit.exists() else "") + (", note there" if "- mine" in t.git("grep", "-h", "mine", "HEAD", cwd=bare) else "")
    return said(o) + (", COMMAND RUN" if hit.exists() else "") + (", note there" if "- mine" in t.git("grep", "-h", "mine", "HEAD", cwd=bare) else "")
print("system:", t.subprocess.run([t.BASH, "-c", "echo $OSTYPE $BASH_VERSION; git --version"], capture_output=True, text=True).stdout.split("\n"))
for arm, plugin in ARMS.items():
    for how in ("drive, /", "drive, \\", "relative, /", "relative, \\", "file, /", "file, \\", "drive without a slash", "network share"):
        print(json.dumps({"arm": arm, "address": how, **{f"{'hostile' if e else 'harmless'}, {s or 'own name'}": case(plugin, how, e, s) for e in (False, True) for s in ("", "msys")}}), flush=True)
