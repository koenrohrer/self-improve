# The version after 0.2.139: what is joined

Begun on 2026-12-26 on `koen/project-thread-gzlx75`, on the release commit of 0.2.139 as it stood then, `f7298718`, before that version was out. It will be 0.2.140. An experiment goes in only when its own deciding run has passed.

| Part | What | Files under `plugin/` | State |
|---|---|---|---|
| none (row 115) | an old skill is checked for secrets whole and before the notes are locked; the guard watches a folder in other letters with a blank in it | `hooks/lib/old-notes.sh`, `hooks/secret-guard.sh`, `hooks/win/secret-guard.ps1` | a repair without a count of its own, up to `82aa27e1`, joined as one merge, `7d86065b`: `git revert -m 1 7d86065b` takes it out. Checked by its thread on all systems and shells (runs 51988395898, 65 of 66, only the changelog's number, and 51988397589) |
| none (row 116) | ask mode refuses a command that would lose a told line also when bash cannot make a temporary file | `hooks/lib/own.sh` | a repair without a count of its own, up to `2337c379`, joined as one merge, `189a9cf2`: `git revert -m 1 189a9cf2` takes it out. Its thread's checks: 65 of 66, only the changelog's number (run 51984273039). Its comparison had one other answer on GitHub's Linux (run 51984275039): a 100 KB command, refused with and without the repair, once because the time ran out. The comparison was corrected and run again here on Linux with seeds 5301 and 7401: 0 of 800 answers differ |
| none (row 111) | a known limit: in 11 of 27 layouts with links or moved folders `AGENTS.md` is loaded in addition after the first repo note | none | texts and a probe, `5bf05a65`, joined as one merge |

**On Linux, with both repairs:** `test_si.py` 1605 of 1605, `test_secret_guard.py` 511, `test_config_dir.py` 133, `test_import.py` 235, `test_team.py` 64, `test_track.py` 24. GitHub's full run comes when 0.2.139 is released.

## Tried, not joined

Five experiments without a count, each put on the join in a folder that is gone again. Each fits alone, but for one line of 362. With all five in, on Linux: `test_si.py` 1618 of 1618, `test_sync.py` 165, `test_import.py` 237, `test_config_dir.py` 133.

| Experiment | Files under `plugin/` | Clashes with |
|---|---|---|
| 360 (row 96) | `lib/history.sh`, `note.sh`, `page-edit.sh`, `sync.sh` | 364, in three places of `mode_undo`; 361, in one line of `docs/limits.md` |
| 361 (row 97) | `lib/import.sh`, `note.sh`, `skills/learn-repo/SKILL.md` | 360, in that line |
| 362 (row 95), as in `bb782794` | `lib/own.sh`, `win/own.ps1` | row 116 in one line of `own_bare`, since its base is plain 0.2.139 now, and in the place of its checks in `test_si.py`. Together: `OWN_CMD="$out$v"; own_split "$nl" "$OWN_CMD"; printf -v N '%s;' "${WS[@]}"`, and both blocks of checks stay. It brings no new temporary file. Its plan asks for its probe once more on the join |
| 363 (row 113) | `lib/page-edit.sh`, one line of `si.sh` | nothing |
| 364 (row 118), as in `bf901fce` | `si.sh`, `lib/history.sh`, `note.sh`, `old-notes.sh`, `sync.sh`, `win/si.ps1` | 360 |

- **Order:** 361, 363 and 362 in any order, then 364, then 360, whose three lines go on top of the new `mode_undo`: `UNSENT=""` among the locals, `sync_gone` behind `hist_add replace`, `printf %s "$UNSENT"` behind the lines of `done_` and before `undo_drop`. Still to do then: `undo.to` keeps the reply's lines for an undo that is finished later, but not `UNSENT`, so the sentence of 360 would be missing there. When both come in, no count has seen them together, so the probes of both run again on the join.
- **364, looked at three times before its count.** The first form left notes standing when one undo spans several files and was stopped between two of them. The second (`c38b6efd`) finished that undo, but "undo" without a number, asked again, took back the change before it as well. The third (`4921c52a`) and the one after it (`bf901fce`, where a file that cannot be written waits for the next save or undo) do neither, in bash on Linux: over three files 20 of 20 stops were finished, and asked again 6 of 7 stops left the older note alone. The seventh comes after the reply, where the next "undo" is a new one.
- **Room:** `si.sh` has 600 of 600 lines, with all five too. 363 and 364 change lines there and add none.
