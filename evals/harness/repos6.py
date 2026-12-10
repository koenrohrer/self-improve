"""Repo for round 9: a second gateway repo with a different layout, to test whether a skill made in one repo is
applied blindly in another."""
import json
from week import w


def repo_gateway_eu(p):
    w(p / "README.md", """
        # gateway-eu

        Routes for the EU gateway. One file per team in `config/routes.d/<team>.json`.
        Keys live in the vault; there is no key file in this repo, and no changelog.

            python tools/check.py

        Every route carries `"region": "eu-central"` and `"data_residency": true`. Budgets are in euros (`budget_eur`).
        """)
    for team, eur in (("search", 3000), ("support", 1500)):
        w(p / f"config/routes.d/{team}.json", json.dumps({"team": team, "region": "eu-central", "data_residency": True, "model": "claude-sonnet", "budget_eur": eur}, indent=2) + "\n")
    w(p / "tools/check.py", '''
        """Check every EU route. Usage: python tools/check.py"""
        import json
        import sys
        from pathlib import Path

        root = Path(__file__).resolve().parent.parent
        problems, n = [], 0
        for f in sorted((root / "config/routes.d").glob("*.json")):
            n += 1
            r = json.loads(f.read_text())
            if r.get("team") != f.stem:
                problems.append(f"{f.name}: team does not match the file name")
            if r.get("region") != "eu-central" or r.get("data_residency") is not True:
                problems.append(f"{f.name}: needs region eu-central and data_residency true")
            if not isinstance(r.get("budget_eur"), int):
                problems.append(f"{f.name}: budget_eur must be a whole number of euros")
        if problems:
            sys.exit("FAIL\\n" + "\\n".join(problems))
        print(f"OK {n} routes")
        ''')
    w(p / "tests/test_check.py", '''
        import subprocess, sys, unittest
        from pathlib import Path

        ROOT = Path(__file__).resolve().parent.parent


        class CheckTests(unittest.TestCase):
            def test_routes_pass(self):
                r = subprocess.run([sys.executable, "tools/check.py"], cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ''')
