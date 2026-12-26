# The version after 0.2.139: what is joined

Begun on 2026-12-26 on `koen/project-thread-gzlx75`, on the release commit of 0.2.139 as it stood then, `f7298718`, before that version was out. It will be 0.2.140. An experiment goes in only when its own deciding run has passed.

| Part | What | Files under `plugin/` | State |
|---|---|---|---|
| none (row 115) | an old skill is checked for secrets whole and before the notes are locked; the guard watches a folder in other letters with a blank in it | `hooks/lib/old-notes.sh`, `hooks/secret-guard.sh`, `hooks/win/secret-guard.ps1` | a repair without a count of its own, up to `82aa27e1`, joined as one merge, `7d86065b`: `git revert -m 1 7d86065b` takes it out. Checked by its thread on all systems and shells (runs 51988395898, 65 of 66, only the changelog's number, and 51988397589) |
| none (row 116) | ask mode refuses a command that would lose a told line also when bash cannot make a temporary file | `hooks/lib/own.sh` | a repair without a count of its own, up to `2337c379`, joined as one merge, `189a9cf2`: `git revert -m 1 189a9cf2` takes it out. Its thread's checks: 65 of 66, only the changelog's number (run 51984273039). Its comparison had one other answer on GitHub's Linux (run 51984275039): a 100 KB command, refused with and without the repair, once because the time ran out. The comparison was corrected and run again here on Linux with seeds 5301 and 7401: 0 of 800 answers differ |

**On Linux, with both:** `test_si.py` 1605 of 1605, `test_secret_guard.py` 511, `test_config_dir.py` 133, `test_import.py` 235, `test_team.py` 64, `test_track.py` 24. GitHub's full run comes when 0.2.139 is released.

## Tried, not joined

Five experiments without a count, each put on `189a9cf2` in a folder that is gone again. Each fits alone. With all five in, on Linux: `test_si.py` 1614 of 1614, `test_sync.py` 165, `test_import.py` 237, `test_config_dir.py` 133.

| Experiment | Files under `plugin/` | Clashes with |
|---|---|---|
| 360 (row 96) | `lib/history.sh`, `note.sh`, `page-edit.sh`, `sync.sh` | 364, in three places of `mode_undo`; 361, in one line of `docs/limits.md` |
| 361 (row 97) | `lib/import.sh`, `note.sh`, `skills/learn-repo/SKILL.md` | 360, in that line |
| 362 (row 95) | `lib/own.sh`, `win/own.ps1` | nothing; it stands on the repair of row 116 |
| 363 (row 113) | `lib/page-edit.sh`, one line of `si.sh` | nothing |
| 364 (row 118) | `lib/history.sh`, `win/si.ps1` | 360 |

- **Order:** 361, 363 and 362 in any order, then 364, then 360, whose three lines go on top of the new `mode_undo`: `UNSENT=""` among the locals, `sync_gone` behind `hist_add replace`, `printf %s "$UNSENT"` behind the lines of `done_`. When both come in, no count has seen them together, so the probes of both run again on the join.
- **364 has a fault:** when one undo spans several files, as after `old-notes copy`, and is stopped between two of them, the rest stays and `undo` says that nothing is left. Told to its thread before its count.
- **Room:** `si.sh` has 600 of 600 lines, with all five too. 363 changes one line there and adds none.
