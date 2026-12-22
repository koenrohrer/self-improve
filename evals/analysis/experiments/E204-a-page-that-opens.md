# Experiment 204: the notes page with Codex or Copilot switched on

Written and committed, with the variant patch and the probe, before the counted run.

## Question

The probe being written for the next experiment found this: with the saved notes switched on in Codex or Copilot (since 0.2.114), a notes page built at the start of a session on a Mac cannot be read. The page takes a number from
`printf '%(%s)T'`. The bash of a Mac (3.2) does not know that format, says so with its exit status, and leaves the text of an earlier `printf` in the variable: here the start script for the other app, line ends and quotes included. Does taking
only digits repair it, and does nothing else change?

## Arms

- **r:** 0.2.122. **v:** `E204-variant.patch`: what is not a number is dropped, and the page's number starts with 0, as it was meant to on an old bash. The two other places with such a format already look at what they got.

## Seen before the plan

One made-up home on the user's Mac: the page's data was readable with Codex off and broken with Codex on. And a trial of the probe with SEED 7 and 10 homes.

## Counting

`E204-probe.py`: 40 made-up homes per seed, with the notes on in Codex, Copilot, both or neither, the plugin in folders with a blank or a quote in the name, and up to five pages built in each by the session start, the page command and the end of a
turn. Counted: pages whose data is not valid JSON, pages without the note saved just before, pages whose number is not the one in the stamp file beside them, homes in which r and v wrote the same pages but for number and time. SEED 2041, 2042 and 2043 on GitHub's Windows Server 2025 (where
the notes cannot be switched on in another app), Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.123** if all of these hold in every run:
1. with v every page can be read, shows the note saved just before and has the number of its stamp file;
2. on the two Macs r has pages that cannot be read, all of them with the notes on in another app: otherwise the cause is not the one above;
3. in every home in which all pages of r can be read, r and v wrote the same pages;
4. every script check passes on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

Codex and Copilot were not run. How many people had the notes switched on in one of them is not known.

## Result

Run on 2026-12-21 on GitHub's machines (run 50943431987) and on the user's Mac, after the plan was pushed (`data/e204_a_page_that_opens.json`). **Not released: three of the 12 runs, those on Windows, gave no counts.** The probe puts the plugin into a folder
whose name can have a quote in it and starts bash with that path on the command line. On Windows the quote gets lost on the way ("it's" became "its"), so there was no script to run and the probe stopped. Hooks are not started that way: they get the path from a
variable. The other nine runs hold every condition: on the two Macs 56 to 84 of 200 pages per seed could not be read with r, all with the notes on in another app, and none with v; on Ubuntu none with either; every other page was the same.

Experiment 205 is the declared second attempt, with the same patch.
