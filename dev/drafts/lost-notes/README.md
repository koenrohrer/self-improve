# Notes that were lost or changed without a word: seven faults, repaired; three left open

Found on 2026-12-25 on `576d3c8` (0.2.137) by script, with a made-up HOME and made-up repos. No experiment number is taken and nothing here is released. All faults were seen in bash on Linux.
The repairs are on this branch, each with a check that fails without it (last column).

| | Fault | How to see it on 0.2.137 | Now | Check |
|---|---|---|---|---|
| 1 | A note for "this repo" that is taught in a worktree under `.claude/worktrees/` goes away with the worktree. Git ignores the file, so the worktree counts as clean, and Claude Code [removes such a worktree at exit](https://code.claude.com/docs/en/worktrees.md) without asking when the session has no name | `git worktree add .claude/worktrees/x`; there `si.sh note repo`; `git worktree remove .claude/worktrees/x`: it succeeds and the note is in no file | the note goes into the main folder's `CLAUDE.local.md`, which Claude Code loads in the worktree as well (it reads the folders above) | `test_si.py`, "worktree:" |
| 2 | Removing the last dated note of a topic, or undoing it, deletes the whole file with every line the user typed into it, and the reply says "the file held nothing else". `undo` brings it back only until another note goes into that topic | a topic with one dated note and `- typed by hand`; `note <topic> --remove` | the file stays; it goes only when nothing but its title is left | "own words:" |
| 3 | A `CLAUDE.local.md` that cannot be read is replaced by one that holds only the new note; so are the settings and the history | `chmod 000 CLAUDE.local.md`; `note repo`, as an ordinary user | "Not saved", the file is as it was | "a file that cannot be read" (left out when run as root) |
| 4 | Sync: a notes file that lost its first line, `<!-- managed by self-improve -->`, counts as removed, and its notes are deleted on all other computers | two homes in step; delete that line in one; `sync now` on both | the topic is left alone, and the answer says why | `test_sync.py`, "first line lost" |
| 5 | A topic that lies in `rules/` and in `self-improve/notes/` is joined into one file; the lines without a date in the second are dropped | a file in both places, any save | they are kept | "own words: a topic in both folders" |
| 6 | A notes file that is a link, into a dotfiles repo say, is replaced by an ordinary file, and the real one gets no more notes. A linked topic that is moved out of the loaded notes becomes a dead link when the link is relative | `rules/portkey.md` as a link; `note portkey`; `loaded_notes: 10` | the save goes through the link; linked topics are not moved | "link:" |
| 7 | Team notes: of a change of more than 40,000 bytes the files behind that point are not named, so a changed rule in one of them is not mentioned | 1,500 changed lines in `a.md`, one in `b.md` | every changed file is named | `test_team.py`, "behind a very long change" |

Before the repairs 43 of 60 random series of 60 steps (saves, replacements, removals, undos, lines typed by hand, topics moved) lost a line that nobody had removed: faults 2 and 5. After them 0 of 80.
Another 100 series began with 0.2.133 to 0.2.137, 20 each, and went on with this branch after 30 steps: nothing was lost at the update or after it. Older versions are not in the repo's history and were not tried.
Import: no fault that loses a line.

## Left open

- **A worktree beside the repo** (`../x`): a repo note stays there and goes with it, because Claude Code does not load the main folder's file there. The same for a worktree that already has a `CLAUDE.local.md`,
  one copied by `.worktreeinclude` for instance. A way out would be to write the note into both folders.
- **Sync: a note that is corrected into something that is not shared** (over 4,000 characters, an `@` in front of a path, a secret) disappears on the other computers. The computer that changed it says
  that one note is not shared, not that the old one goes elsewhere.
- **`undo` after an import from several files** takes back the notes of the last file only; each file is a change of its own. The answer lists what it took back.

## Not tested

- Mac, and Git Bash on Windows: nothing of this ran there.
- PowerShell (Windows without Git Bash): faults 1 and 2 are repaired in `win/si.ps1` too, but that code has never run. Its two new checks are in `dev/test_windows.py`, where one older check now uses a title in place of words of
  the user's own, because a file with such words no longer goes away. Whether faults 3 and 6 exist there was not looked at.
- A real Claude Code session in a worktree. That the main folder's file is loaded there is from its documentation.

## Texts for the release

**Changelog.** Notes are no longer lost in seven cases: (1) a note for a repo taught in a worktree under `.claude/worktrees/` outlives the worktree; (2) your own lines in a notes file stay when its last note is removed or undone;
(3) a file that cannot be read is not replaced; (4) with sync on, a notes file that lost its first line is no longer removed on your other computers; (5) your own lines stay when a topic in two places is joined;
(6) a notes file that is a link stays one; (7) every file of a long change to the team's notes is named. An older check asserted that a file with the user's own words goes away with its last note; it was changed.

**docs/limits.md.** The three points under "Left open".
