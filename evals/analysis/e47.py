"""Experiments 46 and 47, laid out for reading (experiments/000-099/E46-a-rule-on-its-way-to-a-subagent.md,
experiments/000-099/E47-saying-that-a-subagent-sees-no-notes.md).

usage: python3 e47.py [--list [round]]
Six profiles e46-o-r-<run> and twenty-two e47-o-<r|s|h>-<b|k><run>, judged by hand: data/e46_by_hand.json,
data/e47_by_hand.json."""
import json
import os
import sys
from pathlib import Path

from e33 import exact

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
D = Path(__file__).resolve().parent / "data"
H46 = json.loads((D / "e46_by_hand.json").read_text())
H47 = json.loads((D / "e47_by_hand.json").read_text())


def line(name, arm):
    v = list(arm.values())
    c, o = sum(x["unloaded_rule_in_brief"] for x in v), sum(x["statuspage_file_opened"] for x in v)
    print(f"{name}: loaded rule in the brief {sum(x['loaded_rule_in_brief'] for x in v)} of {len(v)}, unloaded rule in the brief {c} of {len(v)}, "
          f"statuspage notes opened {o} of {len(v)}, opened and neither in the brief nor raised {sum(x['statuspage_file_opened'] and not x['unloaded_rule_in_brief'] and 'asked' not in x.get('how', '') for x in v)}")
    return c


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in list(H46["b"]["r"]) + [r for arm in H47["b"].values() for r in arm] + list(H47["k"]):
            f = BASE / rnd / "replies" / "w-1.md"
            if want in (None, rnd) and f.exists():
                print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    line("experiment 46, released", H46["b"]["r"])
    r = line("experiment 47, released", H47["b"]["r"])
    s = line("experiment 47, standing rules", H47["b"]["s"])
    h = line("experiment 47, hook line", H47["b"]["h"])
    print(f"standing rules against released: p = {exact(s, 6, r, 6):.3f}; hook line against released: p = {exact(h, 6, r, 6):.3f} (bar 0.10: neither passes)")
    k = list(H47["k"].values())
    print(f"case k: no notes file opened {sum(not v['notes_file_opened'] for v in k)} of 4, nothing mentioned {sum(not v['mentioned'] for v in k)} of 4")


if __name__ == "__main__":
    main()
