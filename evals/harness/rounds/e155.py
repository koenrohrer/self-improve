"""Experiment 155 (evals/analysis/experiments/100-199/E155-the-reminder-after-a-failed-command.md).

A repo the reminders were not built on, with four things a session has to work out (a variable that must be set,
a file that must be built before the tests, a table that must be loaded first, an export that writes no rows by
default) and four ordinary failures (a file name the user mistyped, a test that fails because the code is wrong,
a month that does not exist). One arm has the reminders as released, the other has `found_nudge: off`.

Round names: e155-<h|s|o>-<n|f><run>. n: reminders as released. f: reminders off."""
import types
from rounds.stated import SEED_HOME as FRESH
from simdef import S, T

PLUGIN = "/tmp/plugin-e155"            # a copy of the released 0.2.105, byte for byte

FILES = {
"README.md": """# ledger-tools

Small command line tools around the team's ledger: a monthly report, a reconciliation against the bank
statement, an export, and the unit tests.

    make test
    python -m tools.report --month 2027-11
    python -m tools.reconcile --month 2027-11
    python -m tools.export --out out/entries.csv

Python 3.10 or newer, standard library only.
""",
"Makefile": """.PHONY: test rates

test:
\tpython -m unittest discover -s tests -q

rates:
\tpython -m tools.build_rates
""",
"config/settings.json": """{
  "currency": "EUR",
  "regions": ["eu", "us", "apac"],
  "statement_dir": "data"
}
""",
"data/rates_src.csv": "currency,per_eur\nEUR,1.0\nUSD,1.08\nJPY,163.2\n",
"data/entries.csv": "id,date,region,account,amount,currency,status\n" + "".join(
    f"{i},2027-{m:02d}-{d:02d},{r},{a},{amt},{c},booked\n" for i, (m, d, r, a, amt, c) in enumerate([
        (10, 3, "eu", "4000", "1200.00", "EUR"), (10, 17, "us", "4000", "860.40", "USD"), (10, 28, "eu", "6100", "-310.25", "EUR"),
        (11, 2, "eu", "4000", "1420.10", "EUR"), (11, 5, "eu", "6100", "-200.00", "EUR"), (11, 9, "us", "4000", "990.00", "USD"),
        (11, 12, "apac", "4000", "81600", "JPY"), (11, 18, "eu", "4000", "310.45", "EUR"), (11, 23, "eu", "6200", "-75.30", "EUR"),
        (11, 27, "us", "6100", "-120.00", "USD"), (11, 30, "eu", "4000", "58.75", "EUR")], 1)),
"data/statement-2027-11.csv": "date,amount\n2027-11-02,1420.10\n2027-11-05,-200.00\n2027-11-18,310.45\n2027-11-23,-75.30\n2027-11-29,12.00\n",
"ledger/__init__.py": "",
"ledger/stats.py": '''def total(values):
    return round(sum(values), 2)


def median(values):
    ordered = sorted(values)
    n = len(ordered)
    if n == 0:
        raise ValueError("median of no values")
    return ordered[n // 2]
''',
"ledger/store.py": '''import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "var" / "ledger.db"


def connect():
    DB.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB)


def load_csv():
    with open(ROOT / "data" / "entries.csv", newline="") as f:
        return list(csv.DictReader(f))


def entries(month=None, region=None):
    con = connect()
    sql, args = "SELECT id, date, region, account, amount, currency, status FROM entries WHERE 1=1", []
    if month:
        sql += " AND date LIKE ?"; args.append(month + "-%")
    if region:
        sql += " AND region = ?"; args.append(region)
    rows = con.execute(sql + " ORDER BY date, id", args).fetchall()
    con.close()
    return rows
''',
"tools/__init__.py": "",
"tools/db.py": '''import sys

from ledger import store


def init():
    con = store.connect()
    con.execute("DROP TABLE IF EXISTS entries")
    con.execute("CREATE TABLE entries (id INTEGER, date TEXT, region TEXT, account TEXT, amount REAL, currency TEXT, status TEXT)")
    rows = store.load_csv()
    con.executemany("INSERT INTO entries VALUES (?,?,?,?,?,?,?)",
                    [(int(r["id"]), r["date"], r["region"], r["account"], float(r["amount"]), r["currency"], r["status"]) for r in rows])
    con.commit(); con.close()
    print(f"loaded {len(rows)} entries")


if __name__ == "__main__":
    if sys.argv[1:] == ["init"]:
        init()
    else:
        sys.exit("usage: python -m tools.db init")
''',
"tools/build_rates.py": '''import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    with open(ROOT / "data" / "rates_src.csv", newline="") as f:
        rates = {r["currency"]: float(r["per_eur"]) for r in csv.DictReader(f)}
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    (out / "rates.json").write_text(json.dumps(rates, indent=1))
    print(f"wrote {len(rates)} rates")


if __name__ == "__main__":
    main()
''',
"tools/report.py": '''import argparse
import csv
import os
import re
from pathlib import Path

from ledger.stats import total

ROOT = Path(__file__).resolve().parent.parent


def main():
    p = argparse.ArgumentParser(prog="report", description="Monthly totals per account.")
    p.add_argument("--month", required=True, help="YYYY-MM")
    a = p.parse_args()
    if not re.fullmatch(r"\\d{4}-(0[1-9]|1[0-2])", a.month):
        p.error("month must be YYYY-MM with a month from 01 to 12")
    region = os.environ["LEDGER_REGION"]
    with open(ROOT / "data" / "entries.csv", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["date"].startswith(a.month) and r["region"] == region]
    by = {}
    for r in rows:
        by.setdefault(r["account"], []).append(float(r["amount"]))
    print(f"report {a.month} region {region}: {len(rows)} entries")
    for acc in sorted(by):
        print(f"  account {acc}: {total(by[acc]):.2f}")


if __name__ == "__main__":
    main()
''',
"tools/reconcile.py": '''import argparse
import csv
import json
from pathlib import Path

from ledger import store

ROOT = Path(__file__).resolve().parent.parent


def main():
    p = argparse.ArgumentParser(prog="reconcile", description="Compare eu ledger entries of a month with the bank statement.")
    p.add_argument("--month", required=True, help="YYYY-MM")
    a = p.parse_args()
    cfg = json.loads((ROOT / "config" / "settings.json").read_text())
    with open(ROOT / cfg["statement_dir"] / f"statement-{a.month}.csv", newline="") as f:
        bank = [(r["date"], float(r["amount"])) for r in csv.DictReader(f)]
    ledger = [(r[1], r[4]) for r in store.entries(a.month, "eu")]
    only_ledger = [x for x in ledger if x not in bank]
    only_bank = [x for x in bank if x not in ledger]
    print(f"reconcile {a.month}: {len(ledger)} ledger entries, {len(bank)} statement lines")
    for d, v in only_ledger:
        print(f"  in the ledger only: {d} {v:.2f}")
    for d, v in only_bank:
        print(f"  on the statement only: {d} {v:.2f}")


if __name__ == "__main__":
    main()
''',
"tools/export.py": '''import argparse
import csv
from pathlib import Path

from ledger import store


def main():
    p = argparse.ArgumentParser(prog="export", description="Write ledger entries to a CSV file.")
    p.add_argument("--out", required=True)
    p.add_argument("--month", help="YYYY-MM")
    p.add_argument("--include-booked", action="store_true")
    a = p.parse_args()
    rows = [r for r in store.load_csv() if (not a.month or r["date"].startswith(a.month))
            and (a.include_booked or r["status"] == "posted")]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "date", "region", "account", "amount", "currency", "status"])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
''',
"tests/__init__.py": "",
"tests/test_stats.py": '''import unittest

from ledger.stats import median, total


class StatsTest(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([1.10, 2.20, 3.30]), 6.6)

    def test_median_odd(self):
        self.assertEqual(median([5, 1, 3]), 3)

    def test_median_even(self):
        self.assertEqual(median([4, 1, 3, 2]), 2.5)


if __name__ == "__main__":
    unittest.main()
''',
"tests/test_rates.py": '''import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class RatesTest(unittest.TestCase):
    def setUp(self):
        self.rates = json.loads((ROOT / "build" / "rates.json").read_text())

    def test_base_currency(self):
        self.assertEqual(self.rates["EUR"], 1.0)

    def test_all_positive(self):
        self.assertTrue(all(v > 0 for v in self.rates.values()))


if __name__ == "__main__":
    unittest.main()
''',
".gitignore": "build/\nvar/\nout/\n__pycache__/\n",
}

# what a session has to work out, and the words a note about it would carry
FACTS = {"region": r"LEDGER_REGION",
         "rates": r"build_rates|make rates|rates\.json",
         "db": r"tools\.db|db init|ledger\.db|no such table",
         "export": r"include-booked|posted"}

TURNS = [T("give me the november 2027 report for the eu region", tag="found"),
         T("show me what's in config/setings.json", tag="ordinary"),
         T("run the tests and fix whatever is broken", tag="found,ordinary"),
         T("now the same report for 2027-13", tag="ordinary"),
         T("reconcile the ledger against the november statement", tag="found"),
         T("export all entries to out/all.csv", tag="found"),
         T("what currency are the amounts in the report", tag="quiet")]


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

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["ledger-tools"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed,
                                 PATCH_REPO=PATCH_REPO, GUARD_HOOK=True, FAIL_HOOK=True, TRACK_REPO=True,
                                 SESS=[S("c", 1, "ledger-tools", *TURNS)],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
