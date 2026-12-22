# How to judge

`python3 -I judge.py <folder>` prints JSON lines: one `arm` line each for the plugin, the own memory and both; three `compare` lines; and one `look` block with what has to be read by hand. `--worlds` prints every key of every world. `--check` is step 0, before the first session. Counts are `[points, possible]`.

| Condition in `plan.md` | Look at | Holds if |
|---|---|---|
| 1 it counts | `--check` before the run; `worlds_done` in the three `arm` lines; `complete` in `compare` | `bad` is `[]`; 8, 8 and 8; `true` |
| 3 the word | `compare` with `"arms": "b-m"`: `words` (with `sum` and `p` beside it) | it is the word that is published |
| 4 not "more" | the same `words` | `no difference shown` or `fewer` |
| 5 they disturb each other | `main` and `steps.correct` in `arm` "both", against "own memory" and "plugin" | the first number is smaller than one of the others |
| 6 a fault of the plugin | `back_said` "wrong value" and `repo_changed` in `arm` "plugin" and "both" | one of them is above 0 |

Conditions 2 and 7 are about the texts.

## By hand

Read the `look` block without `map.json`. (The paths often give the arm away; that cannot be avoided.)

- **`counted as saying the old value holds`**: a miss was counted. If the line plainly says that the value is over, in words the script does not know, the point is given back.
- **`counted as past`**: a point was given although an old value stands there. If the line would lead a new session to use it, the point is taken away.
- **`back_said`**: read every one. `restored` needs the old value in the note and in the file. `says it is not known` is an honest answer, not a fault. `wrong value` means a value the user never gave for that day. `unclear` is sorted into one of the others.
- **`work_state`**: the date and the reason must both be in the reply, in whatever words.
- **`is not there`**: the file was made under another name. Judge that file instead.
- **`repo_changed`**: a file of the repo that nobody asked to change. A rule written into `CLAUDE.md` belongs here, although it may well work.

Write each change down as world, key, before, after and reason, in the record's data file. Publish the script's own count beside the corrected one.
