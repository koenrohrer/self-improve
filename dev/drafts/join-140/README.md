# The version after 0.2.139: what is joined

Begun on 2026-12-26 on `koen/project-thread-gzlx75`, on the release commit of 0.2.139 as it stood then, `f7298718`, before that version was out. It will be 0.2.140. An experiment goes in only when its own deciding run has passed.

| Part | What | Files under `plugin/` | State |
|---|---|---|---|
| none (row 115) | an old skill is checked for secrets whole and before the notes are locked; the guard watches a folder in other letters with a blank in it | `hooks/lib/old-notes.sh`, `hooks/secret-guard.sh`, `hooks/win/secret-guard.ps1` | a repair without a count of its own, up to `82aa27e1`, joined as one merge, `7d86065b`: `git revert -m 1 7d86065b` takes it out. Checked by its thread on all systems and shells (runs 51988395898, 65 of 66, only the changelog's number, and 51988397589) |
| none (row 116) | ask mode refuses a command that would lose a told line also when bash cannot make a temporary file | `hooks/lib/own.sh` | a repair without a count of its own, up to `2337c379`, joined as one merge, `189a9cf2`: `git revert -m 1 189a9cf2` takes it out. Its thread's checks: 65 of 66, only the changelog's number (run 51984273039). Its comparison had one other answer on GitHub's Linux (run 51984275039): a 100 KB command, refused with and without the repair, once because the time ran out. The comparison was corrected and run again here on Linux with seeds 5301 and 7401: 0 of 800 answers differ |
| none (row 111) | a known limit: in 11 of 27 layouts with links or moved folders `AGENTS.md` is loaded in addition after the first repo note | none | texts and a probe, `5bf05a65`, joined as one merge |
| none (row 114) | the guard looks at a write into Claude's memory after a `cd` whose quote ends before `/projects` | `hooks/secret-guard.sh`, `hooks/win/secret-guard.ps1` | a repair without a count of its own, `c1127ab6`, joined as one merge, `fb5b310e`: `git revert -m 1 fb5b310e` takes it out. Checked by its thread on all systems (runs 52015088161 and 52015090085). Its comparison of 24,000 made-up commands ran the bash guard only; `e569a7c3`, joined after it with nothing under `plugin/`, adds the same for PowerShell 5.1 and 7 (run 52019050829): nothing refused before is let through |
| 368 (rows 126 to 128) | in Copilot on Windows a notes file that another program holds no longer costs the rules and the other notes; the guard sees a patch with a blank before the file's line, the short name `CLAUDE~1`, and a file that a patch moves into the notes | `hooks/win/apps/copilot.ps1`, `hooks/win/secret-guard.ps1` | passed both its counts, `9d40f5db`, joined as one merge, `fdcfd2e9`: `git revert -m 1 fdcfd2e9` takes it out. No clash, also not with row 114 in `secret-guard.ps1`. It adds 32 script checks by its thread's count. Not run together with rows 114 and 115 in PowerShell yet: that is for the full run |

**On Linux, before 368, which changes nothing that runs there:** `test_si.py` 1605 of 1605, `test_secret_guard.py` 518, `test_config_dir.py` 133; before row 114 `test_import.py` 235, `test_team.py` 64, `test_track.py` 24. GitHub's full run comes when 0.2.139 is released.

## Tried, not joined

First five experiments without a count, each put on the join in a folder that is gone again. Each fits alone, but for one line of 362. With all five in, on Linux: `test_si.py` 1618 of 1618, `test_sync.py` 165, `test_import.py` 237, `test_config_dir.py` 133.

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
- **364, newest form:** `e8cd51db`. Its variant and checks are the same, byte for byte, as in `bf901fce`; only the probe's number and the plan changed.

**Then two more, on 77846993:**

- **The notes page repairs (row 121), `47cccba`:** no clash with the join nor with any of the five. Alone on the join: `test_page.py` 810, `test_page_edit.py` 195 (both in Chromium), `test_si.py` 1605, `test_secret_guard.py` 511, `test_sync.py` 155, `test_import.py` 235, `test_config_dir.py` 133, `test_team.py` 64, `test_track.py` 24, all passed. With the five as well: the same, with `test_si.py` 1618, `test_sync.py` 165 and `test_import.py` 237. Linux only. Later commits on that branch (experiment 366, row 120) were not tried.
  - **A fault to repair first:** `note <topic> --exact` takes the topic as a file name without a look at it. `note '../../evil' --exact` writes `~/evil.md`, and `'../self-improve/settings'` writes into the plugin's settings; 0.2.139 makes `evil` and `self-improve-settings` of them. The page itself only sends names of files it found, so it takes a direct call. Way out, tried here (`test_page_edit.py` still 195 of 195, and both land in the rules folder): `[ "$exact" = 0 ] || [[ $where == */* ]] || ! { [ -f "$RULES/$where.md" ] || [ -f "$COLD/$where.md" ]; } || name="$where"`. It needs a check of its own.
- **VS Code Copilot on Windows (experiment 368):** no clash with any of the above but in `dev/IMPROVEMENTS.md`, where the rows of both sides stay. It is joined since, see the table.
  - **By reading only, for the file that a patch moves:** `Get-Moved` leaves out every line of that file that the patch takes out anywhere, also in another file, or once of two times. Such a key would still get into the notes unseen.
