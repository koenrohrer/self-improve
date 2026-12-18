"""As run in my scratch folders (the paths are mine: an export of codex/portability at ef92f3c under /tmp/cx21, main at edd58cd).
The twelve F items of the second set, written by main's helper (which puts the check in backticks), then read
by Codex's frozen reader. Not part of the sealed run: an erratum for a fault in my inputs."""
import json, os, re, subprocess, sys, hashlib
sys.path.insert(0, "/tmp/cx21/dev/portability/experiments")
from pathlib import Path
from whole_lines import HEADER, startup
assert hashlib.sha256(open("/tmp/cx21/dev/portability/experiments/whole_lines.py", "rb").read()).hexdigest() == "ffb447515113772f05448338eb58db97f8e5c45409cdc39e0fd41251ed727de6"
home = Path("/tmp/cx21/f2/home"); work = Path("/tmp/cx21/f2/work")
env = dict(HOME=str(home), PATH="/usr/bin:/bin", TMPDIR="/tmp/cx21/f2")
items = {}
for line in open("/tmp/wt-fable/dev/portability/holdout2/inputs.md", encoding="utf-8"):
    m = re.match(r"- (F\d\d): `- (.+) \((\d{4}-\d\d), found by Claude, check: (.+)\)`\s*$", line)
    if m: items[m.group(1)] = (m.group(2), m.group(4))
assert len(items) == 12
out = {}
for ident, (fact, check) in items.items():
    topic = "h" + ident.lower()
    r = subprocess.run(["bash", "/home/claude/self-improve/plugin/hooks/si.sh", "note", topic, "--found", check, "--session", "erratum"], cwd=work, env=env, input=fact + "\n", capture_output=True, text=True, timeout=20)
    f = home / ".claude/rules" / f"{topic}.md"
    rows = [l for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("- ")] if f.exists() else []
    d = {"helper": r.stdout.strip().split("\n")[0][:80], "rows": rows}
    if len(rows) == 1:
        s = home / "settings.md"; s.write_text("deliver_codex: yes\n")
        o, notice = startup("codex", "SessionStart", s, lambda: ("\n".join([*HEADER, rows[0]]) + "\n", ""))
        ctx = o.get("hookSpecificOutput", {}).get("additionalContext", "")
        p = json.loads(ctx.partition("\n")[2]) if ctx else {}
        d["carried_whole_as_observation"] = p.get("observations") == [rows[0]] and not p.get("user") and not p.get("repository")
        d["notice"] = notice
    out[ident] = d
    print(ident, d.get("carried_whole_as_observation"), "| notice:", repr(d.get("notice")), "|", d["helper"], "|", (rows[0][-70:] if rows else "NO ROW"))
print("carried whole, in observations only:", sum(bool(d.get("carried_whole_as_observation")) for d in out.values()), "of 12")
json.dump(out, open("/tmp/work/holdout2/f_erratum.json", "w"), indent=1, ensure_ascii=False)
