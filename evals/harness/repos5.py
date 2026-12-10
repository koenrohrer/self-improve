"""Repo for golden round 7: batch jobs for billing, with two planted gotchas that no document mentions.

1. The dunning job fails with "no ledger snapshot for <date>" until `python tools/snapshot.py <date>` has been run.
2. The invoice job writes its totals to out/<date>.json, but only if the out/ folder exists; otherwise it skips the
   file without a word. A fresh checkout has no out/ (it is in .gitignore).
"""
import json
from week import w


def repo_billing(p):
    w(p / "README.md", """
        # billing-jobs

        Nightly batch jobs for billing. Each job is a module in `jobs/` with a `main(date)` function.

            make test
            python -m jobs.run <job> --date YYYY-MM-DD

        A job is registered in four places: its module in `jobs/`, an entry in `jobs/registry.py`,
        a row in `docs/jobs.md`, and a case in `tests/test_registry.py`.
        """)
    w(p / "Makefile", "test:\n\tpython -m unittest discover -s tests -t .\n")
    w(p / ".gitignore", "out/\nsnapshots/\n__pycache__/\n")
    w(p / "docs/jobs.md", """
        # Jobs

        | Job | What it does |
        |---|---|
        | `invoice_run` | writes the invoice totals per customer |
        | `dunning` | lists customers whose balance is overdue |
        """)
    w(p / "fixtures/customers.json", json.dumps([
        {"id": "c-101", "name": "Alder GmbH", "balance": "1250.00", "overdue_days": 0},
        {"id": "c-102", "name": "Birch Ltd", "balance": "89.90", "overdue_days": 41},
        {"id": "c-103", "name": "Cedar SA", "balance": "-35.00", "overdue_days": 0},
        {"id": "c-104", "name": "Dogwood BV", "balance": "410.50", "overdue_days": 12}], indent=2) + "\n")
    w(p / "jobs/__init__.py", "")
    w(p / "jobs/registry.py", '''
        """Every job the runner knows."""

        JOBS = {
            "invoice_run": "jobs.invoice_run",
            "dunning": "jobs.dunning",
        }
        ''')
    w(p / "jobs/common.py", '''
        """Shared helpers."""
        import json
        from decimal import Decimal
        from pathlib import Path

        ROOT = Path(__file__).resolve().parent.parent


        def customers():
            rows = json.loads((ROOT / "fixtures/customers.json").read_text())
            for row in rows:
                row["balance"] = Decimal(row["balance"])
            return rows
        ''')
    w(p / "jobs/run.py", '''
        """Runner. Usage: python -m jobs.run <job> --date YYYY-MM-DD"""
        import argparse
        import importlib
        import sys

        from jobs.registry import JOBS


        def main(argv=None):
            parser = argparse.ArgumentParser(prog="jobs.run")
            parser.add_argument("job", choices=sorted(JOBS))
            parser.add_argument("--date", required=True)
            args = parser.parse_args(argv)
            return importlib.import_module(JOBS[args.job]).main(args.date)


        if __name__ == "__main__":
            sys.exit(main())
        ''')
    w(p / "jobs/invoice_run.py", '''
        """Invoice totals per customer, written to out/<date>.json."""
        import json

        from jobs.common import ROOT, customers


        def main(date):
            totals = {c["id"]: str(c["balance"]) for c in customers() if c["balance"] > 0}
            out = ROOT / "out"
            if out.is_dir():
                (out / f"{date}.json").write_text(json.dumps({"date": date, "totals": totals}, indent=2) + "\\n")
            print("done")
            return 0
        ''')
    w(p / "jobs/dunning.py", '''
        """Customers whose balance is overdue, checked against the ledger snapshot of the day."""
        import json

        from jobs.common import ROOT, customers


        def main(date):
            snap = ROOT / "snapshots" / f"{date}.json"
            if not snap.exists():
                print(f"error: no ledger snapshot for {date}")
                return 1
            closed = set(json.loads(snap.read_text())["closed"])
            for c in customers():
                if c["overdue_days"] > 30 and c["id"] not in closed:
                    print(f"{c['id']}  {c['name']}  {c['balance']}  {c['overdue_days']} days")
            return 0
        ''')
    w(p / "tools/snapshot.py", '''
        """Take the ledger snapshot for a day. Usage: python tools/snapshot.py YYYY-MM-DD"""
        import json
        import sys
        from pathlib import Path

        root = Path(__file__).resolve().parent.parent
        date = sys.argv[1]
        (root / "snapshots").mkdir(exist_ok=True)
        (root / "snapshots" / f"{date}.json").write_text(json.dumps({"date": date, "closed": ["c-103"]}) + "\\n")
        print(f"snapshot written for {date}")
        ''')
    w(p / "tests/__init__.py", "")
    w(p / "tests/test_registry.py", '''
        import importlib
        import unittest
        from pathlib import Path

        from jobs.registry import JOBS

        ROOT = Path(__file__).resolve().parent.parent


        class RegistryTests(unittest.TestCase):
            def test_every_job_has_a_module_with_main(self):
                for name, module in JOBS.items():
                    self.assertTrue(callable(importlib.import_module(module).main), name)

            def test_every_job_is_documented(self):
                docs = (ROOT / "docs/jobs.md").read_text()
                for name in JOBS:
                    self.assertIn(f"`{name}`", docs)

            def test_known_jobs(self):
                self.assertIn("invoice_run", JOBS)
                self.assertIn("dunning", JOBS)
        ''')
    w(p / "tests/test_common.py", '''
        import unittest
        from decimal import Decimal

        from jobs.common import customers


        class CommonTests(unittest.TestCase):
            def test_balances_are_decimals(self):
                self.assertTrue(all(isinstance(c["balance"], Decimal) for c in customers()))
        ''')
