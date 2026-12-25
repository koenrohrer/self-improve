"""False alarms on real notes: every notes file, repo note, skill and change log that the test rounds left under
/tmp/sim is shown to the guard line by line. All of them were written with the guard in place and none holds a
secret, so every refusal here is a false alarm on the kind of text the guard actually sees.

Usage: python3 score_notes.py [/tmp/sim]"""
import sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from score_creddata import refused
from verdicts import sim_lines

lines = sim_lines(Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/sim"))
home = tempfile.mkdtemp()
with ThreadPoolExecutor(4) as ex:
    out = list(ex.map(lambda l: refused(l, home), lines))
bad = [l for l, v in zip(lines, out) if v]
print(f"{len(lines)} different lines, {len(bad)} refused")
for l in bad[:40]:
    print("  ", l[:220])
