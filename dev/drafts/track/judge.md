# What a script has to find, for each condition of the plan

`probe.py` prints six JSON lines per run. 12 runs: seeds 5101, 5102 and 5103 on three systems of GitHub's and on the owner's Mac. A run without all six lines, or fewer than 12 runs, is a "no".

| Condition | Part | Key | Has to be |
|---|---|---|---|
| 1 the counts | replay | `events` | 200 |
| | | `counts that differ`, `answers not foreseen` | 0 each |
| | | `notes compared`, `of them with a count` | at least 40, at least 10 |
| | | `requests a note came up for`, `corrections`, `re-checks` | at least 63, 18 and 14 |
| | | `undone`, `topics outside the session` | at least 1 each |
| 2 the text | text | `answers compared` | at least 150 |
| | | `independent messages` | 200 |
| | | `answers that differ`, `error text or another exit status`, `messages answered differently` | 0 each |
| 3 secrets | removed secrets | `planted`, `were in the record` | 5 each |
| | | `left in the record` | 0 |
| 4 the time | ordinary prompt, ms | `v - r, median of pairs` | at most 5; on Windows at most 10 |
| | | `r - r, median of pairs` | between -2 and 2, or the run is repeated once |
| 5 the checks | not in the probe | the `checks` run on GitHub for the commit with the patch, and `dev/check.py` and `dev/test_track.py` on the owner's Mac | all pass; only the check count in the changelog is left out here |

The lower limits hold for every seed by the way the events are drawn: 200 events of fixed kinds, never fewer than four notes a request can be about, ten comparisons, each right after such a request. A run below one of them did not do what the plan says.

Reported, not judged: `undo refused`, the medians `r` and `v`, and the parts `other prompts, ms, median of pairs` and `other calls, ms, median of pairs`.

```python
def holds(d, windows):       # d: part -> the JSON of one run
    a, t, z, p = d["replay"], d["text"], d["removed secrets"], d["ordinary prompt, ms"]
    return [a["events"] == 200 and a["counts that differ"] == a["answers not foreseen"] == 0 and a["notes compared"] >= 40 and a["of them with a count"] >= 10 and a["requests a note came up for"] >= 63
                and a["corrections"] >= 18 and a["re-checks"] >= 14 and a["undone"] >= 1 and a["topics outside the session"] >= 1,
            t["answers compared"] >= 150 and t["independent messages"] == 200 and not any(t[k] for k in ("answers that differ", "error text or another exit status", "messages answered differently")),
            z["planted"] == z["were in the record"] == 5 and z["left in the record"] == 0,
            p["v - r, median of pairs"] <= (10 if windows else 5) and abs(p["r - r, median of pairs"]) <= 2]
```
