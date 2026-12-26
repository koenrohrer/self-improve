#!/usr/bin/env python3
"""Experiment 344: rest.py <plugin without the repairs of 328> <plugin v>, with SEED. What experiment 332 ran (../worktree-agents/rest.py), but for the time of a sync, which is measured evenly: sync_even.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from sync_even import even
at = Path(__file__).resolve().parents[1] / "worktree-agents/rest.py"; text = at.read_text(encoding="utf-8"); last = "__file__ = str(at); exec("; assert text.count(last) == 1
new = '''swap('    ratio = statistics.median(y["v"][2] / y["r"][2] for y in x); hold("sync: 10. not slower: the median of v\\'s time over r\\'s is at most 1.10", ratio <= 1.10, f"{ratio:.3f}")',
     '    ratio, each, bad = even(ts, ARMS["r"], ARMS["v"], SEED, int(os.environ.get("EVEN", "24" if NT else "30"))); hold("sync: 10. not slower, measured evenly: the median of v\\'s time over r\\'s is at most 1.10", ratio <= 1.10 and not [b for b in bad if b[0] == "v"], f"{ratio:.3f}, {min(each):.2f} to {max(each):.2f}, {len(each)} series {bad[:1]}")')
'''
__file__ = str(at); exec(compile(text.replace(last, new + last), str(at), "exec"))
