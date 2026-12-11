"""The hook's cue on a set it was not built on.

usage: python3 heldout.py <file.json> [--list]
The file is a list of {"text", "label": "keep"|"none", "kind", "has_task"}. Each message goes through `si.sh prompt`
in a fresh profile, with the ordinary test for a stated fact and with the wide one. --list prints what the wide test
got wrong."""
import json
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledgers import show  # noqa: E402
from replay import fire  # noqa: E402


def main():
    rows = json.loads(Path(sys.argv[1]).read_text())
    for wide in (False, True):
        with tempfile.TemporaryDirectory() as d:
            hit = [fire(r["text"], wide, Path(d), i) for i, r in enumerate(rows)]
        keep = [h for h, r in zip(hit, rows) if r["label"] == "keep"]
        none = [h for h, r in zip(hit, rows) if r["label"] == "none"]
        print("wide test:" if wide else "ordinary test:")
        print("   fired on a message with something to keep:", show(sum(keep), len(keep)))
        print("   fired on a message with nothing to keep:  ", show(sum(none), len(none)))
        print("   of those it fired on, had something to keep:", show(sum(keep), sum(keep) + sum(none)))
        by = defaultdict(lambda: [0, 0])
        for h, r in zip(hit, rows):
            by[(r["label"], r["kind"])][0] += h
            by[(r["label"], r["kind"])][1] += 1
        print("   by kind:", ", ".join(f"{k[0]}/{k[1]} {v[0]}/{v[1]}" for k, v in sorted(by.items())))
        if wide and "--list" in sys.argv:
            for h, r in zip(hit, rows):
                if h != (r["label"] == "keep"):
                    print("    ", "MISSED" if r["label"] == "keep" else "FALSE ", r["kind"][:11].ljust(11), r["text"][:120])


if __name__ == "__main__":
    main()
