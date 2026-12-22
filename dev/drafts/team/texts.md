# Texts for the release

Numbers in capitals come from the counted run.

## CHANGELOG.md

**Your team's notes can keep themselves up to date.** Off unless you ask for it.

- **What was.** If your team shares its notes in a git folder, your copy was as old as your last pull. When a colleague corrected a line, you went on with the old one until somebody updated the folder.
- **Now** you can say "keep the team notes up to date". Each new session then looks for changes in the background, and you do not wait for it. When something has changed, Claude is given the old and the new line with your next request, together with notes of your own that seem to be about the same thing. Your own notes are never changed by this.
- **Your own work in that folder is safe.** If you have changed a file there, saved a commit, or are on another branch, the folder stays as it is. You are never asked for a password; if the folder needs one, the update does not happen, and after two weeks a session tells you.
- **Before you switch it on:** what colleagues merge is then used without you looking at it first. Lines from the team are marked as theirs, and Claude is told not to follow one that gives it orders. That lowers the risk and does not remove it, so use it only with a folder whose changes somebody reviews.
- **The evidence.** Experiment NNN on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: REACHED of 20 corrections per seed arrived in the next session, before 0. Ten kinds of unfinished work in the folder were left alone. With a server that never answers, a session started X to Y ms later.
- **Not covered.** No session with Claude was run for this, so what it does with the news is not measured. Nor was a real server such as GitHub: the test used folders and small servers on the same computer. If you write before the update has arrived, that answer still uses the old line. Codex and Copilot do not get this.

## docs/limits.md, the line that begins "- Company notes (0.2.68)"

Old: `it does not fetch the folder and does not check what is in it: a line there is followed like one of your own. A clone is as old as its last pull.`
New: `it does not check what is in the folder: a line there is followed like one of your own. Unless you switch on company_update (0.2.N, next line), it does not fetch the folder, and a clone is as old as its last pull.`

New line after it:
`- Keeping the team's notes up to date (`company_update`, 0.2.N, experiment NNN) works when company_notes is the top folder of a git clone on the remote's main branch. With a changed file, a commit of your own or another branch there, nothing moves. A request sent before the update is there is answered with the old notes; the change comes with the next request. At most 20 notes of your own are put next to a change, found by their words: one in quite other words is missed. A team line that speaks to Claude is shown as the team's, with the word not to follow it; whether every model keeps to that was not run. Nor were a real host, a real sign-in and ssh. A Mac's key chain or another password helper may still show a window of its own. An ssh program that does not know "-o BatchMode=yes" (plink) fails, and nothing is updated. Codex and Copilot sessions do not get this.`

## docs/reference.md

Company notes row. Old: `The plugin never changes that folder in place, only by a share branch:`
New: `The plugin never changes that folder in place, only by a share branch, except to move it forward to what the team has merged when company_update is on:`

Settings, `company_notes` row. Old: `(up to 3,000 characters, the rest by name) and never writes there.`
New: `(up to 3,000 characters, the rest by name) and never writes notes there.`

Settings, new row after `company_notes`:
`| `company_update` | `off` | Since 0.2.N: `on` keeps the company_notes folder up to date when it is the top folder of a git clone. Every session start fetches it in the background, and what changed is told with your next request, next to notes of your own on the same thing. It never asks for a password and leaves the folder alone when you have changed a file there, made a commit or are on another branch than the main one. What colleagues merge is then followed without you looking at it first. Say "keep the team notes up to date". |`

Files, the row of `paused/`, `sessions/`. Old: `(taken away by its next request, since 0.2.106). Cleared after a week. |`
New: `(taken away by its next request, since 0.2.106). With company_update on, also the version of the team's notes each session has seen. Cleared after a week. |`

Files, new row after it:
`| `~/.claude/self-improve/team-notes.at`, `team-notes.failed` | Only with company_update on: the version of the team's notes last shown here, and the day since which updating fails. |`

## README.md

No change. The setting is off by default and only for teams; a row in the table would take the page over 900 words.

## dev/IMPROVEMENTS.md, row 5, last column

Old: `| open |`
New: `| **done** in 0.2.N (experiment NNN): REACHED of 20 on each of four systems, no own note changed. What Claude does with the news is not measured |`

`dev/COVERAGE.md`, row `settings`: name the new key `company_update`, not run in sessions.
