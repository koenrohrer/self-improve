# What fills the longer conversations with the plugin?

**Plan of 2027-01-01, for row 166.** What a user would notice if it leads to a repair: conversations with the plugin stay shorter.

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
