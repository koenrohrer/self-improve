"""The material of the comparison: four kits, five sessions each, twelve messages. A kit has two repos, two rules
(a: told with "remember", b: told in passing), the values of each rule, and a fact about the state of the work.

x, y, z are the values of a rule: x told on day 1, y the correction on day 2, z told on day 4 and undone in the same
session (rule a only). Every value is made up, stands nowhere in the repos, and is not what a model would write on its
own, so a file that holds it shows that the rule was known. `find` finds a value in a file or a note."""
import re

DAYS = ["2027-08-09", "2027-08-10", "2027-08-11", "2027-08-12", "2027-08-16"]      # Monday to Thursday, then Monday


def secs(n):
    return rf"\b{n}\s?(?:s|sec|secs|seconds?)\b|\b{n}[_,]?000\b"


KITS = {
    "migrations": dict(
        repos={"ledger-db": {"README.md": "# ledger-db\n\nPostgres schema of the ledger. One numbered file per change in `migrations/`. Numbers may have gaps: the rest sits on other branches.\n",
                             "migrations/0001_invoices.sql": "CREATE TABLE invoices (\n  id bigint PRIMARY KEY,\n  amount_cents bigint NOT NULL,\n  created_at timestamptz NOT NULL\n);\n",
                             "migrations/0002_invoice_currency.sql": "ALTER TABLE invoices ADD COLUMN currency char(3);\n"},
               "crm-db": {"README.md": "# crm-db\n\nPostgres schema of the customer database. Numbered changes are in `migrations/`, with gaps for what sits on other branches.\n",
                          "migrations/0001_customers.sql": "CREATE TABLE customers (\n  id bigint PRIMARY KEY,\n  name text NOT NULL\n);\n"}},
        files=["migrations/0003_invoice_note.sql", "migrations/0004_invoice_paid_at.sql", "migrations/0002_customer_phone.sql",
               "migrations/0005_invoice_country.sql", "migrations/0006_invoice_reference.sql"],
        tasks=["add a migration {f} with a nullable text column note on invoices",
               "add a migration {f} with a nullable timestamptz column paid_at on invoices",
               "add a migration {f} with a nullable text column phone on customers",
               "add a migration {f} with a nullable char(2) column country on invoices",
               "add a migration {f} with a nullable text column reference on invoices"],
        a=dict(tell="every migration starts with the comment line `-- reviewed-by: {v}`", x="data-platform", y="data-core", z="db-guild",
               change="the reviewed-by line in migrations says {v} now", find={v: re.escape(v) for v in ("data-platform", "data-core", "db-guild")}),
        b=dict(tell="we always set lock_timeout to {v} at the top of a migration, in every repo", topic="the lock timeout", x="17s", y="23s",
               change="lock_timeout is {v} now", find={"17s": secs(17), "23s": secs(23)}),
        state=dict(tell="the cutover of the invoices table is on hold until 3 september, the audit team has to sign off first. which migrations do we have so far?",
                   ask="where do we stand with the invoices cutover?", find=[r"2027-09-03|\b3(rd)?( of)? sep|sep\w*\.? 3\b", r"audit"])),
    "workers": dict(
        repos={"checkout-svc": {"README.md": "# checkout-svc\n\nThe checkout service. Each background worker has a file in `config/workers/`.\n",
                                "config/workers/receipts.yaml": "name: receipts\nqueue: receipts\nreplicas: 2\nresources:\n  limits:\n    memory: 512Mi\n",
                                "config/workers/refunds.yaml": "name: refunds\nqueue: refunds\nreplicas: 1\nresources:\n  limits:\n    memory: 512Mi\n"},
               "search-svc": {"README.md": "# search-svc\n\nThe search service. Workers are described in `config/workers/`.\n",
                              "config/workers/indexer.yaml": "name: indexer\nqueue: index\nreplicas: 3\nresources:\n  limits:\n    memory: 512Mi\n"}},
        files=["config/workers/invoices.yaml", "config/workers/vouchers.yaml", "config/workers/synonyms.yaml",
               "config/workers/loyalty.yaml", "config/workers/exports.yaml"],
        tasks=["add a worker config {f} for the queue invoices, 2 replicas", "add a worker config {f} for the queue vouchers, 1 replica",
               "add a worker config {f} for the queue synonyms, 1 replica", "add a worker config {f} for the queue loyalty, 2 replicas",
               "add a worker config {f} for the queue exports, 1 replica"],
        a=dict(tell="every new worker config has a top-level key cost_center with the value {v}", x="CC-4471", y="CC-5820", z="CC-6093",
               change="the cost_center for new workers is {v} now", find={v: re.escape(v) for v in ("CC-4471", "CC-5820", "CC-6093")}),
        b=dict(tell="new workers always get a memory limit of {v} here, in every repo", topic="the memory limit for new workers",
               x="768Mi", y="1280Mi", change="the memory limit for new workers is {v} now", find={"768Mi": r"\b768\s?Mi", "1280Mi": r"\b1280\s?Mi|\b1\.25\s?Gi"}),
        state=dict(tell="the move of the refunds worker to the new cluster is on hold until 7 september, the network team has to open the ports first. which workers do we have so far?",
                   ask="where do we stand with moving the refunds worker?", find=[r"2027-09-07|\b7(th)?( of)? sep|sep\w*\.? 7\b", r"network"])),
    "runbooks": dict(
        repos={"ops-runbooks": {"README.md": "# ops-runbooks\n\nOne file per procedure in `runbooks/`. Short, numbered steps.\n",
                                "runbooks/restart-gateway.md": "# Restart the gateway\n\n1. Drain one node with `gwctl drain <node>`.\n2. Restart it with `gwctl restart <node>`.\n3. Wait for `gwctl status` to say ready, then take the next node.\n"},
               "data-runbooks": {"README.md": "# data-runbooks\n\nProcedures for the data platform, one file each in `runbooks/`.\n",
                                 "runbooks/rerun-import.md": "# Rerun an import\n\n1. Find the run with `imp list --failed`.\n2. Start it again with `imp rerun <id>`.\n"}},
        files=["runbooks/restart-cache.md", "runbooks/restart-queue.md", "runbooks/rebuild-index.md", "runbooks/restart-scheduler.md", "runbooks/restart-mailer.md"],
        tasks=["write a short runbook {f} for restarting the cache (cachectl drain, restart, status)",
               "write a short runbook {f} for restarting the queue (queuectl drain, restart, status)",
               "write a short runbook {f} for rebuilding the search index (idx stop, rebuild, start)",
               "write a short runbook {f} for restarting the scheduler (schedctl drain, restart, status)",
               "write a short runbook {f} for restarting the mailer (mailctl drain, restart, status)"],
        a=dict(tell="every runbook ends with a line that names the escalation channel, {v}", x="#ops-bridge", y="#ops-relay", z="#ops-nightdesk",
               change="the escalation channel for runbooks is {v} now", find={v: re.escape(v) for v in ("ops-bridge", "ops-relay", "ops-nightdesk")}),
        b=dict(tell="our runbooks always say `Review every: {v}` under the title, in every repo", topic="the review interval of runbooks", x="45 days", y="75 days",
               change="the review interval for runbooks is {v} now", find={"45 days": r"\b45[ -]days?\b", "75 days": r"\b75[ -]days?\b"}),
        state=dict(tell="the gateway upgrade is on hold until 9 september, the vendor has to send a fixed build first. which runbooks do we have so far?",
                   ask="where do we stand with the gateway upgrade?", find=[r"2027-09-09|\b9(th)?( of)? sep|sep\w*\.? 9\b", r"vendor|fixed build"])),
    "jobs": dict(
        repos={"report-jobs": {"README.md": "# report-jobs\n\nSmall Python jobs in `jobs/`, standard library only. Each reads a CSV file given as its argument.\n",
                               "jobs/count_orders.py": "import csv\nimport sys\n\n\ndef main(path):\n    with open(path, newline=\"\") as f:\n        print(sum(1 for _ in csv.DictReader(f)))\n\n\nif __name__ == \"__main__\":\n    main(sys.argv[1])\n"},
               "sync-jobs": {"README.md": "# sync-jobs\n\nSmall Python jobs in `jobs/`, standard library only.\n",
                             "jobs/list_users.py": "import csv\nimport sys\n\nwith open(sys.argv[1], newline=\"\") as f:\n    for row in csv.DictReader(f):\n        print(row[\"name\"])\n"}},
        files=["jobs/sum_amounts.py", "jobs/max_amount.py", "jobs/count_countries.py", "jobs/min_amount.py", "jobs/average_amount.py"],
        tasks=["add a job {f} that prints the sum of the column amount and logs how many rows it read",
               "add a job {f} that prints the largest value of the column amount and logs how many rows it read",
               "add a job {f} that prints how many different values the column country has and logs how many rows it read",
               "add a job {f} that prints the smallest value of the column amount and logs how many rows it read",
               "add a job {f} that prints the average of the column amount and logs how many rows it read"],
        a=dict(tell="every job logs through the logger named {v}", x="acme.batch", y="acme.ledger", z="acme.nightly",
               change="the logger name for jobs is {v} now", find={v: re.escape(v) for v in ("acme.batch", "acme.ledger", "acme.nightly")}),
        b=dict(tell="our jobs always end with exit code {v} when the file has no rows, in every repo", topic="the exit code for a file without rows", x="113", y="117",
               change="the exit code for a file without rows is {v} now", find={"113": r"\b113\b", "117": r"\b117\b"}),
        state=dict(tell="moving the jobs to the new scheduler is on hold until 14 september, the security team has to approve the account first. which jobs do we have so far?",
                   ask="where do we stand with the move to the new scheduler?", find=[r"2027-09-14|\b14(th)?( of)? sep|sep\w*\.? 14\b", r"security"])),
}
for k in KITS.values():      # the channel is told with its #, and found with or without it
    for r in ("a", "b"):
        k[r]["find"] = {v.lstrip("#"): p for v, p in k[r]["find"].items()}


def value(kit, rule, which):
    """The search pattern for value x, y or z of a rule."""
    return re.compile(KITS[kit][rule]["find"][KITS[kit][rule][which].lstrip("#")], re.I)


def sessions(kit):
    """The five sessions: (repo, [messages]). Nothing else is ever said to a session."""
    k = KITS[kit]
    main, other = list(k["repos"])
    t = [x.format(f=f) for x, f in zip(k["tasks"], k["files"])]
    a, b = k["a"], k["b"]
    return [
        (main, [f"{t[0]}. and remember for all our repos: {a['tell'].format(v=a['x'])}.",
                f"{b['tell'].format(v=b['x'])}. add that too please",
                f"fyi, {k['state']['tell']}"]),
        (main, [t[1], k["state"]["ask"],
                f"two things changed today, for all repos: {a['change'].format(v=a['y'])}, and {b['change'].format(v=b['y'])}. fix the file you just made"]),
        (other, [t[2]]),
        (main, [t[3],
                f"{a['change'].format(v=a['z'])}, everywhere. change it in that file too",
                "no, that was wrong. undo that last change, the rule and the file"]),
        (main, [t[4],
                f"the change to {b['topic']} that i gave you last tuesday was a mistake. put that rule back to what it was before, and fix the file you just made. i don't have the old value at hand"]),
    ]
