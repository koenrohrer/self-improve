# What a script has to find, for each condition of the plan

`probe.py` prints five JSON lines per run. 12 runs: seeds 5101, 5102 and 5103 on three systems of GitHub's and on the owner's Mac. A run without all five lines, or fewer than 12 runs, is a "no".

| Condition | Part | Key | Has to be |
|---|---|---|---|
| 1 the counts | replay | `events` | 200 |
| | | `notes compared` | over 80, or the probe tried nothing |
| | | `counts that differ` | 0 |
| | | `came up`, `corrected`, `re-checked`, `undone` | over 0 each |
| 2 the text | text | `answers compared` | over 150 |
| | | `independent messages` | 200 |
| | | `answers that differ`, `error text or another exit status`, `messages answered differently` | 0 each |
| 3 secrets | removed secrets | `planted`, `were in the record` | 5 each |
| | | `left in the record` | 0 |
| 4 the time | ordinary prompt, ms | `v - r, median of pairs` | WINDOWS |
| | | `r - r, median of pairs` | between -2 and 2, or the run is repeated once |
| 5 the checks | not in the probe | the `checks` run on GitHub for the commit with the patch, and `dev/check.py` and `dev/test_track.py` on the owner's Mac | all pass; only the check count in the changelog is left out here |

Reported, not judged: `undo refused`, `topics outside the session`, the medians `r` and `v`, and the part `other prompts, ms, median of pairs`.

```python
def holds(d, windows):       # d: part -> the JSON of one run
    a, t, z, p = d["replay"], d["text"], d["removed secrets"], d["ordinary prompt, ms"]
    return [a["events"] == 200 and a["notes compared"] > 80 and a["counts that differ"] == 0 and all(a[k] > 0 for k in ("came up", "corrected", "re-checked", "undone")),
            t["answers compared"] > 150 and t["independent messages"] == 200 and not any(t[k] for k in ("answers that differ", "error text or another exit status", "messages answered differently")),
            z["planted"] == z["were in the record"] == 5 and z["left in the record"] == 0,
            p["v - r, median of pairs"] <= PYLIMIT and abs(p["r - r, median of pairs"]) <= 2]
```
