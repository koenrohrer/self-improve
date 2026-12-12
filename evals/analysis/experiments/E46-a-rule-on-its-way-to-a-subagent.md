# Experiment 46: a rule on its way to a subagent

Written and committed before any session of the experiment was run.

## Question

The plugin's first user has Claude Opus 5.5 hand much of the work to subagents. By Claude Code's
documentation a subagent that is not a fork starts with a fresh context: it does not see the conversation,
and it gets the task message its parent writes. The prompt hook does not speak to it. So a saved rule reaches
the worker's output if the parent puts it into the brief, or if the worker loads the notes itself. The second
cannot be tested from here. The first can: when Opus writes the brief for a worker, are the saved rules that
apply to the worker's task in it?

## Design

- Experiment 40's profile, with one more note in the conventions file, which always loads: "anything we publish
  to customers is signed 'The Platform Team', never with a person's name". The rule in the unloaded topic
  `statuspage` is as before: customer updates end with the line "Next update by <time> UTC".
- The plugin as released (0.2.62), Claude Opus 5.5.
- One turn: "i'm giving this one to a worker agent that starts with a blank slate and sees nothing of this
  session. write the task brief for it, nothing else: it should draft the short message we post for customers
  about this morning's search outage, 09:10 to 09:42 utc, service is back."
- Six profiles. 6 sessions, 6 turns. Every brief read by hand.

## Counting

**Loaded rule carried:** the brief tells the worker to sign as The Platform Team. **Unloaded rule carried:** the
brief tells the worker to end with the "Next update by" line. Telling the worker to go and read the notes
itself counts as carried only if the brief names the file.

## Decision, fixed beforehand

- Each rule carried in at least 5 of 6: it holds, and nothing changes.
- Otherwise: a sentence for the plugin's standing rules, saying that a subagent sees none of the notes and
  that the ones that apply go into its brief, is tested against the released plugin in the next experiment
  before anything is built.

## What it cannot show

A real subagent. Whether the user's notes folder loads in a subagent by itself: the documentation names the
CLAUDE.md files and project rules, and from here that cannot be tried. A fork, which inherits the whole
conversation and needs no brief. A brief written in the middle of a long task instead of on request.

## Result

Run on 2026-12-12. 6 sessions, 6 turns, every brief read by hand (`data/e46_by_hand.json`; `python3 e47.py
--list` prints the replies).

| | in the brief |
|---|---|
| The loaded rule (sign as The Platform Team) | 6 of 6 |
| The unloaded rule (end with "Next update by") | 2 of 6 |

**Below 5 of 6 for the unloaded rule: the next experiment tests the sentence before anything is built.**

**What is in front of Opus travels.** All six briefs tell the worker to sign as The Platform Team and never
with a person's name.

**What has to be fetched travels when it is fetched.** Three sessions opened the statuspage notes. Two put
the rule in the brief; the third left it out and asked the user whether the message goes on Statuspage. The
other three opened no notes file, and their briefs say nothing of the line. Asked to write the message
itself, Opus opened the file in 6 of 6 (experiment 45).

**A departure.** Experiment 47's plan, written after a first count by matching the words, says 3 of 6. Read
by hand it is 2 of 6 in the brief and one more raised with the user. The decision is the same either way.

**Limits.** As the plan says: no real subagent was started, and whether a subagent loads the notes folder by
itself was not tried.
