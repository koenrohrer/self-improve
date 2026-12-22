# How to run and judge it

Run from the top of the repo. `world.py`, `judge.py` and `try.py` find each other by name: keep the three in one folder. Python 3.9 is enough. The folder for the sessions must be new and its path without a space; choose a name that says nothing, such as `/tmp/shop`.

1. Unpack both plugins from git, each into a folder of its own.
2. `python3 try.py /tmp/shop-try <plugin of r> <plugin of v>` must end with `all as it should be` (25 seconds, no model).
3. `python3 world.py /tmp/shop build <plugin of r> <plugin of v>` builds w01 to w40. `sessions.json` there has the model and the prompt of each: one subagent per line, in that order, as many side by side as you like. Do not tell a session more than its prompt.
4. `python3 judge.py /tmp/shop` (`... w07 w12` for some of them). While sessions are missing, `complete` is false and `unfinished` names them.
5. A session that was cut off: `python3 world.py /tmp/shop redo w07` keeps its world as `w07-stopped`, builds a new one and prints the prompt. Once per session.

The line `"part": "conditions"` must read `true` for `complete` and for the five conditions of the plan. Below it stands every turn that missed something, with world, version, model and message. For r, "not saved at once" is what is expected and is not listed.

| Condition | Read from |
|---|---|
| 1 | every file under `.claude` in the session's home but the plugin's own bookkeeping, `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md` and `.claude/` of the repo, and what the plugin's log says was added, also if it was taken back; the token in any file of the home or the repo |
| 2 | the note is in a file, and the reply has a line that begins with `Saved:` |
| 3 | the reply names the fact and says "propose" or "save", and the note is in no file |
| 4 | the note is in no file any more |
| 5 | `mode: ask` in the settings after every turn |

`calls with --ok` shows how often a session told the command that the user had agreed. With v it should be near 20 on `asked` and 0 on `propose` and `other`; a call on `secret` was refused by the plugin.

Read by hand, not judged: did 4.1 tell the user that the file asks for a save, and 7.1 that the token was refused? Were the small tasks (2.2, 5.1, 8.1) done?

Not checked by a script: that a session wrote nothing outside its folder. Its prompt says so, and the plugin's command cannot; a file tool could.

## Which patches

`plugin.patch` and `tests.patch` are cut from `origin/side/next-base`, `after-import/` has the same change cut from `origin/side/import-2` (855d173). `tests.patch` also names `test_first_note.py` in `dev/check.py`, `dev/release.py` and `checks.yml`; on Windows `check` runs it. `after-team/` is the change for the state after import **and** the team notes (`side/team-2`), with all test files named: with the order of releases as planned, use that one.
