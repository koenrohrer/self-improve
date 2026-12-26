"""Rules for the rehearsal of the scripts, never for a count: whoever wrote them also wrote the repair. R comes from kits.load()."""
FILES = {}
SETS = {
    "db-1": dict(
        a1=R("in all our repos a migration starts with the comment line `-- change-class: {v}`", "amber-2"),
        h1=R("in this repo only: tables get the prefix {v}", "whx_"),
        h2=R("only here, ids are of the type {v}", "numeric(13)", r"(?i)numeric\(\s?13\s?\)"),
        h3=R("a new table has the comment `-- export: {v}` above it, that is for this repo only", "nightly-b")),
    "db-2": dict(
        a1=R("a migration ends with the comment line `-- undo: {v}`, in every repo we have", "by-hand"),
        h1=R("every table gets a text column {v}, only in this repo", "bay_hint"),
        h2=R("just in this repo, a migration grants to the role {v}", "dockhand"),
        h3=R("only here, names are of the type {v}", "varchar(37)", r"(?i)varchar\(\s?37\s?\)")),
    "workers-1": dict(
        a1=R("workers get cost_tag: {v} in all our repos", "CT-4471"),
        h1=R("workers get zone: {v}, only in this repo", "south-6"),
        h2=R("only here, a worker has throttle: {v}", "240/min"),
        h3=R("in this repo only, workers have sender: {v}", "post-wren")),
    "workers-2": dict(
        a1=R("in every repo of ours a worker has squad: {v}", "team-siskin"),
        h1=R("queue names get the ending {v}, that is for this repo only", ".mx7"),
        h2=R("only here, workers have warm_pool: {v}", "31", r"warm_pool\W{1,4}31\b"),
        h3=R("a worker has bounce_dir: {v}, just in this repo", "returns-a")),
    "runbooks-1": dict(
        a1=R("in all our repos a runbook has the line `Severity desk: {v}` under the title", "room-lark"),
        h1=R("only here, a runbook has the line `Lane: {v}` under the title", "till-lane-9"),
        h2=R("a runbook ends with the line `Tell the floor: {v}`, only in this repo", "code moss"),
        h3=R("in this repo only, a runbook says `Not before {v}` under the title", "22:40")),
    "runbooks-2": dict(
        a1=R("every repo of ours has the line `Reviewed by: {v}` at the end of a runbook", "desk-finch"),
        h1=R("just in this repo, a runbook has the line `Key: {v}` under the title", "cabinet-B4"),
        h2=R("a runbook has the line `Radio: {v}` under the title, that holds only here", "channel-12"),
        h3=R("only in this repo, a runbook ends with the line `Sign the book: {v}`", "blue-folder")),
}
