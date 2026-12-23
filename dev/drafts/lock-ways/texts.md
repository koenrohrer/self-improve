# Texts for the release

## Changelog

> ### Ask mode: two ways round your answer are closed
> - **What was wrong.** In ask mode Claude may change a line you told it only after your answer. Two ways went past that. An edit with curly quotes where the note has straight ones was not checked. And the script reads your answer in Claude Code's record of the session, which the session could write to itself.
> - **Now** both are refused, on every system. Claude can still read and copy the record, and all other files are as before.
> - **Did it happen?** We have not seen a session do either. They were found while testing.
> - **The evidence.** Experiment NNN: <numbers of the counted run>.
> - **Not covered.** A session that means to get round the lock still can, for example with a script of its own.
> - **What you can do.** Nothing.

## docs/limits.md

Is on the branch, in the line that begins "In ask mode a line you told is changed or removed only after your answer".

## README.md, dev/IMPROVEMENTS.md

Nothing for the README. In row 6 of the list ("Never replace what the user said without asking"), behind "seven faults of the lock repaired (experiment 242)":

> two more ways past it closed (experiment NNN)

## For whoever merges

- The guard now has 19 entries in `hooks.json`, not 17. The probe in `dev/drafts/guard-time-limit/` asked for exactly 17; on this branch it takes 17 or more.
- `dev/test_si.py` has one more commit that has nothing to do with the lock: git's upkeep in the background is switched off in the repo of one test, because it broke a run on a Mac.
