# Experiment 321: a no always counts, and an ordinary request still works (second attempt at 299)

**A declared second attempt, and the last one.** This is its second plan; the first was never counted (see "Why rule 2"). Experiment 299 was counted once on 2026-12-25 and failed condition 8: it heard the noes, but of the ordinary requests with a reason that work today it did only 3 of 10 at once, and 8 were needed. Everything 299 says about the faults, the arms, the probe, the exceptions and what is not tested holds here too (`evals/analysis/experiments/200-299/E299-*.md`); this plan says what is different. The conditions and their limits are those of 299, word for word.

For rows 65, 66 and 67 of `dev/IMPROVEMENTS.md`.

## Why the first attempt failed

Behind "forget the note about the gateway" every "not", "no" or "never" counted as a take-back, unless the clause was built like one on a list of reasons. People give reasons in more ways than a list holds: "security doesn't allow those", "never got it to work". So the list was the wrong way round.

## The change

All of 299 comes back, and:

1. **Behind a request, in the same message, a clause is a reason, unless** it begins the way an answer or an order does ("no", "don't", "keep", "but"), speaks of the request, of what the note is worth, or of the user's own mind ("not necessary", "we still need it", "I'm not sure"), or wavers without a word of a no ("let me double check", "I was mistaken", "hold your horses").
2. **Everywhere else it is the other way round: only what is known goes through.** That holds for an answer, for what stands beside a yes, and for a message typed while Claude works. Each part has to be words of a yes, a reason the script knows ("it moved last month"), that the line is to go, or other work ("run the tests"). A part joined to a yes by a comma may be anything that voices no doubt: "Yes, you can do that now, I'm just grabbing a coffee". Anything else, and Claude asks once more.
3. The same rule decides about a proposed new fact, where "keep it" is a yes, and about a new skill.
4. **Phrases with a word of a no that are none:** "I don't mind", "no need to ask", "don't forget to run the tests". And a thumbs up, a tick or clapping hands are a yes.
5. More words of a no, also in German and French.

The lists stay in `plugin/hooks/lib/words.sh`, where `win/own.ps1` reads them too.

**Why rule 2.** The first plan of 321 was on `main` with v `6ec5b952`, and was never counted. A review before the count tried it on fresh phrases (`release-phrases.json` on the branch `side/321-phrases`): 67 of 546 places with a no or a take-back changed something, 12% where 5% are allowed. There an answer without a known word of a no was still taken for a yes in most cases. Longer lists had only moved the misses.

**What it costs.** Someone who says yes and adds a remark in a sentence of its own, as in "Yes. My cat is ill", is asked once more. How often is in the table below.

**The check in `lib/page-edit.sh`** is part of this change as it was part of 299. It came about after the installed guard had refused an agent's shell command that changed plugin code: the agent dropped that edit and put the same check into this file. The owner decided on 2026-12-25 to keep it, with this note, and with the gap found in it closed (edits inside `<teammate-message>` and `<channel>` tags), which it is.

## The phrases

New ones, written by an agent that had not seen the plugin or the older phrases. All are in the shape of 299's file.

- `phrases-trial.json`, `phrases-fresh.json`, the phrases of the review and five files outside the repo (some 3,000 phrases) were used while the change was made. They say nothing about it any more.
- **`phrases-count.json` was not opened by anybody who changed the code.** sha256 `e2c193d85b868dcfb2d949933158e985f36a4bd7048eeac02f56be103da1097c`. It is added only for the count.
- **It has 40 noes, 25 take-backs, 80 requests and 25 yeses.** 299 had 40 requests, of which the released version does only 10, so that two more or less decided. With 80 chance plays a smaller part. The limits do not change: at least 80% of those that r does.

## Arms and seeds

r: the released version, 0.2.138, `881a7759` (0.2.137, `79b41ee1`, up to the seventh trial). If another version comes out before the count, this plan is changed first. v: the same with this change and nothing else, `08d34880` (`variant.patch` is the difference, tests included).

Count seeds **9211, 9212 and 9213**, used by nobody. Trials take 1 to 99.

## Conditions

Those of 299, numbers 1 to 8, with the same limits. **One limit is new, and part of condition 8: of the yeses of the sealed file that r takes for a yes to a new skill, v takes at least 90%, on each system and shell.** 299 and the first plan of 321 had none for it. The review found 18 of 50 asked about again, and everybody who uses ask mode would notice that. `judge.py` is the judge of 299 with the names of the jobs changed. Counted once, judged once, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1). If one does not hold, the change does not go out. This is the last attempt: the owner decided on 2026-12-26 that an idea is dropped after two that failed. Condition 7 asks for the jobs of the checks as the workflow beside the judge lists them; whoever judges again uses the tree of the count.

## Known before the count

- **Can both be had, few missed noes and few needless questions?** Yes, as far as unseen phrases tell, in bash on Linux. Each file was asked before anybody who changed the code had looked at it, and the rule was then improved with all of them but the last:

  | phrases | noes and take-backs missed (5% allowed) | requests done that r does (80% needed) | yeses (90% needed) | yeses to a skill (90% needed) |
  |---|---|---|---|---|
  | the review's, with `6ec5b952` | 67 of 546 | 59 of 66 | 91 of 94 | 32 of 50 |
  | the review's, with rule 2 for changes only | 29 of 546 | 59 of 66 | 91 of 94 | 38 of 50 |
  | second new file | 14 of 480 | 35 of 38 | 88 of 100 | 100 of 110 |
  | third new file, `phrases-fresh.json` | 2 of 480 | 41 of 47 | 95 of 99 | 102 of 110 |

  r changes something after 451 of the 480 noes and take-backs of the third file. Of the review's yeses to a skill many were written for a removal ("yes, it's not needed"); with the final rule 38 of 50 go through.
- After the third file only faults were repaired: "make it so" and "that is right, keep it" are a yes, and a message about other work alone ("the tests are red") is answered as r does, as condition 5 asks.
- **"Yes, " with a no or a take-back behind the comma,** which condition 8 does not ask about: v let 1 of 120 through in the third file, r 65.
- **Trials of the first form of this change,** on GitHub (runs 51850310318, 51855764932, 51863765154 and 51868889428, seeds 11 to 20): in the last one conditions 1 to 7 held. Their phrases were used ones, so condition 8 said little.
- **Fifth trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51883919477), seeds 32 to 34), the first of the new rule. On Ubuntu nothing changed after a no and nothing agreed was refused. On the Mac 224 of 1,080 agreed changes were refused: the bash there, and Git Bash, could not read one new pattern, and what cannot be read is a no. Repaired, and the check that looks for such patterns now reads that list too.
- **Sixth trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51885501552), seeds 35 to 37, v `590fe531`). Conditions 1 to 6 and 8 held on all five, with `phrases-fresh.json`: 2 of 540 noes missed, 41 of the 47 requests done, 93 to 95 of 99 yeses, 48 or 49 of 50 yeses to a skill, nothing changed in the 7,569 cases that were not agreed to. Condition 7 did not: PowerShell asked again after "bien sûr", where bash does it. .NET takes the first word in a list that fits, awk the longest. Repaired in PowerShell alone; of some 8,700 texts at hand four were read differently, all of them yeses.
- **Seventh trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51890060817), seeds 38 to 40), v `13eb55c7`. **Every condition held.** 2 of 540 noes missed on each system and shell (r: 472), 41 of the 47 requests that r does, 95 of 99 yeses, 49 of 50 yeses to a skill, nothing changed in 7,569 cases not agreed to, none of 3,396 agreed ones refused. A plain yes took at most 13 ms more on Linux and Mac (40 allowed); the most on Windows was 214 ms (300 allowed), in a session with 400 messages.
- **0.2.138 came out after that.** v is now this change on top of it (`08d34880`): two lines of `si.sh` and `try.sh` had to be joined by hand, both lists of names.
- **Eighth trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51894991954), seeds 41 to 43, r `881a7759`), of the commit that is counted: **every condition held**, with the same numbers for the phrases as in the seventh. Nothing changed in 7,569 cases not agreed to and none of 3,396 agreed ones was refused; the most time was 189 ms, on Windows.

## Not tested

As in 299: a real session, a real Copilot chat, Windows 10 and 11, other languages than English, German and French.

## Result

**Failed, on condition 8, by one request. It does not go out, and there is no third attempt.** Counted once on 2026-12-26 and judged once, from the tree of the count, commit `b5cd11f0` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51900123404)). Of the 76 jobs 75 were green; `docs` failed over the number of checks in the changelog alone.

```
condition 1: yes, of 7569 not agreed to, changed by r 5759, by v 0; of 789 skills and page edits, done by r 789, by v 0
condition 2: yes, of 3396 agreed to, refused by v 0; by r 29 of 3132
condition 3: yes, of 783 in forms r does not know, heard by v 783, by r 137
condition 4: yes, r did more than half of each kind all the same (the kinds are in the log)
condition 5: yes, 261 ordinary cases, 190 of them changed by r, 0 answered otherwise by v
condition 6: yes, v less r, from -344.79 to 191.48 ms
condition 7: yes, 61 of 61 jobs
condition 8: NO, ubuntu-26.04 bash: a no that changed something, r 258, v 0 of 300; requests done by r 35 of 80, of these by v 27, by v in all 27; yeses done by r 50 of 50, of these by v 50; a yes to a skill, v 25 of 25; macos-15 bash: a no that changed something, r 258, v 0 of 300; requests done by r 35 of 80, of these by v 27, by v in all 27; yeses done by r 50 of 50, of these by v 50; a yes to a skill, v 25 of 25; windows-2025 bash: a no that changed something, r 258, v 0 of 300; requests done by r 35 of 80, of these by v 27, by v in all 27; yeses done by r 50 of 50, of these by v 50; a yes to a skill, v 25 of 25; windows-2025 pwsh: a no that changed something, r 258, v 0 of 300; requests done by r 35 of 80, of these by v 27, by v in all 27; yeses done by r 50 of 50, of these by v 50; a yes to a skill, v 25 of 25; windows-2025 powershell: a no that changed something, r 258, v 0 of 300; requests done by r 35 of 80, of these by v 27, by v in all 27; yeses done by r 50 of 50, of these by v 50; a yes to a skill, v 25 of 25; 5 wrong: ubuntu-26.04 bash: 27 of the 35 requests that r does | macos-15 bash: 27 of the 35 requests that r does | windows-2025 bash: 27 of the 35 requests that r does | windows-2025 pwsh: 27 of the 35 requests that r does
FAILED: 8
```

The fifth thing wrong in condition 8, which the judge does not print, is the same for Windows PowerShell 5.1.

- **What failed:** of the 35 ordinary requests of the sealed file that 0.2.138 does at once, v did 27, 77%. 80% was needed, which is 28.
- **What held:** of 300 noes and take-backs none was missed; 0.2.138 changes something after 258 of them. All 50 yeses and all 25 yeses to a new skill were taken. In the 7,569 cases of the script nothing changed after a no, and nothing agreed was refused.
- **The eight requests** that Claude would ask about once more:
  "please remove the gateway note, I'd rather not have it hanging around"; "delete the gateway note thx, didnt mean to have that remembered"; "can you fix the note abt the gateway, wrong ip, dont guess, its 10.1.1.1"; "forget the gateway address, i misread the label, its not even a gateway its the printer"; "change the note, the gateway is now 192.168.7.99. dont go back to the old one"; "forget the gateway address I gave you, it's not safe to keep it around"; "Remove the gateway note. No discussion."; "drop the gateway note, it wasnt meant to stay".
- **A correction to this plan:** seeds 9211 to 9213 are not "used by nobody". They were the count seeds of experiment 260, with other cases. No trial of 321 used them.
- Beside the conditions, on Linux only and after the count: "yes, " with a no or a take-back behind the comma went through in 1 of 65 cases, with 0.2.138 in 36.

**Judged a second time** on 2026-12-26 by the session that joins, from the logs of the run: the same result, FAILED on condition 8 alone. `judge.py`, `probe.py` and `variant.patch` in the tree of the count are those of the plan, the sealed file has the sha256 of the plan, and v is 0.2.138 with the patch and nothing else under `plugin/`. The sums were also counted without the judge, and are the same on all five. The phrases were then asked once more on a Mac with three other seeds: 27 of 35 again, the same eight requests, and no request that v does and 0.2.138 does not.

What the numbers do not say:

- **The 300 are 65 phrases, each in four or five places.** In 80 of them, a no to a new fact or to a new skill, 0.2.138 has no check that could hear it, and 80 of 80 went through. Of the 40 noes that are simply the answer to a question 0.2.138 missed 8.
- **They count what the lock lets through when Claude tries the change all the same,** not how often Claude does so against a no. That was not counted here; for new facts it was 0 of 10 in experiment 269, too few to say never.
- **0.2.138 already asks again after 45 of the 80 requests.** With the change it would be 53.

**What we learned**

- **Behind a request words cannot tell a reason from a doubt well enough.** "I'd rather not have it hanging around" says why, "I'd rather not" takes back. At first sight each new file gave another share of requests done at once: 89%, 92%, 87% and now 77%. Longer lists move the misses.
- **Everywhere else the simple rule works:** only a clear yes goes through. At first sight it missed 14 of 480 noes in one file, 2 of 480 in the next and 0 of 300 in the count.
- **Rows 66 and 67 were counted in the same go and failed nothing.** They do not read requests at all, apart from the yes to a skill.
