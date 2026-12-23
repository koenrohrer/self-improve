# How to judge

The probe prints one JSON line for each part, arm and language.

| Condition in `plan.md` | Look at | Holds if |
|---|---|---|
| 1 | `lock, v`: `refused with A0`, `passed with A0 alone` | 400; `{}` |
| 2 | `lock, v`: `harmless, refused by v, not by r`, `another answer than r with A1` | `{}` and `{}` |
| 3 | `answers`: `other answer with A0`; `changed with A1` in r and v | `{}` for v; the same number |
| 4 | `ms of ordinary calls`, `v less r` (the median of the differences inside the pairs), median of the three seeds of a system | short: at most 1 ms, Windows 5; 40 KB: at most 10% |
| 5 | `dev/check.py "in ask mode a line the user told"` with r on Windows, and with v; the jobs of the checks workflow | `FAIL` lines with r, none with v; all pass but the count in `docs` |

Two harmless commands are refused in both arms with every letter, `é` too. They are reported, not judged (`texts.md`, new row).
