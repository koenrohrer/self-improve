# What fills the longer conversations with the plugin?

**Plan of 2027-01-01, for row 166.** What a user would notice if it leads to a repair: conversations with the plugin stay shorter.

## Result, 2027-01-01: nothing single, by rule 4

**No single part is the cause on all three models. So the three smaller savings are tested next, and the 6 sessions aren't needed.** 144 sessions, none left out, judged once.

| Share of the extra | Haiku | Sonnet | Opus | All | The record said |
|---|---|---|---|---|---|
| Skills read | 24% | 47% | 45% | 36% | 25% |
| Texts at every start, with the list of skills | 25% | 29% | 24% | 26% | 15% |
| Texts with the messages | 5% | 10% | 8% | 7% | 6% |
| **The plugin's own texts together** | **53%** | **86%** | **77%** | **69%** | 46% |
| Notes and settings read, answers of the note command, the look back's output | 15% | 20% | 20% | 18% | 1% |
| What was written, more calls, other output | 12% | 0% | 8% | 7% | not split |
| Remainder, by inference mostly thinking | 20% | -6% | -4% | 6% | not split |
| Extra at the end, tokens | 27,600 | 15,700 | 19,100 | 20,800 | 20,600 |

The shares are rounded one by one. A minus means less than without the plugin.

- **Rule 1 holds.** A token is 2.64 bytes on Haiku, 2.73 on Sonnet and 2.71 on Opus, not 4.2. In steps where more than 4,000 bytes came back the growth is met to 99 to 100%, and
  to 95 to 103% when the size comes from four projects and is tried on the other four.
- **Rule 2 fails on Haiku:** 53%, where 75% was asked for. Sonnet and Opus reach it.
- **Rule 3 fails:** the largest other part is the notes and answers with 15 to 20%, where 25% was asked for.
- **Only Haiku thinks more with the plugin,** about a fifth of its extra, most of it in the steps that save. Sonnet and Opus don't.
- **The user's task itself gets hardly longer.** The extra is what the plugin brings and the work of saving.

**All steps together, now measured:** 63.2 million tokens with the plugin and 29.6 million without, 2.13 times (Haiku 2.45, Sonnet 1.81, Opus 2.14). 95% of it is read from the cache in
both. The record had worked out "about 2 times".

**The savings, with the measured size of a token:** half of `capture-knowledge` is about 2,700 tokens in each session that saves (not 1,800), and seven skills out of the list about 1,500 in
every session (not 950). The look back's 8,600 did not come from bytes alone and was not worked out again.

**Different from the plan:**

- The records don't say in which steps a helper thought, not even that it did. Rule 1 was therefore checked on the steps in which much text came back, where thinking weighs little.
- After the first split short lines of a skill had been counted as notes. That was repaired, which moved 1 point or less on each model. The verdict was the same before.
- Every helper got about 3,000 tokens after its first step that the records don't show. They are the same in both arms and drop out.

The helpers' events are in the project's files under `experiment-380-steps/`. `split.py` prints every number of the table, by day with `--days`.

## The simpler way: the records of experiment 380 are still there

`dev/drafts/token-use/record.md` left 53% of the extra length unsplit, because the steps of the test sessions were taken for lost. They
are not. The events of the session that ran them still hold every step of every helper: what it read, what it wrote, what came back, and how long the
conversation was. So the question can be answered from **144 sessions that have run**, and the 6 new ones wait.

**Something already seen, before this plan:** in 12 Haiku sessions of experiment 385 a token was about 2.1 to 2.5 bytes. The record took 4.2, a
guess. With half the bytes in a token the plugin's own texts weigh about twice what the record says, and the 53% shrinks. So the first
rule below is not blind. No step of experiment 380 had been split when this was written.

## Step 1: split the saved sessions. No session with a model

- **Material:** the second half of part 2 of experiment 380: 8 projects, each with and without the plugin, on Haiku 5.5, Sonnet 5.6 and Opus 5.6, three days,
  144 sessions, run on 2026-12-30 from 20:32 to 20:50 UTC on 0.2.142. All made up. A session whose record has a gap is left out and named, with
  its partner in the other arm.
- **Only the helpers' events are kept** (`steps.py keep`). The rest of that session's record is not read.
- **Length** is what a step was given: new, read from the cache and written to it. **Extra** is the length at the last step, with the plugin minus without.
- **The size of a token is measured** for each model, from the steps themselves: how much the conversation grew against the bytes that came in.
- **Each byte belongs to one part:** the plugin's texts at the start and with the messages; skills read; notes and settings read; what other commands and reads gave
  back; what the model wrote (commands, files, replies). **Thinking** is what remains of the growth after that; the records say only that it happened.
- **A second cut:** each step serves the user's task or the saving. It is a saving step when its command or file names the plugin, its notes or the own memory's folder.

## What counts, fixed beforehand

Worked out for each model over all its sessions.

1. **The split holds** when the parts without the remainder, in steps that did no thinking, come within 10% of the growth measured there. If not for a model, that
   model gives no answer.
2. **The plugin's own texts are the cause** (start, messages, skills) if they make up at least 75% of the extra on all three models. Then the three smaller savings of the record
   are the repair, in the order of their new sizes.
3. **Another part is the cause** if it makes up at least 25% of the extra on two of the three models, and more than any other part outside the texts. Then a
   repair for that part is planned.
4. **Otherwise nothing single is the cause,** and the three smaller savings are tested next.

If 2 and 3 both hold, 2 goes first.

## Step 2: the 6 sessions, only if step 1 gives no answer

The owner said yes to 6 sessions, and no more: 2 each on Haiku, Sonnet and Opus. They run only if rule 1 fails on two models or the records have gaps in more than a quarter
of the sessions. Then:

- **Project and day:** `clock-repair` of part 2, Monday, once with and once without the plugin of 0.2.148 on each model. Monday starts from nothing, so both begin
  alike, and it has no weekly look back.
- **Recorded:** every step with `steps.py`, saved with the worlds in the project's files before anything is split.
- **Split and judged** by the same rules. Stand-ins of the type `stand-in` only; the first one runs alone and its tools are looked at. A session that breaks isn't run
  again, because six is the whole number: its model then gives no answer.
- **How far 2 sessions on a model carry:** they can show what fills that one conversation. They can't show how large a part is in general, or whether two models differ.
  In experiment 380 the extra on Monday ran from 13,357 to 25,033 tokens between projects. Outside that range the pair counts as unusual and gives no answer.

## Not shown either way

Simulated sessions of 4 to 6 messages. Real ones are often longer, which makes what comes once smaller. And the length isn't the cost: most of it is read from the cache.
