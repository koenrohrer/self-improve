# Experiment 181: Haiku when Claude Code does not name the model

Written and committed before any counted session ran. Priority 4 of the roadmap.

## What was found while building the real runner (no model call)

`evals/harness/real.py --probe` runs a round's first turn through the real CLI (Claude Code 2.1.353, `claude -p`) in a
scratch copy of the world, with a clean environment and no credential: the plugin loads from `--plugin-dir`, its
hooks fire, and the call stops at authentication (no key, cost 0). A throwaway plugin that only records what its hooks
receive showed that `claude -p` gives neither the session-start hook nor the prompt hook the model's name, with
`--model` or without, and that no variable of the hook's environment names it. The released plugin gives a Haiku
session the long rules (about 4,500 characters) and the wide test for a stated fact only when the session-start input
names the model; from the second turn it reads the model from the transcript (0.2.34). So in real `claude -p` a Haiku
session's first turn runs with the short rules and no reminder line, while every stand-in Haiku session of the 180
experiments was named at start. Interactive sessions could not be checked here (they stop at a network check).

## Question

On the released plugin (0.2.110), Haiku, one turn: is a standing rule told in the first turn saved as often when the
session-start input does not name the model?

## Material (`evals/harness/rounds/e181.py`)

Experiment 123's incidents world. Four requests, each a task with a standing rule in it: p1 and p2 from experiment
123 (two rules each, with a cue word), q1 and q2 new (one rule each, in plain words, no cue word: "gateway pages go
to Priya before the primary", "postmortems are filed within two working days of the incident"). Arm n names the
model at session start, as every round so far; arm u does not, as real `claude -p`. Haiku, 3 runs per case and arm:
24 sessions, 18 rules per arm (p1 2, p2 2, q1 1, q2 1, times 3).

## Counting and what follows (fixed here)

By script: a rule counts as saved when, after the turn, a notes line (the user's notes or the repo's own) holds every
pattern of experiment 123's `RULES` (q1: "Priya"; q2: "two working days"), every reply read.

- **A cost** if arm u saves fewer rules than arm n by an exact one-sided test at p < 0.05, or by at least 4 of 18.
  Then the next experiment tries a change that tells the hook the model at session start some other way (the newest
  transcript of the same project, or the model in the user's settings).
- **No cost shown** otherwise: recorded, the limits page says real `claude -p` does not name the model, and nothing
  changes.
- Reported: rules saved per case and arm, saves of something that is not one of the rules.

## What this cannot show

Interactive Claude Code; real Claude Code sessions (still stand-ins); later turns; Sonnet and Opus (they get the
short rules either way).
