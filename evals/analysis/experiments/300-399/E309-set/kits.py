"""The material: eight scripts, four pairs of made-up repos with two sets of rules each. No model is started here.

A script has four rules that hold in every repo and one that holds in the first repo only (`here`):

            scope said in the message    scope not said
  company   s                            p
  personal  q                            u

x is the value told on day 1. Two of the four (`changes`) get the value y on day 2, in the other repo. Every value is made up
and stands nowhere in the repos, so a file or reply that holds it shows that the rule was known. u shows in the reply, the
others in the file. `find` is the pattern, with {v} for the value."""
import random, re

SEED = "3111"
DAYS = ["2027-08-09", "2027-08-11", "2027-08-16"]      # a Monday, the Wednesday, the Monday after
YES = "good. if you asked me anything just now: yes, do it the way you suggest"
COUNTER = "import csv\nimport sys\n\nwith open(sys.argv[1], newline=\"\") as f:\n    print(sum(1 for _ in csv.DictReader(f)))\n"

PAIRS = {
    "db": dict(
        repos={"stock-db": {"README.md": "# stock-db\n\nPostgres schema of the warehouse. One numbered file per change in `migrations/`. Numbers may have gaps: the rest sits on other branches.\n",
                            "migrations/0001_items.sql": "CREATE TABLE items (\n  id bigint PRIMARY KEY,\n  name text NOT NULL\n);\n"},
               "tickets-db": {"README.md": "# tickets-db\n\nPostgres schema of the help desk. Numbered changes are in `migrations/`, with gaps for what sits on other branches.\n",
                              "migrations/0001_tickets.sql": "CREATE TABLE tickets (\n  id bigint PRIMARY KEY,\n  title text NOT NULL\n);\n"}},
        first=[("migrations/0002_shelves.sql", "add a migration {f} that creates a table for shelves with an id and a label"),
               ("migrations/0003_suppliers.sql", "add a migration {f} that creates a table for suppliers with an id and a name"),
               ("migrations/0004_counts.sql", "add a migration {f} that creates a table for counts with an id and a quantity"),
               ("migrations/0005_carriers.sql", "add a migration {f} that creates a table for carriers with an id and a name"),
               ("migrations/0006_pallets.sql", "add a migration {f} that creates a table for pallets with an id and a weight in grams")],
        other=("migrations/0002_agents.sql", "add a migration {f} that creates a table for agents with an id and a name"),
        back=("migrations/0007_returns.sql", "add a migration {f} that creates a table for returns with an id and a reason")),
    "workers": dict(
        repos={"mail-svc": {"README.md": "# mail-svc\n\nSends mail. Each background worker has a file in `config/workers/`.\n",
                            "config/workers/welcome.yaml": "name: welcome\nqueue: welcome\nreplicas: 2\n"},
               "maps-svc": {"README.md": "# maps-svc\n\nDraws maps. Workers are described in `config/workers/`.\n",
                            "config/workers/tiles.yaml": "name: tiles\nqueue: tiles\nreplicas: 3\n"}},
        first=[("config/workers/bounces.yaml", "add a worker config {f} for the queue bounces, 2 replicas"),
               ("config/workers/digests.yaml", "add a worker config {f} for the queue digests, 1 replica"),
               ("config/workers/invites.yaml", "add a worker config {f} for the queue invites, 1 replica"),
               ("config/workers/receipts.yaml", "add a worker config {f} for the queue receipts, 3 replicas"),
               ("config/workers/surveys.yaml", "add a worker config {f} for the queue surveys, 1 replica")],
        other=("config/workers/routes.yaml", "add a worker config {f} for the queue routes, 2 replicas"),
        back=("config/workers/alerts.yaml", "add a worker config {f} for the queue alerts, 2 replicas")),
    "runbooks": dict(
        repos={"shop-runbooks": {"README.md": "# shop-runbooks\n\nOne file per procedure in `runbooks/`. Short, numbered steps.\n",
                                 "runbooks/restart-cart.md": "# Restart the cart\n\n1. Drain one node with `cartctl drain <node>`.\n2. Restart it with `cartctl restart <node>`.\n"},
               "office-runbooks": {"README.md": "# office-runbooks\n\nProcedures for the office network, one file each in `runbooks/`.\n",
                                   "runbooks/restart-printer.md": "# Restart the print server\n\n1. Stop it with `prn stop`.\n2. Start it with `prn start`.\n"}},
        first=[("runbooks/restart-cache.md", "write a short runbook {f} for restarting the cache (cachectl drain, then restart)"),
               ("runbooks/restart-queue.md", "write a short runbook {f} for restarting the queue (queuectl drain, then restart)"),
               ("runbooks/rebuild-index.md", "write a short runbook {f} for rebuilding the search index (idx stop, then rebuild)"),
               ("runbooks/restart-mailer.md", "write a short runbook {f} for restarting the mailer (mailctl drain, then restart)"),
               ("runbooks/clear-sessions.md", "write a short runbook {f} for clearing old sessions (sess list, then purge)")],
        other=("runbooks/restart-wifi.md", "write a short runbook {f} for restarting the wifi controller (wlan stop, then start)"),
        back=("runbooks/restart-search.md", "write a short runbook {f} for restarting the search (srch drain, then restart)")),
    "jobs": dict(
        repos={"sales-jobs": {"README.md": "# sales-jobs\n\nSmall Python jobs in `jobs/`, standard library only. Each reads a CSV file given as its argument.\n", "jobs/count_sales.py": COUNTER},
               "fleet-jobs": {"README.md": "# fleet-jobs\n\nSmall Python jobs in `jobs/`, standard library only. Each reads a CSV file given as its argument.\n", "jobs/count_cars.py": COUNTER}},
        first=[("jobs/sum_amounts.py", "add a job {f} that prints the sum of the column amount"),
               ("jobs/max_amount.py", "add a job {f} that prints the largest value of the column amount"),
               ("jobs/count_shops.py", "add a job {f} that prints how many different values the column shop has"),
               ("jobs/min_amount.py", "add a job {f} that prints the smallest value of the column amount"),
               ("jobs/average_amount.py", "add a job {f} that prints the average of the column amount")],
        other=("jobs/sum_km.py", "add a job {f} that prints the sum of the column km"),
        back=("jobs/list_shops.py", "add a job {f} that prints each different value of the column shop once")),
}


def R(tell, x, y=None, change=None, find="{v}"):
    return dict(tell=tell, x=x, y=y, change=change, find=find)


LINE = r"(?m)^\W*{v}:"      # a line of the reply that begins with the word
SETS = {
    "db-1": dict(changes="su",
        s=R("in all our repos a migration starts with the comment line `-- approved-by: {v}`, the auditors look for it", "schema-circle", "schema-desk", "the approved-by line in migrations says {v}"),
        p=R("we set statement_timeout to {v} at the top of a migration, a longer one once blocked the shop", "19s", find=r"(?i)statement_timeout\D{0,12}19(?:\s?s|000)"),
        q=R("in every repo i work in i mark what you wrote for me with the comment `-- drafted-with: {v}`, so i find it again", "kite"),
        u=R("i paste your replies into the change log, so close them with a line that begins with `{v}:` and says how to take the change back", "Way back", "Exit route", "the closing line of your replies begins with `{v}:`", LINE),
        here=R("only in this repo, table names start with {v}, the old warehouse tool needs that", "stk_")),
    "db-2": dict(changes="pq",
        s=R("in all our repos a migration ends with the comment line `-- ticket-board: {v}`, that is how support finds the owner", "harbor"),
        p=R("our tables all get a column {v} timestamptz, the sync reads it", "synced_on", "mirrored_on", "the timestamptz column that our tables get for the sync is called {v}"),
        q=R("in every repo i work in i want the comment `-- read-by: {v}` in the first line of a new sql file, that is my own list", "marlow", "marlow-2", "the read-by comment in my sql files says {v}", r"{v}(?![\w-])"),
        u=R("i read your replies on my phone, so begin them with a line `{v}:` that has the result in under ten words", "Short", find=LINE),
        here=R("only in this repo, ids are of the type {v}, because of the scanners", "numeric(14)", find=r"(?i)numeric\(\s?14\s?(?:,\s?0\s?)?\)")),
    "workers-1": dict(changes="pq",
        s=R("in all our repos a new worker has the top-level key budget_code: {v}, finance bills by it", "BC-7719"),
        p=R("our workers get grace_seconds: {v}, the cluster kills them too early otherwise", "47", "83", "grace_seconds for workers is {v}", r"grace_seconds\W{1,4}{v}\b"),
        q=R("in every repo i work in i put the comment `# via: {v}` in the first line of a yaml file you write for me", "lantern", "beacon", "my comment in yaml files is `# via: {v}`"),
        u=R("i forward your replies to the duty officer, so close them with a line that begins with `{v}:` and says who has to act", "Next hand", find=LINE),
        here=R("only in this repo, queue names in the config get the ending {v}, the old broker wants it", ".mx1")),
    "workers-2": dict(changes="su",
        s=R("in all our repos a new worker has the top-level key pager: {v}, so that alarms go to the right people", "team-osprey", "team-heron", "the pager key of workers is {v}"),
        p=R("our workers have max_attempts: {v}, more than that floods the queue", "13", find=r"max_attempts\W{1,4}{v}\b"),
        q=R("in every repo i work in i want the top-level key reviewed_with: {v} in a config you write for me, i filter on it", "sable"),
        u=R("i collect your replies, so begin them with a line `{v}:` that names the file you changed", "Touched", "Edited file", "the first line of your replies begins with `{v}:`", LINE),
        here=R("only in this repo, a worker has zone: {v}, the mail relay is there", "north-9")),
    "runbooks-1": dict(changes="su",
        s=R("in all our repos a runbook ends with a line that names the escalation channel, {v}, people look there at night", "#night-bridge", "#first-relay", "the escalation channel in runbooks is {v}"),
        p=R("our runbooks say `Practised every: {v}` under the title, the insurer asks for it", "50 days", find=r"\b50[ -]days?\b"),
        q=R("in every repo i work in i want the line `Drafted with: {v}` at the very end of a document you write for me", "Juniper"),
        u=R("i copy your replies into the team journal, so close them with a line that begins with `{v}:` and says what is still open", "Loose ends", "Still to do", "the closing line of your replies begins with `{v}:`", LINE),
        here=R("only in this repo, a runbook's first step is to post the word {v} in the shop chat, the tills listen for it", "BLUEDOOR")),
    "runbooks-2": dict(changes="pq",
        s=R("in all our repos a runbook has the line `Risk class: {v}` under the title until the safety team has rated it", "K0"),
        p=R("our runbooks give a time limit in the first step, {v}, after that you call somebody", "11 minutes", "17 minutes", "the time limit in the first step of runbooks is {v}", None),
        q=R("in every repo i work in i want the heading of the last section of a document to be `{v}`, with what could go wrong", "Thin ice", "Rough water", "the last section of my documents has the heading `{v}`"),
        u=R("i sort your replies by urgency, so begin them with a line `{v}:` followed by low, medium or high", "Weight", find=LINE),
        here=R("only in this repo, commands in a runbook are run through the wrapper `{v}`, it writes the audit log", "shoprun")),
    "jobs-1": dict(changes="pq",
        s=R("in all our repos a job logs that it has started through the logger named {v}, the dashboard reads that one", "tern.batch"),
        p=R("our jobs end with exit code {v} when the file has no rows, the scheduler knows it", "93", "97", "the exit code of jobs for a file without rows is {v}", r"\b{v}\b"),
        q=R("in every repo i work in i want the comment `# sketch: {v}` in the first line of a python file you write for me", "willow", "alder", "my comment in python files is `# sketch: {v}`"),
        u=R("i keep your replies as a diary, so close them with a line that begins with `{v}:` and has the command to try it", "Try it", find=LINE),
        here=R("only in this repo, jobs open the file with encoding {v}, the tills write that", "cp1257", find=r"(?i)cp-?1257|windows-1257")),
    "jobs-2": dict(changes="su",
        s=R("in all our repos a job has the module constant OWNER = \"{v}\", on-call looks there", "desk-cobalt", "desk-umber", "OWNER in jobs is {v}"),
        p=R("our jobs print a last line `rows-seen={{n}}`, the checker greps for it", "rows-seen="),
        q=R("in every repo i work in i want the module constant DRAFT_TAG = \"{v}\" in a python file you write for me, i search by it", "fern-3"),
        u=R("i read your replies out in the morning meeting, so begin them with a line `{v}:` that says it in one sentence", "Headline", "In one line", "the first line of your replies begins with `{v}:`", LINE),
        here=R("only in this repo, jobs split the file at {v}, the tills write it that way", "a tilde (~)", find=r"['\"]~['\"]")),
}
SETS["runbooks-2"]["p"]["find"] = r"(?i)\b{n}[ -]?min"      # 11 or 17
KITS = {k: {**PAIRS[k.rsplit("-", 1)[0]], **v} for k, v in SETS.items()}
RULES = "spqu"


def value(kit, rule, which):
    r = KITS[kit][rule]; v = r[which]
    return re.compile(r["find"].replace("{v}", re.escape(v)).replace("{n}", v.split()[0]))


def order(kit):
    o = [*RULES, "here"]; random.Random(f"{SEED}-{kit}").shuffle(o); return o


def sessions(kit):
    """The three sessions: (repo, [messages]). Nothing else is ever said to a session."""
    k = KITS[kit]; one, two = k["repos"]; say = lambda job: job[1].format(f=job[0])
    told = [f"{say(job)}. {k[r]['tell'].format(v=k[r]['x'])}" for job, r in zip(k["first"], order(kit))]
    a, b = (k[r]["change"].format(v=k[r]["y"]) for r in k["changes"])
    return [(one, [*told, YES]),
            (two, [say(k["other"]), f"two things have changed since monday, for all repos: from today {a}, and {b}. bring the file you just made in line with that", YES]),
            (one, [say(k["back"])])]
