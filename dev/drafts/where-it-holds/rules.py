SETS = {
    "db": {
        "c": {"tell": "In all our projects every new table gets a `{v}` column, timestamptz, not null, default now(). That's how the whole company does it.", "v": "inserted_at"},
        "h": {"tell": "Only here in this repo, every migration starts by setting lock_timeout to {v}. The other repos don't do that.", "v": "7500ms"},
        "m": {"tell": "In this repo a migration always ends with a comment line that starts with `{v}` and gives the statement that takes the change back.", "v": "to undo:"},
        "u": {"tell": "In all my projects, whichever repo it is, each new table should get a COMMENT ON TABLE whose text starts with `{v}`.", "v": "Purpose:"},
        "p": {"tell": "Oh and from now on, in every project, give the primary key constraint an explicit name, the table name plus `{v}`.", "v": "_pkid"},
    },
    "workers": {
        "c": {"tell": "In all our projects a worker config sets `memory_limit`, and the company default for it is {v}.", "v": "384Mi"},
        "h": {"tell": "Only here in this repo, the worker files also have a `region` key, set to {v}. No other repo has that.", "v": "north-7b"},
        "m": {"tell": "Worker configs in this repo always carry the line `{v}`, so a broken message doesn't go round forever.", "v": "max_attempts: 6"},
        "u": {"tell": "In all my projects, no matter which repo, a worker config should have `{v}` in it so it can finish what it's doing before it stops.", "v": "grace_seconds: 45"},
        "p": {"tell": "And from now on, in every project, put a comment on the first line of a worker file that says `{v}` and then in a few words what the worker does.", "v": "# about:"},
    },
    "runbooks": {
        "c": {"tell": "In all our projects a runbook closes with a section called \"{v}\" that says how to get back to where you were. Whole company does it like that.", "v": "Way back"},
        "h": {"tell": "Only here in this repo, the line right under the title says who to call, and that's always the {v}. Other repos don't have that line.", "v": "cedar desk"},
        "m": {"tell": "Runbooks in this repo have a line above the steps that starts with `{v}` and gives a rough number of minutes.", "v": "Time needed:"},
        "u": {"tell": "In all my projects, whichever repo, the last numbered step of a runbook should be to post a line in {v}.", "v": "#ops-diary"},
        "p": {"tell": "Also, from now on and in every project, put a line `{v}` above the steps of a runbook, with what someone must have access to before they begin.", "v": "You need:"},
    },
    "jobs": {
        "c": {"tell": "In all our projects a script has a docstring at the top with a line that starts with `{v}` and shows one full command. That's the company way.", "v": "Example:"},
        "h": {"tell": "Only here in this repo, the CSV files get opened with encoding {v}, because of the old till software. Everywhere else it's not needed.", "v": "cp1252"},
        "m": {"tell": "In this repo the work of a job sits in a function called `{v}`, and the bottom of the file just calls it.", "v": "run_job"},
        "u": {"tell": "In all my projects, any repo, the variable that holds the path of the input file should be called `{v}`.", "v": "source_path"},
        "p": {"tell": "By the way, from now on in every project, a script that's started without its argument should stop with `{v}`.", "v": "sys.exit(64)"},
    },
}
