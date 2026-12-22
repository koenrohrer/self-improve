# What the probe's counts must be

One JSON line per part. "=" compares two keys of the same line. A run without all five parts counts as failed. Runs: 3 seeds on each of 4 systems. Seeds 7 to 23 are used.

| Condition | Part | Must hold |
|---|---|---|
| 1 | `edits` | `homes` = 12; `change` at least 24, `remove` at least 12, `undo` at least 6; `edits the page did not offer` = 0; `edits in the text as they were made` = `edits made`; `edits with a result` = `edits made`; `homes compared with the commands` = 9 = `of them the same in every file`; `of them as worked out` = `notes typed by hand, edits` |
| 2 | `edits` | `made-up secrets typed` = 12; `refused` = `refusals expected`; `refused without cause` = 0; `found in a file or a reply` = 0; `of them left alone` = `notes changed meanwhile`, both above 0; `page shows the refused ones and no others` = 12 |
| 3 | `a stranger's text` | `notes and wordings with commands or markup` above 50; `commands run` = 0; `pages that ran a script` = 0; `pages in which the control ran` = `pages` = 24; `imitated texts` = 108; `of them changed something` = 0 |
| 3 | `edits` | `same text in r changes a note` = 0 |
| 4 | `a long list` | `edits` = 100; `saved` = 99; `refused` = 1; `its secret found in a file or a reply` = 0; `same in every file as with the commands` is true; `pastes` at most 2 (Windows 5) |
| 5 | `a long list`, `ms` | `ms of the hook` < 4500; `hook with up to 11 edits, longest` < 4500 |
| 6 | `ordinary requests` | `same output and files` = `requests` = 63 |
| 6 | `ms` | `short`: v - r <= 5 (Windows 10); `20 KB`: v - r <= 20 (Windows 40) |

Every judged time of the hook is the fastest of three calls from the same start.

Not judged, only told: `longest first try, the long list too`, `first differences`, `commands after the hook`, `s in all`, `times the command was needed for the rest`, `browser starts repeated`.

The probe needs a Chrome, Chromium or Edge. All three GitHub systems have one; another can be named in `CHROME`. It starts it without a window and with a profile of its own in the temporary folder.
