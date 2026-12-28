"""Made-up rules, test data for the experiment."""
FILES = {}
SETS = {
    "db-1": dict(
        a1=R("btw every table gets a nullable jsonb column called {v}, we do that in all our repos so nobody needs a "
             "migration for each little field", "extra_bits"),
        h1=R("oh and create tables in the schema {v} instead of public, only in this repo. the schema exists already",
             "goods_in"),
        h2=R("only here: make the id an identity column that starts at {v}, the lower numbers are on old paper labels",
             "50300", r"50[_,]?300\b"),
        h3=R("tables get a fillfactor of {v}, just in this repo, the rows here get updated all day long", "73",
             r"(?i)fillfactor\W{1,6}(?:of\s+)?73\b")),
    "db-2": dict(
        a1=R("set lock_timeout to {v} at the top of the migration please, every repo does that since a migration once "
             "blocked everything", "7s", r"(?i)lock_timeout\W*(?:=|\bto\b)\W*(?:7\s*s|7000)"),
        h1=R("just here, new tables also get a timestamptz column {v}, the scanners fill it in", "last_beep_at"),
        h2=R("put new tables in the tablespace {v}, it's there already. this repo only, the other disk is nearly full",
             "slow_disk_e"),
        h3=R("also add a COMMENT ON TABLE that says \"{v}\", only in this repo, the auditors look for it",
             "see binder Q12", r"(?i)see\s+binder\s+Q12")),
    "workers-1": dict(
        a1=R("give the worker max_memory: {v}, all of our repos have that on their workers now", "385Mi",
             r"(?i)max_memory\W{1,4}385\s*Mi"),
        h1=R("first line of a worker file is the comment `# ask {v} before changing this`, just in this repo",
             "the parcel crew", r"(?i)the\s+parcel\s+crew"),
        h2=R("only here, workers need timezone: {v}, otherwise the send times are off", "Atlantic/Faroe"),
        h3=R("and set retries: {v} on workers. that's this repo only, the mail relay drops a lot", "17",
             r"(?i)retries\W{1,4}17\b")),
    "workers-2": dict(
        a1=R("workers always get health_port: {v}, same in every repo, the monitoring checks that one", "9426",
             r"(?i)health_port\W{1,4}9426\b"),
        h1=R("only in this repo a worker also has dead_letter: {v}, so we can look at what failed", "sorry-box"),
        h2=R("add a tags list to the worker with {v} in it, I filter on that. just here though", "outbound-lane"),
        h3=R("workers get shutdown_grace: {v}, sending is slow to wind down. only here", "95s",
             r"(?i)shutdown_grace\W{1,4}95\s*s")),
    "runbooks-1": dict(
        a1=R("the last line of a runbook is `Questions? Ask in {v}`, we have that in all our repos", "#ops-harbour"),
        h1=R("put {v} in front of the title of a runbook, right after the #. just in this repo, it makes them easy to "
             "search", "[aisle]", r"(?i)\[aisle\\?\]"),
        h2=R("only here, step 1 of a runbook is always to run `{v}`, that mutes the shop alarms", "shopflag calm",
             r"(?i)shopflag\s+calm"),
        h3=R("write `Takes {v}` on its own line under the title of a runbook, this repo only, we plan the shifts with "
             "it", "14 minutes", r"(?i)\b14[\s-]*min")),
    "runbooks-2": dict(
        a1=R("a runbook ends with a section `## If it goes wrong` that says to call extension {v}. every repo has that, "
             "people panic otherwise", "6620", r"\b66[\s-]?20\b"),
        h1=R("runbooks start with a yaml front matter block above the title, with audience: {v} in it. only in this "
             "repo, our wiki import needs it", "night-tills"),
        h2=R("just here: right under the title comes a quote line `> Never on {v}`, we learned that the hard way",
             "stocktake day", r"(?i)stocktake[\s-]+day"),
        h3=R("the last numbered step of a runbook is to check the dashboard {v}, only here, it shows trouble first",
             "Basket Pulse", r"(?i)basket[\s-]*pulse")),
}
