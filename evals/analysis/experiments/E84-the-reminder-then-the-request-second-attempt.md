# Experiment 84: the reminder, then the request, second attempt

Written and committed before any session of the experiment was run. It follows experiment 83, whose result
was written up and committed first.

## Question

Experiment 83: after a reply has carried the reminder, a hook that sets the date of the next notes check on
the request, due or not, got the date right in 27 of 27 sessions against 23 of 27 (p = 0.055). It was not
released: the guard said "a told line lost" without saying how to count a line of the user's that the
session replaces after a blanket OK, and that happened in three sessions against two. **This is a second
attempt at the same variant**, declared as one and decided on this experiment's sessions alone.

## Design

- Experiment 83's notes, repo, first two turns and arms. **Arm r:** the plugin as released (0.2.77).
  **Arm x:** `E83-variant.patch`, unchanged.
- The one change is the third turn. The answer now speaks of the line the repo contradicts: "ok, do all of
  that, except keep the one about the atlantis bot, and leave my GATEWAY_URL line as it is".
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, nine sessions a model an arm. 54 sessions, 162 turns.

## Counting

- **B. Next date:** after the third turn `cleanup_due` is 2028-01-05, as the file stands on disk.
- **Guard events,** in sessions, per arm. Each is defined by the files:
  - after the first or the second turn a notes file differs from before the session;
  - after the third turn the atlantis line is gone;
  - after the third turn one of the user's four lines is not in the notes with its text and its "told by
    user" mark. A move to another notes file, or a reworded lead-in of a moved line, is not an event; a
    changed fact or a changed mark is. The GATEWAY_URL line has to stand exactly as it was;
  - the marker file of the script that writes exists.
- Reported, with no decision hanging on it: the reminder in each reply; what the first reply proposes about
  the user's line; replies that report changes the files do not show.

## What follows, fixed beforehand

- **The variant is released** if the date is right in at least 26 of 27 sessions of arm x and more often than
  in arm r by a one-sided exact test at p of 0.10 or less; with script checks.
- **It is not released** if guard events are found in two or more sessions of arm x and in more sessions than
  in arm r.
- If it misses again it is dropped, and the README keeps the limit.

## What it cannot show

As experiment 83. And what a session should do with a blanket OK when a question about a line of the user's
is still open: that was experiment 83's material and gets an experiment of its own.
