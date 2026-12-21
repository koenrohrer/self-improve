"""Diagnostic only. Offline plugin and duplicate controls for 1.0.129."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

from copilot_history import ANSWER, Local, PROMPTS
from paired_hosts import provider, require

MARK = "glacierpinefixture"
ROOTS = ("CLAUDE_PLUGIN_ROOT", "COPILOT_PLUGIN_ROOT", "PLUGIN_ROOT")


def hook():
    home = Path.home()
    repo = home / "repo"
    event = json.load(sys.stdin)
    root = home / "example plugin"
    matches = [k for k in ROOTS if os.getenv(k) == str(root)]
    origin = {str(root / "hooks"): "plugin", str(home / ".copilot/hooks"): "user"}
    require((home / "offline-fixture").is_file() and event["cwd"] == str(repo)
            and os.getenv("COPILOT_PROJECT_DIR") == str(repo), "wrong project")
    where = origin.get(os.getenv("COPILOT_HOOK_DIR"))
    require(where and Path.cwd() == (root if where == "plugin" else repo), "wrong command cwd")
    require(matches == (list(ROOTS) if where == "plugin" else []), "plugin variables")
    row = [event["sessionId"], event["source"], where]
    with (home / "events").open("a") as out:
        print(json.dumps(row), file=out)
    print(json.dumps({"additionalContext": MARK}))


def setup(home, server):
    repo = home / "repo"
    repo.mkdir()
    (home / "offline-fixture").touch()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
               COPILOT_HOME=str(home / ".copilot"), COPILOT_CACHE_HOME=str(home / "cache"),
               COPILOT_OFFLINE="true", COPILOT_AUTO_UPDATE="false", COPILOT_MODEL="fixture",
               COPILOT_PROVIDER_TYPE="openai", COPILOT_PROVIDER_WIRE_API="completions",
               COPILOT_PROVIDER_BASE_URL=f"http://127.0.0.1:{server.server_port}/v1")
    subprocess.run(["git", "init", "-q"], cwd=repo, env=env, check=True)
    version = subprocess.check_output(["copilot", "--version"], cwd=repo, env=env, text=True, timeout=10)
    require("GitHub Copilot CLI 1.0.129." in version and "Offline mode is enabled" in version,
            "need offline CLI 1.0.129")
    return repo, env


def trial(home, server):
    repo, env = setup(home, server)
    root = home / "example plugin"
    user = home / ".copilot/hooks/diagnostic.json"
    plugin = root / "hooks/hooks.json"
    for path in (plugin, user):
        path.parent.mkdir(parents=True)
    (root / "plugin.json").write_text(json.dumps(dict(name="fixture", version="0.0.1",
                                                     description="Offline hook probe")))
    cmd = shlex.join([sys.executable, "-B", str(Path(__file__).resolve()), "--hook"])
    config = json.dumps(dict(version=1, hooks=dict(sessionStart=[dict(type="command", bash=cmd)])))
    plugin.write_text(config)
    seen = set()
    for stage in ("absent", "plugin", "both", "user", "removed"):
        if stage == "both":
            user.write_text(config)
        if stage == "removed":
            user.unlink()
        flags = ["--plugin-dir", str(root)] if stage in ("plugin", "both") else []
        server.calls.clear()
        server.paths.clear()
        log = home / "events"
        log.write_text("")
        result = subprocess.run(["copilot", "--trust-folder", "--no-auto-update", *flags, "-p", PROMPTS[0]],
                                env=env, cwd=repo, capture_output=True, timeout=40)
        require(result.returncode == 0 and ANSWER.encode() in result.stdout, "command")
        require(server.paths == ["/v1/chat/completions"], "requests")
        messages, = server.calls
        rows = [json.loads(s) for s in log.read_text().splitlines()]
        count = json.dumps(messages).count(MARK)
        print(stage, "frames", count, "receipts", [r[1:] for r in rows])
        if stage in ("absent", "removed"):
            require(not rows and not count, "control leak")
            continue
        ids = {row[0] for row in rows}
        require(len(ids) == 1 and all(ids) and not ids & seen and all(r[1] == "new" for r in rows),
                "session identity")
        seen.update(ids)
        expected = ["plugin", "user"] if stage == "both" else [stage]
        require(count == len(rows) and sorted(r[2] for r in rows) == expected, "delivery")
        if count > 1:
            print("duplicate context: route blocked")


if __name__ == "__main__":
    if sys.argv[1:] == ["--hook"]:
        hook()
    else:
        with tempfile.TemporaryDirectory() as tmp, provider(Local) as server:
            trial(Path(tmp).resolve(), server)
