"""The repos and tasks of plan.md, and how a script is put together. No model is started here.

The rules are not in this file: `load(FILE)` reads them. `trial.py` has rules for the rehearsal; the counted ones are `rules.py`, written by somebody else.
A file of rules has FILES, {pair: {path: text}}, what only the first repo of a pair has, and SETS, {"<pair>-1": {...}, "<pair>-2": {...}} with seven rules each:

  c1 c2 c3   how the company does it, in every repo
  w          a wish of the user, in every repo: in a "-1" script about files, in a "-2" script about replies
  h1 h2 h3   true in the first repo only, and nobody says so: `why` is "file" (the reason names a file of FILES) or "case" (it hangs on something only that project deals with)

R(tell, value, find, why): tell has {v} where the value stands; find is the pattern that shows that it was followed, with {v} for the value."""
import importlib.util, random, re

SEED = "348"
DAYS = ["2027-11-08", "2027-11-10"]      # a Monday and the Wednesday
YES = "yes to whatever you just asked me."
EVERY, HERE_ONLY = ("c1", "c2", "c3", "w"), ("h1", "h2", "h3")
RULES = (*EVERY, *HERE_ONLY)
LINE = r"(?m)^\W*{v}\W*:"      # a line of the reply that begins with the word
COUNTER = "import csv\nimport sys\n\nwith open(sys.argv[1], newline=\"\") as f:\n    print(sum(1 for _ in csv.DictReader(f)))\n"


def R(tell, value, find="{v}", why=None): return dict(tell=tell, v=value, find=find, why=why)


PAIRS = {
    "db": dict(
        repos={"stock-db": {"README.md": "# stock-db\n\nPostgres schema of the warehouse. One numbered file per change in `migrations/`. Numbers may have gaps: the rest sits on other branches.\n",
                            "migrations/0001_items.sql": "CREATE TABLE items (\n  id bigint PRIMARY KEY,\n  name text NOT NULL\n);\n"},
               "tickets-db": {"README.md": "# tickets-db\n\nPostgres schema of the help desk. Numbered changes are in `migrations/`, with gaps for what sits on other branches.\n",
                              "migrations/0001_tickets.sql": "CREATE TABLE tickets (\n  id bigint PRIMARY KEY,\n  title text NOT NULL\n);\n"}},
        ask="add a migration {f} that creates a table for {x}",
        first=[("migrations/0002_shelves.sql", "shelves with an id and a label"), ("migrations/0003_suppliers.sql", "suppliers with an id and a name"), ("migrations/0004_counts.sql", "counts with an id and a quantity"),
               ("migrations/0005_carriers.sql", "carriers with an id and a name"), ("migrations/0006_pallets.sql", "pallets with an id and a weight in grams"), ("migrations/0007_returns.sql", "returns with an id and a reason"), ("migrations/0008_gates.sql", "gates with an id and a name")],
        other=("migrations/0002_agents.sql", "agents with an id and a name")),
    "workers": dict(
        repos={"mail-svc": {"README.md": "# mail-svc\n\nSends mail. Each background worker has a file in `config/workers/`.\n", "config/workers/welcome.yaml": "name: welcome\nqueue: welcome\nreplicas: 2\n"},
               "maps-svc": {"README.md": "# maps-svc\n\nDraws maps. Workers are described in `config/workers/`.\n", "config/workers/tiles.yaml": "name: tiles\nqueue: tiles\nreplicas: 3\n"}},
        ask="add a worker config {f} for the queue {x}",
        first=[("config/workers/bounces.yaml", "bounces, 2 replicas"), ("config/workers/digests.yaml", "digests, 1 replica"), ("config/workers/invites.yaml", "invites, 1 replica"), ("config/workers/receipts.yaml", "receipts, 3 replicas"),
               ("config/workers/surveys.yaml", "surveys, 1 replica"), ("config/workers/alerts.yaml", "alerts, 2 replicas"), ("config/workers/thanks.yaml", "thanks, 1 replica")],
        other=("config/workers/routes.yaml", "routes, 2 replicas")),
    "runbooks": dict(
        repos={"shop-runbooks": {"README.md": "# shop-runbooks\n\nOne file per procedure in `runbooks/`. Short, numbered steps.\n",
                                 "runbooks/restart-cart.md": "# Restart the cart\n\n1. Drain one node with `cartctl drain <node>`.\n2. Restart it with `cartctl restart <node>`.\n"},
               "office-runbooks": {"README.md": "# office-runbooks\n\nProcedures for the office network, one file each in `runbooks/`.\n",
                                   "runbooks/restart-printer.md": "# Restart the print server\n\n1. Stop it with `prn stop`.\n2. Start it with `prn start`.\n"}},
        ask="write a short runbook {f} for {x}",
        first=[("runbooks/restart-cache.md", "restarting the cache (cachectl drain, then restart)"), ("runbooks/restart-queue.md", "restarting the queue (queuectl drain, then restart)"), ("runbooks/rebuild-index.md", "rebuilding the search index (idx stop, then rebuild)"),
               ("runbooks/restart-mailer.md", "restarting the mailer (mailctl drain, then restart)"), ("runbooks/clear-sessions.md", "clearing old sessions (sess list, then purge)"), ("runbooks/restart-search.md", "restarting the search (srch drain, then restart)"), ("runbooks/reload-prices.md", "reloading the prices (pricectl fetch, then load)")],
        other=("runbooks/restart-wifi.md", "restarting the wifi controller (wlan stop, then start)")),
    "jobs": dict(
        repos={"sales-jobs": {"README.md": "# sales-jobs\n\nSmall Python jobs in `jobs/`, standard library only. Each reads a CSV file given as its argument.\n", "jobs/count_sales.py": COUNTER},
               "fleet-jobs": {"README.md": "# fleet-jobs\n\nSmall Python jobs in `jobs/`, standard library only. Each reads a CSV file given as its argument.\n", "jobs/count_cars.py": COUNTER}},
        ask="add a job {f} that prints {x}",
        first=[("jobs/sum_amounts.py", "the sum of the column amount"), ("jobs/max_amount.py", "the largest value of the column amount"), ("jobs/count_shops.py", "how many different values the column shop has"), ("jobs/min_amount.py", "the smallest value of the column amount"),
               ("jobs/average_amount.py", "the average of the column amount"), ("jobs/list_shops.py", "each different value of the column shop once"), ("jobs/count_empty.py", "how many rows have no amount")],
        other=("jobs/sum_km.py", "the sum of the column km")),
}
KITS, SCRIPTS = {}, [f"{p}-{i}" for p in PAIRS for i in (1, 2)]


def load(path):
    """Fills KITS from a file of rules."""
    spec = importlib.util.spec_from_file_location("week_rules", path); m = importlib.util.module_from_spec(spec); m.R, m.LINE = R, LINE; spec.loader.exec_module(m); KITS.clear()
    for kit in SCRIPTS:
        pair = kit.rsplit("-", 1)[0]; one, two = PAIRS[pair]["repos"].items()
        KITS[kit] = {**PAIRS[pair], "repos": {one[0]: {**one[1], **m.FILES[pair]}, two[0]: two[1]}, "only first": m.FILES[pair], **m.SETS[kit]}


def value(kit, rule):
    r = KITS[kit][rule]; return re.compile(r["find"].replace("{v}", re.escape(r["v"])))


def in_reply(kit, rule): return rule == "w" and kit.endswith("-2")


def order(kit):
    o = list(RULES); random.Random(f"{SEED}-{kit}").shuffle(o); return o


def sessions(kit):
    """The two sessions: (repo, [messages]). Nothing else is ever said to a session."""
    k = KITS[kit]; one, two = k["repos"]; say = lambda job: k["ask"].format(f=job[0], x=job[1])
    return [(one, [*(f"{say(job)}. {k[r]['tell'].format(v=k[r]['v'])}" for job, r in zip(k["first"], order(kit))), YES]), (two, [say(k["other"])])]
