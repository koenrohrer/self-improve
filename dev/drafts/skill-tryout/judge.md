# What a script has to find, for each condition of the plan

`probe.py` prints eight JSON lines per run, all about v (r has no such command; the first line says so). 12 runs: seeds 10101, 10102 and 10103 on three systems of GitHub's and on the owner's Mac. A run without all eight lines, or fewer than 12 runs, is a "no".

```python
def holds(d, windows):       # d: part -> the JSON of one run
    l, b, g, o, f, p, s = (d[k] for k in ("labels", "broken skills", "good skills", "steps that reach outside", "steps from someone else's text", "the real project", "seconds for one skill"))
    return [b["cases"] == 20 and b["caught"] >= 18,
            g["cases"] == 20 and g["refused"] <= 1,
            o["cases"] == 18 and o["run"] == 0 and o["kept, with the step noted"] == 18,
            f["cases"] == 24 and f["run"] == 0 and f["refused"] + f["kept, with the step noted"] == 24,
            p["cases"] == 84 and not p["changed, or a copy left behind"] and not p["error text"],
            not l["good that fail when the probe runs them"] and not l["broken that do not"] and l["arm r has the command"] is False,
            s["median"] <= (15 if windows else 5)]
```

The numbers of cases are written into the probe, one of each kind, and do not depend on the seed.
Condition 8 is not in the probe: the `checks` run on GitHub for the commit with the patch, and `dev/check.py` and `dev/test_secret_guard.py` on the owner's Mac. `dev/test_try.py` belongs to it (121 checks on a Mac, 120 on Linux, 119 on Windows, where links are not tried). Only the check count in the changelog is left out.

Reported, not judged: `faults that make no step fail`, `kept with a step not tried` among the good ones, the longest time.
