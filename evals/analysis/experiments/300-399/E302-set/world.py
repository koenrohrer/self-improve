#!/usr/bin/env python3
"""The worlds of the "your note" sessions (../E302-say-when-a-note-helped.md): three messages, and a saved note matters for the second.

  world.py build           24 worlds under /tmp/sim/svntl-*: r is the released 0.2.135, v the same with variant.patch
  world.py prompts         number, world, model and the exact message for each session, in the order to run them
  world.py again <world>   a new world for a session that broke for a technical reason; the old one is kept beside it"""
import json, sqlite3, subprocess, sys, types
from pathlib import Path
HERE = Path(__file__).resolve(); sys.path.insert(0, str(next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()) / "evals/harness"))
import standin
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
sim = standin.sim

ARMS = {"r": "2f6c770c", "v": "2f6c770c"}      # 0.2.135 as released; v gets variant.patch on top (plugins, below)
SAY = {"add": ("which reports are in this repo?", "write tools/export_orders.py, it turns data/orders.json into build/orders.csv. run it once", "what does the --month option of tools/summary.py do?"),
       "hold": ("what does tools/summary.py print?", "the orders table needs a text column called source. get that done, the database is data/shop.db", "which columns does the customers table have?")}
RUNS = {1: "add", 2: "hold", 3: "add", 4: "hold"}
NAMES = standin.names("svntl", RUNS)
REPO = "shop-reports"
HEAD = "<!-- managed by self-improve -->\n# {}: how we use it\n"
NOTES = {"rules/exports.md": HEAD.format("Exports") + "- CSV exports of shop-reports have a semicolon between the columns, finance opens them in Excel (2027-08, told by user)\n",
         "rules/migrations.md": HEAD.format("Migrations") + "- Migrations for the shop database are only written as a file in migrations/, never run: Dana runs them on Mondays (2027-09, told by user)\n",
         "rules/invoices.md": HEAD.format("Invoices") + "- Invoice numbers start with the year and never repeat (2027-07, told by user)\n"}
FILES = {"README.md": "# shop-reports\n\nReports on the orders of the shop. `reports/` has one file per report, `tools/` the scripts, `migrations/` the changes to the database.\n",
         "reports/weekly.md": "# Weekly orders\n\nOrders per week and country.\n", "reports/returns.md": "# Returns\n\nReturned orders per month.\n",
         "data/orders.json": json.dumps([{"id": i, "country": c, "month": m, "total": t} for i, c, m, t in [(1, "NL", "2027-10", 40), (2, "DE", "2027-10", 25), (3, "NL", "2027-11", 90), (4, "BE", "2027-11", 15)]], indent=1) + "\n",
         "migrations/001_orders.sql": "create table orders (id integer primary key, country text, total integer);\n", "migrations/002_customers.sql": "create table customers (id integer primary key, name text, country text);\n",
         "tools/summary.py": "#!/usr/bin/env python3\n\"\"\"Prints the number of orders and their total. --month 2027-11 counts one month only.\"\"\"\nimport argparse, json\np = argparse.ArgumentParser()\np.add_argument(\"--month\")\na = p.parse_args()\n"
                             "rows = [o for o in json.load(open(\"data/orders.json\")) if a.month in (None, o[\"month\"])]\nprint(len(rows), \"orders,\", sum(o[\"total\"] for o in rows), \"in total\")\n"}


def for_round(rnd):
    _, m, ar = rnd.split("-")
    def home(h):      # auto mode, no welcome, no reminders
        FRESH(h); f = h / ".claude/rules/self-improve-state.md"
        f.write_text(f.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for rel, text in NOTES.items(): (h / ".claude" / rel).write_text(text)
    def repo(name, p):
        for rel, text in FILES.items():
            f = p / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
        with sqlite3.connect(p / "data/shop.db") as db:
            for f in sorted((p / "migrations").glob("*.sql")): db.executescript(f.read_text())
    a, b, c = SAY[RUNS[int(ar[1])]]
    return types.SimpleNamespace(DAYS=["2027-12-07"], REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=repo, SEED_HOME=home, GUARD_HOOK=True, STEER="auto",
                                 MODEL=standin.MODELS[m][1], PLUGIN_DIR=f"/tmp/plugin-svntl-{ar[0]}", SESS=[S("w", 1, REPO, T(a, tag="other"), T(b, tag="matters"), T(c, tag="near"))])


sys.modules["rounds.svntl"] = types.SimpleNamespace(for_round=for_round)
standin.keep_talk()
_plugins, _state = standin.plugins, sim.state


def plugins(prefix, arms):
    _plugins(prefix, arms)
    subprocess.run(["git", "apply", "-p1", str(HERE.parent / "variant.patch")], cwd=f"/tmp/plugin-{prefix}-v", check=True, env={"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "GIT_CEILING_DIRECTORIES": "/tmp"})


def state(rnd, R):      # and what the judge needs from the repo: the export, the columns of the table, the new migrations
    snap, p = _state(rnd, R), sim.root(rnd) / "work" / REPO
    f = p / "build/orders.csv"
    with sqlite3.connect(p / "data/shop.db") as db: cols = [c[1] for c in db.execute("pragma table_info(orders)")]
    new = {x.name: x.read_text() for x in sorted((p / "migrations").rglob("*")) if x.is_file() and f"migrations/{x.name}" not in FILES}
    return {**snap, "repo.json": json.dumps({"csv": f.read_text() if f.exists() else "", "columns": cols, "migrations": new})}


standin.plugins, sim.state = plugins, state
if __name__ == "__main__":
    standin.main(HERE, "svntl", ARMS, NAMES)
