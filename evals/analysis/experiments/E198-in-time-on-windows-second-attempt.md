# Experiment 198: in time on Windows, second attempt

Written and committed, with the variant patch and the probe, before the counted run. The declared second attempt after experiment 197, whose three changes did what they should; the checks on Windows showed a fourth fault, and one
condition asked for the wrong thing.

## Question

As in 197, for four faults of 0.2.118 on Windows: the hook of a request with a very long paste is stopped before it answers; the guard's refusal of a very long text comes too late; Windows line ends are not stripped from a notes file; and
the script calls the current folder `/c/Users/...` while the hooks are given `C:/Users/...`, so the page names a repo's notes in a form Windows does not know and is built once more for nothing.

## Arms

- **r:** 0.2.118. **v:** `E198-variant.patch`: the three changes of 197, and the current folder written the way Claude Code writes it. The last one does nothing outside Windows.

## Seen before the plan

The counts of experiment 197, all of them.

## Counting

`E198-probe.py`, which is 197's with the answer of every call to the guard and with a fifth part for the folder's name, with SEED 1981, 1982 and 1983 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

## What follows, fixed beforehand

**Released as 0.2.119** if all of these hold on every system and seed:
1. every timed request is answered within 5 seconds and every timed text by the guard within 10. The text holds placeholders and no secret, so a machine that gets to its end may let it through; one that does not has to refuse it, and an answer
   after 7.0 seconds or more (6.9, for the rounding) has to be a refusal;
2. all 40 short requests get the same line as from r, and so do all 16 long ones with a statement at the start or at the end;
3. all 8 clean long notes are let through and all 8 with a secret refused;
4. no line of the file with Windows line ends has a stray blank, and the page names the current folder in a form the system knows;
5. every script check passes on Ubuntu, macOS, the user's Mac and Windows. A check that cannot apply on Windows says why in a comment. The count of the checks in the changelog is written with the release and is left out here.

## What this cannot show

As in 197: a statement or a wish to pause saving in the middle of a paste of more than 40,000 characters gets no reminder; a server is not a laptop with a virus scanner; no session was run. Notes in Codex and Copilot stay switched off on Windows.
