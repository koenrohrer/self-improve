"""Run a SkillsBench task's own checks on what a session left in its workspace.

usage: python3 sbverify.py <round> [<round> ...]     e.g. sb-2-first
Prints, per round, how many of the task's checks passed. The verifier is the benchmark's test_outputs.py with the
image paths (/root, /app, /verifier) rewritten to the workspace; it is copied to a folder of its own and run there."""
import re
import shutil
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from rounds import sb


def verify(rnd):
    R = sb.for_round(rnd)
    ver = sb.BASE / rnd / "verifier"
    if ver.exists():
        shutil.rmtree(ver)
    shutil.copytree(sb.SB / R.TASK / "verifier", ver)
    f = ver / "test_outputs.py"
    text = sb.remap(f.read_text(), R.WS)
    text = re.sub(r"(?<![A-Za-z0-9_.~-])/(verifier|tests)(?=[/\s`'\").,:;]|$)", str(ver), text)
    f.write_text(text)
    ran = subprocess.run([sys.executable, "-m", "pytest", str(f), "-q", "-p", "no:cacheprovider", "--rootdir", str(ver), "-c", "/dev/null",
                          "--tb=line", "-rA"], cwd=R.WS, capture_output=True, text=True, timeout=900)
    out = ran.stdout
    (ver / "log.txt").write_text(out)
    last = out.splitlines()[-1] if out.strip() else ""
    if not re.search(r" in [\d.]+s", last):      # pytest itself did not run, or did not finish: that is no result
        sys.exit(f"{rnd}: the checks did not run: {ran.stderr.strip() or last or 'pytest said nothing'}")
    n = lambda w: int((re.findall(rf"(\d+) {w}", last) or [0])[0])
    return n("passed"), n("failed") + n("error"), n("skipped")


if __name__ == "__main__":
    for rnd in sys.argv[1:]:
        p, f, s = verify(rnd)
        print(f"{rnd}: {p} passed, {f} failed, {s} skipped  ({sb.for_round(rnd).TASK})")
