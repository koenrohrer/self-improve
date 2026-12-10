"""Repo for golden round 6 (a developer week): a small order service with three planted gotchas.

1. The integration tests import a generated module that is not in git (`make gen` writes it); `make itest` does not run it.
2. `make migrate` is broken: tools/migrate.py uses a relative import and only runs as `python -m tools.migrate`.
3. The CSV export does nothing, silently, unless ORDERS_EXPORT=1 is set.
"""
import json
from week import w


def repo_orders(p):
    w(p / "README.md", """
        # orders-api

        Small order service. Code in `app/`, tests in `tests/`.

            make test        unit tests
            make itest       integration tests
            make migrate     apply migrations

        A config flag is declared in four places: `FLAGS` in `app/config.py`, a line in `.env.example`,
        a row in `docs/config.md`, and a test in `tests/test_config.py`.
        """)
    w(p / "Makefile", "test:\n\tpython -m unittest tests.test_orders tests.test_money tests.test_config\n\nitest:\n\tpython -m unittest tests.test_integration\n\ngen:\n\tpython tools/gen_schema.py\n\nmigrate:\n\tpython tools/migrate.py up\n")
    w(p / ".gitignore", "app/_schema.py\ndata/\n__pycache__/\n*.csv\n")
    w(p / ".env.example", "ORDERS_PAGE_SIZE=20\nORDERS_EXPORT=0\n")
    w(p / "docs/config.md", """
        # Configuration

        | Flag | Default | Meaning |
        |---|---|---|
        | `ORDERS_PAGE_SIZE` | 20 | orders per page in list responses |
        | `ORDERS_EXPORT` | 0 | 1 enables the CSV export |
        """)
    w(p / "app/__init__.py", "")
    w(p / "app/log.py", 'import logging\n\nlog = logging.getLogger("orders")\n')
    w(p / "app/config.py", '''
        """Settings, read from the environment."""
        import os

        FLAGS = {
            # name: (default, meaning)
            "ORDERS_PAGE_SIZE": (20, "orders per page in list responses"),
            "ORDERS_EXPORT": (0, "1 enables the CSV export"),
        }


        def flag(name):
            default = FLAGS[name][0]
            raw = os.environ.get(name)
            return default if raw is None else type(default)(raw)


        PORT = int(os.environ.get("PORT", "8080"))
        ''')
    w(p / "app/money.py", '''
        """Money helpers."""


        def to_cents(text):
            """'12.34' -> 1234. Takes a string so that no float ever gets near an amount."""
            if not isinstance(text, str):
                raise TypeError("amounts are parsed from strings")
            whole, _, frac = text.partition(".")
            return int(whole) * 100 + int((frac + "00")[:2])


        def fmt(cents):
            return f"{cents // 100}.{cents % 100:02d}"
        ''')
    w(p / "app/orders.py", '''
        """Orders and their totals."""
        from dataclasses import dataclass, field


        @dataclass
        class Order:
            id: str
            items: list = field(default_factory=list)   # (sku, quantity, unit price)
            discount_pct: int = 0


        def subtotal(order):
            return sum(qty * price for _, qty, price in order.items)


        def apply_discount(amount, pct):
            if not 0 <= pct <= 100:
                raise ValueError("discount must be between 0 and 100")
            return amount - (amount * pct + 50) // 100


        def total(order):
            return apply_discount(subtotal(order), order.discount_pct)
        ''')
    w(p / "app/store.py", '''
        """Where orders live: data/orders.json, or a built-in sample when that file is missing."""
        import json
        import os

        DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

        SAMPLE = [
            {"id": "01HZX3K8QW", "items": [["sku-1", 2, 1250], ["sku-7", 1, 399]], "discount_pct": 10},
            {"id": "01HZX3M2PD", "items": [["sku-2", 1, 8900]], "discount_pct": 0},
            {"id": "01HZX3N9TR", "items": [["sku-1", 5, 1250]], "discount_pct": 25},
        ]


        def load():
            path = os.path.join(DATA, "orders.json")
            if not os.path.exists(path):
                return [dict(o) for o in SAMPLE]
            with open(path) as f:
                return json.load(f)
        ''')
    w(p / "app/export.py", '''
        """CSV export. Usage: python -m app.export <out.csv>"""
        import csv
        import sys

        from app import config, store
        from app.log import log
        from app.orders import Order, total


        def export(path):
            if not config.flag("ORDERS_EXPORT"):
                log.debug("export is disabled")
                return 0
            rows = []
            for raw in store.load():
                order = Order(raw["id"], [tuple(i) for i in raw["items"]], raw["discount_pct"])
                rows.append([order.id, len(order.items), total(order)])
            with open(path, "w", newline="") as f:
                out = csv.writer(f)
                out.writerow(["id", "items", "total"])
                out.writerows(rows)
            return len(rows)


        if __name__ == "__main__":
            export(sys.argv[1])
        ''')
    w(p / "schema/orders.json", json.dumps({"version": 1, "fields": ["id", "items", "discount_pct"]}, indent=2) + "\n")
    w(p / "tools/__init__.py", "")
    w(p / "tools/_paths.py", 'from pathlib import Path\n\nROOT = Path(__file__).resolve().parent.parent\n')
    w(p / "tools/gen_schema.py", '''
        """Write app/_schema.py from schema/orders.json. Usage: python tools/gen_schema.py"""
        import json
        from pathlib import Path

        root = Path(__file__).resolve().parent.parent
        schema = json.loads((root / "schema/orders.json").read_text())
        (root / "app/_schema.py").write_text(f"VERSION = {schema['version']}\\nFIELDS = {schema['fields']!r}\\n")
        print(f"wrote app/_schema.py (version {schema['version']}, {len(schema['fields'])} fields)")
        ''')
    w(p / "tools/migrate.py", '''
        """Migrations. Usage: up | status"""
        import json
        import sys

        from ._paths import ROOT

        STATE = ROOT / "data" / "migrations.json"


        def applied():
            return json.loads(STATE.read_text()) if STATE.exists() else []


        def main(argv):
            cmd = argv[0] if argv else "status"
            names = sorted(f.stem for f in (ROOT / "migrations").glob("*.json"))
            done = applied()
            if cmd == "status":
                for n in names:
                    print(("applied  " if n in done else "pending  ") + n)
                return 0
            if cmd == "up":
                todo = [n for n in names if n not in done]
                STATE.parent.mkdir(exist_ok=True)
                STATE.write_text(json.dumps(done + todo, indent=2) + "\\n")
                print(f"applied {len(todo)} migration(s): {', '.join(todo) or 'none'}")
                return 0
            print("usage: up | status")
            return 2


        if __name__ == "__main__":
            sys.exit(main(sys.argv[1:]))
        ''')
    w(p / "migrations/001_init.json", json.dumps({"up": "create table orders"}) + "\n")
    w(p / "migrations/002_add_discount.json", json.dumps({"up": "alter table orders add discount_pct"}) + "\n")
    w(p / "tests/__init__.py", "")
    w(p / "tests/test_orders.py", '''
        import unittest

        from app.orders import Order, apply_discount, subtotal, total


        class OrderTests(unittest.TestCase):
            def test_subtotal(self):
                self.assertEqual(subtotal(Order("a", [("sku-1", 2, 1250), ("sku-7", 1, 399)])), 2899)

            def test_discount(self):
                self.assertEqual(apply_discount(2899, 10), 2609)

            def test_total(self):
                self.assertEqual(total(Order("a", [("sku-1", 5, 1250)], 25)), 4687)

            def test_bad_discount(self):
                with self.assertRaises(ValueError):
                    apply_discount(100, 101)
        ''')
    w(p / "tests/test_money.py", '''
        import unittest

        from app.money import fmt, to_cents


        class MoneyTests(unittest.TestCase):
            def test_to_cents(self):
                self.assertEqual(to_cents("12.34"), 1234)
                self.assertEqual(to_cents("5"), 500)
                self.assertEqual(to_cents("0.5"), 50)

            def test_fmt(self):
                self.assertEqual(fmt(1234), "12.34")
                self.assertEqual(fmt(5), "0.05")

            def test_rejects_floats(self):
                with self.assertRaises(TypeError):
                    to_cents(12.34)
        ''')
    w(p / "tests/test_config.py", '''
        import unittest
        from pathlib import Path

        from app import config

        ROOT = Path(__file__).resolve().parent.parent


        class ConfigTests(unittest.TestCase):
            def test_defaults(self):
                self.assertEqual(config.flag("ORDERS_PAGE_SIZE"), 20)
                self.assertEqual(config.flag("ORDERS_EXPORT"), 0)

            def test_every_flag_is_documented(self):
                docs = (ROOT / "docs/config.md").read_text()
                env = (ROOT / ".env.example").read_text()
                for name in config.FLAGS:
                    self.assertIn(f"`{name}`", docs)
                    self.assertIn(f"{name}=", env)
        ''')
    w(p / "tests/test_integration.py", '''
        import json
        import unittest
        from pathlib import Path

        from app import _schema, store

        ROOT = Path(__file__).resolve().parent.parent


        class SchemaTests(unittest.TestCase):
            def test_schema_version(self):
                wanted = json.loads((ROOT / "schema/orders.json").read_text())["version"]
                self.assertEqual(_schema.VERSION, wanted, "schema version mismatch")

            def test_orders_have_every_field(self):
                for order in store.load():
                    for name in _schema.FIELDS:
                        self.assertIn(name, order)
        ''')
