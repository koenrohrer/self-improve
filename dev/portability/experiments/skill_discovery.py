"""Run python3 -B skill_discovery.py with Codex on PATH. No thread or turn."""
from http.server import HTTPServer
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import tempfile
import threading

from P2b_transport import Sink, require

PREFIX = "si-preview-"
DESC = "Display the synthetic preview label on explicit request."


def install(root, directory, suffix):
    folder = root / directory / "skills" / (PREFIX + suffix)
    folder.mkdir(parents=True)
    path = folder / "SKILL.md"
    path.write_text(f"""---
name: {folder.name}
description: {DESC}
disable-model-invocation: true
---
Display "synthetic preview".
""")
    if directory == ".agents":
        (folder / "agents").mkdir()
        (folder / "agents/openai.yaml").write_text("policy:\n  allow_implicit_invocation: false\n")
    return path


def exercise(home, server):
    config = home / ".codex"
    config.mkdir()
    config.joinpath("config.toml").write_text(f"""
model_provider = "fixture"
model = "fixture"
[model_providers.fixture]
name = "fixture"
base_url = "http://127.0.0.1:{server.server_port}/v1"
wire_api = "responses"
[analytics]
enabled = false
""")
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               CODEX_HOME=str(config), TMPDIR=str(home), NO_PROXY="127.0.0.1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    a, b = home / "repo A", home / "repo B"
    for repo in (a, b):
        subprocess.run(["git", "init", "-q", str(repo)], cwd=home, env=env, check=True)
    print(subprocess.check_output(["codex", "--version"], cwd=a, env=env, text=True).strip())
    with subprocess.Popen(["codex", "app-server"], cwd=a, env=env, text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as proc:
        events = queue.Queue()

        def read():
            for line in proc.stdout:
                events.put(json.loads(line))

        def rpc(number, method, params):
            msg = dict(method=method, params=params)
            if number is not None:
                msg["id"] = number
            proc.stdin.write(json.dumps(msg) + "\n")
            proc.stdin.flush()
            if number is None:
                return
            for _ in range(100):
                event = events.get(timeout=10)
                if event.get("id") == number:
                    require("result" in event, "RPC failed")
                    return event["result"]
            raise RuntimeError("missing response")

        def check(number, expected, controls=()):
            data = rpc(number, "skills/list", dict(cwds=[str(a), str(b)], forceReload=True))["data"]
            require(len(data) == 2 and {d["cwd"] for d in data} == {str(a), str(b)}, "wrong roots")
            for entry in data:
                root = Path(entry["cwd"])
                require(not entry["errors"], "listing errors")
                rows = [s for s in entry["skills"] if s["name"].startswith(PREFIX)]
                overlap = [s["name"] for s in rows if s["name"] in controls]
                print(number, root.name, sorted(s["name"] for s in rows), "controls", overlap)
                actual = [(s["name"], s["path"], s["scope"], s["enabled"], s["description"])
                          for s in rows if s["name"] not in controls]
                want = [(p.parent.name, str(p), scope, True, DESC) for p, scope in expected
                        if scope == "user" or root == a]
                require(sorted(actual) == sorted(want), "unexpected skill metadata or scope")

        reader = threading.Thread(target=read, daemon=True)
        reader.start()
        try:
            rpc(1, "initialize", {"clientInfo": {"name": "si_probe", "version": "0.1"}})
            rpc(None, "initialized", {})
            check(2, [])
            project = install(a, ".agents", "project")
            personal = install(home, ".agents", "personal")
            controls = [install(a, ".github", "github"), install(home, ".copilot", "copilot")]
            check(3, [(project, "repo"), (personal, "user")], {p.parent.name for p in controls})
            for p in [project, personal, *controls]:
                shutil.rmtree(p.parent)
            check(4, [])
        finally:
            proc.kill()
            proc.wait(timeout=5)
            reader.join(timeout=5)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Sink) as server:
        server.calls = []
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            exercise(Path(tmp).resolve(), server)
        finally:
            server.shutdown()
            worker.join()
        require(not server.calls, "unexpected inference request")
        print("discovery passed, zero provider POSTs")
