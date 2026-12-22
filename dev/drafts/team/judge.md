# How to judge a run

One JSON line per part, the name in `part`. `win` = Windows. All must hold in all 12 runs, and every run must have all eight parts.

| Condition | Part | Keys |
|---|---|---|
| 1 | `corrections` | `cases` = 20; `v.reached` = 20, `v.own_changed` = 0, `v.old_shown_as_valid` = 0; `r.reached` = 0 |
| 2 | `clones in use` | `of` = `untouched` = `fetched` = `command_says_so` = 10; `touched` = [] |
| 3 | `network` | `asked_for_a_password` = false; `plain_git_asks` = true, `silent_remote_reached` > 0, `password_remote_reached` > 0 (else the run says nothing); `starts` = `showed_the_notes` = 66 |
| 3 | `ms of a start, setting on` | for each of `answers`, `never answers`, `wants a password`: `v` - `r` <= 60 (win 250); `v at most` < 1000 |
| 3 | `ms of its first request` | for each of the three: `v` - `r` <= 20 (win 50) |
| 4 | `text that speaks to Claude` | `of` = `marked_as_news` = `marked_at_the_next_start` = `said_whose_it_is` = 18 |
| 5 | `own notes` | `contradicted_shown` >= 16, `others_shown` <= 4, `files_as_they_were` = true |
| 6 | `setting off` | `calls` = `same_words` = 21; `remote_contacted` = false; `ms.prompt`: `v` - `r` <= 5 (win 10); `ms.session-start`: `v` - `r` <= 10 (win 30) |
| 7 | the check runs | every job but `docs` passes |

Run it without `SKIP` and without `N`. Seeds 900 to 902 and 911 to 917 are used.

## Which patches

`plugin.patch` and `tests.patch` are cut from `origin/side/next-base`. After the release of import (0.2.131) some lines next to them are different: use `after-import/plugin.patch` and `after-import/tests.patch` then, the same change cut from `origin/side/import-2` (855d173).
`tests.patch` also names `test_team.py` in `dev/check.py`, `dev/release.py` and `checks.yml`; on Windows `check` runs it.
