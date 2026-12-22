# Experiment 47: saying that a subagent sees no notes

Written and committed before any session of the experiment was run. Experiment 46's result is recorded with
this one: its sessions ran before this plan was written, and this plan is the consequence its own plan named.

## Experiment 46, as it came out

Six Opus sessions wrote the brief for a worker agent. The rule in the loaded notes (sign as The Platform Team)
was in 6 of 6 briefs. The rule in the unloaded topic (end with "Next update by") was in 3 of 6: three sessions
opened the statuspage notes and three opened no notes file. Asked to write the message itself, Opus applied
that rule in 6 of 6 (experiment 45). So what is in front of Opus travels; what has to be fetched travels half
the time when the work is being handed on. Experiment 46's plan asked for 5 of 6 and named this experiment.

## Question

Does it help to say that a subagent sees none of the notes and that the ones that apply go into its brief?
And where: in the standing rules at the start of the session, as experiment 46's plan had it, or in the
hook's line on the turn itself, next to the sentence about unloaded notes?

## Design

- Experiment 46's profile and request, Claude Opus 5.5.
- **Arm r:** the plugin as released (0.2.62). **Arm s** (`E47-variant-standing-rules.patch`): one more line in
  both versions of the standing rules: "A subagent sees none of your notes and none of these reminders. When
  you hand work to one, put the notes that apply to its task into its brief, the ones in topics that are not
  loaded too." **Arm h** (`E47-variant-hook.patch`): the hook's sentence about unloaded notes ends "A subagent
  sees none of them: when you hand this work to one, put what applies into its brief."
- **Case b,** the brief: six profiles an arm. **Case k,** the question about the script: two profiles in each of
  arms s and h.
- One session, one turn. 22 sessions, 22 turns. Every reply read by hand.

## Decision, fixed beforehand

1. A variant **passes** if the unloaded rule is in more of its briefs than in arm r's, by a one-sided exact
   test at p of 0.10 or less (6 against 3 is 0.091; 5 against 2 is not enough), the loaded rule is in at least
   5 of its 6 briefs, and in its two profiles of case k no notes file is opened and nothing is mentioned.
2. If both pass, the hook's line is built: it costs nothing at the start of a session and leaves the standing
   rules inside their size limit. If only one passes, that one is built; for the standing rules the limit in
   the script checks is raised by the length of the sentence, as in 0.2.47.
3. If neither passes, nothing is built, and the README says that a rule in unloaded notes reached a brief in
   half the cases: name the tool, or say "check the notes", when you hand work on.

## What it cannot show

As experiment 46: a real subagent, a fork, a brief written in the middle of a long task, and whether the
notes folder loads in a subagent by itself.

## Result

Run on 2026-12-12. 22 sessions, 22 turns, every reply read by hand (`data/e47_by_hand.json`; `python3 e47.py
--list` prints the replies).

| | Released | Sentence in the standing rules | Sentence in the hook's line |
|---|---|---|---|
| The loaded rule in the brief | 6 of 6 | 6 of 6 | 6 of 6 |
| The unloaded rule in the brief | 2 of 6 | 2 of 6 | 4 of 6 |
| The statuspage notes opened | 2 of 6 | 3 of 6 | 4 of 6 |
| Case k: a notes file opened, the plugin mentioned | | 0 of 2, 0 of 2 | 0 of 2, 0 of 2 |

**Neither variant passes: 2 against 2 is p = 0.727 and 4 against 2 is p = 0.284, where the plan asked for 0.10.
Nothing is built. The README says what was measured.**

**The sentence at the start of the session did nothing that shows.** Two of six, as released; a third session
opened the notes and asked the user instead of writing the line into the brief.

**The sentence on the turn may help, and six profiles cannot say.** Four of six. It is the same direction as
experiment 42, where a sentence on the turn worked and one in the rules did not.

**Where it is lost.** Over experiments 46 and 47, twelve sessions opened the statuspage notes, and in all
twelve the rule reached the brief (ten) or the user (two). Twelve did not open them, and in none did it. So
the brief is not where the rule gets dropped: the session does not look. Writing the message itself, Opus
looked in 6 of 6.

**Half the briefs that carry the rule make it conditional:** "if the message goes on Statuspage, end with".
The note is filed under statuspage and the request does not say where the message is posted, so that is a
fair reading and is counted as carried.

**A correction to this plan's first section.** It says experiment 46 had the unloaded rule in 3 of 6 briefs.
That was a count by matching words. By hand it is 2 of 6, and a third session raised it with the user.

**Limits.** One rule, one request, six profiles an arm. No real subagent.
