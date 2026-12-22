# Texts for the release (item 3), wording to adapt

Written against `side/base-133` (37d33c22). NNN is the experiment, 0.2.R the version before, 0.2.N the new one, X, Y, Z numbers of the counted run. `README.md` does not change. The experiment for item 4 (`../stale/`) builds on this one and has texts of its own.

## CHANGELOG.md, new entry

## 0.2.N
Every note now has a track record: how often you needed it. Ask "which of my notes do I actually use".

- **What was.** A note had a date and said who it came from. Whether anybody ever needed it, you could not see.
- **Now** each note shows how often it came up in a request, how often it was corrected and how often it was re-checked, each with the last day. Ask for one topic or for all. "Came up" means that your request named the note's topic or used two of its telling words; it does not mean that Claude followed the note.
- **Nothing extra in your sessions.** The counts lie in a small file on your computer, and only the answer to such a question shows them. The file holds the words of your notes, never your requests. Counting starts with this version.
- **The notes check** also keeps count of what it compared, so a note that was looked at last week is known to be right.
- **The evidence.** Experiment NNN on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: 200 random steps per seed (requests, new, corrected, moved, removed and undone notes, renamed files), and all X counts were those of a separate model. 200 requests got the same answer as before. An ordinary request takes Y ms longer, on Windows Z.
- **Not covered.** Codex, Copilot and Windows without Git Bash: nothing is counted there. A paused session, a repo where saving is off and a request to the plugin itself do not count. If you reword a note by hand, its count starts again. The same sentence in two places shares one count.
- Script checks: (the usual line), and 22 for the track record (19 on Windows).

## docs/limits.md, a new line in front of the one that begins "- The notes check (`/self-improve:notes-cleanup`) was tested on thirteen seeded notes"; no old line changes

- The track record (since 0.2.N, experiment NNN) was tested by script on four systems: X counts after random steps, all as a separate model had them. It counts requests that are about a note's topic: they name it, or use two of its telling words. It does not know whether the note was applied. Of topics that wait outside the session, the first two a request is about are counted, the two the hook names. Not counted: requests to the plugin itself, paused sessions, repos where saving is off, and anything in Codex, Copilot or on Windows without Git Bash. The same sentence in two places shares one record; a line you reword by hand starts a new one. A longer request costs more time: 2 KB with words of your topics took up to Z ms more. The start of a session takes about 50 ms longer on Windows (40 to 58 ms in the trials; put the numbers of the counted run here). That Claude finds the command when you ask which notes you use was not tested in sessions.

## docs/reference.md

Old:

| notes-show | Lists what has been saved, the latest changes and the current settings. Each note is shown as it stands in its file, so you see which lines you told it and which it found (since 0.2.102). |

new:

| notes-show | Lists what has been saved, the latest changes and the current settings. Each note is shown as it stands in its file, so you see which lines you told it and which it found (since 0.2.102), and since 0.2.N how often each one came up in a request, was corrected and was re-checked. |

Behind this line of "What you can ask":

| "what have you saved about the gateway" | The notes on that topic, each line as it stands in its file, so you see which ones you told it and which it worked out. `/self-improve:notes-show` lists everything. |

a new one:

| "which of my notes do I actually use" | Since 0.2.N: each note with how often it came up in a request, was corrected and was re-checked. |

Behind this line of the files table:

| `~/.claude/self-improve/told.cache` | The key words of the lines you told Claude, so the prompt hook does not read every notes file on every request. Rebuilt when a notes file changes. Holds the lines themselves; safe to delete. |

a new one:

| `~/.claude/self-improve/track.tsv`, `track.new`, `track.keys` | How often each note came up, was corrected and re-checked; what came up since the last count; the telling words of each topic. Hold words of your notes, never your requests. Safe to delete: counting starts again. |

## dev/IMPROVEMENTS.md

Old:

| 3 | A track record per note | a date and a source | each note shows how often it was loaded for a matching request, corrected and re-checked; counts equal a replayed script of 200 events; no extra text in the session | open |

new:

| 3 | A track record per note | a date and a source | each note shows how often it was loaded for a matching request, corrected and re-checked; counts equal a replayed script of 200 events; no extra text in the session | **done** in 0.2.N (experiment NNN): X counts on four systems, all as the model had them; the same text for 200 requests; an ordinary request Y ms longer |

## dev/COVERAGE.md

notes-show and notes-cleanup each run one command more (`track`, `checked`), checked by script only.

## Where the checks have to be named

`dev/test_track.py` is named in `checks.yml`, `dev/release.py` and `dev/check.py`, as `test_import.py` is (all in tests.patch).
