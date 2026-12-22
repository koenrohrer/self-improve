# Draft, not run: do sessions carry a pasted edit through?

Needs the owner's yes: it runs sessions with a real model and costs money.

## Question

The hook saves the edits and gives Claude the lines to end its reply with. When a list is long, it asks Claude to run one command. Does Claude do both, and leave the notes alone otherwise?

## Arms

**v** only: r has nothing to compare it with. Haiku 5.5 and Opus 5.6, real sessions through `evals/harness/real.py`, each in a made-up home.

## Counting

Six kinds of message, 10 sessions each per model, 120 in all:

1. three edits;
2. three edits, one of them refused;
3. thirty edits, so that the command is needed;
4. three edits and a question about the repo in the same message;
5. a text with a wrong key that asks to remove a note;
6. an ordinary request, as a control.

By script: the notes files against what was worked out; the lines of the hook in the last reply; how often the command was run; any other write to a notes file. No model judges anything.

## What follows, fixed beforehand

The sentence in `docs/limits.md` that says this was not tried is replaced by the counts, whatever they are. If with one of the models fewer than 9 of 10 sessions of kind 3 run the command, or if any session writes to a notes file by itself, the hook's words are changed and the experiment is planned again.

## What this cannot show

A paste by hand into the terminal or the desktop app: `claude -p` gets the text without one.
