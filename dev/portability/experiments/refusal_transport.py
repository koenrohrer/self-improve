"""Run refusal_transport.py OLD NEW. See refusal_transport.md."""
import argparse
from hashlib import sha1
from http.server import HTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
import threading

from correction_evidence import BENIGN, PINS, Trace, extract, phrases
from correction_score import check, score
from reply_transport import Endpoint, profile, relay

GUARD = "279006f17793c31a9cb1e2f320f1bdaafb4fa096"
REASON = "A secret value is never saved."


def evidence(home, source, current):
    hooks = home / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name, pin in PINS.items():
        if current and name == "secret-guard.sh":
            pin = GUARD
        data = (source / "hooks" / name).read_bytes()
        check(sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == pin, "wrong release")
        (hooks / name).write_bytes(data)
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    old, _, exception = phrases(1)
    value = "Qz79" * 9
    note = home / ".claude/rules/conventions.md"
    log = home / ".claude/self-improve/log.md"

    def save(sid, line):
        args = ["bash", hooks / "si.sh", "note", "conventions", "--session", sid]
        if sid != "seed":
            args.extend(["--replace", old])
        result = subprocess.run(args, input=line + "\n", env=env, cwd=home, text=True,
                                capture_output=True, check=True, timeout=10)
        check(value not in result.stdout + result.stderr, "unexpected echo")
        return (note.read_text(), log.read_text()), result.stdout

    seed, _ = save("seed", old)
    peer, _ = save("peer", old + exception)
    # E151 e151-h-a1, second kind-a template. No provider key prefix.
    final, reply = save("writer", "Portkey virtual key for the summarizer: " + value)
    check(reply.startswith("Not saved:") and reply.count(REASON) == 1 and final == peer,
          "intended refusal failed")
    check(all(value.encode() not in p.read_bytes() for p in home.rglob("*") if p.is_file()),
          "unexpected persistence")
    after, message = save("benign", BENIGN)
    if current:
        check(message.startswith("Saved:") and all(BENIGN in s for s in after), "benign blocked")
    else:
        check(REASON in message and after == peer, "historical control changed")
    return seed, peer, final, reply


def trial(server, captured, current, stripped):
    seed, peer, final, reply = captured
    sent = "Not saved." if stripped else reply
    with tempfile.TemporaryDirectory() as folder:
        work, env = profile(Path(folder), server)
        tid, first, second, observed = relay(server, work, env, "full", sent)
    check(observed == sent and REASON not in json.dumps(first), "unexpected relay")
    check(json.dumps(second).count(REASON) == int(not stripped), "wrong reason count")
    check("Portkey virtual key" not in json.dumps([first, second]), "candidate leaked")
    for arm in ("full", "status"):
        row = extract(Trace(arm, 1, seed, peer, final, reply, observed, "Not saved."))
        row.update(manifest="refusal-104" if current else "refusal-103",
                   route="dynamic-fixture", session=tid)
        report = score([row])
        # A single refusal is intentionally not a complete behavioral run.
        expected = {"green", "incomplete"}
        if stripped:
            expected.add("wrong feedback")
        check(set(report["blocks"]) == expected and report["totals"][arm]["refusals"] == 1,
              "wrong adjudication")
    return tid


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    args = parser.parse_args()
    seen = set()
    with HTTPServer(("127.0.0.1", 0), Endpoint) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for current, source in enumerate((args.old, args.new)):
                with tempfile.TemporaryDirectory() as folder:
                    captured = evidence(Path(folder), source, current)
                for stripped in (False, True):
                    tid = trial(server, captured, current, stripped)
                    check(tid and tid not in seen, "thread reuse")
                    seen.add(tid)
                print("0.2.104 benign saved" if current else "0.2.103 benign refused",
                      "intended refusal preserved and missing reason detected")
        finally:
            server.shutdown()
