# Experiment 354: A `CLAUDE.md` with only front matter counts as none

**Released in 0.2.139.** The plan was on `main` before the count, first written in `15442f90`, then in `dev/drafts/front-matter/plan.md`. Its scripts and patches now lie in `E354-set/`, as they were; where they name a path, it is the old one.

Claude Code passes over a `CLAUDE.md` that holds nothing but front matter, and loads the team's `AGENTS.md`. The plugin takes that file for one with text. So the first repo note makes a `CLAUDE.local.md` without the line `@AGENTS.md`, and the `AGENTS.md` is no longer loaded, in the main
folder too. Nothing says so. That is so in 0.2.138 and in the join after it.

## What changes

`variant.patch`, a few lines in `has_text` (`lib/note.sh`) and `Has-Text` (`win/si.ps1`), and `checks.patch` with the script checks. Both are against the join `39bc2091`, which holds experiment 344. When the first line is `---`, all up to the next `---` is passed over, wherever in a line that stands, as Claude Code
does it; what comes after it counts as before. Without a second `---` the file counts as text.

## Seen before the plan

- In the real Claude Code 2.1.358 on Linux: 329 files, 29 written by hand and 300 drawn at random, 52 of them none for Claude Code. `has_text` and the pattern of `Has-Text`, run by Python, agree in all. A first draft that asked for a line with nothing but `---` was wrong in 3 of 40 drawn ones; the rule was then
  read off 22 more files.
- Run 51917305340, commit e45f0c77, 14 of 14 jobs: `probe.py` with seed 35497 passed on Windows in all three shells, on macOS and on Ubuntu; b lost the `AGENTS.md` in 20 of 69 forms, v in none. `test_si.py` passed on macOS and in Git Bash, and `test_windows.py` whole in both PowerShells. The other script checks were not run with the change.
- With the change taken out, exactly the new check fails in "alone" in both PowerShells, and one in bash on Linux.
- Against `39bc2091` no script check is missing. Three lines are altered: the lists of repos for a first note got three cases each, and a count's name says 10 where it said 7.

- **Files with real text, by a second reader** (Claude Code 2.1.300 on a Mac, 12 files, one look each): none with text that Claude Code loads was taken for one without, among them a dividing line, a first `---` with no second one, a table and a long dash in a line. Rules that stand between two `---` at the very top
  count as none, because Claude Code passes over them too. The rule in bash, the pattern of PowerShell (run by Python) and a third one written apart agree in 6,000 drawn files.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the join, v is the join with `variant.patch`; the run first checks that v is what lies on the branch. Homes, repos, notes and keys are made up; nothing is logged in and no model takes part.

- **app**, seeds 35401 and 35402, on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Linux: `probe.py`. The first repo note beside 29 forms of a `CLAUDE.md` written by hand and 40 drawn with the seed; the 20 kinds of repo of 344, with a note from a worktree; and front matter in three places.
- **Script checks:** all of them, beside it, on the same commit, with `dev/test_sync.py` as on `main` in 331f4c77 (that of the join does not print the code of a crash): `.github/workflows/checks.yml`, copied to `checks-354.yml` for that push, with this branch in `push` and nothing else changed. A first form of this plan left out all but `test_si.py` and `test_windows.py`, because the others did not call the
  changed lines. That was wrong: `test_import.py` does.

## What follows, fixed beforehand

It passes when all of these hold for every system, shell and seed. 1 to 6 are judged by `probe.py`.

1. In every form a session after the first note is given what it was given before, and the note.
2. A `CLAUDE.md` counts as none exactly where it does for Claude Code, and the reply names the line `@AGENTS.md` exactly there.
3. The test sees the fault: b loses the `AGENTS.md` in the first 14 forms. If not, the run counts for nothing.
4. Where b loses nothing, b and v write the same bytes.
5. In the 20 kinds of 344 all is as with b: where the note is, what is loaded, and what the reply says.
6. With front matter in `CLAUDE.md`, in `.claude/CLAUDE.md` or in the main folder's `CLAUDE.local.md`, a note from a worktree leaves the rules loaded and is loaded itself.
7. Every job of the script checks passes, except `docs`: that one compares the number of checks with the changelog, which is written when the change is joined. It is read, and may fail by that number only. **One fault is excused, once:**
   a crash of Git Bash itself (row 104). It is one only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652` (0x80000004). That job is run again whole, once, and then has to pass; the
   result names it. A second such job, or a failure in any other test file, whatever ended it, is a failure. `test_sync.py` forgives one more by itself, in its series of killed syncs, as in 345. Row 105 is not excused: it is repaired in the join.

If one of them fails, the change is not released and the fault stays a named limit. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed; nothing else is repeated but what 7 allows.

## Result, 2026-12-26: passed

Runs 51922268680 (the count, 6 of 6 jobs) and 51922268807 (the script checks, 60 of 61), both on d9429516. Judged once; no job was run again, and no crash of Git Bash had to be excused. Every condition line is in `count.txt`.

- **Conditions 1 to 6** held on Windows (Git Bash, PowerShell 5.1 and 7), macOS and Linux, with both seeds. Of 69 forms of a `CLAUDE.md` the join loses the team's `AGENTS.md` in 20 after the first note, the change in none.
- **Condition 7:** every job passed but `docs`, which failed on the one number the plan allows: the changelog says 1552 script checks, 1577 ran and passed. Whoever joins the change writes the new number.

The change can go into the next version: `variant.patch` and `checks.patch`.

**Judged a second time** on 2026-12-26 by the session that joins, from the logs of both runs: the same result, passed.

- The counted commit is the join with `variant.patch` and `checks.patch`, byte for byte, with `dev/test_sync.py` as on `main` in 331f4c77. The probe and the job are the plan's; `checks-354.yml` differs from `checks.yml` in its name and its branch.
- 60 of 60 condition lines are ok, and each is in `count.txt` as the log has it. Each of the 67 jobs ran once.
- In the script checks nothing failed but the number in the changelog, and no crash of Git Bash was printed. No check of main's is missing: seven of its lines were altered, by the join and by this change, and ask the same or more.

## Not tested, and what stays open

- A no-break space (U+00A0) counts as a blank for Claude Code. In bash it does not, so a `CLAUDE.md` with nothing but that, or with one behind a mark of front matter, is still taken for text. In PowerShell the other way round: one in front of a comment counts as none. Seen in 4 files on Linux, the last by reading only.
- A file with a byte order mark and then only a comment: PowerShell takes it for none, Claude Code does not. By reading only.
- An interactive session, other versions of Claude Code, and a user's own Windows computer. Rows 102 and 109 stay open.
