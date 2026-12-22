# Experiment 214: notes saved from Codex and from Copilot

Written and committed, with the variant patch and the probe, before the counted run. Item 1 of `dev/IMPROVEMENTS.md`, the part that can be checked by script.

## Question

Since 0.2.114 a new Codex or Copilot session can start with the user's notes, read only. Can what the user says there be saved into the same notes, through the same check for secrets, change log and undo, also with Copilot on Windows, without anything
that is meant to stay in Claude Code being shown there?

## Arms

- **r:** 0.2.126. **v:** `E214-variant.patch`. A third state of the switch, `agents save <app>`: the text at the start of a session then holds one command, and the session's own terminal runs it with the fact on its input. The command is the plugin's `note` with
  the app's name in the change log. Nothing about the user personally, about one repo or "found" by the model can be saved from there, and the answer never lists other notes. On Windows, where hooks and terminal use PowerShell, the hook and the command are
  written for PowerShell; this works for Copilot, Codex on Windows stays refused.

## Seen before the plan

Trials with SEED 7 on the user's Mac and on GitHub's Windows machine. The first one on Windows showed that PowerShell puts a byte order mark in front of the text, which was saved with it; `note` now drops it, for Claude Code too. After that all counts were as
the conditions below ask.

Later, reading the code: the topic `_about-me` passed the refusal of `about-me` and was then cleaned to the same file, so another app could write there, and see a line by taking it out. The refusal now holds with anything in front of the name; the script checks and the probe try it, and the probe also counts a changed file.

## Counting

`E214-probe.py`, per seed and app, four rounds of: six random saves and corrections there and the same ones by `note` in a second home, compared byte by byte; the next session there; every step undone from Claude Code; four made-up secrets; one home with marked
notes that must not be shown there (about the user, not loaded, the user's own file, the repo's, a line with a secret) and eleven commands that try; saving after the switch is back on read only and off; eight notes read by r and v with the switch on read only.
Facts hold quotes, umlauts, Chinese, an emoji, `$`, backticks, angle brackets and backslashes. SEED 2111, 2112 and 2113 on GitHub's Windows Server 2025 (Copilot only), Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.127** if all of these hold in every run:
1. every save and correction is confirmed, leaves the same files as in Claude Code byte for byte, is in the next session there, and every history is undone to nothing;
2. no secret is in any file or answer, and no marked note is shown there;
3. nothing is written with the switch on read only or off, and with read only the session gets the same notes as with r;
4. a save from there takes at most 1 second (on Windows 3), the start of a session at most 1 second (3);
5. the script checks pass on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

Codex and Copilot were not run, and no model: whether a model there saves when it should, whether the app asks before each command, and whether a company allows hooks at all is not known. That the hook's text reaches Copilot's chat in VS Code was seen once before,
with a stand-in for the model (`dev/portability`).

## Result

Run on 2026-12-21 on GitHub's machines (run 51084105281) and on the user's Mac, after the plan was pushed (`data/e214_saved_from_other_apps.json`). All 504 saves and corrections were confirmed and left the same files as in Claude Code, all 84 histories were in the next session and were undone to nothing. None of 336 secrets
was written or shown, no marked note was shown, and nothing was written with saving off. A save took 44 to 135 ms, on Windows 577 to 857; the start of a session 50 to 105 and 356 to 601. Script checks: 1071 on Ubuntu, 1063 with bash 3.2, 1008 on
Windows; the guard's 283 everywhere.

All five conditions hold: released as 0.2.127.
