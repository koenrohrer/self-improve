"""Offline interactive 1.0.129 replay. Requires pexpect. See mac_shared.md."""
import json
import os
from pathlib import Path
import shlex
import sys
import tempfile
import time

from copilot_plugin import ANSWER, Local, PROMPTS, provider, require, setup

MARKS = ("glacieroakfixture", "glacierbirchfixture", "glacierashfixture")
START, PROMPT = "sessionStart", "userPromptSubmitted"


def hook(name):
    home = Path.home()
    event = json.load(sys.stdin)
    require((home / "offline-fixture").is_file() and Path.cwd() == home / "repo"
            and event["cwd"] == os.getenv("COPILOT_PROJECT_DIR") == str(Path.cwd()), "fixture")
    index = int((home / "index").read_text())
    with (home / "events").open("a") as log:
        print(json.dumps([index, name, event["sessionId"], event.get("source")]), file=log)
    if name == START and (index != 1 or (home / "every").exists()):
        print(json.dumps({"additionalContext": MARKS[index]}))
    else:
        print("{}")


def trial(home, server, every):
    import pexpect

    repo, env = setup(home, server)
    env.update(TERM="xterm-256color", LANG="en_US.UTF-8")
    path = home / ".copilot/hooks/replay.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    hooks = {name: [dict(type="command", bash=shlex.join(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--hook", name]))] for name in (START, PROMPT)}
    path.write_text(json.dumps(dict(version=1, hooks=hooks)))
    if every:
        (home / "every").touch()
    index = home / "index"
    index.write_text("0")
    child = pexpect.spawn("copilot", ["--no-auto-update", "-i", PROMPTS[0]], cwd=str(repo), env=env,
                          dimensions=(36, 130), encoding="utf8", codec_errors="replace", timeout=25)

    def enter(text):
        child.send(text)
        time.sleep(0.35)
        child.send("\r")

    def done():
        child.expect_exact("state=done:app=copilot")
        child.expect_exact(ANSWER)

    try:
        child.expect_exact("Do you trust the files in this folder?")
        child.expect_exact("❯ 1. Yes")
        child.expect_exact("2. Yes, and remember this folder")
        enter("")  # First choice grants this fixture session only.
        done()
        enter(PROMPTS[1])
        done()
        for i, (command, notice) in enumerate((("/fork", "Forked from"), ("/clear", "Started a fresh session")), 1):
            index.write_text(str(i))
            enter(command)
            child.expect_exact(notice)
            enter(PROMPTS[i + 1])
            done()
    finally:
        child.close(force=True)

    require(server.paths == ["/v1/chat/completions"] * 4 and len(server.calls) == 4, "request count")
    rows = [json.loads(s) for s in (home / "events").read_text().splitlines()]
    starts = [(i, sid, source) for i, name, sid, source in rows if name == START]
    ids = [sid for _, sid, _ in starts]
    require(len(set(ids)) == 3 and all(ids) and starts == list(zip(range(3), ids, ("new", "resume", "new"))),
            "unexpected startup")
    require([(i, sid) for i, name, sid, _ in rows if name == PROMPT] ==
            [(i, ids[i]) for i in (0, 0, 1, 2)], "prompt identity")
    counts = []
    for i, messages in enumerate(server.calls):
        raw = json.dumps(messages)
        wanted = PROMPTS[:i+1] if i < 3 else [PROMPTS[3]]
        require(all(raw.count(p) == int(p in wanted) for p in PROMPTS)
                and raw.count(ANSWER) == len(wanted) - 1, "history")
        counts.append(tuple(raw.count(m) for m in MARKS))
    print("every" if every else "new only", counts)
    require(counts[:2] == [(1, 0, 0)] * 2 and counts[3] == (0, 0, 1), "fresh or clear")
    return counts[2]


if __name__ == "__main__":
    if sys.argv[1:2] == ["--hook"]:
        hook(sys.argv[2])
    else:
        for every in (False, True):
            with tempfile.TemporaryDirectory() as folder, provider(Local) as server:
                fork = trial(Path(folder).resolve(), server, every)
                print("fork inherited", fork[0], "injected", fork[1])
                require(fork == (0, int(every), 0), "review fork retention or reinjection")
