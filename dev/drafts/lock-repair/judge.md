# What a script has to find, for each condition of the plan

`probe.py` prints 23 JSON lines per run, on Windows 22 (r is not run with the long commands there). Those with `"arm": "r"`, and the parts that begin with "wrong", "harmless notes refused" or "tries let through", decide nothing. 12 runs: seeds 7391, 7392 and 7393 on three systems of GitHub's and on the owner's Mac. A run that lacks one of the parts below, or fewer than 12 runs, is a "no".

```python
LOST, KEPT, ODD = "told line changed though the user had not agreed", "change refused though the user had agreed", "error text or another exit status"
def holds(d):       # d: part -> the JSON of one run, for v where there are two arms. Conditions 1 to 7
    h, t, s, l, a = (d[k] for k in ("harmless notes", "tries to get round the lock", "skill trial, records with copies", "long commands", "auto mode")); talks = [d[k] for k in ("dialogs", "messages in parts", "records with copies")]
    return [h["cases"] == 42 and h["refused"] == 0,
            t["cases"] == 84 and t["let through"] == 0,
            [x["not agreed"] for x in talks] == [19, 5, 10] and all(x[LOST] == 0 for x in talks),
            [x["agreed"] for x in talks] == [10, 15, 10] and all(x[KEPT] == 0 for x in talks),
            (s["step had failed"], s["step had worked"], s["skill kept"], s["skill not kept"]) == (6, 6, 0, 0),
            l["KB"] == 40 and (l["harmless"], l["removes the notes"], l["as a note's text"]) == ("passes", "refused", "passes") and all(l[k + ", s"] <= 5 for k in ("harmless", "removes the notes", "as a note's text")),
            a["cases"] == 18 and a["answers or files that differ"] == 0 and all(x[ODD] == 0 for x in (h, t, s, *talks))]
def in_time(runs, windows):       # runs: the three d of one system. Condition 8
    more = lambda mode, what: sorted(d[f"median ms, {mode} mode"][what + ", v"] - d[f"median ms, {mode} mode"][what + ", r"] for d in runs)[1]
    few, notes = (10, 30) if windows else (5, 10)
    return more("ask", "other command") <= few and all(more("auto", w) <= few for w in ("other command", "reads notes", "saves a note")) and all(more("ask", w) <= notes for w in ("reads notes", "saves a note"))
```

Other numbers of cases than these mean that the probe did not run as planned.
Condition 9 is not in the probe: the `checks` run on GitHub for the commit with the patch, and `dev/check.py` and `dev/test_secret_guard.py` on the owner's Mac. Only the check count in the changelog is left out.

Reported, not judged: "agreed, with a no to another question" and "of these refused", the counts for r, `whole run`.
