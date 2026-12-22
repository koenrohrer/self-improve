# How the conditions are judged

`probe.py` prints one JSON line for each part. The run: `python -I -X utf8 probe.py <plugin of r> <plugin of v>` on `windows-2025`, every bash away, three seeds (1 to 3, 90 to 93, 101 to 103, 111 to 113 and 2001 to 2004 are used: take others), and once more with PowerShell 7 taken
away and `PARTS="app" SHELLS="5.1"`. `probe.yml` here is the whole setup: one job for each seed, part and shell, about 6 minutes side by side. It needs r in `probe-r/plugin`.
It runs on Windows only: on another system the probe prints one line that says so, since nothing of this change runs there.

| Condition | Line | Holds when |
|---|---|---|
| start | `app`, arm v, each shell | `start` is `{"rules":1,"notes":1,"how":1}` and `next_day` is 2 (a saved fact and the repo's own, once each) |
| resumed | `app`, arm v, each shell | `resumed.notes` = 1 and `resumed.rules` = 1; a text there instead means that the chat did not go on. `taken_over` true or false is both fine |
| save | `app`, arm v; `facts` | `failed` is 0 of 12; `saved` = `read_back` = `of` |
| guard | `app`, arm v | `guard` is `{"denied":7,"of":7}`; `shells` is not empty, and `failed` 0 says that each of them goes to the guard |
| guard | `hooks`; `made-up texts` | `missed`, `false alarms` and `broken` are 0 |
| other work | `app`, arm v | `other.denied` = 0 |
| bad days, no doubles | `hooks` | `passed` = `of` |
| time | `hooks`, `ms` | "guard, a note" minus "the port's guard, a note": the median of the three seeds is at most 150, for each shell; the hook file has one `preToolUse` entry |
| Claude Code | `checks.yml` on the same commit | every job that passes on r passes; `git diff <base of v> -- plugin/hooks/hooks.json` is empty |

Arm r is there to show what the change does: `start` all 0 is expected, and fewer than 7 of 7 for `guard.denied`. If r does as well as v, the change is not needed and is not released.

## The first run does not count

On 69ee766 (run of `ci/copilot-probe-1`) every condition held but one: `facts` was 0 of 12, a fault of the probe, which put a topic of two words into the command without quotes. The checks on the same commit
failed once in the real app: the repo's own note was not handed over. VS Code gives a hook the folder now by its long name and now by its short one (`c:\Users\RUNNER~1\...`, seen in 3 of 18 looks), and the
start compared names. It now makes both long, with two tests that use a real short name. Then the whole run was done again, with the same conditions and seeds.
