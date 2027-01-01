# What uses the tokens in a session with the plugin

A look at saved data, 2026-12-31: experiment 380, part 2 (288 sessions, 0.2.142), and the installed Claude Code 2.1.358 with a small
server in the model's place. No session with a model, nothing changed in the plugin. A token is taken as 4.2 bytes, which is a guess.

**Corrected on 2027-01-01: the shares below are wrong.** The guess of 4.2 bytes was too high; measured, it is about 2.7. The steps had been kept after all. Skills are 36% of the extra, the
texts at the start 26%, and only about 13% is more writing and thinking, not 53%. All steps together are 2.13 times, measured. See [where the length goes](../where-the-length-goes/plan.md).
The 1.9 itself was measured and stays.

## First: the 1.9 isn't tokens used

**The number counts how long the conversation was at its end, not what all its steps used together.**

- **Measured in the real Claude Code** (`real.py`): a helper with three steps of 21,100, 32,100 and 43,100 tokens is reported as 43,100, not
  as the sum of 96,300.
- **Seen in the data too:** w056 ran 16 shell commands in its second session and stands with 16,014 tokens. The sum of 16 steps would be far more.

So "took 1.9 times the tokens" in `README.md`, `plan.md` of 380 and the record of E380 should read: **"the conversations were 1.9 times
as long at the end".** The same holds for every token sum of this project that comes from helpers, such as the 531,108 of experiment 385.

**All steps together: about 2 times,** worked out in `cum.py`. Each step sends the whole conversation again. With 8,000 to 14,000 tokens
at the start it comes to 2.0 to 2.2 times. Most of that is read from the cache. If a read costs a tenth and a write 1.25 times the
normal price (assumed), it is still 2.0 to 2.1. What it means for the weekly limit isn't known.

## Where the extra length comes from

The 144 sessions with the plugin ended 2.97 million tokens longer than the others, about 20,600 each.

| Part | Share | How it is known |
|---|---|---|
| Skills read, mostly `capture-knowledge` and `skill-upkeep` | 25% | sizes measured; for Haiku worked out from the commands it used |
| Text at every start: the list of 15 skills (9.4 KB) and the short rules (3.2 KB) | 15% | measured |
| Text with the messages; on Haiku also the fuller rules (5.7 KB) | 6% | measured |
| Notes and the state file | 1% | measured |
| More commands, what they print, more thinking, longer replies | 53% | the remainder; not split, because output and thinking weren't kept |

| | Monday | Wednesday | Monday after | All | Shell commands |
|---|---|---|---|---|---|
| Haiku | 1.74 | 2.35 | 2.65 | 2.21 | 1.44 |
| Sonnet | 1.75 | 1.41 | 1.90 | 1.69 | 1.10 |
| Opus | 1.71 | 1.85 | 2.10 | 1.89 | 1.36 |

Each number is with the plugin against without. The last day is the longest because the weekly look back ran then, in 47 of 48 sessions.
Part 1 shows the same picture.

## How much is due to the test

- **The look back came in every third session.** For a user it comes once a week. Without the last day it is 1.78 instead of 1.93.
- **Nearly every session had something to save.** In the real Claude Code, with a scripted session of six messages and three commands each
  (`real.py`, on 0.2.146), the last request was 1.25 to 1.31 times as large when nothing was saved, and 1.54 to 1.59 times with two notes.
  The script does no more work and no more thinking with the plugin, so the second number is a lower bound.
- **Reading the skill as a file makes no real difference.** The real Claude Code puts the whole skill into the conversation too (14.2 KB), once.
- **The skill list is the same size** there, about 9 KB for these 15.
- **The cache doesn't change the 1.9,** because that number is a length.
- **Not known:** how long the longer paths and the line before each command in the test made it. They are there in both arms, but the plugin's
  sessions run more commands. Real sessions are often longer, which makes the fixed part smaller.

## Three possible savings

Sizes are worked out for part 2. All three together: 1.93 would become about 1.70. None is tested.

1. **The weekly look back only when a script finds something.** About 14% of the extra here, 8,600 tokens in each session that has one. For a user
   that is once a week, so little over a week. In 71 sessions with it (both parts) it led to three saved lines in two of them.
   Cost: a fact that the script doesn't see stays lost. These made-up weeks left little unsaved, so real weeks may give more.
2. **A shorter `capture-knowledge`, half of 14.9 KB.** About 7% here, 1,800 tokens in each session that saves. This is the one a user would notice
   most often. Cost: it holds the rules on where a note belongs, on secrets and on ask mode. A cut may lose saves or file them wrongly.
3. **Seven rarely used skills out of the list** (learn-repo, learn-reviews, share-notes, team-notes, notes-page, notes-cleanup, doctor). About 5%
   here, 950 tokens in every session, also when nothing is saved. Cost: they would start only by their command, no longer by a sentence such as "check my notes".

The secret guard is no saving: it puts nothing into the conversation unless it refuses.

## What would answer the rest

- **The 53%:** six sessions, one project on three models with and without the plugin, with the whole record kept (each step's use, output, thinking).
- **Saving 2:** the first row of 380 again with the short skill, at least the 8 projects of part 1 on three models, 72 sessions, against the
  same bar of 92% and with every wrongly filed note counted.

## Checked again

The release thread asked Claude Code 2.1.300 on a Mac, with a made-up home and a server in the model's place, about helpers whose steps have a known size:

| The helper ran | Its steps, tokens | Sum | Reported |
|---|---|---|---|
| in the foreground | 21,100, 32,100, 43,100 | 96,300 | 43,100 |
| in the foreground | 21,100, 45,300, 32,200 | 98,600 | 32,200 |
| in the foreground | 21,100, 32,100, 34,200, 43,150, 48,200 | 178,750 | 48,200 |
| in the background | 21,100, 32,100, 43,100 | 96,300 | 43,301 |
| in the background | 21,100, 48,000, 32,200 | 101,300 | 35,301 |

In the foreground it is the last step alone. In the background it is what the last step read plus what all steps wrote. Neither is the sum.
On this version the session had to be started with `--permission-mode default`: in auto mode the check for a new helper gets no answer from such a server.
The shares, the "about 2 times" and the three savings above were not worked out again.
