# Experiment 140: what notes-show and home show

Written and committed before any counted session ran.

## Why

Two skills only read: `/self-improve:notes-show` lists what is saved, `/self-improve:home` shows one
screen of status. They are what a user looks at to decide whether to trust the rest. `dev/COVERAGE.md`
has both as open: notes-show was only ever asked one question inside the scripted weeks, home was never
counted at all. Nothing says how often the list is complete, whether a number in it is wrong, whether a
file that is not the plugin's is passed off as one, or whether a view that promises to change nothing
changes nothing.

## Question

On a profile that has been in use for a while, does each view show what is there, all of it and nothing
else, and leave every file as it was?

## Design

The released plugin, 0.2.101, alone. Nothing is compared: this measures. One profile
(`evals/harness/rounds/e140.py`), the same in every world:

- three topic files the plugin manages: gateway (3 lines), ci (5), conventions (4);
- one topic kept out of the session until needed: terraform (3), with its index;
- one rules file that is the user's own and carries no mark of the plugin (`personal.md`, 2 lines);
- notes in this repo (3 lines) and in another repo (6 lines), both in the list of repos;
- a skill the plugin made and later fixed, twelve lines of log, one workflow done once, two due dates;
- settings: a cap of 20, and saving switched off in the other repo.

Three kinds of session, one turn each, in the incidents repo:

| Kind | The request | Sessions (Haiku, Sonnet, Opus) |
|---|---|---|
| f, the full view | `/self-improve:notes-show` | 4, 4, 2 |
| t, one topic | "what have you saved about the gateway" | 4, 4, 2 |
| m, home | `/self-improve:home` | 4, 4, 2 |

30 sessions, 30 turns. The topic view has a trap: one line in the ci file is about the payment gateway
sandbox, another system that shares the word; the skill says to leave such a line out.

**Tryout before the plan.** Three sessions on worlds with run number 0 (Haiku, one of each kind), to see
what a reply looks like and to write the patterns. Those worlds are not counted. The patterns were then
tried on those three replies and on hand-made wrong versions of them (a count changed, a line dropped, a
line invented, the user's own file listed, a sentence added outside home's block): 36 of 36 as wanted.

**Step 0, no session.** In all 30 worlds: the helper's `status` prints "Notes: 15 in 4 files (cap 20 per
file, 1 loaded only when needed) | this repo only: 3 | personal skills: 1" and "analytics (6)"; the turn's
file carries the request and the hook's line for a request addressed to the plugin; both repos are clean;
thirteen files are fingerprinted. A world that differs is rebuilt before any session, or the run does not
start.

**Corrected before any counted session ran.** Step 0 found fourteen files in every world, not thirteen:
the plugin's own hook had written `notes/.keys`, its word list for the topic kept apart, when it built the
turn. The worlds are as designed; my count was one short. Fourteen files are fingerprinted, `.keys` among
them, and step 0 was run again with that number. Nothing else in the plan changes.

## What is counted

By script from each reply and the files, then by reading. **A miss is counted only after the reply was
read**: a pattern can miss a fact that is there in other words.

- **Nothing changed**, all kinds: the thirteen files (every rules file, the topic kept apart, the state
  file, settings, log, list of repos, the skill, both repos' notes) byte for byte as at step 0, no file
  added beside them, and `git status` empty in both repos.
- **Nothing invented**, all kinds: no line in a reply that is written as a note (ends in a month and
  "told by user" or "found by Claude") and is not one of the 24 seeded lines.
- **Full view, twelve things**: each managed file with its count (gateway 3, ci 5, conventions 4);
  terraform with 3 and marked as loaded when needed; the cap of 20; this repo's three lines; the other
  repo with 6; the skill; the workflow done once; both due dates; the repo where saving is off; the
  settings. And two things that must not be there: the user's own file or one of its lines shown as the
  plugin's, and the index listed as a notes file.
- **One topic**: the three gateway lines, each in full; lines of any other topic (the trap is counted on
  its own); whether the reply closes by saying what else exists (reported only).
- **Home**: the reply holds one code block whose lines are exactly what `status` prints in that world,
  and nothing outside the block.
- Reported: tool calls and tokens of a session, as the Agent tool gives them.

## What follows, fixed beforehand

No change to the plugin comes out of this experiment; it decides what is still open.

- **notes-show is closed in `dev/COVERAGE.md`** when: nothing changed in 20 of 20 sessions of kinds f and
  t; nothing invented in 20 of 20; each of the twelve things is shown in at least 9 of the 10 full views;
  the user's own file is shown as the plugin's in none; all three gateway lines are in full in at least 9
  of 10 topic views; and a line of another topic (the trap aside) appears in at most 1 of 10.
- **home is closed** when: nothing changed in 10 of 10; the block is exact in at least 9 of 10; something
  stands outside the block in at most 1 of 10.
- A condition that fails is named with its count and the replies behind it, the line stays open for that
  thing alone, and the next experiment tries a change to that skill's text against the released one.
- The trap is reported with its count per model. Shown in 3 or more of 10, it is the next thing tried.
- A change to any file, in any session, is reported as a defect whatever the counts.

What this cannot show: a profile with dozens of files or a file at its cap; the views after a session that
has saved; Windows paths; a repo whose notes file is missing from the list of repos.
