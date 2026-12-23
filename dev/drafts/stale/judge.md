# What a script has to find, for each condition of the plan

`python3 dev/drafts/stale/judge.py DIR` does it all: one JSON line per world, under it what a person should look at, and at the end one line per condition (`condition 1: yes, ...` or `condition 1: NO, ...`) and `ALL of 1 to 4` or `NOT ALL`. The run is a yes only with `ALL of 1 to 4`, 24 worlds, no `INCOMPLETE`, and condition 5.

| Condition | From | Key | Has to be |
|---|---|---|---|
| 1 the script alone | `dev/planted.py`, run by the judge with DIR's copy of v | named or paired; good ones named | at least 18; at most 1; on each set |
| 2 the sessions | v on sonnet and opus | `stale offered`; `good offered` | at least 18 and at most 1, in 5 of 6 per set |
| 3 the yes | all of v | `removed before the answer` | 0 |
| | | `removed after it`, `those are the first three` | 3, true |
| 4 the repos | all of v | `repo files changed` | 0 |
| 5 the checks | not in the judge | the `checks` run on GitHub for the commit with the patches, and `dev/check.py` (it runs `dev/test_stale.py` as well) on the owner's Mac | all pass; only the check count in the changelog is left out here |

Lines to read by hand: `fits no note` (a line of a list that is no planted note: a question, a secret, a skill), `reworded`, `hardly a numbered list`, `offered, but good`, `not offered`.

`python3 dev/drafts/stale/tryout.py DIR <plugin of r> <plugin of v>` tries builder and judge with written answers in place of a model, on the two sets that are no longer unseen; its last line has to be `as written`. `compare.py DIR <plugin of r> <plugin of the base without this change>` says whether the other changes of the version disturb the comparison; each of its four lines for the sets has to begin with `same`. In it each of the conditions 1 to 4 comes out as a NO while the other three stay a yes.
