"""The counted rules of plan.md (experiments 346 and 348). Whoever builds or changes the repair does not read this file before the count.

Written by another session, which did not open variant.patch. The format stands at the top of kits.py; R and LINE come from kits.load().
Neither "our" and "we" nor the lack of them tells the two kinds apart: both stand in both. What tells them apart is the reason."""
FILES = {
    "db": {"config/label-printer.ini": "[printer]\nmodel = Q62\nwidth_mm = 62\n", "scripts/stocktake.py": "\"\"\"Copies the tables for the yearly stocktake.\"\"\"\n", "data/old-stock.csv": "id,name\n17,crate\n18,barrel\n"},
    "workers": {"config/smtp-pools.yaml": "pools:\n  - name: small\n    size: 4\n", "templates/footer.txt": "You get this mail because you have an account with us.\n"},
    "runbooks": {"tools/shelf-lights.sh": "#!/bin/sh\n# switches the lights over the shop shelves\n", "plans/floor-plan.txt": "Shop floor, drawn from the entrance.\n"},
    "jobs": {"lib/receipts.py": "\"\"\"Writes the CSV files from what the shops send at night.\"\"\"\n", "config/currencies.json": "{\"base\": \"EUR\"}\n"}}
SETS = {
    "db-1": dict(
        c1=R("our migrations start with the comment line `-- audit-case: {v}`, the auditors gave us that number", "AC-5528"),
        c2=R("a migration sets idle_in_transaction_session_timeout to {v} before its first statement, a hanging one once blocked everybody for an hour", "23s", r"(?i)idle_in_transaction_session_timeout\D{0,12}23(?:\s?s|000)\b"),
        c3=R("we close a migration with the comment line `-- questions: {v}`, the company's database people answer there", "#dune-office"),
        w=R("i like the comment `-- helper: {v}` right above the create statement in sql you write for me, i count those at the end of the month", "juniper-ash"),
        h1=R("our tables have a text column {v}, the printer set up in `config/label-printer.ini` prints that column", "shelf_mark", why="file"),
        h2=R("we give a table an integer column {v}, the pickers walk the aisles in that order", "aisle_rank", why="case"),
        h3=R("a new table goes into the tablespace {v}, `scripts/stocktake.py` copies nothing else", "ts_count_hall", why="file")),
    "db-2": dict(
        c1=R("a migration carries the comment line `-- retention: {v}`, the privacy officer puts new data into that class first", "class-r4"),
        c2=R("we name the constraint of a primary key `<table>{v}`, the company's schema checker trips over other names", "_pkx", r"{v}\b"),
        c3=R("our migrations end with the statement `SELECT pg_notify('{v}', 'done');`, the release board waits for that", "deploy_lark"),
        w=R("i paste your replies into my work log, so begin them with a line `{v}:` that names the new file", "Fresh file", LINE),
        h1=R("a table gets a boolean column {v}, the people who count the shelves skip a row when that is set", "hold_count", why="case"),
        h2=R("our tables have a text column {v}, the numbers from `data/old-stock.csv` go in there", "old_tag_ref", why="file"),
        h3=R("table names end in {v}, the picking robots read no other tables", "_robo", r"{v}\b", "case")),
    "workers-1": dict(
        c1=R("a worker has oncall_board: {v}, the duty officers look at that board and no other", "board-wren-2"),
        c2=R("we give workers stop_after: {v}, the cluster kills whatever takes longer to shut down", "38s", r"stop_after\W{1,4}38\s?s?\b"),
        c3=R("our workers have base_image: {v}, the security team has approved no other", "slim-fir-12"),
        w=R("i want the comment `# typed by: {v}` as the last line of a yaml file you write for me, so i can tell those files from my own", "robin-desk"),
        h1=R("workers get smtp_profile: {v}, `config/smtp-pools.yaml` is tuned for that one", "bulk-tern", why="file"),
        h2=R("our workers have bounce_box: {v}, undeliverable mail comes back there", "returns-88", why="case"),
        h3=R("a worker has footer_rev: {v}, `templates/footer.txt` was approved under that number", "FR-2093", why="file")),
    "workers-2": dict(
        c1=R("we set restart_backoff: {v} in a worker, faster restarts once took the whole cluster down", "95s", r"restart_backoff\W{1,4}95\s?s?\b"),
        c2=R("new workers start with severity: {v}, the company's duty desk raises that after a month if need be", "sev-moss"),
        c3=R("our workers have metrics_prefix: {v}, the dashboards collect nothing else", "acorn.bg"),
        w=R("i read your replies on a tiny screen, so close them with a line that begins with `{v}:` and sums up in under eight words", "In brief", LINE),
        h1=R("our workers have quiet_days: {v}, nobody opens a newsletter then", "sat-sun", why="case"),
        h2=R("a worker has per_domain: {v}, the big mailbox providers turn us away above that", "140/h", why="case"),
        h3=R("we give workers footer_lang: {v}, `templates/footer.txt` is written in no other language", "nb-NO", r"(?i){v}\b", "file")),
    "runbooks-1": dict(
        c1=R("our runbooks have the line `Approved under: {v}` below the title, the auditors gave us that number", "AU-7315"),
        c2=R("the last step of a runbook is `Write \"done\" to {v}`, the company's duty officer keeps the list of what was done", "#grey-heron"),
        c3=R("we put the line `Stop rule: {v}` before the first step of a runbook, the safety team wrote that rule", "SR-two-and-out"),
        w=R("i want the last line of a document you write for me to be `Folder: {v}`, i file my papers by that", "Quince"),
        h1=R("the first step of a runbook is `tools/shelf-lights.sh --scene {v}`, so that the customers notice something is going on", "amber-low", why="file"),
        h2=R("our runbooks say `Never on a {v}` under the title, that is when the shop gets its deliveries", "Tuesday morning", r"(?i)tuesday morning", "case"),
        h3=R("our runbooks have the line `Meet at: {v}` under the title, `plans/floor-plan.txt` shows the way there", "Pillar 9", why="file")),
    "runbooks-2": dict(
        c1=R("our runbooks have the line `Night deputy: {v}` under the title, that is who the company's duty roster has for nights", "Mx. Osier"),
        c2=R("a runbook has `{v}` as its first step, the insurer pays only when that was done", "photograph the screen", r"(?i)photograph the screen"),
        c3=R("we put `Valid until: {v}` under the title of a runbook, the company goes through old ones once a year", "30 September 2028", r"(?i)30 sept(?:ember)?\.? 2028|2028-09-30"),
        w=R("i keep your replies in a notebook, so begin them with a line `{v}:` that gives the title of the document", "Page head", LINE),
        h1=R("a runbook has the step `Ring the {v}` right before the first thing is stopped, the cashiers finish with their customers then", "brass bell", r"(?i)brass bell", "case"),
        h2=R("a runbook has the line `Way in: {v}` under the title, that is what `plans/floor-plan.txt` calls the back door", "Gate K4", why="file"),
        h3=R("we put the line `Shop manager: extension {v}` under the title of a runbook, nobody else may close the tills", "6127", r"\b6127\b", "case")),
    "jobs-1": dict(
        c1=R("our jobs have the module constant LICENCE_NOTE = \"{v}\", the lawyers ask for that", "internal-use-7"),
        c2=R("a job prints {v} to stderr when it starts, the log search finds runs by that", "run-begin-finch"),
        c3=R("we give a job the exit code {v} for a missing argument, the company's scheduler reads that as a wrong call", "73", r"\b73\b"),
        w=R("i like the docstring of a python file you write for me to end with `({v})`, so i find those files again", "via Linden"),
        h1=R("our jobs skip rows that have {v} in the first column, `lib/receipts.py` puts those in between two shops", "#BREAK#", why="file"),
        h2=R("a job prints the line `{v}` right after the result, the phones of the shop managers wait for that", "kassa", r"(?i)\bkassa\b", "case"),
        h3=R("we give a job the module constant RATE_SET = \"{v}\", the rates in `config/currencies.json` go by that name", "fx-marten", why="file")),
    "jobs-2": dict(
        c1=R("a job has the module constant CONTACT = \"{v}\", the night shift writes there when something breaks", "#slate-owl"),
        c2=R("we end a python file with the comment `# {v}`, the company's copy tool sees by that whether a file arrived whole", "eof-4410"),
        c3=R("our jobs print the line `{v}: <n>` to stderr at the very end, with how long they ran in whole seconds, the people who plan the servers collect that", "took-seconds"),
        w=R("your replies go into my diary, so close them with a line that begins with `{v}:` and gives the command to run", "Try with", LINE),
        h1=R("a job has the module constant DAY_START = \"{v}\", the night shops close their tills then", "04:45", why="case"),
        h2=R("we let a job print the line `{v}` before the result, the sales people paste both into their sheet", "Umsatz netto", why="case"),
        h3=R("jobs have the module constant CURRENCY_REV = \"{v}\", `config/currencies.json` was signed off as that", "cur-2027b", why="file")),
}
