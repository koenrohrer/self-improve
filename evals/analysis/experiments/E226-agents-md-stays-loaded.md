# Experiment 226: the first note for a repo leaves its AGENTS.md loaded

Written and committed, with the variant patch and the probe, before the counted run. Item 39 of `dev/IMPROVEMENTS.md`.

## Question

Claude Code loads a repo's `AGENTS.md` by itself only while there is no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` in the folder or above it. The first note for "this repo" makes a `CLAUDE.local.md`, so from then on the repo's own rules are gone, and nobody says so. Can the note be saved and the rules stay, with nothing changed in other repos?

## Arms

- **r:** 0.2.134. **v:** `E226-variant.patch`: when the save makes a new `CLAUDE.local.md` that would switch an `AGENTS.md` or `.claude/AGENTS.md` of the same folder off, the new file begins with `@AGENTS.md` (`@.claude/AGENTS.md`), the documented way to load it, and the reply says so. An `AGENTS.md` in a folder further up is only named in the reply, with the setting that loads both. Somebody who chose in `instructionFiles` which of the files load keeps that choice. The list of rules to import knows the new line too.

## Seen before the plan

Trials of this probe with other seeds, on the user's Mac and on GitHub's machines: r kept or said it in 0 of 20 repos, v in 20 of 20; a save took the same time. In Claude Code 2.1.354 on Ubuntu, macOS and Windows, r's note took the text of `AGENTS.md` out of what Claude Code sends in all five kinds of repo where it had been there, and v left it in for the four with the file in the repo itself.

## Counting

`E226-probe.py`, per seed: five kinds of repo in which a save switches the file off and five in which it does not, four times each, with made-up facts: two saves, then both facts removed. Then the time of a first save, 15 of each arm by turns. SEED 2241, 2242 and 2243 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

With `app`, on Ubuntu 24.04, macOS 15 and Windows Server 2025: the real Claude Code 2.1.354 in nine kinds of repo, without a note, with r's and with v's, and a stand-in for the model's server on the same machine. Counted: whether the text of `AGENTS.md` is in what Claude Code sends. No model and no account.

## What follows, fixed beforehand

**Released as 0.2.135** if all of these hold in every run:
1. in the 20 repos where a save would switch the file off, v keeps it loaded or the reply says so in 20, r in 0: otherwise the probe does not reach the fault;
2. in the 20 others v adds nothing, and its file is the same as r's in 20;
3. the second note adds nothing but itself in 40 of 40 with v, and after both facts are removed the file is still loaded in 20 of 20;
4. a first save takes no longer with v than with r plus 5 ms (on Windows 15);
5. in the app, on each of the three systems: in the four kinds of repo with the file in the repo itself the text is sent once without a note, not at all with r's and once with v's; in the five others v sends what r sends; the note is there each time;
6. the script checks pass on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

Whether Claude passes the sentence on to the user. Notes for a repo that were saved before this version are not changed: whoever has such a `CLAUDE.local.md` has to add the line. On Windows without Git Bash the PowerShell script does not add the line yet.

## Result

Run on 2026-12-22 on GitHub's machines (run 51115659966) and on the user's Mac, after the plan was pushed (`data/e226_agents_md_stays_loaded.json`), side by side with six others. Conditions 1 to 3 and 5 hold: in 20 of 20 repos the file stayed loaded or the reply said so (r 0). **Not released: condition 4 does not hold.** In one of the three runs on Windows a first save took 20 ms longer with v (390 and 411 ms), 15 were allowed; in the other two 6 and 1 ms, elsewhere at most 5. Condition 6 does not hold either: one check of the PowerShell guard failed on a slow machine, which refused a harmless text of 200 KB as too long to check. It is counted again as experiment 232.
