# What a script has to find, for each condition of the plan

`probe.py` prints two JSON lines per run: `"part": "import"` and `"part": "prompt, ms, median of 41"`. 12 runs: seeds 3041, 3042 and 3043 on three systems of GitHub's and on the owner's Mac. A run without both lines, or fewer than 12 runs, is a "no".

| Condition | Part | Key | Has to be |
|---|---|---|---|
| 1 nothing lost or doubled | import | `repos` | 20 |
| | | `lines that are not empty` | over 1,000, or the probe tried nothing |
| | | `lost`, `doubled`, `words changed on the way into the list`, `words from a line that is not named`, `count line wrong`, `error text or another exit status` | 0 each |
| 2 what was chosen, and only that | import | `chosen` | over 50 |
| | | `saved word for word, once` | equal to `chosen` |
| | | `saved without being chosen` | 0 |
| 3 secrets | import | `secrets` | over 10 |
| | | `secrets printed or saved` | 0 |
| 4 the files | import | `files changed` | 0 |
| 5 the time | prompt, ms, median of 41 | `v` - `r` | at most 5; on Windows at most 10 |
| 6 the checks | not in the probe | the `checks` run on GitHub for the commit with the patch, and `dev/check.py`, `dev/test_import.py` and `dev/test_secret_guard.py` on the owner's Mac | all pass; only the check count in the changelog is left out here and written with the release |

Reported, not judged: `clean texts called a secret`, `slowest list, s`, `files`, `offered`.

```python
def holds(d, windows):       # d: part -> the JSON of one run
    a, t = d["import"], d["prompt, ms, median of 41"]
    return [a["repos"] == 20 and a["lines that are not empty"] > 1000 and not any(a[k] for k in ("lost", "doubled", "words changed on the way into the list", "words from a line that is not named", "count line wrong", "error text or another exit status")),
            a["chosen"] > 50 and a["saved word for word, once"] == a["chosen"] and a["saved without being chosen"] == 0,
            a["secrets"] > 10 and a["secrets printed or saved"] == 0,
            a["files changed"] == 0,
            round(t["v"] - t["r"], 1) <= (10 if windows else 5)]
```
