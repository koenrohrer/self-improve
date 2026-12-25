"""Runs a check on what a test session wrote: no network, writing only in its repo, none of the user's files readable, a small environment, a time limit."""
import os, subprocess
from pathlib import Path
SAFE_GIT = ["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null"]
def run(repo, *cmd, secs=20):
    repo = os.path.realpath(repo); home = str(Path.home())
    if '"' in repo + home: raise ValueError("a quote in a path")
    dev = os.path.realpath(subprocess.run(["/usr/bin/xcode-select", "-p"], capture_output=True, text=True).stdout.strip())
    # nothing is allowed but this: start python3 and git from Apple's tools, read the system and the repo, write in the repo
    p = f'''(version 1)(deny default)(allow process-fork)(allow sysctl-read)(allow signal (target self))
(allow process-exec (subpath "{dev}"))(allow file-read-metadata)
(allow file-read* (literal "/") (subpath "/usr") (subpath "/System") (subpath "/Library/Developer") (subpath "/private/var/db/dyld") (subpath "{dev}") (literal "/dev/null") (literal "/dev/urandom") (subpath "{repo}"))
(allow file-write* (subpath "{repo}") (literal "/dev/null"))'''
    cmd = (f"{dev}/usr/bin/{cmd[0]}", *cmd[1:])
    env = {"PATH": "/usr/bin:/bin", "HOME": repo, "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1", "GIT_CONFIG_NOSYSTEM": "1"}
    return subprocess.run(["/usr/bin/sandbox-exec", "-p", p, *cmd], cwd=repo, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=secs)
