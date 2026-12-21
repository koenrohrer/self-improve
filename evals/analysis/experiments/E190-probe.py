"""Experiment 190. usage: E190-probe.py DIR, where DIR holds plugin/ and dev/test_si.py of arm v.
Breaks the plugin on purpose, one way at a time, and runs only the checks named "agents" on each copy: every fault has to be noticed.
Also times the hook with 30 notes. One line of JSON per result."""
import json, os, re, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from shutil import copytree
src = Path(sys.argv[1]).resolve()
FAULTS = {
    "none": None,
    "no consent needed": ('setting "$AG_KEY" off; [ "$V" = on ] || return 0\n  jfield source', "jfield source"),
    "about me goes along": ("about-me*) continue ;; ", ""),
    "the user's own files go along": ('    [[ ${L[0]:-} == "<!-- $MARK"* ]] || continue\n    for line in "${L[@]}"; do\n      is_fact', '    for line in "${L[@]}"; do\n      is_fact'),
    "no secret check": ('agent_clean "\\"$all\\"" || check=1', "check=0"),
    "the switch for local saves counts": ("| SECRET_GUARD_IGNORE_SETTINGS=1 bash", "| bash"),
    "a guard that does not work goes unnoticed": ("""&& [[ $OUT == *'"deny"'* ]] || return 0""", "|| true"),
    "delivered again on resume and fork": ("copilot_notes:startup) ;; *) return 0 ;; esac", "copilot_notes:startup) ;; esac"),
    "the user's hooks file is overwritten": ('if [ -n "$have" ] && [ "$have" != "$AG_JSON" ]; then', "if false; then"),
    "off leaves the hook": ('then rm -f "$AG_FILE" 2>/dev/null', "then :"),
}
test = (src / "dev/test_si.py").read_text()
head = test[:test.index("# ---- self-test and syntax")]; body = test[test.index("# --- the notes in Codex and Copilot"):]
body = re.sub(r"\nprint\(f\"\{len\(results\).*", '\nprint(f"{len(results) - len(bad)}/{len(results)} passed")\nsys.exit(1 if bad else 0)\n', body, flags=re.S)
def run(name):
    d = Path(tempfile.mkdtemp(prefix="e190-")); copytree(src / "plugin", d / "plugin"); (d / "dev").mkdir(); (d / "dev/t.py").write_text(head + body)
    if FAULTS[name]:
        f = d / "plugin/hooks/si.sh"; t = f.read_text(); a, b = FAULTS[name]; assert t.count(a) == 1, name; f.write_text(t.replace(a, b))
    p = subprocess.run([sys.executable, str(d / "dev/t.py")], capture_output=True, text=True)
    return dict(fault=name, result=p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr[-300:], failed=re.findall(r"^FAIL (.*?)\s*$", p.stdout, flags=re.M), exit=p.returncode)
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run, FAULTS): print(json.dumps(r, ensure_ascii=False), flush=True)
h = Path(tempfile.mkdtemp(prefix="e190-")); (h / ".codex").mkdir(); (h / ".claude/rules").mkdir(parents=True)
for i in range(3): (h / f".claude/rules/t{i}.md").write_text("<!-- managed by self-improve -->\n# T\n" + "".join(f"- fact {j}: the gateway for team {j} listens on port 80{j:02d} behind the proxy (2026-12, told by user)\n" for j in range(10)))
env = {"HOME": str(h), "PATH": os.environ["PATH"]}; si = str(src / "plugin/hooks/si.sh")
subprocess.run(["/bin/bash", si, "agents", "on", "codex"], env=env, check=True, capture_output=True); ms = []
for _ in range(15):
    t = time.time(); p = subprocess.run(["/bin/bash", str(h / ".claude/self-improve/agent-notes.sh"), "codex"], input='{"source":"startup"}', env=env, capture_output=True, text=True); ms.append((time.time() - t) * 1000)
print(json.dumps(dict(notes=json.loads(p.stdout)["hookSpecificOutput"]["additionalContext"].count("\n- "), median_ms=round(statistics.median(ms)), max_ms=round(max(ms)))))
