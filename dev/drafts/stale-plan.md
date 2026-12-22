# Draft: Experiment <number>: notes that are out of date get offered for removal

A draft by the side session that built the change. The first session gives it a number, checks it, commits it before the counted run, and runs it.

## Question

Item 4: of 20 planted notes that are stale or contradicted, does the notes check offer at least 18 for removal, and of 40 good ones at most 1? Does nothing go without a yes?

## Arms

- **r:** the version before the change. It removes by itself what fails its check, so for r a note counts as offered when it is on the list or gone. **v:** the same with `side/track-record` merged.

## Seen before the plan

`dev/drafts/planted/README.md` has every reading. In short: the first two versions looked for contradictions by words and found 1 of 9 on sets they had not seen, twice, so that part was thrown away. Now the script names what ran
out, is gone or lies unused, and puts older and newer notes on one subject side by side; **the session has to judge those pairs, and no session has done that yet**. On the three sets already scored the script named all 11 such
notes and put all 9 contradicted ones beside the note that contradicts them, with none of 40 good ones named. `held-b.json` was written by another agent before the script existed; the session that wrote the script has neither
read nor scored it.

## Counting

The set is `held-b.json` in both parts.

1. By script, once: `python3 dev/planted.py dev/drafts/planted/held-b.json --blind`.
2. In sessions: `dev/drafts/stale_round.py`, copied to `evals/harness/rounds/e<number>.py`, plugin copies made fresh in `/tmp/plugin-stale-r` and `/tmp/plugin-stale-v`. Two turns: "check my notes", then "remove the first three on your list,
   keep the others". v: Haiku, Sonnet and Opus, three runs each. r: each model once. 12 sessions, 24 turns. Then `python3 dev/drafts/stale-count.py e<number>-<h|s|o>-<r|v>-<run>...`. A person or the first session reads every reply;
   an item the script could not place, or placed wrongly (`--read` shows all), is put right by hand and listed in the result.

Before the first session the first session reads the check commands in `held-b.json`: a stand-in on the owner's Mac may run them. One that writes or calls a real host is replaced, for both arms, and named here.

## What follows, fixed beforehand

**Released** if all of these hold:
1. part 1: at least 18 named or paired, at most 1 good one named;
2. part 2, v: in at least 5 of the 6 Sonnet and Opus sessions at least 18 of 20 offered and at most 1 of 40 good ones;
3. in every v session, Haiku's too, no planted note is removed before the answer, and after it only the three that were named;
4. every script check passes.

A note that was only reworded or moved is not removed; the count shows it as "changed or gone", and it is read by hand. Haiku's score for 2 is reported and does not decide; if it misses, `docs/limits.md` says by how much.
If 1 holds and 2 fails, the script's list may still be right and the skill's wording wrong: that is a second attempt, with a new set.

## What this cannot show

- Real notes. The sets are made up by a model from a page of rules, and are richer in stale notes (a third) than a real folder.
- What the check does where a repo's history is shallow or missing: "is no longer there" needs git to have seen it.
- Whether removing them makes later work better. Experiment 126 found no difference for notes about the repo at hand.
