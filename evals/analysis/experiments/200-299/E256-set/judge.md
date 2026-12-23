# How to judge

The probe prints one JSON line for each part, arm and language.

| Condition in `plan.md` | Look at | Holds if |
|---|---|---|
| 1 | `guard, v`: `stopped with A0`, `stopped with A1`, `missed with A0 alone`; `guard, r`: `stopped with A1` | the two are the same; `{}`; v's `stopped with A1` not below r's |
| 2 | `guard, v`: `refused by v, not by r`; `real text`: `by v only` | `[]` in both languages; `[]` for each file |
| 3 | `helpers, v`: `other answer with A0`, `another answer than r with A1` | no name that begins with `sessions` or `try`; `{}` |
| 4 | `ms of ordinary calls`, `v less r` (the median of the differences inside the pairs), median of the three seeds of a system | under 30 KB: at most 1 ms, Windows 5; of 30 KB: at most 10% |
| 5 | job `old` with r on Windows, and with v; the jobs of the checks workflow | `FAIL` lines with r, none with v; all pass but the count in `docs` |

The two cases that begin with `ask mode` are reported, not judged: they show a fault in `own.sh` that this patch leaves as it is.
