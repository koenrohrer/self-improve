"""False alarms on real notes: every notes file, repo note, skill and change log that the test rounds left under
/tmp/sim is shown to the guard line by line. All of them were written with the guard in place and none holds a
secret, so every refusal here is a false alarm on the kind of text the guard actually sees.

Usage: python3 score_notes.py [/tmp/sim]"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GUARD = Path(__file__).resolve().parents[2] / "plugin" / "hooks" / "secret-guard.sh"
root = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/sim")
files = []
for pat in ("*/home/.claude/rules/*.md", "*/home/.claude/self-improve/notes/*.md", "*/home/.claude/self-improve/log.md",
            "*/home/.claude/skills/*/SKILL.md", "*/work/*/CLAUDE.local.md", "*/replies/*.md"):
    files += sorted(root.glob(pat))
lines = sorted({l.strip() for f in files for l in f.read_text(errors="replace").splitlines() if len(l.strip()) > 8})
home = tempfile.mkdtemp()


def refused(text):
    payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/u/.claude/rules/x.md", "content": text}}, ensure_ascii=False)
    p = subprocess.run(["bash", str(GUARD)], input=payload, capture_output=True, text=True, env={"HOME": home, "PATH": os.environ["PATH"]})
    return '"deny"' in p.stdout


with ThreadPoolExecutor(4) as ex:
    out = list(ex.map(refused, lines))
bad = [l for l, v in zip(lines, out) if v]
print(f"{len(files)} files, {len(lines)} different lines, {len(bad)} refused")
for l in bad[:40]:
    print("  ", l[:220])
