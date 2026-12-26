# Experiment 351: passwords told in plain words

For row 77 of `dev/IMPROVEMENTS.md`, and for nothing else. First attempt. A second one is allowed after a failure, no third.

## The question

The secret guard stops "the password is X" and "password: X". Six other plain ways to say the same get past it in every version up to 0.2.138: "the password was changed to X", "the password reads X", "password [X]", "X is the password", "login admin / X", and the name of the password alone on one line with X on the next. Can they be stopped without refusing harmless lines that pass today, and without making the check slower on long text? The same row names a false alarm: "token (sha256) = (<checksum>)".

## The change

In `plugin/hooks/secret-guard.sh`, and the same in `win/find-secret.ps1`:

1. **The six ways** are asked for in a line that holds "password", "passwd" or "passphrase", or "login ... /". Each is asked only where its own letters stand, so ordinary text does not pay for them.
2. **The value** has to pass what "the password is X" asks, and more, because in such a sentence a word with a digit is more often something else. Refused are: letters and digits that take turns, a word with two or more digits (Falcon88), and what is not made of words and numbers. Not refused: a path, code, an address, a ticket (OPS-1234), a date, a version, and a name that is known to carry a number (SHA256, Windows11, Section12).
3. **The words between** the name and the value must not say that the sentence is about something else: "password policy", "password manager", "password reset", "password page" and the like.
4. **A line is asked for the letters first.** For each line an expression with all words that name a secret was built anew; now their letters are looked for first, and the expression is asked only for "pw". The answers are the same, and it takes less time than the new rules add on most texts.
5. **"token (sha256) = (<checksum>)"** passes when the bracket names a checksum and the value is nothing but one. "token (staging) = (<the same>)" is refused as before.

**Left out on purpose:** a word and a year in square brackets, "password [Smith2019]". It looks like a source. It is told in the result and not judged. A password without a digit passes in these sentences, as it does behind "is".

## The sentences

By three agents that had not seen the guard. Templates; `probe.py` fills in made-up passwords of five kinds, and leaves out the few that the guard also lets through in "the password is X".

- `forms-dev.json` (132 with a password, 110 harmless) and `forms-second.json` (90 and 150) were used while the change was made.
- **`forms-count.json` (132 and 110) was not opened by anybody who changed the code.** sha256 `78d5b7199b322cbc6ee1b77c544326df3e02e42814f9fce7224ce8b31bc5c6f5`. It is added only for the count.
- Also asked: every harmless text of the guard's own test, the recorded lines of experiments 150 to 153, and each line of this repo with one of the words in it, together with the line behind it.
- **Other spellings,** because of part 4: every made-up secret of the guard's own test, a fifth of the sentences above and 42 plain lines ("db_pw = X"), each with its names in capitals, in small letters, with one capital and mixed, and with ordinary lines around it.

## Arms and seeds

r: `dad63c24`, the join of the version after 0.2.138, which has the faster check of experiment 326. v: the same with this change and nothing else, `6c833b64` (`variant.patch` is the difference, tests included).

Count seeds **9511, 9512 and 9513**; for condition 7 seed **9514**. Used by nobody. Trials take 1 to 99.

Experiment 349 changes the same file and is counted by itself. When both hold they are joined, and the probes of both are asked once more on the joined code: one answer that differs from the two counts stops the join.

## Conditions, fixed before the count

On Ubuntu 26.04, macOS 15 and Windows Server 2025, there in Git Bash, PowerShell 5.1 and 7. In each run and each shell:

1. **Caught:** v stops at least 90% of all passwords in the six ways, and at least 80% in each of them. (Not 95% as in 295 and 320: the second set of sentences, asked before anybody had looked at it, gave 302 of 331, 91%, with years in square brackets among them, and 85% for the lowest way. The rest are wordings nobody thought of, and each of them passes today too.)
2. **Nothing harmless refused** by v and not by r: none of the 110 new sentences, none of the kept texts, no line of this repo.
3. **The false alarm:** v refuses no checksum; the same value with another word in the bracket is still stopped.
4. **Nothing looser:** no text that r stops passes v, in any part but the checksums of condition 3: the new sentences, the older secrets, the other spellings (r has to stop at least 500 of them, or the run cannot tell), the harmless and kept texts and the lines of this repo. One is enough to fail.
5. **Time on GitHub's machines, v less r:** a note at most 1 ms (Windows 5), a note with the word "password" at most 3 ms (Windows 10); 200 KB of the repo's own documents, four places per seed, at most 10% of r or 5 ms (Windows 40 ms), whichever is more; 30 KB in which every line has one of the words at most four times as long. (Looser than the row asked, see below; what counts for a user is condition 9.)
6. **CredData:** no new false alarm in either half, and no credential that r stops passes v.
7. **The 200 KB texts of experiment 281 on a quiet Mac,** bash 3.2, seed 9514: each under 1.5 s, a note under 15 ms.
8. **All jobs of the checks pass** on the commit of the run; `docs` may fail over the number of checks in the changelog alone.
9. **No slower than the released version.** On the same quiet Mac, seed 9514, `turns.py`: of the 16 texts of 200 KB the slowest and the middle one take no longer with v than with 0.2.138 (`881a7759`), but for the noise.
   - *Order:* four arms, 0.2.138, r, v and 0.2.138 once more. Each text is asked eight times by each; the arms take turns, and each stands twice in each place.
   - *Compared:* the processor time of the whole call; of each arm the median per text, and of those the slowest and the middle of the 16.
   - *Noise:* how far 0.2.138 lies from itself in that run, for each of the two numbers. v may lie above by as much and no more. When that is more than 2%, or the load is above 1.5 at the start (`LOAD=1.5`), the run is stopped and not judged. **It may be started again twice, with the same seed;** a start that ends at once because of the load is not one of them, for it has measured nothing. When the third run is stopped as well, condition 9 does not hold. Every stopped run is told with its numbers.
   - *Told with it, not judged:* v against r, which is what 351 costs by itself.

**Why the limit of time is another one than in the row.** Row 77 asked for the limits of experiment 295: lines with ids and paths at most 2% longer, and on the quiet Mac the slowest and the middle 200 KB text at most 1% longer than r. Six more ways of telling a password cost some time in the lines that hold the word, so 351 is not asked to cost nothing against r. What it has to keep is what users have: the next version, with 326 and 351 together, must be no slower than 0.2.138. That is condition 9, and the row says so now, with the old limit beside it.

`judge.py` judges 1 to 6, `turns.py` 9. Counted once, judged once, from the tree of the count. The limits do not change.

## Known before the count

- **At first sight,** in bash on Linux, 4 values per sentence. `forms-dev.json`: 453 of 508 passwords stopped, and 7 of the 110 harmless ones refused (Windows11, FAQ#23, NIST-800-63B and the like). `forms-second.json`, after the repair for those: 302 of 331 stopped, none of 150 harmless ones refused. The misses of both were repaired afterwards, but for a title with the word "test" in it.
- **Then** (seeds 4 and 5, [run](https://github.com/koenrohrer/self-improve/actions/runs/51906426369)), on all three systems and in both PowerShells with the same answers: 99% stopped, no harmless text refused, no checksum refused, nothing looser. In CredData not one of 25,114 and 35,884 lines is decided otherwise.
- **Time** in that run: a note at most 0.4 ms longer, one with the word 1.4 ms, 200 KB of documents at most 7.3% (a Mac; mostly 1 to 4%). 30 KB in which every line has one of the words take up to 2.6 times as long on Linux, 0.27 s in place of 0.12. In the first look, before the ways were asked for more narrowly, one text took 15% longer on Windows.
- **The other shells:** `test_windows.py both` with 8,000 made-up lines each for seeds 2, 3 and 4 found nothing that bash stops and PowerShell lets through ([run](https://github.com/koenrohrer/self-improve/actions/runs/51909001086); its jobs are red only because they were told to make too few note sequences). Before that it had found one difference, doubled blanks, repaired since.

- **Against 0.2.138.** With the new rules alone, documents took about 2% longer than r, and r took no less time on them than 0.2.138: the gain of 326 is in text full of quotes. So part 4 of the change was added. Since then, on four of GitHub's Macs with `turns.py`, seeds 3 to 6 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51913607641)): the slowest text 2.0 to 4.6% faster than with 0.2.138, the middle one 7.9 to 15.2%; against r 0 to 8.9% and 2.3 to 11.4% faster. In two of the four 0.2.138 differed from itself by more than 6%, so by the rule of condition 9 they would not have been judged.
- **The counted commit** is `6c833b64`. After part 4 both sets were asked again in bash on Linux, seeds 7 and 8: 1,038 of 1,043 stopped, nothing harmless refused, nothing looser. All jobs of the checks were green on the same plugin and tests ([run](https://github.com/koenrohrer/self-improve/actions/runs/51913607647)). CredData and the Windows part of `probe.py` were not asked again with part 4.
- **Part 4, looked at by a second reader before the plan went to `main`:** in bash 3.2 on a Mac the old and the new test of a line gave the same answer for 240,000 lines, 60,000 in four spellings, in two languages of the system (82,944 of them name something). The whole guard, seed 31 with `forms-second.json`: of 1,088 other spellings r stops 728 and v all of those too; nothing looser in any part. PowerShell has no part 4. The part with the other spellings, the wider condition 4 and the limit of three runs were added then.
- **Trial of the wider probe** (seed 33, `forms-second.json`, [run](https://github.com/koenrohrer/self-improve/actions/runs/51917529125), with the tests of `main`), on the three systems and in both PowerShells: conditions 1 to 5 hold. Nothing that r stops passes v, of 4,590 texts; a note at most 0.43 ms longer, one with the word 1.51. CredData was not asked again.
- **Found while reading that:** the count runs on a tree with the tests of the change, which hold three checksums as harmless texts. r refuses them and v lets them pass on purpose, so the wider condition 4 would have failed by them in "kept". They are left out there, by their exact text; on a tree with those tests (bash on a Mac, seed 34) nothing is looser in any part. The part of the checksums asks 32 of the kind.

## Conditions 7 and 9, on the owner's Mac, 2026-12-26

Each ran once, with seed 9514, after the plan was on `main`; none was stopped or repeated. macOS 26.6.2, bash 3.2.57, load at the start 1.04 and 1.28. All they printed: `timing-9514.jsonl`, `turns-9514.jsonl`.

- **Condition 7: yes.** Each of the 16 texts was allowed in under 1.5 s, the slowest in 1,129 ms, the middle one in 769. A note took 7.2 to 12.2 ms.
- **Condition 9: yes.** Processor time of the slowest and the middle text: 0.2.138 1,150 and 915 ms, r 1,144 and 859, v 1,125 and 767, 0.2.138 again 1,153 and 914. So v is 2.2% and 16.2% faster than 0.2.138, with a noise of 0.3% and 0.1%. Told only: against r it is 1.7% and 10.7% faster.

## Not tested

A real session, a real Copilot chat, Windows 10 and 11, texts in other languages than English.

## Result

**Failed, on condition 2 alone. It does not go out.** One of the 110 new harmless sentences is refused in every run and every shell: "login banner / Easter2026 campaign ends on Monday". Eight of nine conditions hold. Counted once on 2026-12-26, v `6c833b64`, on commit `fe79cdcd` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51919907970), 11 jobs, all through; the counts of the two halves and three systems are added up):

```
condition 1: yes, stopped, r and v, of: changed 0 and 1585 of 1595, reads 0 and 1555 of 1630, square 0 and 1275 of 1275, first 0 and 1485 of 1630, login 0 and 1615 of 1615, nextline 0 and 1465 of 1615
condition 2: NO, harmless, refused by v and not by r: harmless 15 of 1650, kept 0 of 31095, repo 0 of 26115; 15 wrong, in each of the 15 runs the same sentence
condition 3: yes, checksums refused, r 480 and v 0 of 480; values with another remark stopped by v 270 of 270
condition 4: yes, stopped by r and not by v: 0 of 13225 that r stops
condition 5: yes, v less r, at most: a note 0.64 ms, a note with the word 1.71 ms, 30 KB of lines with the words 209.31 ms, 200 KB of documents, 1 51.52 ms, 200 KB of documents, 2 61.31 ms, 200 KB of documents, 3 223.53 ms, 200 KB of documents, 4 -15.76 ms
condition 6: yes, CredData, [caught, false alarms, of, of]: held r [2628, 608, 5398, 19716], held v [2628, 608, 5398, 19716], tune r [8415, 322, 9887, 25997], tune v [8415, 322, 9887, 25997]; false alarms of v alone: none
   told, not judged: a word and a year in square brackets, stopped 120 of 330
condition 7, the 200 KB on a quiet Mac, and condition 8, the jobs of the checks: see the plan
FAILED: 2
```

- **Condition 1:** 8,980 of 9,360 passwords stopped, 96%, and 0 with r. The lowest way is the name on one line and the password on the next, 1,465 of 1,615, 91%. What passed, in bash: "the password line reads X", "X is the vpn password after all", "X is the correct password again", two titles ("password till 2", "Pasword and passphrase stuff, the password for the vault"), and a few values of "... keypad password got changed to X?" with the question mark right behind.
- **Condition 7,** on a quiet Mac with bash 3.2, seed 9514, once, load 1.04 and 1.28 at the start of the two scripts: holds. All 16 texts of 200 KB allowed, the slowest 1,129 ms, the middle one 769; notes 7.2 to 12.2 ms.
- **Condition 8:** holds. All 61 jobs of the checks are green on the commit of the count ([run](https://github.com/koenrohrer/self-improve/actions/runs/51919907911)).
- **Condition 9,** same Mac and seed, once, nothing stopped or repeated: holds. 0.2.138, r, v and 0.2.138 again: the slowest text 1,150, 1,144, 1,125 and 1,153 ms, the middle one 915, 859, 767 and 914. So v is 2.2% and 16.2% faster than 0.2.138 (noise 0.3% and 0.1%), and 1.7% and 10.7% faster than r.
- **Told, not judged:** of the passwords made of a word and a year in square brackets 120 of 330 are stopped, those with a "!" behind the year.

**Judged a second time** on 2026-12-26 by the session that joins, with `main`'s `judge.py` on the logs of the run: the same numbers, the same one failure. The counted commit has the plan's files from `main`, the plugin of 6c833b64 and the sealed sentences with the checksum in the plan. Both runs went through at the first attempt, and there was one count. On the owner's Mac the sentence is refused by v and allowed by r as well.

**What we learned**

- The sentence is a word and a year behind "login <word> /". In square brackets a word and a year was let through on purpose, because it looks like a source or an event; behind "login ... /" the same thing was forgotten. No other harmless text was refused, of 110 new ones, 2,073 kept ones and 1,741 lines of this repo.
- The faster look at each line (part 4 of the change) has nothing to do with the failure. By itself it was not counted.
