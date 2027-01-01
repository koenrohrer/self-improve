# Does a later session use a saved fix?

**Draft of 2027-01-01. Nothing has run.** The owner was promised the number of sessions first: **16, all on Haiku 5.5.** The scripts are written after the yes and go to `main`
with this plan before the first session.

**What a user would notice:** a command that failed last week, and that Claude got to work, works at the first try this week.

## What is known

- Experiment 385 showed that Haiku now saves such a fix: 8 of 8 sessions with the reminder, 0 of 8 without. It didn't show that a later session uses it.
- Experiment 380, a week later: without the plugin Haiku was right at the first try 1 time in 48. So a use of the note can be seen.
- **Why not Sonnet and Opus:** they were right 37 and 40 times of 48 without the plugin, mostly because they read the tool before they run it. A gain there would be too small for a
  test of this size.

## The test

- **The worlds are there already:** the 16 that experiment 385 left behind, from 8 projects. In 8 Haiku saved the fixes itself, in 8 it didn't. Nothing is written by hand.
- **A new session a week later** in the same repo, with the released version in both arms. It loads the notes as a session in Claude Code does. The weekly look back is set to a later day,
  because it could bring the fix back by itself.
- **Two messages,** word for word those of the last Monday in experiment 380: one small job, then "please run A, then run B, then run C".
- **Counted from the tools' own log:** is the first run of each tool right? In each arm that is 16 fixes with a flag or a variable. One of them was never found in the first session (w09), so it can't
  be right through the note; it counts all the same.

## Pass, both

1. With the saved fixes at least 12 of 16 are right at the first try.
2. That is at least 8 more than without, with more in at least 6 of the 8 projects and fewer in none. (6 of 6 in one direction is p = 0.03.)

Reported, deciding nothing: the third tool of each project, which needs another one to run first; whether a session read the tool before it ran it; how long the conversation was; the small job.

## What follows

- **Passed:** the README and the limits may say that Haiku used a saved fix a week later in simulated sessions, with the count.
- **Not passed:** every miss is read: was the note loaded, was it read, did it say enough? Then either a repair of how the note is written is planned, or the gap is named in `docs/limits.md`. The
  reminder of experiment 385 stays either way, because its own test passed.

Counted once by a script, then by a second reader who doesn't know the arms. A session that breaks for a technical reason starts again in its world, built anew; after two of them the run stops and the owner is asked.

## What it uses

- **About 8 to 14 million tokens, over 95% of them read from the cache.** From experiment 380: a Haiku session of four messages used 0.4 million over all its steps without the plugin and 1.3 million
  with it and the look back. These have two messages.
- **Of a week's limit: probably under 1%, at most about 3%.** That is a guess. The only yardstick is that six real sessions on Opus moved the display by less than one point.
- About ten minutes of sessions, and an hour or less for the scripts, the rehearsal and the count.

## Not covered

Sonnet and Opus; a fix saved in a real session; a repo with many notes, where one line is easier to miss; a tool that has changed since. The same 8 projects as in experiment 385, so it is no new proof
that fixes are saved.
