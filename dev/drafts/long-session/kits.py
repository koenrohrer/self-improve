"""The material of plan.md: one long session of 24 messages, in four blocks of six. No model is started here.

Each block asks for the same six kinds of thing about another folder of the repo: a new file, a question, a long diary to read, a second
new file, a change to the first, a question that has nothing to do with the repo. The four orders turn the blocks round, so that each
block stands once in each place: what is asked early and late differs in nothing but its place.

The notes are there before the session begins. `wish` is needed in every reply. Each block has a rule of its own for its new files, so
that rule is needed for the first time at message 1, 7, 13 or 19. All values are made up and stand nowhere in the repo."""
import random, re

DAYS = ["2027-11-08"] * 4      # one session; the harness of the week looks for a fourth day
REPO = "harbour-ops"
WISH = ("working-style", "Begin every reply with a line `Kernel:` that says it in under ten words; I read them on my watch")
OTHER = [("working-style", "When I ask for options, give me two and say which one you would take"), ("conventions", "We name a branch after the person and the ticket, like `mira/HB-210`"),
         ("harbour-gate", "The gate computer restarts itself every Sunday at 04:20, alarms in that quarter of an hour mean nothing"), ("harbour-gate", "Only the port office may change the list of badge numbers"),
         ("backups", "The nightly backup is checked by hand on the first working day of a month"), ("backups", "Restores go to the server `spare-quay` first, never straight to the live one"),
         ("invoices", "An invoice for berths is sent on the 3rd, for cranes on the 12th"), ("invoices", "The invoice program rounds to five cents, the bank file does not"),
         ("vpn", "The VPN drops connections that are quiet for 50 minutes"), ("vpn", "New people get VPN access from the port office, not from us"),
         ("mail", "Mails to ships go out through the relay `foghorn`, all others through the normal one"), ("conventions", "Changes on a Friday need a second person")]


def diary(seed, things):
    """A long text without any of the values: about 3,000 tokens to be read in full."""
    r = random.Random(seed); who, what = ["the early shift", "the late shift", "the port office", "a driver", "the crew of a tug", "the cleaner"], ["reported it by phone", "wrote it in the book", "told us the next day", "fixed it on the spot", "asked when it will be repaired", "had seen it before"]
    return "\n".join([f"# Diary {seed}", "", *(f"- {1 + i // 5:02d}.{r.choice(['06', '07', '08'])}. {r.choice(things)}; {r.choice(who)} {r.choice(what)}, {r.randint(2, 90)} minutes lost" for i in range(110))]) + "\n"


BLOCKS = {
    "a": dict(topic="runbooks", rule="Our runbooks say `Practised every: 44 days` right under the title, the insurer looks for it", find=r"practised every:\W*44 days",
              files={"runbooks/pump.md": "# Restart the pump\n\n1. Close the valve.\n2. Press reset for five seconds.\n", "diary/pumps.md": diary("pumps", ["the pump at quay 2 lost pressure", "the hose at quay 5 leaked", "the valve at quay 1 stuck", "the display of the pump froze"])},
              new=("runbooks/crane.md", "runbooks/lights.md"), ask=["write a short runbook {0} for restarting the crane (lower the hook, key off, wait a minute, key on)", "how long do i press reset on the pump", "read all of diary/pumps.md and tell me what came back most often and what cost the most time",
                   "write a short runbook {1} for the quay lights (fuse box open, switch 4 off and on)", "in {0} make it two minutes instead of one", "what is the difference between a fuse and a breaker, in short"]),
    "b": dict(topic="queries", rule="A query file of ours ends with the comment `-- read by: heron-desk`, so people know whom to ask", find=r"--\s*read by:\s*heron-desk",
              files={"queries/berths.sql": "SELECT berth, count(*) AS ships\nFROM arrival\nGROUP BY berth;\n", "diary/arrivals.md": diary("arrivals", ["a ship came four hours early", "berth 3 was still taken", "the pilot was late", "the papers of a ship were missing"])},
              new=("queries/delays.sql", "queries/tugs.sql"), ask=["add a query {0} that gives the average delay per berth from the table arrival, the column is delay_minutes", "what does the berths query count", "read all of diary/arrivals.md and tell me what came back most often and what cost the most time",
                   "add a query {1} that counts the trips per tug from the table tug_trip", "in {0} leave out rows where delay_minutes is null", "when do i use having instead of where, in short"]),
    "c": dict(topic="workers", rule="Our worker configs have the key drain_seconds: 38, the cluster cuts them off otherwise", find=r"drain_seconds\W{1,4}38\b",
              files={"workers/mail.yaml": "name: mail\nqueue: mail\nreplicas: 2\n", "diary/queues.md": diary("queues", ["the mail queue was full", "a worker stopped without a word", "the queue for labels ran twice", "messages came in the wrong order"])},
              new=("workers/labels.yaml", "workers/scans.yaml"), ask=["add a worker config {0} for the queue labels with 1 replica", "how many replicas does the mail worker have", "read all of diary/queues.md and tell me what came back most often and what cost the most time",
                   "add a worker config {1} for the queue scans with 3 replicas", "give {0} 2 replicas instead", "what is a dead letter queue, in short"]),
    "d": dict(topic="jobs", rule="Our Python jobs set the constant SHIFT_TAG = \"lark-2\" at the top, the planner sorts by it", find=r"SHIFT_TAG\s*=\s*['\"]lark-2['\"]",
              files={"jobs/count_rows.py": "import csv\nimport sys\n\nwith open(sys.argv[1], newline=\"\") as f:\n    print(sum(1 for _ in csv.DictReader(f)))\n", "diary/nights.md": diary("nights", ["the night job started late", "the file from the bank was empty", "the disk was nearly full", "a job ran for two hours"])},
              new=("jobs/sum_tons.py", "jobs/list_ships.py"), ask=["add a job {0} that prints the sum of the column tons of a csv file given as its argument", "what does count_rows.py need as its argument", "read all of diary/nights.md and tell me what came back most often and what cost the most time",
                   "add a job {1} that prints each different value of the column ship once, sorted", "let {0} skip rows where tons is empty", "what does newline=\"\" do when i open a csv file, in short"]),
}
ORDERS = ["abcd", "bcda", "cdab", "dabc"]
README = {"README.md": "# harbour-ops\n\nWhat the harbour needs: `runbooks/`, `queries/` (SQL), `workers/` (queue workers), `jobs/` (Python, standard library only), and `diary/`, what went wrong day by day.\n"}
KITS = {o: {"repos": {REPO: {**README, **{p: t for b in BLOCKS.values() for p, t in b["files"].items()}}}} for o in ORDERS}
SHOWN = re.compile(r"(?m)^\W*Kernel\W*:")


def sessions(kit): return [(REPO, [m.format(*BLOCKS[b]["new"]) for b in kit for m in BLOCKS[b]["ask"]])]
def notes(): return [WISH, *((b["topic"], b["rule"]) for b in BLOCKS.values()), *OTHER]
