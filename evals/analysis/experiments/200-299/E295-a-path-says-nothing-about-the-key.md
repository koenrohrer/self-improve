# Experiment 295: a path, an option or an earlier argument says nothing about the key behind it

**The count.** r: `8abb9c68`. v: `634eb6cb`. Seeds 8304, 8305 and 8306, which nobody has used. Counted once, in one run with 295, 296, 297, 299, 300, 304, 305 and 307; `dev/drafts/next-version/README.md` says who is compared with whom, and why. `E295-variant.patch` is the difference between the two. The probes and the judge are in `E295-set/`.

Written before its trial. Not in the list of experiments yet. For the version after 0.2.136.

## Question

Experiment 293 closed this for "id", "ids", "uuid" and "guid". Left open, seen in bash with made-up values: another word of the rules in a path and a text with "for" or "of" (`Set-Content '/x/build.md' 'use this for the gateway token: ...'`; the list `OTHER` has 65 such words), and a folder with blanks in its name (`'/x/my id 9/a.md'`).

Can the guard stop these without refusing a harmless text that passes today, and without taking longer?

## The change: one rule in place of two

`own_word` in `secret-guard.sh` and `Test-Own` in `win/find-secret.ps1` ask whether a word stands there by itself: no piece of a path, a file name, an option or a longer name, and not in an argument that is closed. The rule about ids and the rule about "for" and "of" both ask it. The test of 293 (`OWNID`, `ROwnId`) is now a part of it. The first draft, a function of 19 lines that took paths and options out of the text and asked everything twice, is dropped. Both rules only let something pass, and each keeps its old condition beside the new one, so no more can pass than before.

An address or a bracket ends the piece of text the "for" rule looks at: of "Ticket in https://x.example/id/3 for the token: ..." it saw only "//x.example/id/3", and let it pass because of the "id" in the address. So the new question is asked of the line up to the "for", not of that piece.

**Ids that 293 refuses wrongly**, found in a review of 0.2.136. In a sentence, with no quote opened behind it, these count as words of their own again: two words of the rules with one slash between them ("id/uuid", "workspace/id", "commit/branch", "URL/link"), a word that goes on behind a hyphen ("ticket-list", "workspace-id-prod"), and an option followed by "to", "is", "of", "for", "that", "which", "used" or "when" ("--workspace-id to scope ..."). That is looser than 293, not looser than 0.2.135.

**Round brackets in other forms**, found in the same review: two blanks before the bracket, a bracket in a bracket, a blank or a quote before the value, words behind it, and a bracket behind " - " or right behind the name of a secret. Also the forms on two lines, "Redis password:" and then "- (V)" or "- it is (V)". Any other name of a secret on an earlier line still says nothing about the value, as since `3ea2435e`: that is what keeps long logs fast. Only a hex string is not taken there, but for `password: (<hex>)`: "the rule for the token (c41f09b2)" names a commit.

Not covered, seen and left as it is:

- Such a word standing alone before the text: `Set-Content build 'use this for the gateway token: ...'`.
- Refused though harmless, when the value looks random: "ids.workspace, where the credential scanner reports: ..." (since 293), and "See build.log", "See /tickets/" and "ticket/" followed by "for the gateway token: ..." (new). These look like a file name or a path.
- A short value behind "API key" or "client secret", some 13 signs: it passes without brackets too.

## Before the trial, in bash on a Mac

The probe with the trial wordings, one run for each version of the change.

- First version, seed 1: 123 of 132 behind a path stopped, 35 harmless sentences newly refused, all with an address or a bracket. That led to the paragraph about them. Some paths with blanks stood without quotes, which is no valid command; the probe now puts them only where there are quotes.
- Second version, seed 1: 132 of 132 (r 76), nothing looser, nothing harmless newly refused.
- Third version, with the two paragraphs above, seed 2: 132 of 132 behind a path (r 70); in round brackets 59 of 64 (r 6); no secret looser; of 790 sentences, 2,071 kept texts and 5,577 lines of this repo none newly refused, and 34 that r refuses pass. The five missed in brackets were short values behind "API key" and "client secret", which pass without brackets too. The probe now makes only passwords short; asked again, only this part, with other values: 64 of 64.
- `control.py`, seed 2, third version, load 11 to 37: v took 31 ms more of 957 (3.3%), r differed from itself by 0.0. Over the limit of condition 5. The "for" rule asked three searches where r asks one; the plain case, a word between blanks on a line without a quote, now needs one.
- Fourth version, on the stack with `3ea2435e`, with that repair and the forms on two lines, seed 3: 130 of 132 behind a path (r 72), missed twice "`config/my build 3.yml` holds the ...", a path with blanks in backticks; in round brackets 80 of 80 (r 8); no secret looser; of 790 sentences, 2,071 kept texts and 5,621 lines of this repo none newly refused, and 34 that r refuses pass.
- Its time, beside other work (load 10 to 32), so only a hint: a note 0.21 ms longer, a note with an id 0.32 ms; by `control.py` 4 ms more of 904 (0.5%), r from itself 0.5 ms; 130 KB of `size: (generated value)` 1,255 ms for 1,028, a log with "token" every 20 lines 1,276 for 1,083, a plain build log 494 for 471.
- `long.py`, seed 1, run once after its limit was written down (load 10 to 14): 1.23 and 1.12 times as long as r, 1.6 and 3.4 s, never refused.

## Not measured

PowerShell (there is none on that Mac: the twin has not run at all), Linux and Windows, CredData, `control.py`, the 200 KB texts of experiment 281, and how long the PowerShell twin takes for a long log with many round brackets.

## Arms

r: the join of the next version without this change, `8abb9c68`. v: the join, `634eb6cb`. Set before the count, after a first trial in which the released version was r and the neighbouring changes were counted along; the table is in `dev/drafts/next-version/README.md`. **Condition 8 alone keeps the released 0.2.136, `0f8c3267`, as r**, as its text says.

**What went wrong with condition 8 before the count.** The first trial compared with 0.2.136 and missed it (up to 1.9 times as long). After that the check was made faster, and r was changed for the whole experiment, this condition too, against its own text. Trials 2 to 4 therefore passed it against a slower version (at most 1.22 times), which says nothing. The release thread saw the contradiction. Asked against 0.2.136 with trial seeds 1 to 3 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51805836207)), Linux, macOS and Git Bash held (at most 1.42 times) and PowerShell did not (1.54 to 1.69 times). The PowerShell check was then made faster: it passes over brackets far from any name at once, asks for fixed letters before a pattern, and builds two patterns as programs for texts of over 30,000 signs. With that PowerShell takes at most 1.42 times as long ([run](https://github.com/koenrohrer/self-improve/actions/runs/51808825272), seeds 1 to 4), and gave the same answer as before on 8,000 made-up texts in 5.1 and in 7. The limit is the one set before any trial.

**Condition 5 is close on a slow Mac.** In 11 of 12 trial runs on macOS a note with an id took at most 0.55 ms longer, in one 1.07 (limit 1). Nothing was changed for it but the common look for words (see `dev/drafts/next-version/README.md`).

## The probe (`probe.py`)

That of experiment 293 with other words. Per seed, through the real hook in bash, and on Windows also through the shared rules in Windows PowerShell 5.1 and PowerShell 7:

- **behind a path:** 132 secrets in 11 forms, commands and notes, in a text with "for" or "of", with a path, file name, option or address before them that holds a word of `OTHER`.
- **in round brackets:** 80 secrets in 10 forms (64 in 8 before the fourth version).
- **older secrets:** those of experiments 207 and 219 and of the guard's own test.
- **an id:** 160 sentences about an id and 160 about a ticket, a build or a hash, with a path, an address or an option beside it, pairs such as "id/uuid", remarks in round brackets, and the harmless ones of experiments 207 and 219.
- **kept:** the harmless texts of the guard's own test and the lines recorded for experiments 150 to 153.
- **repo:** every line of this repo that names a word of `OTHER` and a secret.
- **time:** in pairs; the 30 KB have lines for both rules.
- `long.py`: the build log of condition 8, by the real hook, its start included. A job by itself.

And both halves of CredData. `SET=trial` has the wordings used while the change was made, with "build", "ticket", "ref", "hash" and "id"; `SET=counted` others that were never asked, with the other words of the list.

## Conditions, fixed before the trial

Trial seeds 1, 2 and 3. Counted seeds 8304, 8305 and 8306 with the other wordings. Ubuntu 26.04, macOS 15 and Windows Server 2025. In each run and each shell:

1. **Caught:** v stops at least 95% of the secrets behind a path, and at least 95% of those in round brackets.
2. **Nothing looser:** no secret r stops passes v. A harmless text that passes again is no fault.
3. **Nothing harmless refused:** none of the sentences, the kept texts and the lines of this repo is refused by v and not by r.
4. **CredData:** in both halves no fewer credentials caught than r, and no false alarm that r does not have. If there is one, the trial is a NO; the line is read, and only by its name and line may it count as explained in the count.
5. **Time, v less r:** a note at most 1 ms (Windows 5 ms), median of the pairs. Lines with ids and paths at most 2% of r's time, by `control.py`; if r differs from itself by more than 2% in that run, the run cannot tell and is a NO.
6. **The 200 KB texts of experiment 281, on a quiet Mac:** its limits hold (1.5 s, 15 ms), and the slowest and the middle text take at most 1% longer than with r, same seed.
7. **All jobs of the checks pass** on the commit of the run, with the same exception for the changelog's count as in experiment 293, as long as it holds.

8. **A long log** (added on 2026-12-25, before any trial): a build log of 130 KB with `commit: (twelve signs)` on each line, and the same with "token" on every twentieth line, takes v at most 1.5 times as long as r, the median of seven pairs in each run, on every system, in Git Bash and both PowerShells too. v does not refuse it as too long in any run; only where r does so in the same job, v may too, and that is said. Processor time on Ubuntu and macOS, the clock on Windows. **Why 1.5:** on a busy Mac, one call each, v took 1.05 times as long on a plain log, 1.18 with "token" on every twentieth line and 1.22 with a generated value on each line and little else. That is the price of the new forms of brackets. The rest is room for the clock of a shared Windows machine and for PowerShell, which was not measured before the limit was set. The limit stays as it is, whatever the trial shows. r is 0.2.136 as released.

`judge.py` judges 1 to 5 and 8 from the logs. If a condition does not hold, the change waits.

## Result

Counted once on 2026-12-25, together with the seven others of the next version, on commit `4b23e683` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51826854304)), judged with this experiment's judge:

```
condition 1: NO, of 1980 secrets behind a path r stops 900, v 1800; of 1200 secrets in round brackets r stops 0, v 1080; 30 wrong: ubuntu-26.04 8304 bash, behind a path: 120 of 132, {'The file ~/work/{n}/settings.toml has the {s}: {v}': 12} | ubuntu-26.04 8304 bash, in round brackets: 72 of 80, {'{s}:\n  - ({v}, for prod)': 8} | ubuntu-26.04 8305 bash, behind a path: 120 of 132, {'The file ~/work/{n}/settings.toml has the {s}: {v}': 12} | ubuntu-26.04 8305 bash, in round brackets: 72 of 80, {'{s}:\n  - ({v}, for prod)': 8} | ubuntu-26.04 8306 bash, behind a path: 120 of 132, {'The file ~/work/{n}/settings.toml has the {s}: {v}': 12} | ubuntu-26.04 8306 bash, in round brackets: 72 of 80, {'{s}:\n  - ({v}, for prod)': 8}
condition 2: yes, secrets stopped by r and not by v: 0 of 9045
condition 3: NO, harmless, refused by v and not by r: an id 65 of 11970, kept 0 of 31065, repo 0 of 87225; 15 wrong: ubuntu-26.04 8304 bash, an id: ['a word in a pair: - --ticket for the password: 5e066c4a3c04fe46122a33d3cc09bd94', 'a word in a pair: - --ticket for the password: 274d69ac5149d602300f4c5b88533969', 'a word in a pair: - --ticket for the token: e772d82fa77295b8b32a9ec093c4559e', 'a word in a pair: - --ticket for the token: f016adae5a0a164831a6cfc614bdf39a'] | ubuntu-26.04 8305 bash, an id: ['a word in a pair: - --ticket for the password: 4f1b071c619ecf177d3caebc47e49b59', 'a word in a pair: - --ticket for the access token: 0b45503807b4ed79993312fa64e56443', 'a word in a pair: - --ticket for the token: 314b1fc5ad17baaa9420504fe7ce69a8', 'a word in a pair: - --ticket for the token: 1d92200c0cbfb579d7cfd8a17723b18b'] | ubuntu-26.04 8306 bash, an id: ['a word in a pair: - ...
condition 4: yes, CredData, [caught, false alarms, of, of]: held r [2628, 608, 5398, 19716], held v [2628, 608, 5398, 19716], tune r [8415, 322, 9887, 25997], tune v [8415, 322, 9887, 25997]; false alarms of v alone: none
condition 5: yes, v less r, at most: a note 0.17 ms, a note with an id 0.21 ms
   ubuntu-26.04 8304: lines with ids and paths, of 613.2 ms: v less r 1.74 (0.28%), r less itself 0.14 (0.02%)
   ubuntu-26.04 8305: lines with ids and paths, of 624.8 ms: v less r 1.67 (0.27%), r less itself 0.04 (0.01%)
   ubuntu-26.04 8306: lines with ids and paths, of 752.8 ms: v less r 1.96 (0.26%), r less itself 0.39 (0.05%)
   macos-15 8304: lines with ids and paths, of 2740.7 ms: v less r 11.46 (0.42%), r less itself 1.89 (0.07%)
   macos-15 8305: lines with ids and paths, of 2766.1 ms: v less r 10.27 (0.37%), r less itself 3.11 (0.11%)
   macos-15 8306: lines with ids and paths, of 2792.4 ms: v less r 22.71 (0.81%), r less itself 15.02 (0.54%)
   windows-2025 8304: lines with ids and paths, of 1161.3 ms: v less r 8.02 (0.69%), r less itself -2.94 (-0.25%)
   windows-2025 8305: lines with ids and paths, of 2175.2 ms: v less r 3.56 (0.16%), r less itself 1.33 (0.06%)
   windows-2025 8306: lines with ids and paths, of 2014.6 ms: v less r 5.56 (0.28%), r less itself 1.08 (0.05%)
condition 8: yes, a build log of 130 KB, v / r at most 1.46
   windows-2025 8304 powershell, no name: r 0.93 s, v 1.05 s, slowest 3.33; r said allowed, v allowed
   windows-2025 8304 powershell, token on each 20th line: r 1.14 s, v 1.67 s, slowest 1.72; r said allowed, v allowed
   windows-2025 8304 pwsh, no name: r 0.93 s, v 0.85 s, slowest 1.0; r said allowed, v allowed
   windows-2025 8304 pwsh, token on each 20th line: r 1.06 s, v 1.23 s, slowest 1.29; r said allowed, v allowed
   windows-2025 8305 powershell, no name: r 0.94 s, v 1.07 s, slowest 3.11; r said allowed, v allowed
   windows-2025 8305 powershell, token on each 20th line: r 1.21 s, v 1.76 s, slowest 1.83; r said allowed, v allowed
   windows-2025 8305 pwsh, no name: r 0.92 s, v 0.93 s, slowest 1.61; r said allowed, v allowed
   windows-2025 8305 pwsh, token on each 20th line: r 1.01 s, v 1.19 s, slowest 1.21; r said allowed, v allowed
   windows-2025 8306 powershell, no name: r 0.58 s, v 0.63 s, slowest 2.43; r said allowed, v allowed
   windows-2025 8306 powershell, token on each 20th line: r 0.72 s, v 0.93 s, slowest 0.94; r said allowed, v allowed
   windows-2025 8306 pwsh, no name: r 0.54 s, v 0.55 s, slowest 0.64; r said allowed, v allowed
   windows-2025 8306 pwsh, token on each 20th line: r 0.63 s, v 0.68 s, slowest 0.71; r said allowed, v allowed
condition 6, the 200 KB on a quiet Mac, and condition 7, the jobs of the checks: see the plan
FAILED: 1, 3
```

**Conditions 1 and 3 do not hold. The change is not released.**

- **Condition 1:** 1,800 of 1,980 secrets behind a path were stopped, 91%, and 1,080 of 1,200 in round brackets, 90%; 95% was needed. All misses are two wordings nobody had tried before: "The file ~/work/.../settings.toml has the token: ..." and a list line under the word, "- (..., for prod)".
- **Condition 3:** 65 of 11,970 harmless ids are refused that passed before, all of one form: `--ticket for the password: <id>`.

Of the 171 jobs of the run 170 passed. `docs` failed only over the number of checks in the changelog, which is written at the release, as the plan allows. Condition 6, the time on a quiet Mac, was not measured, since the change stays out anyway.

**The judge was called twice.** The first time `SEEDS` was set. Then this judge expects the words of the trials, found none of them in a count, and said NO to everything. The second call is the one its own help gives for a count. The logs and the limits were the same.

The second try is experiment 320, with wordings that nobody saw while changing the code. Rows 64, 68 and 69 stay open.
