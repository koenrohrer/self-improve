"""Run with python3 dev/portability/probe_pause_race.py (Bash and Node).

Only the control may save. A pause made while a note waits for the lock refuses it.
No host identity or approval is inferred. Synthetic traces stay in the disposable directory.
"""
import os
from pathlib import Path
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
HELPER = HERE.parents[1] / "plugin/hooks/si.sh"
CONTRACT = HERE / "probe_write_contract.mjs"


def mutations(home, env):
    source = CONTRACT.read_text()
    subprocess.run(["node", str(CONTRACT)], cwd=home, env=env, check=True, timeout=10)
    cases = [
        (">= 1000", "> 1000", "invalid age"),
        ("used.has(identity(request))", "false", "duplicate callback"),
        ("pending = null\n                if (!valid", "if (!valid", "prior grant"),
        ("fields.some(k => request[k] !== grant.snapshot[k])", "false", "changed host"),
        ("paused = value; pending = null", "paused = false; pending = null", "still paused"),
        ('if (paused && grant.decision !== "user-confirmed") return false', "",
         "external pause at save"),
    ]
    for old, new, reason in cases:
        if source.count(old) != 1:
            raise RuntimeError("mutation target changed: " + reason)
        mutant = home / "mutant.mjs"
        mutant.write_text(source.replace(old, new))
        result = subprocess.run(["node", str(mutant)], cwd=home, env=env,
                                capture_output=True, text=True, timeout=10)
        if not result.returncode or "Error: " + reason + "\n" not in result.stderr:
            raise RuntimeError("mutation not caught as expected: " + reason)
    print("mutations detected", len(cases))


def replay(home, env, sid, phase):
    state = home / ".claude/self-improve"
    lock = state / "note.lock"
    paths = [home / ".claude/rules/conventions.md", state / "log.md"]
    line = "Use violet labels for " + sid + "."

    def snapshot():
        return [p.read_bytes() if p.exists() else b"" for p in paths]

    def pause():
        subprocess.run(["bash", str(HELPER), "pause", sid], cwd=home, env=env,
                       check=True, capture_output=True, timeout=5)
        if not (state / "paused" / sid).read_text().startswith("paused"):
            raise RuntimeError("pause not recorded")

    before = snapshot()
    if phase == "before":
        pause()
    lock.mkdir(parents=True)
    trace = home / "trace"
    with trace.open("w") as out, subprocess.Popen(
            ["bash", "-x", str(HELPER), "note", "conventions", "--session", sid],
            cwd=home, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=out, text=True) as proc:
        try:
            proc.stdin.write(line + "\n")
            proc.stdin.close()
            if phase != "before":
                deadline = time.monotonic() + 4
                while "+ sleep 0.1" not in trace.read_text().partition("+ note_lock\n")[2]:
                    if proc.poll() is not None or time.monotonic() >= deadline:
                        raise RuntimeError("did not observe lock contention")
                    time.sleep(0.01)
                if phase == "waiting":
                    pause()
                if snapshot() != before or proc.poll() is not None:
                    raise RuntimeError("writer did not remain blocked")
            lock.rmdir()
            if proc.wait(timeout=8):
                raise RuntimeError("helper failed")
            reply = proc.stdout.read()
        finally:
            if proc.poll() is None:
                proc.kill()
    after = snapshot()
    if after == before and "saving is paused" in reply:
        return "refused"
    if all(line.encode() not in data for data in before) and all(line.encode() in data for data in after) and "Saved:" in reply:
        return "saved"
    raise RuntimeError("unexpected note or log state")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        env = dict(PATH=os.environ["PATH"], HOME=tmp, USERPROFILE=tmp)
        mutations(root, env)
        for host in ("codex", "copilot"):
            for phase in ("before", "control", "waiting"):
                result = replay(root, env, host + "-" + phase, phase)
                print(host, phase, result)
                if result != ("saved" if phase == "control" else "refused"):
                    raise RuntimeError("unexpected outcome: " + result)
