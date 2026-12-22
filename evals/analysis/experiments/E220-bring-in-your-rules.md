# Experiment 220: rules that are already written down

Written and committed, with the variant patch and the probe, before the counted run. Item 8 of `dev/IMPROVEMENTS.md`.

## Question

Someone who installs the plugin often has rules written down already, for Claude Code, Copilot, Cursor or Codex. Today nothing brings them into the notes (item 8 of `dev/IMPROVEMENTS.md`). Does `si.sh import` list them so that no line of a file is lost
or counted twice, does it save exactly the numbers chosen, word for word, and do secrets stay out of both the list and the notes?

## Arms

- **r:** 0.2.129. It has no such command, so there is nothing to compare in the lists; it runs only for the time of an ordinary prompt.
- **v:** `E220-variant.patch`: the new part `hooks/lib/import.sh`, four lines in `hooks/si.sh`, a section in the `learn-repo` skill and two of its trigger phrases.

What v does with a line: it becomes a note or part of one (a list item with what is nested under it, or a paragraph; the headings above it and the words that open its list stand in front), or the list names it by number with the reason it is not offered (heading, code,
table, front matter, comment, pointer to another file, the same as another number, too long for one note, looks like a secret, holds characters that cannot be seen), or it is empty.

## Seen before the plan

- `dev/test_import.py`, 20 sample repos written by hand with the notes expected from each, was written together with the script. Its first run had 11 failures from five causes; one cause was a fault of the script (a rule in bold was put in front of the next paragraph), the others wrong expectations.
- The probe was tried with SEED 1, 2, 3 (20 repos each) and 9 (5 repos). Its first run found a fault the 20 repos had not: 115 of 120 planted secrets were in the list. The first version asked the guard about 40 lines at once, and on a Mac the guard reads only the first
  kilobyte of a text with a letter that is not ASCII (the fault repaired in 0.2.124). Now each line is judged on its own, inside one process: 0 of 120. With the same seeds: 0 of 5,468 lines lost or doubled, 309 of 309 chosen notes saved.
- The same probe on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 with SEED 1, 2 and 9, on the base before 0.2.125: the same counts on each, 0 of 5,254 lines lost or doubled, 324 of 324 chosen notes saved, 0 of 107 secrets.
- Then moved to the base with 0.2.125 and the plugin changes of experiments 213 to 218. Changed on the way: `si.sh` names no app, two settings that keep `AGENTS.md` out of Claude Code are respected, one sentence is worded more carefully. A review of the commit found three ways in which a file someone else wrote could mislead, and one more was found while repairing them; each has a check that fails without the repair: a line holding the words that say who a note came from is not offered; signs of the shell and a comma in a file name become `?` in the note; a `*` or `?` behind an `@` is not looked up on the disk. The probe now gives every file of both arms one date and counts error texts. SEED 4, 5 and 6 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 (run 50962550325) and on the user's Mac, the same counts on each: 0 of 4,581 lines lost or doubled,
  311 of 311 chosen notes saved, 0 of 80 secrets, no error text. An ordinary prompt with v took between 0.3 ms less and 1.7 ms more than with r. In the same run every script check passed on Ubuntu, macOS and Windows but for the count in the changelog.

## Counting

`E220-probe.py`: 20 made-up repos per seed, one to five rule files each out of nine places, put together at random from headings, lists, nested lists, paragraphs, code, tables, comments, quotes, dividers, over-long lines and secrets, with both kinds of line end, with and without a
byte-order mark and front matter. Every line of text carries a word of its own, so that the probe can follow it without asking the script. From each list up to 12 numbers are drawn and saved.

Counted: lines that are not empty and not named in the list (lost) or named more than once (doubled); lines whose words are not in the note they became; notes with words from another file or from a line the list does not name; chosen numbers whose text is in the notes exactly
once; notes nobody chose; planted secrets in the list, the answer or any file of the home folder; clean texts called a secret; rule files that changed; lists whose own count does not add up; calls that print an error or end with another exit status than 0; the longest time for a list; the median time of an ordinary prompt, r and v.

SEED 3041, 3042 and 3043, not used before, on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs, 60 different repos, each on four systems. A script judges the conditions, by the keys the probe prints.

## What follows, fixed beforehand

**Released as 0.2.130** if all of these hold in every run:
1. no line lost, none doubled, none with changed words, no word from an unnamed line, every list's count adds up, and no call prints an error;
2. every chosen note is saved exactly once, and nothing that was not chosen;
3. no planted secret is printed or saved. The five wordings of the probe are ones the guard stops when they stand alone, so one that gets through is the import's fault;
4. no rule file changed;
5. the median time of an ordinary prompt with v is at most 5 ms above r (on Windows, where a program start alone varies by more, 10 ms);
6. every script check passes on Ubuntu, macOS, the user's Mac and Windows, `dev/test_import.py` with them; the count in the changelog is written with the release and is left out here.

Reported and not decisive: clean texts called a secret, and the longest time for a list.

## What this cannot show

- Whether a session uses the command when it should, shows the list whole and waits for the answer: that needs sessions, a later experiment. The script saves nothing without the number of the list and `--ok`, but both come from the session, not from the user.
- Whether the notes offered are the ones people want. The repos are made up; no public repo was read.
- Secrets in a wording the guard does not know are listed like any other line.
- Copilot, Cursor and Codex were not run. File names and formats are from their public documentation as of 2026-12-21; Cursor's rules page now leads to docs.grok.com, which describes the same `.cursor/rules/*.mdc`.
- When the first note for a repo makes a `CLAUDE.local.md`, Claude Code stops loading that repo's `AGENTS.md` by itself. The import says so and offers a line `@AGENTS.md` for that file. By the documentation that should bring it back; it was not tried.

## Result

Run on 2026-12-21 and 22 on GitHub's machines (run 51115625104) and on the user's Mac, after the plan was pushed (`data/e220_bring_in_your_rules.json`). On each system the 60 repos held 4,834 lines that are not empty: none lost, none doubled, none changed. All 283 chosen notes were saved word for word and once, nothing else was saved, no rule file
changed, and none of 110 planted secrets was printed or saved. 0 clean texts were called a secret; the slowest list took 1.4 s; an ordinary prompt took at most 0.5 ms longer. Script checks: 1076 on Ubuntu, 1068 with bash 3.2, 1013 on Windows; the guard's 291 everywhere; the import's 228 (223 on Windows).

Every condition holds: released as 0.2.130.
