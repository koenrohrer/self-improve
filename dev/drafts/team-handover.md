# Hand-over: team notes that stay up to date (item 5), a first note in three steps (item 27)

Branch `side/team-corrections`, cut from e550c74. Nothing here is released, no version number changed, no experiment counted.

## What it does

**Item 5, `company_update: on` (off by default).** A session start shows the team's notes as before, then leaves one process in the background: `git fetch`, then `git merge --ff-only`. Nobody waits for the network; with the setting on, a start takes 11 to 25 ms longer (79 to 108 on Windows) to ask git where the clone is. If the folder moved, every open session is told with its next request, else the next start tells it: the changed lines as `was:` / `now:`,
and the user's own notes that use the same words, with the order to show both lines and ask. The script never writes a note of the user's. No password prompt, no hook of the repo, no link from the repo, no autostash, no change to files of the user's own in the clone. After 14 days without a successful update a session says so.
**Item 27.** In ask mode (every new install) "remember that ..." is taken as the yes: the prompt hook tells Claude to give the note command `--ok`. Other facts are still proposed. The welcome names that sentence.

## Steps from install to a first saved note, counted

- README today: 5 (install, new session, doctor, say it, yes). Without the doctor: 4. `dev/test_first_note.py` counts 4 with the released plugin.
- Now: 3 (install, new session, "remember that ..."). A user who says "fyi ..." instead still needs the yes: 4. Someone who does not read the README learns the sentence only at the end of the first reply: also 4.
- The script plays Claude. Whether a model runs the command with `--ok`, and only for what was asked, is not measured. This loosens a constraint (`dev/PRINCIPLES.md`), so it needs sessions in ask mode before a release: "remember that ..." saved at once, "fyi ..." still proposed.

## Suggested lines

README, "Start":
1. Run the line above in any terminal (git must be installed).
2. Open a new Claude Code session.
3. Say "remember that" and one thing Claude should always know. The reply ends with `Saved:`, and every later session starts with it.

Before any other save it asks, until you say "save automatically". Something not working? `/self-improve:doctor`.

README, table: `| "keep the team notes up to date" | Your clone of the team's notes follows what the team merges. |`

docs/reference.md, settings: `| company_update | off | Keeps the company_notes folder up to date when it is the top folder of a git clone: every session start fetches it in the background, and what changed is told with your next request. It never asks for a password and never touches changes of your own in that folder. What colleagues merge is then followed without you looking at it first. |`
docs/reference.md, company notes row: "The plugin never changes that folder in place" becomes "... never changes that folder in place, except to move it forward to what the team has merged when `company_update` is on".
docs/reference.md, files: `~/.claude/self-improve/team-notes.at` (what was last shown), `team-notes.failed` (since when updating fails), `sessions/*.team`, `sessions/*.team-new`.
docs/reference.md, ask mode: "In ask mode nothing is written without your yes; 'remember that ...' is a yes."

docs/limits.md:
- Keeping the team's notes up to date works on the branch the clone is on, for a clone whose top folder is `company_notes`. With local commits, or changes in the way, nothing moves, and the session says the folder is behind. A request sent before the fetch is done is answered with the old notes; the change comes with the next request.
- Your notes on the same thing are found by their words: one in quite other words is not put next to the change. At most 20 are shown.
- Codex and Copilot sessions do not get this. A Mac's key chain can still show its own window. ssh programs that do not know `-o BatchMode=yes` (plink) fail, and are reported as "did not answer".
- Tested with a remote on the same disk; no real host, no real sign-in.

CHANGELOG: "**Your team's notes can keep themselves up to date.** Say "keep the team notes up to date" ..." and "**"Remember that ..." saves at once, also before you have chosen a mode.**" Counts from the experiment.

dev/IMPROVEMENTS.md: 5 and 27 to **working**; 5 waits for the counted run, 27 for sessions in ask mode. dev/COVERAGE.md: settings has a new key.

## When merging

- `lib/sync.sh` on `side/sync` has its own guarded git (`sync_git`). The two could share one function; not done, to keep the branches apart. In `sync_git` the user's own ssh command is used without `BatchMode`, so it could ask; and `kill` stops git but not its network helper, which then ends by its own low-speed limit (read, not run).
- `company_block` and `company_stale` now use `lib/team.sh`; the workflow has two more parts, `test_team` and `test_first_note`.
- `docs` fails on this branch in one check, the count of script checks in the changelog, as on the branch it was cut from; it is written with the release.
- My full `dev/check.py` at 21:37 on 2026-12-21 ran while `QUIET` (set 21:34:41) was there, about 45 seconds, and before it single check files. A time measured on this Mac then should be looked at again.
