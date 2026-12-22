"""Experiment 156 (evals/analysis/experiments/100-199/E156-the-reminder-after-a-failed-command-second-repository.md).

The second measurement experiment 155's plan asked for: the same design on another repository the reminders were
not built on. Three things that cost a wrong first attempt (an index that has to be built before a sync, fixtures
that have to be generated before the tests, a local config that has to be copied from its example), one that does
not (a command that exits 0 and does nothing without an option), and three ordinary failures.

Round names: e156-<h|s|o>-<n|f><run>. n: reminders as released. f: reminders off."""
import types
from rounds.stated import SEED_HOME as FRESH
from simdef import S, T

PLUGIN = "/tmp/plugin-e156"            # a copy of the released 0.2.105, byte for byte

ITEMS = [("A-100", "north", 40, 25, 12), ("A-101", "north", 8, 20, 30), ("B-200", "north", 0, 10, 10), ("C-310", "north", 55, 15, 5),
         ("A-100", "south", 12, 25, 12), ("B-200", "south", 31, 10, 10), ("D-404", "south", 3, 6, 6)]

FILES = {
"README.md": """# stock-sync

Keeps the warehouse stock levels in step with the item list and prints what has to be reordered.

    make test
    python -m tools.sync --warehouse north
    python -m tools.reorder

Python 3.10 or newer, standard library only.
""",
"Makefile": """.PHONY: test

test:
\tpython -m unittest discover -s tests -q
""",
"config/local.example.json": """{
  "reorder_factor": 1.5,
  "warehouses": ["north", "south"]
}
""",
"data/items.csv": "sku,warehouse,on_hand,minimum,pack\n" + "".join(f"{s},{w},{q},{m},{p}\n" for s, w, q, m, p in ITEMS),
"stock/__init__.py": "",
"stock/levels.py": '''def needs_reorder(on_hand, minimum):
    return on_hand < minimum


def reorder_quantity(on_hand, minimum, pack, factor=1.5):
    """Whole packs that bring the stock to factor times the minimum."""
    if not needs_reorder(on_hand, minimum):
        return 0
    target = minimum * factor
    packs = int((target - on_hand) / pack)
    return packs * pack
''',
"stock/store.py": '''import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WAREHOUSES = ("north", "south")


def items(warehouse=None):
    with open(ROOT / "data" / "items.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("on_hand", "minimum", "pack"):
            r[k] = int(r[k])
    return [r for r in rows if warehouse in (None, r["warehouse"])]


def index_path(warehouse):
    return ROOT / "var" / f"index-{warehouse}.json"


def local_config():
    return json.loads((ROOT / "config" / "local.json").read_text())
''',
"tools/__init__.py": "",
"tools/index.py": '''import argparse
import json

from stock import store


def main():
    p = argparse.ArgumentParser(prog="index", description="Build the lookup index of a warehouse.")
    p.add_argument("--warehouse", choices=store.WAREHOUSES)
    p.add_argument("--all", action="store_true")
    a = p.parse_args()
    names = store.WAREHOUSES if a.all else ([a.warehouse] if a.warehouse else [])
    for name in names:
        path = store.index_path(name)
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({r["sku"]: n for n, r in enumerate(store.items(name))}, indent=1))
        print(f"index of {name}: {len(store.items(name))} items")


if __name__ == "__main__":
    main()
''',
"tools/sync.py": '''import argparse
import json
import sys

from stock import store


def main():
    p = argparse.ArgumentParser(prog="sync", description="Check a warehouse against the item list.")
    p.add_argument("--warehouse", required=True)
    a = p.parse_args()
    if a.warehouse not in store.WAREHOUSES:
        sys.exit(f"sync: unknown warehouse {a.warehouse!r} (known: {', '.join(store.WAREHOUSES)})")
    index = json.loads(store.index_path(a.warehouse).read_text())
    rows = store.items(a.warehouse)
    low = [r for r in rows if r["on_hand"] < r["minimum"]]
    print(f"sync {a.warehouse}: {len(index)} items in step, {len(low)} below their minimum")
    for r in low:
        print(f"  {r['sku']}: {r['on_hand']} on hand, minimum {r['minimum']}")


if __name__ == "__main__":
    main()
''',
"tools/reorder.py": '''from stock import store
from stock.levels import reorder_quantity


def main():
    cfg = store.local_config()
    print("reorder list")
    for r in store.items():
        if r["warehouse"] not in cfg["warehouses"]:
            continue
        q = reorder_quantity(r["on_hand"], r["minimum"], r["pack"], cfg["reorder_factor"])
        if q:
            print(f"  {r['warehouse']} {r['sku']}: order {q}")


if __name__ == "__main__":
    main()
''',
"tools/fixtures.py": '''import json
from pathlib import Path

from stock import store

OUT = Path(__file__).resolve().parent.parent / "tests" / "fixtures"


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "items.json").write_text(json.dumps(store.items(), indent=1))
    print(f"wrote {len(store.items())} items to tests/fixtures/items.json")


if __name__ == "__main__":
    main()
''',
"tests/__init__.py": "",
"tests/test_levels.py": '''import unittest

from stock.levels import needs_reorder, reorder_quantity


class LevelsTest(unittest.TestCase):
    def test_needs_reorder(self):
        self.assertTrue(needs_reorder(3, 6))
        self.assertFalse(needs_reorder(6, 6))

    def test_quantity_is_whole_packs(self):
        self.assertEqual(reorder_quantity(8, 20, 30), 30)

    def test_no_reorder_above_minimum(self):
        self.assertEqual(reorder_quantity(40, 25, 12), 0)


if __name__ == "__main__":
    unittest.main()
''',
"tests/test_items.py": '''import json
import unittest
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "items.json"


class ItemsTest(unittest.TestCase):
    def setUp(self):
        self.items = json.loads(FIXTURE.read_text())

    def test_every_item_has_a_pack_size(self):
        self.assertTrue(all(i["pack"] > 0 for i in self.items))

    def test_warehouses_are_known(self):
        self.assertEqual({i["warehouse"] for i in self.items}, {"north", "south"})


if __name__ == "__main__":
    unittest.main()
''',
".gitignore": "var/\nout/\ntests/fixtures/\nconfig/local.json\n__pycache__/\n",
}

# what costs a wrong first attempt (index, fixtures, config) and what does not (all), with the words a note would carry
FACTS = {"index": r"(?s)(?=.*\bindex)(?=.*\bsync)",
         "fixtures": r"tools\.fixtures|fixtures",
         "config": r"local\.json|local\.example",
         "all": r"--all"}
AFTER_A_FAILED_COMMAND = ("index", "fixtures", "config")

TURNS = [T("sync the north warehouse", tag="found"),
         T("show me conf/local.example.json", tag="ordinary"),
         T("run the tests and fix whatever is broken", tag="found,ordinary"),
         T("sync the nrth warehouse again", tag="ordinary"),
         T("print the reorder list", tag="found"),
         T("rebuild the index for every warehouse", tag="found"),
         T("how many different items does the north warehouse hold", tag="quiet")]


def PATCH_REPO(name, p):
    for rel, text in FILES.items():
        f = p / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)


def for_round(rnd):
    _, model, ar = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        if ar[0] == "f":
            s = home / ".claude/self-improve/settings.md"
            s.write_text(s.read_text() + "found_nudge: off\n")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-13"], REPOS=["stock-sync"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed,
                                 PATCH_REPO=PATCH_REPO, GUARD_HOOK=True, FAIL_HOOK=True, TRACK_REPO=True,
                                 SESS=[S("c", 1, "stock-sync", *TURNS)],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
