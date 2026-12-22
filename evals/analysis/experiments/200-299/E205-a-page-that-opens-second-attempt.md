# Experiment 205: the notes page with Codex or Copilot switched on, second attempt

Written and committed, with the variant patch and the probe, before the counted run. The declared second attempt after experiment 204, whose probe stopped on Windows.

## Question

As in 204. The probe being written for the experiment on the helper script in parts found this: with the saved notes switched on in Codex or Copilot (since 0.2.114), a notes page built at the start of a session on a Mac cannot be read. The page takes a number from
`printf '%(%s)T'`. The bash of a Mac (3.2) does not know that format, says so with its exit status, and leaves the text of an earlier `printf` in the variable: here the start script for the other app, line ends and quotes included. Does taking
only digits repair it, and does nothing else change?

## Arms

- **r:** 0.2.122. **v:** `E205-variant.patch`, the same as in 204: what is not a number is dropped, and the page's number starts with 0, as it was meant to on an old bash. The two other places with such a format already look at what they got.

## Seen before the plan

One made-up home on the user's Mac: the page's data was readable with Codex off and broken with Codex on. And all counts of experiment 204, on Ubuntu and the Macs.

## Counting

`E205-probe.py`, 204's but for one folder name on Windows: 40 made-up homes per seed, with the notes on in Codex, Copilot, both or neither, the plugin in folders with a blank or a quote in the name (on Windows an accent in place of the quote, which a command line there loses), and up to five pages built in each by the session start, the page command and the end of a
turn. Counted: pages whose data is not valid JSON, pages without the note saved just before, pages whose number is not the one in the stamp file beside them, homes in which r and v wrote the same pages but for number and time. SEED 2051, 2052 and 2053 on GitHub's Windows Server 2025 (where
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

Run on 2026-12-21 on GitHub's machines (run 50945187197) and on the user's Mac, after the plan was pushed (`data/e205_a_page_that_opens.json`). On the two Macs 47 to 67 of 200 pages per seed could not be read with r, all of them with the notes on in another app;
on Windows and Ubuntu 0. With v every one of the 200 pages per seed could be read, showed the note saved just before and had the number of its stamp file. Wherever r's pages could be read, v wrote the same. Script checks: 1004 on Ubuntu,
997 with bash 3.2, 959 on Windows; the guard's 256 everywhere.

All four conditions hold: released as 0.2.123.
