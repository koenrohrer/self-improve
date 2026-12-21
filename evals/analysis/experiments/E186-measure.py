"""Experiment 186: both arms' script checks and guard times under this machine's /bin/bash.
Run: python3 E186-measure.py OUT.json CHECKS_REF   (CHECKS_REF: the commit that holds the two test files, the same for both arms)
Arm r: plugin/ of 0.2.111 (RELEASED below); arm v: the same with E186-variant.patch applied. Nothing outside a temp folder is written."""
import io, json, random, re, statistics, subprocess, sys, tarfile, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
OUT, CHECKS = Path(sys.argv[1]), sys.argv[2]
RELEASED = "db88eaa"      # main before this experiment: plugin/ is 0.2.111
tmp = Path(tempfile.mkdtemp(prefix="e186-")).resolve()
def export(ref, path, to):
    raw = subprocess.run(["git", "-C", str(REPO), "archive", ref, path], capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(raw)).extractall(to)
for arm in "rv":
    (tmp / arm).mkdir(); export(RELEASED, "plugin", tmp / arm)
    for f in ("dev/test_si.py", "dev/test_secret_guard.py"): export(CHECKS, f, tmp / arm)
subprocess.run(["git", "apply", "--directory=plugin", str(HERE / "E186-variant.patch")], cwd=tmp / "v", check=True)

def suite(arm, name):
    t = time.time(); p = subprocess.run([sys.executable, f"dev/{name}.py"], cwd=tmp / arm, capture_output=True, text=True)
    m = re.search(r"(\d+)/(\d+) passed", p.stdout)
    fails = [re.sub(r"[\d.]+s$|/[^ ]*e186-[^ ]*", "", l[5:])[:160] for l in p.stdout.splitlines() if l.startswith("FAIL ")]
    return {"exit": p.returncode, "passed": m and [int(m[1]), int(m[2])], "fails": fails, "seconds": round(time.time() - t), "crash": None if m else p.stderr[-400:]}
def guard_time(arm, kb):
    line = "- fact line number one (2026-12, told by user)\n"
    d = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/portkey.md", "content": line * (kb * 1000 // len(line))}})
    t = time.time()
    try: subprocess.run(["/bin/bash", str(tmp / arm / "plugin/hooks/secret-guard.sh")], input=d, capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired: return None
    return round(time.time() - t, 2)
def same_text(seed):
    """texts where the replacement for bash 3.2 differs from the replacement it stands in for"""
    src = (tmp / "v/plugin/hooks/secret-guard.sh").read_text(encoding="utf-8"); cut = lambda a: src[src.index(a):src.index("\n}\n", src.index(a)) + 3]
    old = re.sub(r"  if \(\( BASH_VERSINFO\[0\] < 4 \)\); then unescape_old.*\n", "", cut("unescape() {")); assert "unescape_old" not in old
    bits = ["\\", "\\\\", "\\n", "\\r", "\\t", '\\"', '"', "n", "u", "\\u2013", "\\u2014", "\\u2192", "\\u00f6", "\\u20", "\\u12G4", "–", "—", "→", "ö", "*", "?", "[a]", " ", "  ", "\t", ".", "abc", "'", "$x", "`", "-", "\\/", "\\b", "U"]
    r = random.Random(seed); cases = ["".join(r.choice(bits) for _ in range(r.randint(0, 14))) for _ in range(1000)]
    script = cut("unescape_old() {") + old + '\nn=0; for s in "$@"; do unescape "$s"; A=$OUT; LC_ALL=C; unescape_old "$s"; unset LC_ALL; [ "$A" = "$OUT" ] || n=$((n + 1)); done; echo $n $#'
    d, n = subprocess.run(["/bin/bash", "-c", script, "x", *cases], capture_output=True, text=True, check=True).stdout.split()
    return [int(d), int(n)]

res = {"bash": subprocess.run(["/bin/bash", "--version"], capture_output=True, text=True).stdout.splitlines()[0], "python": sys.version.split()[0], "checks": CHECKS, "rounds": []}
for _ in range(2):
    with ThreadPoolExecutor(4) as ex:
        jobs = {f"{a}_{n}": ex.submit(suite, a, n) for a in "rv" for n in ("test_si", "test_secret_guard")}
        res["rounds"].append({k: j.result() for k, j in jobs.items()})
with ThreadPoolExecutor(4) as ex: res["same_text"] = list(ex.map(same_text, range(101, 106)))
res["guard_seconds"] = {f"{a}_{kb}KB": [guard_time(a, kb) for _ in range(5 if a == "v" else 1)] for a in "vr" for kb in (12, 25, 50, 100, 250)}
OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
for i, r in enumerate(res["rounds"]): print("round", i + 1, {k: (x["exit"], x["passed"], f"{x['seconds']} s") for k, x in r.items()})
print("texts that differ:", res["same_text"]); print("guard seconds:", res["guard_seconds"])
