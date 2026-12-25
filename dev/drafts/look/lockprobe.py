"""Does git leave work behind after a commit, that changes the folder a moment later? Prints what appeared or went within half a second."""
import collections, os, platform, shutil, subprocess, tempfile, time
from pathlib import Path
print(subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip(), platform.platform())
def look(d): return {str(f.relative_to(d)) for f in d.rglob("*") if f.is_file() and f.name not in ("index", "index.lock")}
for what, extra in (("as in the probe", []), ("without upkeep", ["-c", "maintenance.auto=false", "-c", "gc.auto=0"])):
    n, names = 0, collections.Counter()
    for i in range(300):
        d = Path(tempfile.mkdtemp(prefix="lk")).resolve(); g = lambda *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@example.com", *extra, *a], capture_output=True, check=True, env={"PATH": os.environ["PATH"], "HOME": str(d.parent)})
        (d / "a").write_text("x"); g("init", "-q"); g("add", "."); g("commit", "-qm", "x"); a = look(d); time.sleep(.3 if i < 100 else .05); b = look(d); n += a != b; names.update(a ^ b); shutil.rmtree(d, ignore_errors=True)
    print(what, n, "of 300", dict(names), flush=True)
