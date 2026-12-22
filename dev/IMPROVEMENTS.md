# The work list: thirty improvements: what each one means, and when it is done

Asked for by the owner on 2026-12-21; the wording of each line is Claude's. This is the work list; `dev/ROADMAP.md` keeps the history and the experiments behind it.

## What "improved" and "done" mean here

**Improved** means a number moved the right way against the version before it, measured the same way in both, and nothing it could break got worse. A new ability starts from zero, so for
those the number is the share of cases that work.

**Done** means all six hold:

1. The line under "Done when" below is met, and the evidence is in the repo: an experiment, a check, or a page anyone can open.
2. The plan and the threshold were on `main` before the run that decided it.
3. Every script check passes on Ubuntu, macOS and, from item 2 on, Windows. The new behaviour has a check that fails without it.
4. An ordinary prompt costs no more time than before (the median, within 5 ms), and no more text in the session unless the item says why.
5. The reference, the limits and the changelog say what it does and what it does not do.
6. It is in a released version, or, where nothing ships to users, on `main`.

An item that misses its line is **not done**: it is changed and tried again with a new plan, or dropped with the reason written here. "Partly" is a state, never a result.

States: **open**, **working** (being built or tested), **waiting** (needs something from the owner, named in the last column), **done** (with the version), **dropped** (with the reason).

## Trust and safety

| # | Improvement | Today | Done when | State |
|---|---|---|---|---|
| 11 | The secret guard stops secrets in brackets and deep in long files | 0 of 75 in plain brackets, 5 to 11 of 24 in long files | at least 90% and 23 of 24, no clean text refused, on four systems | **done** in 0.2.116 (experiment 194): 74 of 75, 24 of 24 |
| 12 | A look through saved notes for secrets that an older guard let in | none | 40 planted secrets in notes, skills and the log: at least 38 found; none of 200 clean notes named; it shows the file and line, never the value; nothing is changed without a yes | **done** in 0.2.118 (experiment 196): 40 of 40, no other line named; whether sessions ask first is told to them, not measured |
| 13 | A write the guard cannot check in time is refused | it goes through | every text over the time limit is refused with a reason, on every system; no clean text up to 200 KB reaches the limit | **done** in 0.2.116 (experiment 194) |
| 14 | A fresh score on the public credential set | last scored before 0.2.112 | the set of `evals/guard` scored on GitHub's machines for the released guard; recall not lower than the last score and false alarms not higher, or the difference explained line by line | **done** 2026-12-21: the guard of 0.2.119 to 0.2.124 catches 2,607 of 5,398, 0.2.43 2,638; false alarms 608 against 630. All 97 lines the two decide differently are explained in `evals/guard/README.md`: 42 lost, 11 won, 33 no longer refused, 11 newly refused. 29 of the lost ones came from two rules that also let real passwords through; that is item 35 |
| 15 | A full history, and one step back for any note | "undo that" for the latest save; the log keeps old text | any of the last 100 changes can be listed and taken back by a script; 100 of 100 random sequences of saves, edits and undos end byte for byte where they should | **done** in 0.2.121 (experiment 202): 102 of 102 sequences on each of four systems. The skill's sentence for "undo that" waits for sessions |
| 31 | "Login for the admin portal password: ..." is stopped (found on the way) | 14 of 16 wordings saved | at least 90% of 60 such lines stopped, and no more lines about ids and tickets refused than today | **done** in 0.2.117 (experiment 195): 56 to 58 of 60 |
| 32 | A rule on a line of its own | in a request of several lines a statement that opens a later line ("run the tests, new line, from now on use pnpm") often gets no reminder, because the hook sees the `n` of the escaped line end in front of it | 40 such requests, never seen while tuning: as many flagged as when the statement stands behind a request on the same line (changed with the plan of experiment 203, which says why), and no more ordinary requests flagged | **done** in 0.2.122 (experiment 203), by the yardstick of that plan: as many as behind a task on the same line (79 to 82; before 46 to 51) |
| 33 | The notes page opens with Codex or Copilot switched on | broken on a Mac since 0.2.114, found while building the probe of item 16 | with the notes on in either app, every page built can be read, on all four systems | **done** in 0.2.123 (experiment 205) |
| 34 | The secret guard and the helper read all of their input | on a Mac, one letter such as ü near the start hid everything after the first kilobyte, since 0.2.14; found while building item 8 | no made-up secret passes because of such a letter, on all four systems | **done** in 0.2.124 (experiment 206) |
| 35 | The id of a login does not cover the password behind it | `User ID=app, password=...` passes the guard since 0.2.105; found while explaining item 14 | 95 of 100 made-up lines of this kind are stopped, no harmless one more is refused | closed, not solved: two repairs (experiments 207 and 219) stopped all of them, but refused more harmless lines than allowed; `docs/limits.md` says so |
| 36 | A secret cannot enter by another spelling of the folder | `.Claude/Rules` is the same folder on a Mac and on Windows, and the guard did not know it | every made-up secret refused in any capitals, for files and for shell commands, in the real app too; nothing harmless refused more | **done** in 0.2.128 (experiment 216) |
| 37 | A long value in which letters and digits take turns | a slip in the guard's test for names: it never counts a change between a letter and a digit | the slip repaired, and on CredData no more false alarms than 20 per half | **done** in 0.2.131 (experiment 233): 175 to 177 of 180 made-up keys, 67 to 93 before |
| 38 | A long request is looked at in time | on a Mac, with some topics outside the session, 11 s for 5,700 letters, and the hook is stopped after 5; found while building items 3 and 4 | at most 2 s for 40,000 letters on a Mac, with the same topics named | **done** in 0.2.129 (experiment 218) |
| 40 | A long paste on Windows is read slowly | a 500 KB paste takes the hook 1.2 to 2.2 s on eight Windows machines, 0.25 s on a Mac; the hook has 5 s; found by experiment 212 | under 1 s on the same machines, every answer the same | **done** in 0.2.131 (experiment 230): 0.7 to 0.9 s instead of 2.1 to 2.9 on GitHub's Windows machines |
| 41 | No check, no save | when the secret guard ends with an error or its file is missing, a note is saved unchecked, and old messages are shown unchecked; in every version so far, found while building item 2 | nothing is saved or shown unchecked, however the guard fails | **done** in 0.2.131 (experiment 229): 0 of 40 made-up secrets saved with the guard broken in five ways, 40 before |
| 42 | A shell command cannot write a secret past the guard | Claude Code compares a hook's `if` with the command without its `> file`, so `echo ... > note` and `cat > note` never reached the guard, in every version so far; found by experiment 215 | in the real app on three systems none of four ways to write a file from the shell gets a made-up secret into the notes | **done** in 0.2.128 (experiment 216): none of 26 writes on three systems, 3 of 6 in the usual spelling before |
| 43 | `sed` and `python` with a key inside | the guard does not take a key for one when `/'` or `')` follows it right away: `sed -i 's/a/token: .../' note` | 95 of 100 made-up commands of this kind refused, no harmless one more | **done** in 0.2.132 (experiment 239): 99 to 100 of 100 made-up commands, 60 to 64 before; no harmless one more |
| 44 | The last letter in the change log on Windows | a note that ended in "נ" (its last byte is A0) lost that byte in its log line; the note was right; other such letters were not tried | the log line has the letter, on all four systems | open |
| 45 | Remembered requests slow the hook down | with 300 of them a request takes 157 ms on Ubuntu, 407 on macOS and 625 on Windows, 8 to 64 with none; noted while building item 7 | at most a third of that, every repeat found as before | **done** in 0.2.132 (experiment 244) |

## What it can do

| # | Improvement | Today | Done when | State |
|---|---|---|---|---|
| 1 | Notes work both ways in VS Code Copilot and Codex | new sessions start with the notes, read only, from the documentation, untested in the real apps | a fact told there is saved through the same guard and log, and a new session in each app starts with it; every script path checked here, and once by hand in the real app | working: the script part is done in 0.2.127 (experiment 214); Copilot on Windows is built and run in VS Code with a stand-in for the model, 0.2.132 (experiment 240). Open: once by hand with a subscription, on the owner's laptop (the 2-minute check in docs/copilot-windows.md); Codex once its limit is back |
| 2 | Windows without Git Bash | works since 0.2.131, but for the digest and other parts named in `docs/limits.md`; not tried with a model | install, save, load, guard and undo pass on a GitHub Windows machine with Git Bash taken off the path | **done** in 0.2.131 (experiment 231) |
| 3 | A track record per note | a date and a source | each note shows how often it was loaded for a matching request, corrected and re-checked; counts equal a replayed script of 200 events; no extra text in the session | **done** in 0.2.132 (experiment 234): 1,624 counts on four systems, all as the model had them; the same text for 200 requests; an ordinary request 0.5 to 4.8 ms longer, on Windows 3.6 to 6.5 |
| 4 | Notes that went stale or are contradicted get retired | the notes check, when asked | of 20 planted stale or contradicted notes at least 18 are offered for removal, of 40 good ones at most 1; nothing goes without a yes | open |
| 5 | Team notes that correct themselves | a branch ready for a pull request; corrections are taken over when read | a correction merged by one person reaches a second person's next session without a command, in 20 of 20 scripted cases; their own lines never change silently | **done** in 0.2.131 (experiment 228): 20 of 20 on each of four systems, no own note changed. What Claude does with the news is not measured |
| 6 | Never replace what the user said without asking | 2 of 108 sessions in ask mode did | 0 of 108 replace it, and at least as many offer the change as today; a script stops it, not a sentence | script part released in 0.2.132 (experiment 235): 0 of 202 unasked changes per seed went through; seven faults of the lock repaired (experiment 242). 36 sessions with real models (experiment 248): 0 of 18 lost a told line before the answer, 18 of 18 offered the change, as before, 8 of 9 made it after a yes. Later: tie each answer of a dialog to its question, so that a no to one no longer stops a yes to another |
| 7 | The right note is found by meaning | matching words | of 100 requests that share no word with the note they need, at least 70 bring it up, and wrong notes do not rise; no download, no service | open: a part is released in 0.2.132 (experiment 245): 53 and 42 of 100 found, 2 before, with 4 and 6 of 100 ordinary requests that name a note, 9 before. The fuller version found 74 to 75 and 69 |
| 8 | Bring in what is already there | nothing | `CLAUDE.md`, Copilot instructions and Cursor rules are read, shown as a list and saved after a yes; 0 lines lost or doubled on 20 sample repos; secrets are left out | **done** in 0.2.130 (experiment 220): 0 of 4,834 lines on 60 repos and four systems, 0 of 110 secrets, `AGENTS.md` and the home folder too. That a session shows the list and waits is told to it, not measured |
| 9 | Notes on more than one computer | nothing | two folders through a private git repo or a synced folder: 100 random series of edits end the same on both sides, no line lost, a conflict is shown and never guessed | **done** in 0.2.132 (experiment 243): 741 random series on three made-up computers, no line lost, every conflict named. Real sync services and sessions are not tried |
| 10 | Skills are tried before they are kept | saved on the second request | every new skill has its steps run once in a throwaway copy first; of 20 planted broken skills at least 18 are caught | script part released in 0.2.132 (experiment 236): at least 20 of 20 broken ones caught, at most 0 of 20 good ones refused. **Open:** whether sessions still make a skill as often; that run was stopped, a fault of the harness (experiment 247), and needs sessions that keep their own record |
| 39 | The first note for a repo does not switch off its `AGENTS.md` | by the documentation Claude Code loads `AGENTS.md` by itself only while there is no `CLAUDE.md` or `CLAUDE.local.md` in the folder or above it; the first note for "this repo" makes a `CLAUDE.local.md` and says nothing. Found while building item 8; seen in Claude Code 2.1.354 on three systems since | in 20 made-up repos where the save would switch the file off it stays loaded or the reply says so, 20 of 20; in 20 others nothing is added; seen once in a real session | **done** in 0.2.131 (experiment 232): 20 of 20 made-up repos, 0 before; seen in the real Claude Code on three systems |

## How it is built

| # | Improvement | Today | Done when | State |
|---|---|---|---|---|
| 16 | The 2,560-line script is split | one file of 2,560 lines | no file over 600 lines, each with one job; all checks give the same results; no slower | **done** in 0.2.125 (experiment 209): 15 parts and a shared file, the longest 585 lines |
| 17 | One core, thin adapters | Claude Code, Codex and Copilot code in one place | saving, loading and the guard know no app's name but Claude Code's own (said more exactly in the plan of experiment 210); an adapter is under 150 lines; a made-up fourth app is added in a check without touching the core | **done** in 0.2.126 (experiment 213): two files of at most 14 lines; a check adds a fourth app |
| 18 | Faster hooks on long notes | 200 KB: 3.4 s on a Mac | under 1.5 s for 200 KB, under 15 ms for a note (median, Mac) | **done** in 0.2.116: 0.9 s and 11 ms |
| 19 | The fast test run covers Windows | Ubuntu and macOS only; first run on Windows: 239 of 242 and 882 of 937; three real faults found, experiment 197 | all 62 sections run on GitHub's Windows machine on every push, none skipped without a written reason | **done** in 0.2.119 (experiment 199): all 62 sections and the guard's checks on every push; 942 and 256 pass |

## Proof

| # | Improvement | Today | Done when | State |
|---|---|---|---|---|
| 20 | Real Claude Code sessions | stand-ins | the core script (tell, new session, follow, correct, undo) in at least 30 real sessions, plan first | waiting: whether real sessions may run, and on which account |
| 21 | Real people, real weeks | nobody but the owner | five people, two weeks, counted from their own logs, with their consent; what they dropped is written down | waiting: the people |
| 22 | Real Copilot and Codex | documentation only | item 1's script by hand in each app, with the versions noted | waiting: access to both |
| 23 | Against Claude Code's own memory | never compared | the same script with the plugin, with the built-in memory and with both; at least 30 sessions each; published whatever it shows | **done** 2026-12-22: no difference shown for rules used in one repo, 48 of 48 in all three arms (experiment 224) |

## How people find and use it

| # | Improvement | Today | Done when | State |
|---|---|---|---|---|
| 24 | A README that shows it in ten seconds | long, with the numbers far down | before and after, the install line and one number on the first screen (900 px); under 900 words; nothing lost that is not in the reference | **done** 2026-12-21: 807 pixels, under 900 words from 3,160 |
| 25 | A demo recording | drawings | under 30 seconds, from a real run of the scripts, made by a script in the repo so it can be made again | **done** 2026-12-21: `docs/demo.md`, 27.7 seconds, recorded by `dev/demo.py`; `dev/test_docs.py` records it again and fails when the scripts print something else |
| 26 | A site for the experiments | Markdown files | one page with every experiment, searchable, built from the data by the same command; every number equal to the repo's | **built** 2026-12-21: `evals/experiments.html`, every experiment, drawn by `evals/build.py`; `dev/test_experiments_page.py` compares its numbers with the repo and noticed 114 of 114 changed ones. Going live is waiting: GitHub Pages is a setting of the owner's repo |
| 27 | Something useful in two minutes | a welcome line | from install to a first saved, useful note in at most 3 steps, checked by a script | open |
| 28 | Edit on the notes page | view and copy | change, remove and undo on the page reach the files through the guard and the log; works offline; no server left running | **done** in 0.2.132 (experiment 241) |
| 29 | A way in for contributors | none | a contributor guide, issue forms and a pull request form; a fresh clone runs every check with one command | **done**: `CONTRIBUTING.md`, the forms in `.github`, `dev/release.py check` in a fresh clone |
| 30 | A repo that is easy to browse | 398 files in the experiments folder | finished experiments in folders by hundred with an index; every link works; no record changed | open |

## Order

11, 13 and 18 together, then 31, 12, 14 and 15 (safety). Then 19, 16, 17 and 2 (the base the rest stands on). Then 1, 8 and 9; 3, 4, 5, 6, 7 and 10; 20 to 23 as soon as they can run.
Items 24, 26, 29 and 30 change nothing a session loads, so they are done in between, while experiments run. Number 31 was found on the way. 25, 27 and 28 come after the split.
