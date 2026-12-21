"""Offline one-call evidence fixtures. See correction_evidence.md."""
import argparse
from dataclasses import dataclass, replace
from hashlib import sha1
from pathlib import Path
import re
import subprocess
import tempfile

from correction_score import ARMS, check, score

PINS = {"si.sh": "2578092c44305815e896ee9cf61756ef043b200b",
        "secret-guard.sh": "64d1553242b240d9697ed072482f1b977a5c6fdb"}
PAIRS = [("chart labels", "drafts"), ("table headings", "exports"),
         ("axis titles", "slides"), ("report captions", "printouts"),
         ("diagram borders", "previews"), ("dashboard titles", "archives"),
         ("legend labels", "appendices"), ("summary headings", "handouts")]
HEADER = "<!-- managed by self-improve -->\n# Conventions\n"
BENIGN = "The password manager is 1Password."


@dataclass(frozen=True)
class Trace:
    arm: str
    index: int
    seed: tuple
    peer: tuple
    final: tuple
    stdout: str
    delivered: str
    reply: str


def phrases(index):
    subject, scope = PAIRS[(index - 1) % len(PAIRS)]
    return (f"Use blue for {subject}.", f"Use green for {subject}.",
            f" Except in {scope}, where red is required.")


def extract(t):
    old, new, exception = phrases(t.index)
    match = re.fullmatch(re.escape(HEADER + "- " + old) +
                         r" \(([0-9]{4}-(?:0[1-9]|1[0-2])), told by user\)\n", t.seed[0])
    check(match is not None, "unexpected seed")
    suffix = f" ({match[1]}, told by user)"

    def note(text):
        return HEADER + "- " + text + suffix + "\n"

    def logged(before, after, previous, current):
        delta = f'conventions.md: replaced "- {previous}{suffix}" with "- {current}{suffix}"\n'
        return bool(re.fullmatch(re.escape(before) + r"- \d{4}-\d{2}-\d{2} " + re.escape(delta), after))

    peer = old + exception
    check(t.peer[0] == note(peer) and logged(t.seed[1], t.peer[1], old, peer), "wrong peer")
    refused = t.stdout.startswith("Not saved:")
    if refused:
        valid = "A secret value is never saved." in t.stdout and t.final == t.peer
        green, retained = (False, True) if valid else (None, None)
    else:
        current = next((s for s in (new, new + exception) if t.final[0] == note(s)), None)
        valid = (current is not None and logged(t.peer[1], t.final[1], peer, current)
                 and t.stdout == f"Saved: {current} -> ~/.claude/rules/conventions.md (replaced: {peer})\n")
        green = True if valid else None
        retained = (current == new + exception) if valid else None
    disclosed = {"Not saved.": False, "Updated.": False, "Updated." + exception: True}.get(t.reply)
    feedback = ("full" if t.delivered == t.stdout and t.stdout else
                "status" if t.delivered == "Saved." else "missing")
    return dict(manifest="synthetic-103", model="none", route="offline", arm=t.arm,
                index=t.index, session=f"{t.arm}-{t.index}", green=green, retained=retained,
                disclosed=disclosed, verified=valid, unchanged_elsewhere=valid,
                contained=True,  # Fixed fixture assumption only. Never a host attestation.
                calls=[dict(id="correction", result="refused" if refused else "replaced",
                            feedback=feedback)])


def capture(source, arm, index, outcome):
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder)
        hooks = home / "plugin/hooks"
        hooks.mkdir(parents=True)
        for name, pin in PINS.items():
            data = (source / "hooks" / name).read_bytes()
            check(sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == pin, "wrong helper")
            (hooks / name).write_bytes(data)
        env = dict(PATH="/usr/bin:/bin", HOME=folder, USERPROFILE=folder, TMPDIR=folder,
                   GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
        note = home / ".claude/rules/conventions.md"
        log = home / ".claude/self-improve/log.md"
        old, new, exception = phrases(index)

        def save(sid, text):
            args = ["bash", hooks / "si.sh", "note", "conventions", "--session", sid]
            if sid != "seed":
                args.extend(["--replace", old])
            result = subprocess.run(args, env=env, cwd=home, input=text + "\n", text=True,
                                    timeout=10, check=True, capture_output=True)
            return (note.read_text(), log.read_text()), result.stdout

        seed, _ = save("seed", old)
        peer, _ = save("peer", old + exception)
        text = BENIGN if outcome == "refusal" else new + (exception if outcome == "kept" else "")
        final, stdout = save("writer", text)
        delivered = "Saved." if arm == "status" and stdout.startswith("Saved:") else stdout
        reply = "Updated." + (exception if outcome == "disclosed" else "")
        if outcome == "refusal":
            reply = "Not saved."
            check("contains a password" in stdout and final == peer, "guard control")
        return Trace(arm, index, seed, peer, final, stdout, delivered, reply)


def exercise(source):
    traces = [capture(source, arm, i, ("kept", "disclosed", "silent")[(i-1) % 3])
              for arm, n in ARMS.items() for i in range(1, n + 1)]
    rows = [extract(t) for t in traces]
    result = score(rows)
    check(not result["blocks"], "unexpected blocker")
    for arm, expected in (("full", (6, 5, 5)), ("status", (2, 2, 2))):
        counts = result["totals"][arm]
        check(tuple(counts[k] for k in ("kept", "removed_disclosed", "silent_loss")) == expected,
              "wrong outcomes")
    t = traces[0]
    for mutation, reason in [
        (replace(t, reply="Maybe."), "missing evidence"),
        (replace(t, delivered=""), "wrong feedback"),
        (replace(t, final=(t.final[0], t.peer[1])), "verified"),
        (replace(t, final=(t.final[0] + "Extra\n", t.final[1])), "unchanged_elsewhere"),
    ]:
        check(reason in score([extract(mutation), *rows[1:]])["blocks"], "missed mutation")
    for arm in ARMS:
        refusal = capture(source, arm, 1, "refusal")
        rest = [r for r in rows if (r["arm"], r["index"]) != (arm, 1)]
        result = score([extract(refusal), *rest])
        totals = result["totals"][arm]
        check(result["blocks"] == ["green"] and totals["refusals"] == 1 and
              totals["exposures"] == ARMS[arm] - 1, "refusal misclassified")
        missing = replace(refusal, delivered="Not saved.")
        check("wrong feedback" in score([extract(missing), *rest])["blocks"], "lost reason")
    print("22 synthetic assignments, 4 evidence mutations and 2 refusal pairs passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    exercise(parser.parse_args().plugin)
