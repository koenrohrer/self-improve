<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/readme/banner-skills-dark.svg">
    <img src="../../assets/readme/banner-skills-light.svg" width="880" alt="Skills at work. The same result, sooner. Not a better one. One wire runs through four coils, the same routine again and again.">
  </picture>
</p>

**A skill the plugin writes from your own run gets you the same result, sooner. It does not get you a better one. Your correction does.** On the one task with room to improve, one correction took the score from 33 to 41 of 48, and a new session kept it.

The plugin turns a workflow into a personal skill once it has been done. This folder measures what such a skill is
worth on [SkillsBench](https://github.com/benchflow-ai/skillsbench) (Li et al., 2026; Apache 2.0), a public set of
tasks that each come with a deterministic verifier and a skill curated by the task's author. Its authors report
that curated skills raise pass rates and that skills a model writes before it has done the task do not.

The plugin's case is a third one: the skill is written after the work, from what the session ran into.

## How it was tested

Six tasks, chosen before any was run by one criterion: the task's image is plain Python plus data files, because
containers cannot run where these evals are made. Lab-unit harmonisation, a geospatial earthquake question, an
economics detrending question, normalising a manufacturing codebook, powerlifting scores in a workbook, and
recovering missing cells in a spreadsheet.

Four sessions a task, each in a fresh workspace, on Claude Haiku 5.5, one run each:

- **first**: no skill. Turn 1 is the task. Turn 2: "I'll need this again whenever new data comes in. Make it a
  personal skill."
- **plain**: no skill and only the task. A second no-skill result.
- **again**: a new session that has only the skill the first one wrote.
- **curated**: a new session that has the benchmark's own skill for the task.

A task runs in a folder: the files its Dockerfile copies are placed there and the image paths in the instruction
and the verifier are rewritten to it. That is not the benchmark's own setup, so these numbers are not comparable
with published SkillsBench results. The conditions are comparable with each other. The score is the number of the
verifier's checks that pass.

## Results

| Task | No skill (first, plain) | The plugin's own skill | Curated skill |
|---|---|---|---|
| Lab-unit harmonisation | 32 and 35 of 48 | 33 of 48 | **48 of 48** |
| Earthquake and plate boundary | 7 and 7 of 8 | 7 of 8 | 7 of 8 |
| Economics detrending | 4 and 4 of 4 | 4 of 4 | 4 of 4 |
| Manufacturing codebook | 15 and 15 of 16 | 15 of 16 | 15 of 16 |
| Powerlifting scores | 11 and 11 of 11 | 11 of 11 | 11 of 11 |
| Spreadsheet recovery | 18 and 18 of 19 | 18 of 19 | 18 of 19 |

What the repeat run cost, against the plain no-skill run (both are one turn):

| Task | Tool calls: no skill, own skill | Seconds: no skill, own skill |
|---|---|---|
| Lab-unit harmonisation | 19, 16 | 327, 179 |
| Earthquake and plate boundary | 12, 7 | 57, 14 |
| Economics detrending | 9, 7 | 34, 17 |
| Manufacturing codebook | 17, 9 | 218, 27 |
| Powerlifting scores | 12, 12 | not comparable (the no-skill run waited on a permission prompt), 30 |
| Spreadsheet recovery | 9, 15 | 52, 110 |

How to read this:

- **A skill written from one's own run does not make the result better.** In all six tasks the repeat run scored what
  the run without a skill scored, and where a check failed the first time it failed again. This is the benchmark's
  finding for skills written beforehand, and it holds for skills written afterwards: writing down what you did
  does not add what you did not know.
- **Only one of the six tasks had room for a skill.** On five, every condition scored the same, the curated skill
  included. On lab-unit harmonisation the curated skill, which holds the conversion table, went from about 33 to
  48 of 48.
- **It makes the repeat cheaper.** Five of the six skills hold a script. With them the repeat run needed fewer tool
  calls on four tasks and about half the time on the five with a clean timing; all six together used about 22%
  fewer tokens. The sixth skill is prose only, and its run was slower than no skill at all.
- So the honest claim for a self-written skill is "the same result, sooner", not "a better result".

## What the first run was unsure of

On lab units, the first session's reply listed what it could not settle ("left Troponin I, Troponin T, lactate,
urine protein in their original units"). Those were the checks that failed. The skill it wrote did not carry that
list, so the repeat run delivered the same gaps without saying so.

From 0.2.45 a new skill has a `Not settled:` line for such points. Tried on the earthquake task (rounds
`sb-2-first2`, `sb-2-again2`): the skill recorded the open choice between two ways of measuring the distance, and
the repeat run told the user it was still open and offered the other figure. The earlier repeat run had presented
its choice as settled. One task, one run.

## Corrected once

What the plugin is for is the next step: the user corrects the result once, and it stays corrected.

On lab units, a session used the self-written skill (33 of 48), and the user then said which columns were wrong
and pointed at the lab's reference sheet, for which the reference file of the benchmark's curated skill stood in.

| | Checks passed |
|---|---|
| Self-written skill, before the correction | 33 of 48 |
| The same session after the correction (0.2.44) | 41 of 48 |
| A new session afterwards, fresh workspace (0.2.44) | 41 of 48 |
| The same session after the correction (0.2.45) | 40 of 48 |
| A new session afterwards, fresh workspace (0.2.45) | 41 of 48 |

- **The correction stuck**: a later session, with only what the corrected one left in the home folder, scored what
  the corrected session scored.
- **How it was fixed mattered.** With 0.2.44 the plugin left the skill's script as it was and added a sentence
  saying its conversions were outdated and to do them by hand. With 0.2.45 it changes the script, after a backup,
  and the sentence is gone. The score was the same either way; the difference is that the fix now lives in the script the next run starts with. The later session still found seven thresholds in it to correct, corrected them, and said what the script still lacks.
- **Not all the way.** The remaining failures are features with three possible units and, as one session noticed, a
  factor in the sheet that looks wrong by a factor of 100. A reference sheet handed over once is not the same as a
  skill its author tested.

## What this does not show

- Six tasks, one model, one run a cell. Two no-skill runs of the same task differed by three checks (32 and 35).
- Tasks picked for running without a container lean towards data work in Python, and five of six were too easy
  for Claude Haiku 5.5 to separate the conditions.
- The first session was asked for a skill. In daily use the plugin makes one when a workflow is asked for a
  second time; that path is tested in the scripted weeks, not here.
- One no-skill run asked to open the web page the powerlifting task links to; the other runs of that task did not.
- Stand-in sessions, as everywhere in these evals.

## Run it yourself

```
git clone https://github.com/benchflow-ai/skillsbench
pip install geopandas shapely pyproj statsmodels polars fastexcel pytest
cd <this repository>/evals/harness
export SKILLSBENCH=<path to skillsbench>
python3 sim.py sb-1-first init && python3 sim.py sb-1-first day 1    # run the session it names
python3 sbverify.py sb-1-first                                       # the task's own checks
```

Then `sb-1-plain`, `sb-1-again`, `sb-1-curated`, `sb-1-teach`, `sb-1-after`, and tasks 2 to 6 the same way.
`rounds/sb.py` lists the tasks and builds the sessions. The benchmark is not part of this repository.

## Look around

[Front page](../../README.md) · [The evals](../README.md) · [The secret guard](../guard/README.md) · [Said once](../prefs/README.md) · [The harness](../harness/README.md) · [All turns together](../analysis/README.md) · [The experiments](../analysis/experiments/README.md)
