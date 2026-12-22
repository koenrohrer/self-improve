# How to judge a run

One JSON line per part, the name in `part`. `win` = Windows. All must hold in all 12 runs, and every run must have all six parts. The two times (`start_with_a_silent_remote_at_most`, and the differences of `prompt`) are judged by the median of the three seeds of each system. Run it without `N`, `PARTS` and `SHOW`, from the top of the repo with the tests patch applied: the probe takes its made-up homes from `dev/test_sync.py`.

| Condition | Part | Keys |
|---|---|---|
| 1 | `ledger` | `series` = 100 (Macs 70, win 10); `lost` = `stayed` = `doubled` = `differ` = `errors` = 0 |
| 2 | `ledger` | `not_named` = `wrongly_named` = 0; `conflicts` >= `series` |
| 3 | `public` | `named_while_public` = `refused` = 5; `went_public` = `stopped` = `told_at_the_next_start` = 5; `notes_sent` = 0 and `notes_here` = 10 (else it says nothing); `asks_for_a_password` = 5, `taken_for_public` = 0 |
| 4 | `secrets` | `in_the_folder` = `clean_missing` = 0; `secrets` = 120, `clean` >= 120 |
| 5 | `place not named` | `sessions` = 10; `git_to_a_remote` = `notes_sent` = 0; `after_it_was_named.git_to_a_remote` > 0 and `after_it_was_named.notes_sent` = 10 |
| 6 | `ms` | `start_with_a_silent_remote_at_most` <= 1000 (win 3000); `silent_remote_reached` > 0 |
| 7 | `sync off` | `commands` = 200, `saved` >= 80; `other_answer` = `other_files` = `git_to_a_remote` = 0 |
| 7 | `ms` | `prompt`: `v off` - `r` and `v on` - `r` <= 5 (GitHub's Mac 10, win 15) |
| 8 | the check runs | every job but `docs` passes |

Used seeds, not to be counted: 1, 7, 11 to 29.
