# Track record and stale notes (items 3 and 4): hand-over

Branch `side/track-record`, cut from `side/split-base`. Not released, not numbered, no version touched.

## What it does

- **Track record** (`plugin/hooks/lib/track.sh`). `si.sh track [topic]` prints each note as it stands with `[came up 5 times, last 2026-12-01; corrected 1 time; re-checked 2 times, last 2026-11-20]`. `notes-show` uses it when a user asks.
  The prompt hook only adds a line to a small file; the end of the turn, a session start or a change to a note counts it in. A record hangs on the note's own words, so it goes along when a file is renamed or a topic moves out
  of the session, a corrected note takes its record over, and an undo gives it back.
- **What may be out of date** (`plugin/hooks/lib/stale.sh`). `si.sh stale` names notes that held until a day that is over, that name a file, script or name their repo no longer has, or that Claude found half a year ago and no
  request was about since; then up to 30 older notes, each next to the newer notes on the same things. It changes nothing.
- **The notes check** starts from that list, judges the pairs, and removes nothing without a yes, in auto mode too. `si.sh checked` notes what was compared and still holds.

## Files

New: `plugin/hooks/lib/track.sh`, `lib/stale.sh`, `dev/test_track.py` (in `checks.yml`, scripts and windows), `dev/planted.py`, `dev/drafts/planted/`.
Changed: `si.sh` (three commands, `load` lines, usage), `lib/prompt.sh`, `lib/turn.sh`, `lib/session-start.sh`, `lib/note.sh`, `lib/history.sh`, the skills notes-cleanup and notes-show.
Drafts: `track-plan.md` with `track-probe.py`; `stale-plan.md` with `stale_round.py` and `stale-count.py`.

**When merging:** `lib/prompt.sh` is at 600 lines, the most a part may have, so another branch that adds a line there makes that check fail. `lib/note.sh` and `lib/history.sh` call `track_write` before and after a change; a new
way to change a note file (edits on the page, team corrections) goes through `mode_note` and is counted by itself, a way round it is only found by the next fold and counts as a new note.
A note saved by PowerShell without Git Bash is not counted. Do not open or score `dev/drafts/planted/held-b.json` before the plan is committed.

## Two things you may not expect

1. **The notes check asks more than before.** In auto mode it used to remove a "found by Claude" line that failed its check, had none, or was about another repo and over three months old (experiments 75 and 76). Item 4 says nothing
   goes without a yes, so now these go on the list. And a line whose check cannot run here is kept however old: in the planted sets the old rule would have offered good notes in daily use, more than the one in 40 allowed.
2. **A fault in the released version, found on the way and repaired in `lib/prompt.sh`.** On a Mac, with notes that wait outside the session, a long request took the prompt hook 4 to 5 s at 4 KB and 43 s at 12 KB; the hook is
   stopped after 5 s, so its reminders were lost. bash 3.2 replaces characters in a long text very slowly; there it now goes word by word (12 KB: about 1 s). Newer bash is left as it was. Small change on a Mac: "post" and "mortem" with a line break between them now count as "post mortem".
   It deserves its own line in the changelog, and could be released by itself.

## Suggested lines

**README, table:** `| /self-improve:notes-cleanup | Finds notes that are out of date and asks which to remove. |`

**docs/reference.md**
- Line 48: "Finds saved notes that no longer hold and asks you which to remove: notes that ran out, that name something the repo no longer has, that a newer note contradicts, or that Claude worked out and nobody needed for half a
  year. Nothing is removed without your yes. Also enforces the cap. If 30 days pass without one, a reply ends with a one-line reminder, at most once a week."
- Line 62: in place of "and a cleanup you ask for removes stale lines": "a cleanup you ask for lists stale lines and removes the ones you pick".
- Line 73: "`/self-improve:notes-cleanup` re-checks your notes, about once a month, and lists what should go, with the reason. You pick."
- Line 94: "Checks saved notes again and lists the ones that are out of date; you say which go. About once a month."
- What you can ask: `| "which of my notes do I actually use" | Each note with how often it came up in a request, was corrected and re-checked. |`
- Files table: `| ~/.claude/self-improve/track.tsv, track.new, track.keys | How often each note came up, was corrected and re-checked; what came up since the last count; the telling words of each topic. Holds the notes' own words, never your requests. Safe to delete: counting starts again. |`

**docs/limits.md**
- New: "The track record counts requests that are about a note's topic: they name it, or use two of its telling words. It does not know whether the note was applied. Requests to the plugin itself, paused sessions and repos where
  saving is off are not counted, nor is anything in Codex, Copilot or on Windows without Git Bash. The same sentence in two places shares one record; a line you reword by hand starts a new one."
- New: "The list of notes that may be out of date is meant to miss one rather than doubt a good one. 'No longer there' needs the repo's git history of the last two years and the repo at hand. Whether two notes contradict each other is
  judged by the session: <result of the experiment>. At most 30 older notes are shown beside newer ones."
- Line 93 (experiments 75 and 76): add "Since 0.2.<n> it lists such lines and waits for your answer in auto mode too."

**CHANGELOG**
> The notes check finds what is out of date and asks before it removes anything; every note has a track record.
> - **Now** each note shows how often it came up in a request, was corrected and re-checked: ask "which of my notes do I actually use". Counted on your computer, in a file of its own, with no extra text in a session.
> - **The notes check** lists notes that ran out, name something that is gone, were never needed, or are contradicted by a newer one. It used to remove some lines by itself in auto mode; now nothing goes without your yes.
> - **Also repaired:** on a Mac a long request could take the plugin longer than its five seconds, and its reminders were lost.
> - **The evidence.** <experiments>

**dev/IMPROVEMENTS.md**
- 3: `working: built and checked by replay on <n> systems; experiment <number>`
- 4: `working: the script names or pairs 20 of 20 on three planted sets, no good one named; sessions have not judged the pairs yet; experiment <number>`

## Checked

- `dev/test_track.py`: 31 of 31 on Ubuntu 26.04 and 24.04, macOS 15 and the owner's Mac, 28 of 28 on Windows (one replay less, no link). Without the feature 27 of these checks fail.
- All other checks pass on GitHub (`ci/track-7`: the branch plus the probe jobs), except the one known until a release: the changelog says 1006 script checks, 1073 ran.
- Speed: an ordinary request takes 1 to 2 ms longer on Ubuntu and the Mac, **3 to 4 ms on Windows, close to the limit of 5**; by a rougher way of counting two of six Windows readings are over it. All readings: "Seen before the plan"
  in `track-plan.md`. Longer requests with words of the topics in them cost more (2 KB: up to 17 ms on Ubuntu, 24 on Windows).
- No text changes: session start, six kinds of request and 200 messages by somebody else print the same as before on four systems.

## Not tested

- No session has run the new skill text, so nobody has seen how well Claude judges the pairs, or that it waits for the yes.
- Undoing a change is refused once a re-check changed the month of that line, as before this branch.
- The draft round `stale_round.py` was tried with the tuning set and hand-written replies only, no session.
- One timing run on the owner's Mac overlapped a QUIET period for about three minutes (`track-overlap-with-quiet.md` in the shared notes).

## Throwaway branches

`ci/track-1` to `ci/track-7`. None is for main; the last ones carry extra jobs and scripts.
