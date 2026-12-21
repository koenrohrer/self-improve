"""Q31 diagnostic only. See copilot_history.md. No production hooks."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import http.client
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import threading

from P2b_transport import require

ARMS = ("control", "fresh", "prompt")
EVENTS = ("sessionStart", "userPromptSubmitted")
START, END = "amberhistorybegin", "amberhistoryend"
FRAME = START + "x" * (8192 - len(START + END)) + END
ANSWER = "SyntheticReplyBirch"
PROMPTS = [f"FixtureMaple{i:02d}." for i in range(10)]


def output(arm, name, source):
    if (arm == "fresh" and name == EVENTS[0] and source == "new") or (
            arm == "prompt" and name == EVENTS[1]):
        return {"additionalContext": FRAME}
    return {}


def hook(arm, name):
    home = Path.home()
    event = json.load(sys.stdin)
    require(arm in ARMS and name in EVENTS and (home / "offline-fixture").is_file()
            and home / "repo" == Path.cwd() and str(Path.cwd()) == event["cwd"]
            == os.environ.get("COPILOT_PROJECT_DIR"), "unexpected hook")
    source = event.get("source")
    with (home / "receipts").open("a") as log:
        print(json.dumps([name, event["sessionId"], source]), file=log)
    print(json.dumps(output(arm, name, source)))


def count(messages, index):
    raw = json.dumps(messages)
    require(all(raw.count(p) == int(i <= index) for i, p in enumerate(PROMPTS))
            and raw.count(ANSWER) == index, "missing or duplicated history")
    copies = raw.count(FRAME)
    require(raw.count(START) == raw.count(END) == copies, "partial frame")
    return copies


class Local(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.server.paths.append(self.path)
        if self.path != "/v1/chat/completions":
            return self.send_error(400)
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.last_body = body
        self.server.calls.append(body["messages"])
        stream = body.get("stream", False)
        base = dict(id="chatcmpl-fixture", created=1700000000, model="fixture")
        msg = dict(role="assistant", content=ANSWER)
        if stream:
            chunks = [dict(index=0, delta=msg, finish_reason=None),
                      dict(index=0, delta={}, finish_reason="stop")]
            data = "".join("data: " + json.dumps(dict(base, object="chat.completion.chunk",
                                                      choices=[item])) + "\n\n" for item in chunks)
            data += "data: [DONE]\n\n"
        else:
            choice = dict(index=0, message=msg, finish_reason="stop")
            data = json.dumps(dict(base, object="chat.completion", choices=[choice]))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream" if stream else "application/json")
        self.send_header("Content-Length", str(len(data.encode())))
        self.end_headers()
        self.wfile.write(data.encode())


def trial(home, server, binary, arm):
    repo = home / "repo"
    repo.mkdir()
    (home / "offline-fixture").touch()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), TMPDIR=str(home),
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
               COPILOT_HOME=str(home / ".copilot"), COPILOT_CACHE_HOME=str(home / "cache"),
               COPILOT_OFFLINE="true", COPILOT_AUTO_UPDATE="false", COPILOT_MODEL="fixture",
               COPILOT_PROVIDER_TYPE="openai", COPILOT_PROVIDER_WIRE_API="completions",
               COPILOT_PROVIDER_BASE_URL=f"http://127.0.0.1:{server.server_port}/v1")
    subprocess.run(["git", "init", "-q"], cwd=repo, env=env, check=True)
    version = subprocess.check_output([binary, "--version"], cwd=repo, env=env, text=True, timeout=10)
    require("GitHub Copilot CLI 1.0.129." in version and "Offline mode is enabled" in version,
            "need offline CLI 1.0.129")
    path = home / ".copilot/hooks/history.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    hooks = {name: [dict(type="command", bash=shlex.join(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--hook", arm, name]))]
        for name in EVENTS}
    path.write_text(json.dumps(dict(version=1, hooks=hooks)))
    counts = []
    sid = None
    for i, prompt in enumerate(PROMPTS):
        server.paths.clear()
        server.calls.clear()
        log = home / "receipts"
        log.write_text("")
        flag = "--trust-folder" if i == 0 else "--resume=" + sid
        result = subprocess.run([binary, flag, "--no-auto-update", "-p", prompt],
                                env=env, cwd=repo, capture_output=True, timeout=40)
        require(result.returncode == 0 and ANSWER.encode() in result.stdout, "unsuccessful command")
        rows = sorted(json.loads(line) for line in log.read_text().splitlines())
        if i == 0:
            sid = rows[0][1]
            require(isinstance(sid, str) and re.fullmatch(r"[a-zA-Z0-9_-]+", sid), "identity")
        require(rows == [[EVENTS[0], sid, "new" if i == 0 else "resume"],
                         [EVENTS[1], sid, None]], "unexpected receipts")
        require(server.paths == ["/v1/chat/completions"] and len(server.calls) == 1, "request count")
        copies = count(server.calls[0], i)
        require(arm != "control" or copies == 0, "control contamination")
        counts.append(copies)
    print(arm, counts, "frame bytes", sum(counts) * len(FRAME))
    if arm == "fresh":
        print("startup retention", "one each" if counts == [1] * 10 else "unqualified")


def self_test(server):
    require(len(FRAME.encode()) == 8192, "frame size")
    for arm in ARMS:
        messages = []
        for i, prompt in enumerate(PROMPTS):
            for name in EVENTS:
                reply = output(arm, name, ("resume" if i else "new") if name == EVENTS[0] else None)
                if reply:
                    messages.append(dict(role="system", content=reply["additionalContext"]))
            messages.append(dict(role="user", content=prompt))
            expected = {"control": 0, "fresh": 1, "prompt": i + 1}[arm]
            require(count(messages, i) == expected, "count")
            messages.append(dict(role="assistant", content=ANSWER))
    for bad in ([], [PROMPTS[0], START], [PROMPTS[0], END], [PROMPTS[0]] * 2):
        try:
            count(bad, 0)
        except RuntimeError:
            continue
        raise RuntimeError("accepted broken history")
    for stream in (True, False):
        conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        conn.request("POST", "/v1/chat/completions", json.dumps(dict(messages=[], stream=stream)))
        response = conn.getresponse()
        raw = response.read().decode()
        conn.close()
        require(response.status == 200 and raw.count(ANSWER) == 1, "response")
        if stream:
            require(raw.endswith("data: [DONE]\n\n"), "missing terminator")
        else:
            require(json.loads(raw)["choices"][0]["message"]["content"] == ANSWER, "message")
    print("synthetic counting, refusal and HTTP checks passed; no Copilot executed")


def main(arg):
    with HTTPServer(("127.0.0.1", 0), Local) as server:
        server.paths, server.calls = [], []
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            if arg == "--self-test":
                return self_test(server)
            require(Path(arg).is_absolute() and Path(arg).is_file(), "absolute CLI path required")
            for arm in ARMS:
                with tempfile.TemporaryDirectory() as tmp:
                    trial(Path(tmp).resolve(), server, arg, arm)
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    if sys.argv[1] == "--hook":
        hook(*sys.argv[2:])
    else:
        main(sys.argv[1])
