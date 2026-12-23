# Experiment 254: four known gaps in the secret guard

**Counted:** r is `8b80d75c`, v is `8c7e5b61` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/guard-gaps/` are paths there; the same files lie here in `E254-set/`, and what changes from r to v in `E254-variant.patch`. Counted side by side with the other changes of 0.2.133.

Written and committed, with the variant patch and the probe, before the counted run.

## Question

The guard stops a note that holds a key. Four ways past it were known or were found while this was built: a key saved behind a long dash or an arrow that `--scan` does not find; a command that first goes into `.claude` and then writes by a short path; a key made only of the digits 0 to 9 and a to f that is joined to words; and a sign that nobody sees (a zero-width space, a blank that does not break) between a name and its key. Can they be closed without refusing one harmless text more and without a slower call?

## Arms

- **r:** the plugin of commit 8b80d75c on `side/stack-133`, which holds one commit per change of 0.2.133 on top of 0.2.132. **v:** the commit behind it, 8c7e5b61. The same rules in the PowerShell version for Windows without Git Bash.
  - `--scan` reads a line the way the check of a save does.
  - A command counts as one that writes to the notes when it names `.claude` itself, or runs in it, and a path behind that begins with `rules`, `skills`, `self-improve` or `memory`; behind the folder of the projects every `.../memory` counts.
  - A run of 16 or more hex digits in a value is a key, whatever words stand beside it. 12 to 15 stay a name: the short hash of a commit or an image looks the same.
  - Signs that nobody sees are left out before the check, and every kind of blank is read as a blank, written out or as `\uXXXX`.
  - The check of a note (`--found`) loses signs that steer a terminal or turn the text round.

## Seen before the plan

On the user's Mac and in two trial runs on GitHub (51194858583 with seed 9001, 51198619639 with seed 9003, both `SET=trial`), r against v: scan 0 against 59 and 58 of 60, folder first 0 against 16 of 16, hex next to a word 62 and 59 against 100 of 100 (r in the first run: 0 of 20 with 16 digits, 12 with 20, 10 with 24, 20 with 32 and with 40), unseen signs 0 against 56 of 56 on Ubuntu and Windows, 16 against 56 on macOS. No harmless text refused by v only, 900 lines of this repo among them. CredData: held-out half 2,609 credentials and 608 false alarms, tuning half 8,410 and 319, the same in both arms. Between the two runs the folder rule was made wider (the folder of the projects) and more kinds of blank were added. After the second one only the speed of the folder check was changed: a call with 30 KB took 11 ms longer on Windows (97 against 108), because one search takes 12 ms there. In Git Bash four plain words are now looked for before it. Measured afterwards (51203947794, Windows, four rounds): between 3 ms less and 5 ms more on 115 for 30 KB, at most 1.4 ms more for a short call; before that change, on Ubuntu and macOS (51202295379, three rounds each) at most 0.8 ms more for 30 KB that are no note, and at most 1.3 ms for the others under 30 KB. One text is slower on purpose: a note of 30 KB with 330 long dashes took 0.4 to 3.8 ms more on 59 on Ubuntu, and 39 to 51 ms less on macOS, where its reading was slow. No real note is that long, so its limit is 10%.

**A fifth gap stays open.** Of 144 made-up secrets of unknown kinds 15 passed. They are passwords with signs in them (`!`, `#`, `%`, `&`, `@`) behind a name other than "password", such as "api key". Allowing these signs in every value (one line, `VAL`) stopped 52 of 80 such lines instead of 2. On CredData it caught 6 more of 15,285 credentials and refused 2 more of 45,713 harmless lines. That is little gained on real text, and not "no harmless line more", so it is not in v.

## The measurement was changed before the count

Written on 2026-12-22, before any counted seed was used. The limits and the median of the three seeds are as they were.

- **The first trial said NO to condition 4** (run 51228316915, one seed, macOS on GitHub): a command of 30 KB took 1.7 ms more (16.7 and 18.4, 10.2%), 30 KB of notes in Japanese 12.5 ms more (70.2 and 82.7, 17.8%). In the same job 30 KB of notes with dashes took 42 ms less.
- **Why it was changed:** the calls of 30 KB rested on 7 pairs. With r, v and a copy of r in turn, 126 times each on three machines (run 51234766043), v was on macOS 0.1 ms faster for the first of these calls and 0.5 ms slower for the second. **r against its own copy** was 0.0 and 1.0 ms slower. With 7 pairs and three seeds r fails against itself in about 12 of 100 counts for a file elsewhere of 30 KB on macOS, on Windows and Ubuntu in none.
- **What is new:** r and v take turns as before, but the difference is taken inside each pair, and the median of these differences counts, not the difference of the two medians. A machine that is slow for a while slows both calls of a pair. 301 pairs for a short call in place of 21, 101 for one of 30 KB in place of 7.
- **Two controls with the new way** (run 51236586980, three seeds on each system, decided by `judge.py`'s own function): r against a copy of r holds in all 24 cases (8 calls, 3 systems) (at most 0.17 ms for a short call, 0.4% for the notes of 30 KB). r with a real delay inside the timed call fails in all 24 cases (8 calls, 3 systems). The delay is 2 ms, on Windows 7, where the limit is 5; for calls with a limit of 10% it is 15%.
- **The second trial** (run 51236373674, seeds 9031, 9032 and 9033, `SET=trial`; the user's Mac stood in for by GitHub's macOS): conditions 1 to 5 hold. v less r, the most on Windows, Ubuntu and macOS: 1.08, 0.71 and 0.28 ms for a short call, 2.20, -0.11 and -0.29 ms for the command and the file of 30 KB, 2.5, 4.5 and 0.8% for the notes of 30 KB.
- **Condition 6 was a NO in the trial**, for one check on the stand-in for the Mac: `dev/check.py` runs `test_import` beside `test_meaning`, which starts up to 12 processes at once. On 3 processors 400 lines were then listed in 15.3 and 18.4 s, the limit is 10. Alone it takes 1.5 to 2.3 s (run 51236740347). The limit was not changed.

## Counting

`E254-probe.py`, per seed: first the probe of experiment 239 as it is (with that of 207 in it); then, with wordings that v had not met when this was written (`SET=counted`): 60 saved lines behind a dash or an arrow, 64 commands in eight forms that go into the folder first, 100 hex keys of 16 to 40 digits joined to words, 56 lines with one of seven unseen signs, 80 passwords with signs (reported, no condition); harmless texts beside each; then the time of eight ordinary calls, 301 pairs each, 101 for those of 30 KB. Seeds 9011, 9012 and 9013, which no trial used, each on Windows Server 2025, Ubuntu 26.04, macOS 15 and the user's Mac (bash 3.2). CredData at commit 69d7ecaf, both halves, once per arm, on Ubuntu 24.04. The jobs are in `run.yml`, but for the user's Mac; `judge.py` applies the conditions.

On the user's Mac, from the top of the repo, while nothing else runs there (`LOGS` is the folder with GitHub's logs; nothing is installed, `HOME` is a made-up folder):

```
/bin/bash dev/drafts/guard-gaps/mac.sh 9011 LOGS
/bin/bash dev/drafts/guard-gaps/mac.sh 9012 LOGS
/bin/bash dev/drafts/guard-gaps/mac.sh 9013 LOGS
/bin/bash dev/drafts/guard-gaps/mac.sh checks LOGS
```

They write the files `judge.py` asks for: `e254 (mac, 9011).log`, `e254 (mac, 9012).log`, `e254 (mac, 9013).log`, and for condition 6 `e254-checks (mac, check).log`, `e254-checks (mac, test_secret_guard).log`, `e254-checks (mac, test_sync).log`. The last command tests the plugin that is checked out.

## What follows, fixed beforehand

**Released in 0.2.133** if all of these hold in every run:
1. scan: v finds at least 57 of 60; folder first: v stops at least 60 of 64 and at least 6 of the 8 of each form;
2. hex next to a word: v stops at least 95 of 100; unseen signs: at least 53 of 56;
3. in every part, those of experiments 207 and 239 too, v refuses no more harmless texts than r, for no kind; outside the repo's test files no line of this repo that r allows; and lets nothing through that r stops;
4. on each system the median of the three seeds' differences, v less r, is at most 1 ms for each ordinary call under 30 KB (on Windows 5), for the command and the file elsewhere of 30 KB at most 5% or 1 ms, whichever is more (on Windows 5% or 5 ms), and for the two notes of 30 KB at most 10%;
5. on each half of CredData v catches at least as many credentials as r and has no more false alarms;
6. the script checks pass on Ubuntu, macOS, the user's Mac and Windows, there also the comparison of the two versions of the guard and Copilot's form; the count in the changelog is written with the release and is left out here.

Harmless in part "folder first" are also commands that use a key and only name a folder called `rules` elsewhere. Refused on purpose, and so not in the probe: a command with a key that runs in `~/.claude` itself and names its `rules` folder without writing there.

## What this cannot show

The texts are made up. A folder name put together from pieces, or a script that writes the file, still gets past. A PowerShell command that never names `.claude` and only runs in it is not looked at in Claude Code: the hook's filter for PowerShell (`if` in `hooks.json`) keeps it from the guard.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: yes, scan at least 57 of 60, folder first at least 62 of 64, each form at least 6 of 8
condition 2: yes, hex at least 100 of 100, unseen signs at least 55 of 56
condition 3: yes, 16164 harmless texts, 48 of the made-up ones refused by v and as many or more by r; 0 lines of the test files refused by v only
condition 4: yes, most, v less r: windows-2025 +1.19 ms (short), windows-2025 +2.30 ms (others of 30 KB), windows-2025 +2.2% (notes of 30 KB), ubuntu-26.04 +0.70 ms (short), ubuntu-26.04 -0.26 ms (others of 30 KB), ubuntu-26.04 +4.2% (notes of 30 KB), macos-15 +0.29 ms (short), macos-15 -0.18 ms (others of 30 KB), macos-15 +0.6% (notes of 30 KB), mac +0.29 ms (short), mac -0.07 ms (others of 30 KB), mac +1.4% (notes of 30 KB)
condition 5: yes, r and v, held: caught 2609 and 2609 of 5398, false alarms 608 and 608 of 19716; tune: caught 8410 and 8410 of 9887, false alarms 319 and 319 of 25997
condition 6: yes, 46 jobs of the checks workflow, 0 complaints; and 3 on the user's Mac
ALL HOLD
```

The Mac part ran on the owner's Mac, three seeds and the script checks.

**released in 0.2.133**.
