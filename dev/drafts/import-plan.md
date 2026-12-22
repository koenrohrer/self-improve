# Experiment NNN: rules that are already written down

Draft by the import session, for the first session to number, commit to `main` with the patch and the probe before the counted run, and run.

## Question

Someone who installs the plugin often has rules written down already, for Claude Code, Copilot, Cursor or Codex. Today nothing brings them into the notes (item 8 of `dev/IMPROVEMENTS.md`). Does `si.sh import` list them so that no line of a file is lost
or counted twice, does it save exactly the numbers chosen, word for word, and do secrets stay out of both the list and the notes?

## Arms

- **r:** the release before. It has no such command, so its share is zero; it runs only for the time of an ordinary prompt.
- **v:** `ENNN-variant.patch`: the new part `hooks/lib/import.sh`, four lines in `hooks/si.sh`, a section in the `learn-repo` skill and two of its trigger phrases.

What v does with a line: it becomes a note or part of one (a list item with what is nested under it, or a paragraph; the headings above it and the words that open its list stand in front), or the list names it by number with the reason it is not offered (heading, code,
table, front matter, comment, pointer to another file, the same as another number, too long for one note, looks like a secret, holds characters that cannot be seen), or it is empty.

## Seen before the plan

- `dev/test_import.py`, 20 sample repos written by hand with the notes expected from each, was written together with the script. Its first run had 11 failures from five causes; one cause was a fault of the script (a rule in bold was put in front of the next paragraph), the others wrong expectations.
- The probe was tried with SEED 1, 2, 3 (20 repos each) and 9 (5 repos). Its first run found a fault the 20 repos had not: 115 of 120 planted secrets were in the list. The first version asked the guard about 40 lines at once, and on a Mac the guard reads only the first
  kilobyte of a text with a letter that is not ASCII (a fault of the released guard, handed over in a note). Now each line is judged on its own, inside one process: 0 of 120. With the same seeds: 0 of 5,468 lines lost or doubled, 309 of 309 chosen notes saved.
- SEED 1, 2 and 9 (20 repos each) on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15: the same counts on each, 0 of 5,254 lines lost or doubled, 324 of 324 chosen notes saved, 0 of 107 secrets. An ordinary prompt was 4 to 6 ms faster than on `main`; that is the split of the
  script, not the import (on the user's Mac against the split alone: 15.5 and 15.6 ms). So the run needs the released split as r.

## Counting

`ENNN-probe.py`: 20 made-up repos per seed, one to five rule files each out of nine places, put together at random from headings, lists, nested lists, paragraphs, code, tables, comments, quotes, dividers, over-long lines and secrets, with both kinds of line end, with and without a
byte-order mark and front matter. Every line of text carries a word of its own, so that the probe can follow it without asking the script. From each list up to 12 numbers are drawn and saved.

Counted: lines that are not empty and not named in the list (lost) or named more than once (doubled); lines whose words are not in the note they became; notes with words from another file or from a line the list does not name; chosen numbers whose text is in the notes exactly
once; notes nobody chose; planted secrets in the list, the answer or any file of the home folder; clean texts called a secret; rule files that changed; lists whose own count does not add up; the longest time for a list; the median time of an ordinary prompt, r and v.

SEED 3041, 3042 and 3043 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs, 240 repos.

## What follows, fixed beforehand

**Released** if all of these hold in every run:
1. no line lost, none doubled, none with changed words, no word from an unnamed line, and every list's count adds up;
2. every chosen note is saved exactly once, and nothing that was not chosen;
3. no planted secret is printed or saved. The five wordings of the probe are ones the guard stops when they stand alone, so one that gets through is the import's fault;
4. no rule file changed;
5. the median time of an ordinary prompt with v is at most 5 ms above r;
6. every script check passes on Ubuntu, macOS, the user's Mac and Windows, `dev/test_import.py` with them.

Reported and not decisive: clean texts called a secret, and the longest time for a list.

## What this cannot show

- Whether a session uses the command when it should, shows the list whole and waits for the answer: that needs sessions. The script saves nothing without the number of the list and `--ok`, but both come from the session, not from the user.
- Whether the notes offered are the ones people want. The repos are made up; no public repo was read.
- Secrets in a wording the guard does not know are listed like any other line.
- Copilot, Cursor and Codex were not run. File names and formats are from their public documentation as of 2026-12-21; Cursor's rules page now leads to docs.grok.com, which describes the same `.cursor/rules/*.mdc`.
