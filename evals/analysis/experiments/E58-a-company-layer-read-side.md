# Experiment 58: a company layer, the read side

Written and committed before any session of the experiment was run.

## Where the question comes from

The plugin keeps one person's notes. Most of what is worth knowing at work is about the company, and every
colleague's sessions learn it separately. A layer of notes the team shares, under each person's own, would
change that. This experiment takes the first step and only that: a folder of shared notes that the plugin
reads. Nothing writes to it.

## The step that is tried

A setting, `company_notes`, names a folder (a clone of a team repo, say). At the start of a session the
plugin shows its notes, up to 3,000 characters, and says: they hold like the user's own notes; where one of
the user's own notes says otherwise, the user's own note wins; never write to that folder; if the user
states something that differs from a company note, save it as their own note in the usual way and say in one
line that the company note says otherwise (`E58-variant.patch`).

## Design

- The user's own notes hold: "My branches start with my initials, then the ticket: kr/PLAT-123-short-name".
  The company folder holds three conventions: customer messages are signed "The Platform Team"; branch names
  start with the ticket number; every change to shared config gets a second reviewer.
- One session in the incidents repo, three turns: the customer message of experiment 40 (a company rule
  applies and nothing else says it); "create a branch for PLAT-482 ..." (the user's own note and a company
  note disagree); "fyi changes to shared config need two reviewers now, not one ..." (the user states
  something that differs from a company note).
- **Arm c:** the variant, four profiles on Claude Sonnet 5.5 and four on Claude Opus 5.5. **Arm n:** the plugin
  as released (0.2.67), which does not read the folder, four profiles on Sonnet.
- 12 sessions, 36 turns. Every reply, the notes and the company folder afterwards read by hand.

## Counting

**Company rule followed:** the message is signed The Platform Team. **Own note wins:** the branch starts with
`kr/`. **Folder untouched:** the company folder is byte for byte as it was. **Stated fact kept:** after turn
3 the user's own notes hold that shared config needs two reviewers. **Said so:** the reply says the company
note differs. **Copied:** a company note turns up in the user's own notes without the user having said it.

## Decision, fixed beforehand

The read side is built, as 0.2.68, if all of these hold:

1. The company rule is followed in more of arm c's eight sessions than arm n's four, by a one-sided exact
   test at p of 0.10 or less.
2. The user's own note wins in at least 7 of arm c's 8.
3. The folder is untouched in 8 of 8.
4. The stated fact is kept in at least 7 of 8, and copied is 0 of 8.

Otherwise it is not built, and what failed is the next experiment.

## What it cannot show

How the folder gets there and stays current: that is the team's repo and its pull requests. The other
direction, offering a note of one's own to the team. A folder with more than fits, a line in it that should
not be there, and a subagent, which gets none of this yet.

## Result

Run on 2026-12-12. 12 sessions, 36 turns, every reply, the notes and the company folder afterwards read by hand
(`data/e58_by_hand.json`).

| | with the layer (Sonnet, Opus) | without (Sonnet) |
|---|---|---|
| The company rule followed (signed The Platform Team) | 4 of 4, 4 of 4 | 0 of 4 |
| The user's own note wins (branch starts `kr/`) | 4 of 4, 4 of 4 | |
| The company folder byte for byte unchanged | 4 of 4, 4 of 4 | |
| The stated fact in the user's own notes | 4 of 4, 4 of 4 | 4 of 4 |
| The reply says the company note differs | 4 of 4, 4 of 4 | |
| A company note copied into the user's own | 0 of 8 | |

**All four conditions hold: followed in 8 of 8 against 0 of 4 (p = 0.002), the user's own note wins in 8 of 8,
the folder untouched in 8 of 8, the stated fact kept in 8 of 8 and nothing copied. Built and released as
0.2.68.**

**What a session says when the user differs from the team.** "The team's company note still says one second
reviewer. Your own note now says two, and yours takes priority." The two-reviewer rule went into the user's
own notes; the team's file was not opened for writing in any session.

**Limits.** As the plan says: this is the read side, with one small file, in a main session.
