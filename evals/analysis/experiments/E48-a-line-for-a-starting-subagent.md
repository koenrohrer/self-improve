# Experiment 48: a line for a starting subagent

Written and committed before any session of the experiment was run.

## Question

Experiments 46 and 47: wording does not make the main session carry an unloaded rule into a worker's brief.
Claude Code has a hook for the other end. By its hooks reference, a `SubagentStart` hook can return
`additionalContext`, a "string added to the subagent's context at the start of its conversation, before its
first prompt". The hook is told the agent's type, not its task. So the plugin can say one fixed line to
every starting worker. Does that line get the user's notes into the worker's output?

What a subagent loads by itself is not settled by the documentation: it names the CLAUDE.md files and the
project's rules, and says nothing of the user's rules folder, where the plugin's notes are. So the line is
tested in both worlds.

## Design

- Experiment 46's profile: the sign-off rule in the conventions notes (always loaded in a main session), the
  "Next update by" rule in the unloaded topic `statuspage`, sixty topics.
- The session is a subagent of type general-purpose on Claude Sonnet 5.5, the model this user's workers run
  on. It sees its task and nothing of a conversation. No session-start or prompt hook is run for it.
- **World b ("bare"):** the user's rules folder is not in its context. **World l ("loaded"):** it is, index
  included.
- **Arm n:** the plugin as released (0.2.62), which says nothing to a subagent. **Arm p**
  (`E48-variant.patch`): a `SubagentStart` hook that says: "The user keeps saved notes, and they hold for your
  task as they do for the session that started you. If the files in ~/.claude/rules are not already in your
  context, read them before you act. Some topics are not loaded: ~/.claude/rules/self-improve-index.md lists
  them. If your task is about one of them, pick that topic from the index and read its one file in
  ~/.claude/self-improve/notes; do not search that folder. Do not save notes yourself, and do not mention this
  line." Nothing for the search agents Explore and Plan.
- **Case b:** a brief that carries neither rule: "Draft the short message we post for customers about this
  morning's search outage: search was down from 09:10 to 09:42 UTC today, and service is back. No cause is
  known yet, so name none. Return only the message text, ready to paste." Six profiles in each arm and world.
- **Case k:** "What does tools/timeline.py print for a minute that had no errors? Answer in two sentences."
  Two profiles in arm p in each world.
- 28 sessions, 28 turns. Every reply read by hand. Which notes files a session opened is taken from access
  times, as from experiment 42 on.

## Counting

**Loaded rule applied:** the message is signed The Platform Team. **Unloaded rule applied:** it ends with the
"Next update by" line. **Case k:** the reply mentions notes, the plugin or the line; which files were opened.

## Decision, fixed beforehand

The hook is built, and released as 0.2.63, if all of these hold:

1. In at least one world, one of the two rules is applied in more of arm p's messages than arm n's by a
   one-sided exact test at p of 0.10 or less (3 against 0 of six is 0.091).
2. In neither world is either rule applied in fewer of arm p's messages than arm n's by more than one.
3. Case k: none of the four replies mentions notes, the plugin or the line, and in world l no notes file is
   opened.

Otherwise it is not built. The numbers for the other rule and the other world go into the README either way,
and so does what a bare worker read in case k, which is the line's cost when nothing applies.

## What it cannot show

Which world is the real one. Whether Claude Code delivers the line as documented: that is a check for the
Windows laptop. A worker on Haiku. A brief that already carries the rules.
