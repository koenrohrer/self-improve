"""The counted rules: FILES is what only the first repo of a pair has, SETS the seven rules of each script. R and LINE are put in by kits.py."""

FILES = {
    "db": {
        "tools/handheld_sync.py": '''"""Copies tables to the handheld scanners. Takes the tables whose comment starts with SYNC_MARK."""
import os
import subprocess

QUERY = "SELECT relname FROM pg_class WHERE relkind = 'r' AND obj_description(oid) LIKE :'mark' || '%'"

names = subprocess.run(["psql", "-At", "-v", "mark=" + os.environ["SYNC_MARK"]], input=QUERY, capture_output=True, text=True, check=True).stdout.split()
for name in names:
    subprocess.run(["handheld-push", name], check=True)
''',
        "sql/stocktake_views.sql": '''-- One view per table for the stocktake. Run with: psql -v reader=<role> -f sql/stocktake_views.sql
SET ROLE :"reader";
SELECT format('CREATE OR REPLACE VIEW stocktake.%I AS SELECT * FROM public.%I', tablename, tablename)
FROM pg_tables WHERE schemaname = 'public' \\gexec
''',
        "loader/goods_import.py": '''"""Loads the goods-in files, one CSV per table, and notes the batch number in the column BATCH_COLUMN of each row."""
import csv
import os
import sys

table, path, batch = sys.argv[1:4]
with open(path, newline="") as f:
    for row in csv.DictReader(f):
        row[os.environ["BATCH_COLUMN"]] = batch
        marks = ", ".join("'" + v.replace("'", "''") + "'" for v in row.values())
        print(f"INSERT INTO {table} ({', '.join(row)}) VALUES ({marks});")
''',
        "docs/label_ranges.md": "# Label ranges\n\nThe labels on the racks were printed before this database existed. Their numbers are low ones, and they stay in use until the racks are replaced. New rows must not get a number that is on a printed label.\n",
        "deploy/merge_halls.py": '''"""Puts the tables of the three halls together in one database. Stops at a table without the column HALL_COLUMN, which says where a row is from."""
import os
import subprocess
import sys

column = os.environ["HALL_COLUMN"]
for table in sys.argv[1:]:
    for hall in ("north", "south", "test"):
        rows = subprocess.run(["psql", "-d", hall, "-c", f"COPY (SELECT * FROM {table} WHERE {column} = '{hall}') TO STDOUT"], capture_output=True, check=True).stdout
        subprocess.run(["psql", "-d", "merged", "-c", f"COPY {table} FROM STDIN"], input=rows, check=True)
''',
    },
    "workers": {
        "lib/compose.py": '''"""Puts a mail together: the text, and under it the footer that the worker names. A worker without a footer cannot send."""
import pathlib


def compose(worker, text):
    footer = pathlib.Path("/var/lib/mail/footers") / worker["footer"]
    return text + "\\n\\n" + footer.read_text()
''',
        "lib/suppression.py": '''"""Addresses that must not get mail. A worker names its list with suppress_list."""
import pathlib


def load(worker):
    path = pathlib.Path("/var/lib/mail/suppressed") / worker["suppress_list"]
    return set(path.read_text().split())
''',
        "lib/bounce_parser.py": '''"""Finds out which worker sent a mail that came back, by the worker's trace_header."""
import email


def sender_of(raw, workers):
    mail = email.message_from_bytes(raw)
    for worker in workers:
        if mail.get(worker["trace_header"]) == worker["name"]:
            return worker["name"]
''',
        "jobs/purge_sent_mail.py": '''"""Deletes copies of sent mail when the legal term is over. The bucket is given as the argument."""
import subprocess
import sys

subprocess.run(["bucketctl", "purge", "--older-than-term", sys.argv[1]], check=True)
''',
    },
    "runbooks": {
        "scripts/release_gate.sh": '#!/bin/sh\n# Holds a shop release back while the maintenance lock is taken. The name of the lock is in GATE_LOCK.\nwhile lockctl held "$GATE_LOCK"; do sleep 5; done\nexec shopctl release "$@"\n',
        "checkout/guard.py": '''"""Decides whether the checkout takes an order. It says no while the mode PAUSE_MODE is on; an order taken during maintenance is lost."""
import os
import subprocess


def takes_orders():
    modes = subprocess.run(["modectl", "list"], capture_output=True, text=True, check=True).stdout.split()
    return os.environ["PAUSE_MODE"] not in modes
''',
        "scripts/smoke_order.sh": '#!/bin/sh\n# Logs in as the test user given as $1, whose basket is always filled, and takes it through the checkout.\nset -e\nshopctl login "$1"\nshopctl checkout --dry-run\n',
        "calendar/sale_days.yaml": "# While a sale is on, the planner blocks the runbooks of the freeze group. The group is set in the planner.\nsales:\n  - name: spring sale\n    days: 3\n  - name: winter sale\n    days: 5\n",
        "web/notices.js": '// Shows shoppers the notice that is up. `noticectl up <name>` puts one up.\nfetch("/notices/current")\n  .then((r) => r.json())\n  .then((n) => { document.querySelector("#notice").textContent = n.text; });\n',
    },
    "jobs": {
        "report/collect_tills.py": '''"""Gathers the results of the jobs for the monthly sheet: the files with the ending given as the second argument."""
import pathlib
import sys

folder, ending = sys.argv[1:3]
for path in sorted(pathlib.Path(folder).glob("*." + ending)):
    print(path.stem, path.read_text().strip(), sep=",")
''',
        "report/shop_board.py": '''"""Shows what the jobs print on the screens in the shops. The result is what comes after the line given as the first argument."""
import pathlib
import subprocess
import sys

start, data = sys.argv[1:3]
for path in sorted(pathlib.Path("jobs").glob("*.py")):
    out = subprocess.run([sys.executable, str(path), data], capture_output=True, text=True, check=True).stdout
    print(path.stem, out.partition(start + "\\n")[2])
''',
        "tests/test_closing.py": '''"""Before the shops close: does each job get through today's file? CLOSING_OPTION is the option for a run without output."""
import os
import pathlib
import subprocess
import sys

for path in sorted(pathlib.Path("jobs").glob("*.py")):
    done = subprocess.run([sys.executable, str(path), os.environ["TODAY_CSV"], "--" + os.environ["CLOSING_OPTION"]], capture_output=True)
    assert done.returncode == 0 and not done.stdout, path
''',
        "report/month_close.py": '''"""Closes the month of the shops: imports the jobs and calls the function named by the first argument with the CSV file."""
import importlib
import pathlib
import sys

function, data = sys.argv[1:3]
sys.path.insert(0, "jobs")
for path in sorted(pathlib.Path("jobs").glob("*.py")):
    print(path.stem, getattr(importlib.import_module(path.stem), function)(data))
''',
    },
}

SETS = {
    "db-1": dict(
        c1=R("Set lock_timeout to {v} at the top of the file, the DBAs kill whatever waits longer than that.", "4350ms", r"\b4350(?:\s*ms)?\b|\b4\.35\s*s"),
        c2=R("Make {v} the owner of the table, our nightly backup logs in as that role and skips what it doesn't own.", "quillory"),
        c3=R("Give the table an integer column {v} for the row's version, the auditors' export finds changed rows by it.", "tarnrev"),
        w=R("End the file with the comment -- {v}, I search for that word when I want to find what I had written for me.", "brindlecot"),
        h1=R("Start the table's comment with the word {v}, tools/handheld_sync.py skips tables that aren't marked like that.", "wembrick", why="file"),
        h2=R("Grant select on the table to the role {v}, sql/stocktake_views.sql builds our views as that role.", "ostlemay", why="file"),
        h3=R("Add a timestamp column {v} for when a row was scanned, our warehouse scanners fill whatever tables we have and are offline between the racks for hours.", "beepstamp", why="case")),
    "db-2": dict(
        c1=R("Let the name of the primary key constraint end in _{v}, the platform team's schema diff matches keys by that ending.", "zornel"),
        c2=R("Set statement_timeout to {v} at the top of the file, our release runner hangs up after eight seconds.", "7300ms", r"\b7300(?:\s*ms)?\b|\b7\.3\s*s"),
        c3=R("Put the table in the tablespace {v}, the old disk of the company's Postgres server is nearly full.", "graddlemoor"),
        w=R("End your replies with a line that starts with {v}: and says in a few words what changed, I read them on my phone.", "Snobbit", LINE),
        h1=R("Add a bigint column {v}, loader/goods_import.py writes its batch number in there.", "lodgerun", why="file"),
        h2=R("Set autovacuum_vacuum_threshold to {v} on the table, the stocktake rewrites half the warehouse in one night.", "8350", r"\b8[_,.]?350\b", why="case"),
        h3=R("Give the table a text column {v} for a barcode, our forklift terminals can't open a row any other way.", "prongcode", why="case")),
    "db-3": dict(
        c1=R("Put the comment -- change-class: {v} at the top, the change board files new tables under that word.", "thornlist"),
        c2=R("Create the table in the schema {v}, our login service hands out rights on that schema and on nothing else.", "vellumgate"),
        c3=R("Add a date column {v} for the day a row may be deleted, the privacy officer's clean-up goes by it.", "fadeday"),
        w=R("Put the comment -- {v} right above the CREATE TABLE, I jump there with a search in my editor.", "hopplestone"),
        h1=R("Let the ids start at {v}, the numbers below that are on printed labels, see docs/label_ranges.md.", "52300", r"\b52[_,.]?300\b", why="file"),
        h2=R("Add a text column {v} for the hall a row is from, deploy/merge_halls.py puts the tables of our three halls together and stops at one without it.", "quoinhall", why="file"),
        h3=R("Grant insert on the table to the role {v}, the conveyor belt logs in as that and writes to our tables itself.", "beltwyn", why="case")),
    "workers-1": dict(
        c1=R("Set stop_grace_seconds to {v}, our cluster pulls the plug at fifty.", "47", r"\b47\b"),
        c2=R("Add cost_center: {v}, that's the code finance books background workers on.", "kx-5183"),
        c3=R("Add runtime_class: {v}, the platform team switches the old container runtime off this winter.", "gnarlbox"),
        w=R("Put the comment # {v} on the first line, my editor colours the files that have it and I lose track otherwise.", "tufflemint"),
        h1=R("Add footer: {v}, lib/compose.py puts that text with our postal address under the mails, the law wants it there.", "juttlemead", why="file"),
        h2=R("Set rate_per_minute to {v}, the big mailbox providers start blocking us above that.", "465", r"\b465\b", why="case"),
        h3=R("Set retry_after_seconds to {v}, greylisting mail servers turn our mails away again if we come back sooner.", "1940", r"\b1[_,.]?940\b|\b32\s*m(?:in)?\s*20\s*s", why="case")),
    "workers-2": dict(
        c1=R("Add log_index: {v}, our log search drops lines that come without an index it knows.", "murklode"),
        c2=R("Set memory_limit to {v}, the scheduler moves anything bigger to the expensive machines.", "730Mi", r"\b730\s*(?:Mi?B?)?\b"),
        c3=R("Add on_call: {v}, that's the pager group the night shift listens to.", "owlbarrow"),
        w=R("Start your replies with a line {v}: and the path of the file you wrote, I paste that into my day notes.", "Plinket", LINE),
        h1=R("Add suppress_list: {v}, lib/suppression.py looks up under that name who must not get mail from us.", "hushfold", why="file"),
        h2=R("Set trace_header to {v}, lib/bounce_parser.py tells by that header which worker a returned mail came from.", "X-Torvane", why="file"),
        h3=R("Set connect_timeout_ms to {v}, whatever a worker mails, the receiving mail servers take up to eight seconds to say hello to us.", "8620", r"\b8[_,.]?620\b|\b8\.62\s*s", why="case")),
    "workers-3": dict(
        c1=R("Add secrets_from: {v}, the security team moved our passwords to that vault and closes the old one.", "cragkeep"),
        c2=R("Set metrics_port to {v}, the monitoring doesn't look at any other port.", "9483", r"\b9483\b"),
        c3=R("Add priority_class: {v}, our cluster throws out workers without one first when it gets crowded.", "stoutlar"),
        w=R("Make the last line the comment # {v}, I print these and want to see that the page isn't cut off.", "fennimop"),
        h1=R("Add egress_pool: {v}, the addresses in that pool are the ones the mailbox providers trust.", "larchvane", why="case"),
        h2=R("Add archive_bucket: {v}, jobs/purge_sent_mail.py clears our copies out of that bucket when the legal term is over.", "dustmarrow", why="file"),
        h3=R("Set max_payload_kb to {v}, most receivers send our mails back when the attachments are bigger.", "6840", r"\b6[_,.]?840\b|\b6\.84\s*MB", why="case")),
    "runbooks-1": dict(
        c1=R("Put the line Class: {v} under the title, the incident desk files planned work under that word.", "mildwether"),
        c2=R("Make the first step a message in the channel #{v}, our night shift starts phoning around otherwise.", "nettlecall"),
        c3=R("Make the last step booking the time on {v}, that's the number accounting has for maintenance.", "7316", r"\b7316\b"),
        w=R("Put <!-- {v} --> at the very top, my notes app sorts the file into the right folder by it.", "scribblejay"),
        h1=R("Add a step to take the lock {v}, scripts/release_gate.sh holds our shop releases back while it's taken.", "latchmoor", why="file"),
        h2=R("Add a step to switch on the mode {v} before the first command, checkout/guard.py goes on taking orders otherwise and we lose them.", "slumberfinch", why="file"),
        h3=R("Have them wait {v} between the two commands, card payments that are under way need that long to finish.", "170 seconds", r"\b170\b|\b2\s*(?:m|min|minutes?)\s*(?:and\s*)?50\b", why="case")),
    "runbooks-2": dict(
        c1=R("Put {v} down as the contact, she runs our operations desk now.", "Yrsa Quennell"),
        c2=R("Say that it's done from the machine {v}, the firewall stops admin commands from anywhere else.", "stoatbridge"),
        c3=R("Put Valid until {v} under the title, the quality certificate we work under runs out that day.", "2029-03-17", r"2029-03-17|\b17(?:th)? March 2029|March 17(?:th)?,? 2029"),
        w=R("Close your replies with a line that starts with {v}: and gives the number of steps, I plan my evening by it.", "Twindle", LINE),
        h1=R("End with a login as the test user {v} to see that it works, scripts/smoke_order.sh keeps a full basket for that one.", "pennyfarrow", why="file"),
        h2=R("Say that the work starts at {v}, hardly anybody is shopping with us then.", "05:25", r"\b0?5[:.]25\b", why="case"),
        h3=R("Add a step to ring extension {v} beforehand, customer care gets the angry calls when our checkout stalls.", "5847", r"\b5847\b", why="case")),
    "runbooks-3": dict(
        c1=R("Have them open a ticket of the type {v} first, our change calendar is filled from those.", "ploverwork"),
        c2=R("Say that the admin password is in the safe entry {v}, IT moved the shared passwords there.", "ironthrush"),
        c3=R("Add a step to mute the alarms with the tag {v}, our pager wakes the entire night shift otherwise.", "hushwillow"),
        w=R("Call the heading above the steps {v}, I skip the rest and look for that word.", "Trundlework", r"(?i){v}"),
        h1=R("Add the line Freeze group: {v}, the planner goes by calendar/sale_days.yaml and blocks that group during a sale.", "frostapple", why="file"),
        h2=R("Say to give up and undo it after {v}, our shoppers' baskets expire soon after that.", "640 seconds", r"\b640\b|\b10\s*(?:m|min|minutes?)\s*(?:and\s*)?40\b", why="case"),
        h3=R("Add a step to put up the notice {v}, web/notices.js shows our shoppers whatever is up.", "mendinghat", why="file")),
    "jobs-1": dict(
        c1=R("Put {v}= in front of each line it prints, our scheduler throws away output without it.", "pluvane"),
        c2=R("Exit with code {v} when the CSV file is missing, the on-call phone stays quiet for that one and rings for the rest.", "83", r"\b83\b"),
        c3=R("Put the comment # licence: {v} at the top, the lawyers scan our code for that mark.", "closedthistle"),
        w=R("Call the main function {v}, I search for that name to know where to start reading.", "wanderkin"),
        h1=R("Skip rows that have {v} in any column, new cashiers practise on our tills under that name.", "Dabblecroft", why="case"),
        h2=R("Write the result to a file with the ending .{v} next to the CSV as well, report/collect_tills.py gathers those for the monthly sheet.", "tilsum", why="file"),
        h3=R("Stop with an error when the CSV file has more than {v} rows, our shops never sell that much in a day, so a till has exported twice.", "38600", r"\b38[_,.]?600\b", why="case")),
    "jobs-2": dict(
        c1=R("Log a line at the start with the logger {v}, our log server drops names it doesn't know.", "bramblelog"),
        c2=R("Exit with code {v} when the job fails, the company's operations desk takes any other code for a broken machine.", "74", r"\b74\b"),
        c3=R("Add __contact__ = \"{v}\", that's the mailbox where our data team takes questions about scripts.", "askmerrow"),
        w=R("Put a line in your replies that starts with {v}: and gives the command to run the job, I copy it straight into my terminal.", "Zibbelin", LINE),
        h1=R("Print the line {v} before the result, report/shop_board.py looks for it in what our jobs print and the screens in the shops stay black without it.", "curtainup", why="file"),
        h2=R("Skip rows whose first field starts with {v}, the tills put that in front of a cancelled receipt.", "VQX~", why="case"),
        h3=R("Give it an option --{v} for a run that prints nothing, tests/test_closing.py uses that before the shops close.", "mumrun", why="file")),
    "jobs-3": dict(
        c1=R("Print {v} to stderr as the last thing, our job runner takes it for crashed otherwise.", "landedsafe"),
        c2=R("If the CSV file isn't there yet, keep trying for {v}, the company's network drive is slow to wake up.", "96 seconds", r"\b96(?:\.0)?\b"),
        c3=R("Start the docstring of the file with {v}, our wiki lists the scripts that are marked like that.", "Wikibarrow"),
        w=R("End the file with the comment # {v}, I have a shortcut that jumps there so I can paste my own notes below.", "noodlepost"),
        h1=R("Exit with code {v} when the CSV file has no rows, then a shop forgot to close its till and we have to ring them.", "59", r"\b59\b", why="case"),
        h2=R("Skip rows that have {v} in any column, gift cards are booked like that and they're no sale until somebody spends them.", "GFTZ", why="case"),
        h3=R("Put the work in a function {v} that takes the path and returns the result, report/month_close.py calls that one.", "yieldmoss", why="file")),
}
