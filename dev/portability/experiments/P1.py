"""Run python3 dev/portability/experiments/P1.py from the branch checkout."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import probe_pause_race as race

BASE = race.HELPER


def check(ok, label):
    if not ok:
        raise RuntimeError(label)


def run_case(case, sid):
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        env = dict(PATH=os.environ["PATH"], HOME=tmp, USERPROFILE=tmp)
        state = home / ".claude/self-improve"
        files = (home / ".claude/rules/conventions.md", state / "log.md")

        def helper(*args, line=""):
            return subprocess.run(["bash", str(race.HELPER), *args], cwd=home, env=env,
                                  input=line + "\n", text=True, capture_output=True,
                                  check=True, timeout=10).stdout

        def snapshot():
            return [p.read_bytes() if p.exists() else None for p in files]

        def note(session, line, *options, refusal=None):
            before = snapshot()
            out = helper("note", "conventions", "--session", session, *options, line=line)
            after = snapshot()
            if refusal:
                check(before == after and refusal in out, case + " refusal")
            else:
                check("Saved:" in out and all(line.encode() in data for data in after),
                      case + " save")
            check(not (state / "note.lock").exists(), case + " lock")

        if case in ("waiting", "control", "before"):
            value = race.replay(home, env, sid, case)
            check(not (state / "note.lock").exists(), case + " lock")
            return value
        if case == "off":
            helper("repo-off", tmp)
            note(sid, "Use blue squares.", refusal="switched off for this repo")
        else:
            helper("pause", sid)
            check((state / "paused" / sid).read_text().startswith("paused"), "marker")
            if case == "other":
                note(sid + "-other", "Use small circles.")
            elif case == "asked":
                note(sid, "Use green squares.", "--asked")
                note(sid, "Use purple squares.", refusal="saving is paused")
        return "ok"


def compare(root):
    blob = subprocess.check_output(["git", "hash-object", BASE], text=True).strip()
    check(blob == "da21b929337d702e68c4a1fecb5b02c20b5d6d1c", "baseline changed")
    hooks = root / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name in ("si.sh", "secret-guard.sh"):
        shutil.copyfile(BASE.parent / name, hooks / name)
    subprocess.run(["patch", "--batch", "--fuzz=0", "-p1", "-i", HERE / "P1-variant.patch"],
                   cwd=root, check=True)
    arms = {"control": BASE, "variant": hooks / "si.sh"}
    pairs = []
    for i in range(6):
        sid = ("codex" if i % 2 == 0 else "copilot") + f"-sample-{i}"
        results = {}
        for arm in (list(arms) if i % 2 == 0 else list(reversed(arms))):
            race.HELPER = arms[arm]
            results[arm] = run_case("waiting", sid)
            guards = [run_case(c, sid) for c in ("before", "control", "other", "asked", "off")]
            print(sid, arm, results[arm], *guards, flush=True)
            check(guards == ["refused", "saved", "ok", "ok", "ok"], "guard")
        pairs.append((results["control"], results["variant"]))
    check(pairs == [("saved", "refused")] * 6, "do not advance")
    print("P1 meets the further-testing threshold, paired sign p = 1/64")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        compare(Path(tmp))
