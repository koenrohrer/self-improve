# Experiment 203: a statement on a line of its own

Written and committed, with the variant patch and the probe, before the counted run. Item 32 of `dev/IMPROVEMENTS.md`.

## Question

"run the tests", new line, "from now on use pnpm": the hook reads the request with its JSON escapes, so the second line starts with the `n` of the escaped line end ("nfrom now on"), and the words it looks for are not found at the start of a word.
Does a blank behind every line end bring those reminders back, without new ones for ordinary requests?

## Arms

- **r:** 0.2.121. **v:** `E203-variant.patch`: a blank goes behind every escaped line end before the text is looked at. By `sed`, because the bash of a Mac needs seconds to replace a thousand of them itself.

Two wider forms were tried and dropped: they also took "no ..." and "when you ..." at the start of a later line for a standing rule. Behind a task such words mostly belong to that task ("no new dependencies", "if you find errors, fix them").

## The yardstick

Item 32 said "as many flagged as when the statement stands alone". That is too much for the same reason: some words count only at the start of a request. The yardstick is now: what is seen behind a request **on the same line** is seen on the next
line too. The item says so from now on.

## Seen before the plan

`batch2` of the messages of earlier experiments (400, 35 of them seen alone), with which v was made: on the next line 19 of 35 with r and 27 with v, on the same line 27. And one trial of the probe with SEED 7 on 60 of the messages that are
counted; nothing was changed in v after it.

## Counting

`E203-probe.py`: every message of `heldout`, `batch3`, `batch4` and `batch5` and the plain requests of `e50` and `e51`, each first alone; every one that is seen alone then behind another request, on the same line and in four forms on a line of its own.
150 pairs of requests without a statement, 40 made-up logs, and the time for up to 480 KB. SEED 2031, 2032 and 2033 (they choose the requests in front and the pairs) on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's
Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.122** if all of these hold in every run:
1. in all four forms v misses nothing that is seen on the same line, and v sees more than r on the next line;
2. every message on one line gets the same answer from r and v;
3. no pair of requests without a statement is seen on two lines and not on one, and v takes no more of the logs for a statement than r;
4. a request with two lines takes at most 100 ms longer than with r, and every answer comes within 5 seconds;
5. every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

The reminder is a line in the context; whether Claude then saves more was measured in earlier experiments for statements it does see, not here. No session was run.

## Result

Run on 2026-12-21 on GitHub's machines (run 50940896239) and on the user's Mac, after the plan was pushed (`data/e203_a_line_of_its_own.json`). Of 603 messages 103 are seen as a statement alone and 79 to 82 behind a request on the same line. On the next line r
saw 46 to 51, v 79 to 82, and v missed none that was seen on the same line, in all four forms. Every message on one line got the same answer; no pair of plain requests was seen on two lines and not on one. The longest answer took 2,487 ms. Script checks:
1002 on Ubuntu, 995 with bash 3.2, 959 on Windows; the guard's 256 everywhere.

All five conditions hold: released as 0.2.122.
