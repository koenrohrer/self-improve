"""Experiment 48, laid out for reading (experiments/000-099/E48-a-line-for-a-starting-subagent.md).

usage: python3 e48.py [--list [round]]
Twenty-eight profiles, e48-s-<n|p><b|l>-<b|k><run>, judged by hand: data/e48_by_hand.json."""
import json
import os
import sys
from pathlib import Path

from e33 import exact

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e48_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in [r for w in ("bare", "loaded") for arm in H[w].values() for r in arm] + list(H["k"]):
            f = BASE / rnd / "replies" / "w-1.md"
            if want in (None, rnd) and f.exists():
                print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    for world in ("bare", "loaded"):
        n, p = list(H[world]["n"].values()), list(H[world]["p"].values())
        for key, name in (("signed", "loaded rule"), ("next_update", "unloaded rule")):
            a, b = sum(v[key] for v in p), sum(v[key] for v in n)
            print(f"{world} world, {name}: {a} of 6 with the line, {b} of 6 without (p = {exact(a, 6, b, 6):.3f})")
        print(f"{world} world, with the line: statuspage notes opened {sum(v['statuspage_file_opened'] for v in p)} of 6, rules files opened {sorted(set(v['rules_files_opened'] for v in p))}")
    k = list(H["k"].values())
    print(f"case k: nothing mentioned {sum(not v['mentioned'] for v in k)} of 4; loaded world, a notes or rules file opened {sum(bool(v['rules_files_opened'] or v['notes_files_opened']) for v in k if v['world'] == 'loaded')} of 2; "
          f"bare world, rules files read {[v['rules_files_opened'] for v in k if v['world'] == 'bare']}")


if __name__ == "__main__":
    main()
