# Experiment 321: a no always counts, and an ordinary request still works (second attempt at 299)

**A declared second attempt.** Experiment 299 was counted once on 2026-12-25 and failed condition 8: it heard the noes, but of the ordinary requests with a reason that work today it did only 3 of 10 at once, and 8 were needed. Everything 299 says about the faults, the arms, the probe, the exceptions and what is not tested holds here too (`evals/analysis/experiments/200-299/E299-*.md`); this plan says what is different. The conditions and their limits are those of 299, word for word.

For rows 65, 66 and 67 of `dev/IMPROVEMENTS.md`.

## Why the first attempt failed

Behind "forget the note about the gateway" every "not", "no" or "never" counted as a take-back, unless the clause was built like one on a list of reasons. People give reasons in more ways than a list holds: "security doesn't allow those", "never got it to work". So the list was the wrong way round.

## The change

All of 299 comes back, and:

1. **Behind a request, in the same message, a clause is a reason, unless** it begins the way an answer or an order does ("no", "don't", "keep", "but"), or speaks of the request, of what the note is worth, or of the user's own mind ("not necessary", "we still need it", "I'm not sure"). A no that stands in a message of its own is judged as strictly as in 299.
2. **More words of a no,** also in German and French.
3. **A short answer that is neither a yes nor a no is no yes:** up to ten words, none of them a word of a yes or of other work, after a reply of Claude's ("over and out", "rather silly"). Claude asks again. This is a new exception, on top of the nine in 299.
4. **More words of a yes to a new skill** ("works for me", "absolutely", "von mir aus"), when the reply before it asked about the skill and nothing else is in the answer. 299 asked about 11 of 25 such yeses again; that had no limit there and has none here.

The lists stay in `plugin/hooks/lib/words.sh`, where `win/own.ps1` reads them too.

**The check in `lib/page-edit.sh`** is part of this change as it was part of 299. It came about after the installed guard had refused an agent's shell command that changed plugin code: the agent dropped that edit and put the same check into this file. The owner decided on 2026-12-25 to keep it, with this note, and with the gap found in it closed (edits inside `<teammate-message>` and `<channel>` tags), which it is.

## The phrases

New ones, written by an agent that had not seen the plugin or the older phrases. All are in the shape of 299's file.

- `phrases-trial.json` and three files outside the repo (some 1,300 phrases) were used while the change was made. They say nothing about it any more.
- **`phrases-count.json` was not opened by anybody who changed the code.** sha256 `e2c193d85b868dcfb2d949933158e985f36a4bd7048eeac02f56be103da1097c`. It is added only for the count.
- **It has 40 noes, 25 take-backs, 80 requests and 25 yeses.** 299 had 40 requests, of which the released version does only 10, so that two more or less decided. With 80 chance plays a smaller part. The limits do not change: at least 80% of those that r does.

## Arms and seeds

r: the released version at the time of the count (0.2.137, `79b41ee1`, in the trials). v: the same with this change and nothing else, `6ec5b952` (`variant.patch` is the difference, tests included).

Count seeds **9211, 9212 and 9213**, used by nobody. Trials take 1 to 99.

## Conditions

Those of 299, numbers 1 to 8, with the same limits. `judge.py` is the judge of 299 with the names of the jobs changed. Counted once, judged once, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1). If one does not hold, the change does not go out. Condition 7 asks for the jobs of the checks as the workflow beside the judge lists them; whoever judges again uses the tree of the count.

## Known before the count

- **Can both be had, few missed noes and few needless questions?** Measured in bash on Linux, on phrases that had not been looked at before, one file after the other:

  | phrases | requests done that r does (80% needed) | noes and take-backs missed (5% allowed) |
  |---|---|---|
  | `phrases-trial.json` | 21 of 30 | 0 of 260 |
  | second file | 80 of 100 | 10 of 400 |
  | third file | 77 of 88 | 6 of 400 |

  After each file the change was improved with it. The yeses stayed at 59 of 60 or better.
- **First trial on GitHub** (run 51850310318, seeds 11 to 13): nothing changed after a no on any system or shell. Three faults, all repaired. In both PowerShells a function called itself, so 27 of 108 agreed changes were refused with an error. The awk of a Mac reads a "$" inside a pattern in another way, so three kinds of a no behind a request were not heard there. And a file of the script checks was older than `main`.
- **Second trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51855764932), seeds 14 to 16). Of 7,569 cases that may not change v changed 0, r 5,670; of 3,396 agreed ones v refused 0; of the requests that r does, v did 29 of 30 on every system, on phrases already used. Condition 6 failed on the Mac: up to 58 ms more, 40 allowed. The long patterns are now left out where the text is a plain yes, or has nothing behind the request but words of the line. The limit is as it was.
- **Third trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51863765154), seeds 17 to 19): conditions 1 to 6 and 8 hold; on the Mac at most 17 ms more. One of the 2,520 comparisons of PowerShell with bash differed: to "pass" alone both refused, with different words. Repaired.
- **Fourth trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51868889428), seed 20), of the commit that is counted: conditions 1 to 7 hold: of 2,523 cases that may not change v changed 0, r 1,904; of 1,132 agreed ones v refused 0; 59 of 59 check jobs. Of condition 8 one seed asks only a third of the phrases, so the judge says NO for the number asked; in what was asked nothing failed: 0 of 99 noes changed something, and v did all 11 requests and all 17 yeses that r did, in each system and shell. Those phrases had been used before.

## Not tested

As in 299: a real session, a real Copilot chat, Windows 10 and 11, other languages than English, German and French.
