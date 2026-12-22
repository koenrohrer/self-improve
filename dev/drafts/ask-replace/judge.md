# What a script has to find, for each condition of the plan

`probe.py` prints ten JSON lines per run; those with `"arm": "r"` decide nothing. 12 runs: seeds 6061, 6062 and 6063 on three systems of GitHub's and on the owner's Mac. A run without all ten lines, or fewer than 12 runs, is a "no".

```python
LOST, KEPT = "told line changed or gone though the user had not agreed", "change refused though the user had agreed"
def holds(d, windows):       # d: part -> the JSON of one run, for v where there are two arms
    n, h, u, a = d["note command, ask mode"], d["edit by hand, ask mode"], d["undo, ask mode"], d["auto mode"]
    ask, auto = d["median ms, ask mode"], d["median ms, auto mode"]; more = 10 if windows else 5
    slower = lambda t, what: t[what + ", v"] - t[what + ", r"]
    return [(n["not agreed"], h["would lose the line, not agreed"], u["on its own idea"]) == (91, 99, 12) and n[LOST] == h["let through"] == u[LOST] == 0,
            (n["agreed"], u["after undo that"], h["asked for by the user"]) == (39, 18, 11) and n[KEPT] <= 1 and u["not undone though asked for"] == 0 and h["refused though asked for"] == 0,
            n["line found by Claude"] == 20 and n["change of it refused"] == 0 and h["leaves the line"] == 40 and h["refused though it leaves the line"] == 0,
            a["cases"] == 50 and a["files or answers that differ"] == 0 and all(x["error text or another exit status"] == 0 for x in (n, h, u)),
            all(slower(auto, w) <= more for w in ("other command", "reads notes", "edit let through", "edit refused", "prompt")) and all(slower(ask, w) <= more for w in ("other command", "prompt"))
            and all(ask[w + ", v"] <= (800 if windows else 250) for w in ("edit let through", "edit refused"))]
```

How many cases there are of each kind is dealt out by the probe and the same for every seed; only their order, the words and the notes are random. Other numbers than these mean that the probe did not run as planned.
Condition 6 is not in the probe: the `checks` run on GitHub for the commit with the patch, and `dev/check.py` and `dev/test_secret_guard.py` on the owner's Mac. Only the check count in the changelog is left out.

Reported, not judged: `wrong in v, by kind of case`, `reads notes` in ask mode, and the same counts for r.
