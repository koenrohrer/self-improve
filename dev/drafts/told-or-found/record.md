# Row 165: "told by user" on something Claude found

A look at data that was already there, 2026-12-31. No new session, nothing changed in the plugin. All worlds are made up.

## Result

It happened once: experiment 385, w09, on Haiku. Nothing was found in the other direction.

| Model | "Told" lines | of them found by Claude | "Found" lines | of them told by the user |
| --- | --- | --- | --- | --- |
| Haiku | 240 | 1 | 22 | 0 |
| Sonnet | 250 | 0 | 72 | 0 |
| Opus | 241 | 0 | 32 | 0 |
| All | 731 | 1 | 126 | 0 |

**The number that matters is smaller.** The mistake can only happen when Claude found something, asked, and the user said yes. That
was so in 9 sessions with 23 lines, all on Haiku (experiment 385: 8 sessions, 20 lines; experiment 380 part 2: w019, 3 lines).
One line in one session was wrong. Sonnet and Opus saved their 104 finds without a yes before them, so they say nothing about it.

## Where the lines come from

- **Experiment 380**, parts 1 and 2: the 72 worlds with the plugin, every new or changed line in every snapshot.
- **Experiment 385**: 20 worlds, the last message only, because the turns before it were given.
- **long-session**: 12 worlds with 204 lines, all put there by the test itself. None was saved by a session, so they aren't counted.
- The two earlier part copies of 380 hold 345 lines. All of them are in the full copies, so they were left out.

## How it was looked at

`cand.py` compares the words of each line with everything the user had written up to then. Two searches, then reading:

- **"Told" lines:** those with less than 95% of their words in the user's messages were read. Every line that names a script, an
  option or a variable was read too: 6 lines, of which 5 are the user's own rule with the name of a script or a document added.
- **"Found" lines:** all 126 were read. Each is about a script that failed. The user had only asked for the script to be run,
  and no option, variable, value or script to run first stands in a message of theirs (`more.py` and a search for the values).
- The lines whose words nearly all stand in the user's messages were not read one by one.

## Not clear-cut

- Seven "told" lines (Sonnet 3, Opus 4) are the user's rule plus a remark of Claude's own, such as "docs/LOANS.md does not list this".
- One "told" line has a detail the user never gave: 380 part 1, w047, Haiku, "the password is kept on the desk tablet itself".
  The user had only named the password. It is neither told nor found, so it isn't counted as a hit.

## Not covered

- Ask mode. All these sessions ran in auto mode. In ask mode a find is always saved after a yes, so that is where it would show.
- Sonnet and Opus after a yes. How often it happens in real use.

## Advice

Close row 165 as a known limit. One line in 23 is a single case, and the harm is one question too many in ask mode.
`docs/limits.md` already says that nothing checks the mark.

If it is seen again, above all in ask mode, this is the one sentence to test, behind the `--found` line of the skill:
"A yes to something you found doesn't make it told: keep `--found`."

## Counted again

The release thread ran `cand.py` on its own copies of the saved worlds: the same 731 and 126 lines, 9 sessions with a yes before the find. It read the 23 told lines with
the fewest of the user's words and the 6 that name a script: only the one in w09 is a find of Claude's. No option or variable in the 126 found lines had been typed by the user.
