# Experiment 357: passwords told in plain words, second and last attempt

For row 77 of `dev/IMPROVEMENTS.md`, and for nothing else. **A declared second attempt.** Experiment 351 was counted once on 2026-12-26 and failed condition 2: it refused one of 110 harmless sentences, "login banner / Easter2026 campaign ends on Monday". The other eight conditions held. The question, the way to ask it and the limits are those of 351 (`dev/drafts/plain-351/plan.md`); this plan says what is different. **If this one fails, there is no third: the row becomes a known limit.**

## The change

All of 351, and in bash and PowerShell alike:

1. **A word and a year behind "login ... /" is no password.** This is the rule that was missing. 351 let "password [Smith2019]" through because a word and a year is as often an event or a source, and forgot it behind "login".
2. **The same gap in the other ways,** found by going through all rules with made-up lines:
   - "Password campaign", with "Easter2026" on the next line, and "the password poster was changed to Easter2026": a word and a year counts only when nothing else is named between the password and the value. "The password was changed to Harbor2022" is still stopped.
   - The words that say that a sentence is about something else were known in one form only: "policy" and not "policies", "rule" and not "rules".
   - Words for things that were missing: banner, poster, campaign, workshop, report, reset, history, help desk and some 40 more. They count behind the name of the password and as the user of a login, not in front of the name: "X is the workshop password" is still stopped.
   - Names that carry a number, beside "Windows11" and "Section12": Office365, iPhone15, Team42, Gate14, Route66 and the like.
3. **Two misses of 351 that are of the same kind:** a question mark right behind the value ("changed to X?") is no part of it; and "under", "behind", "inside", "near" and "you" end the words that belong to the name, as "in" and "on" do ("the password under the modem reads X").

**What it costs, on purpose:** "login admin / Summer2026" is let through, as in every version before.

How the gap was looked for: 77 words for things, 54 innocent names with a number and seven ways to put them, 29,106 made-up lines (`login {word} / {name}` and so on). With square brackets and "is the password" none was refused. In the other five the words and names named above were, before they were added. What is left are words that can as well belong to a password or a user, such as "server", "team" or "service", with a name that looks like a password.

## The sentences

- `forms-dev.json`, `forms-second.json` and the sealed file of 351, `forms-count.json`, all in `dev/drafts/plain-351/`, are used now. The last one served as the trial file (`forms-third.json` in the trial).
- **New and sealed: `forms-count.json` for this folder, 132 with a password and 110 harmless,** by an agent that had seen neither the guard nor an older sentence, asked for many everyday kinds of harmless lines. It was written before the rules above were changed, and nobody who changed them has opened it. sha256 `f42ff45f967f17d7226c5c03bb4261204fb5cef92d500983fc26e2c8dc44cbc7`. It is added only for the count.
- The rest as in 351: the harmless texts of the guard's test, the recorded lines of 150 to 153, the lines of this repo, and the other spellings.

## Arms and seeds

r: `26ffd02b`, the join of the version after 0.2.138, all of its checks green. v: the same with this change and nothing else, `f09b119d` (`variant.patch` is the difference, tests included). The probe, the judge and the timing are those of 351 but for the seeds, the names of the jobs and the folder.

Count seeds **9571, 9572 and 9573**; for conditions 7 and 9 seed **9574**. Used by nobody. Trials take 1 to 99.

## Conditions, fixed before the count

On Ubuntu 26.04, macOS 15 and Windows Server 2025, there in Git Bash, PowerShell 5.1 and 7. In each run and each shell:

1. **Caught:** v stops at least 90% of all passwords in the six ways, and at least 80% in each of them. (Not 95% as in 295 and 320: the second set of sentences, asked before anybody had looked at it, gave 302 of 331, 91%, with years in square brackets among them, and 85% for the lowest way. The rest are wordings nobody thought of, and each of them passes today too.)
2. **Nothing harmless refused** by v and not by r: none of the 110 new sentences, none of the kept texts, no line of this repo.
3. **The false alarm:** v refuses no checksum; the same value with another word in the bracket is still stopped.
4. **Nothing looser:** no text that r stops passes v, in any part but the checksums of condition 3: the new sentences, the older secrets, the other spellings (r has to stop at least 500 of them, or the run cannot tell), the harmless and kept texts and the lines of this repo. One is enough to fail.
5. **Time on GitHub's machines, v less r:** a note at most 1 ms (Windows 5), a note with the word "password" at most 3 ms (Windows 10); 200 KB of the repo's own documents, four places per seed, at most 10% of r or 5 ms (Windows 40 ms), whichever is more; 30 KB in which every line has one of the words at most four times as long. (Looser than the row asked, see below; what counts for a user is condition 9.)
6. **CredData:** no new false alarm in either half, and no credential that r stops passes v.
7. **The 200 KB texts of experiment 281 on a quiet Mac,** bash 3.2, seed 9574: each under 1.5 s, a note under 15 ms.
8. **All jobs of the checks pass** on the commit of the run; `docs` may fail over the number of checks in the changelog alone.
9. **No slower than the released version.** On the same quiet Mac, seed 9574, `turns.py`: of the 16 texts of 200 KB the slowest and the middle one take no longer with v than with 0.2.138 (`881a7759`), but for the noise.
   - *Order:* four arms, 0.2.138, r, v and 0.2.138 once more. Each text is asked eight times by each; the arms take turns, and each stands twice in each place.
   - *Compared:* the processor time of the whole call; of each arm the median per text, and of those the slowest and the middle of the 16.
   - *Noise:* how far 0.2.138 lies from itself in that run, for each of the two numbers. v may lie above by as much and no more. When that is more than 2%, or the load is above 1.5 at the start (`LOAD=1.5`), the run is stopped and not judged. **It may be started again twice, with the same seed;** a start that ends at once because of the load is not one of them, for it has measured nothing. When the third run is stopped as well, condition 9 does not hold. Every stopped run is told with its numbers.
   - *Told with it, not judged:* v against r, which is what 357 costs by itself.

**Why the limit of time is another one than in the row.** Row 77 asked for the limits of experiment 295: lines with ids and paths at most 2% longer, and on the quiet Mac the slowest and the middle 200 KB text at most 1% longer than r. Six more ways of telling a password cost some time in the lines that hold the word, so 357 is not asked to cost nothing against r. What it has to keep is what users have: the next version, with 326 and 357 together, must be no slower than 0.2.138. That is condition 9, and the row says so now, with the old limit beside it.

`judge.py` judges 1 to 6, `turns.py` 9. Counted once, judged once, from the tree of the count. The limits do not change.

## Known before the count

- **Trial** (seeds 41 and 42 with the sentences of 351's count, [run](https://github.com/koenrohrer/self-improve/actions/runs/51925863595), r `b9a6265e`, which has the same guard as `26ffd02b`), on the three systems and in both PowerShells: conditions 1 to 6 hold. 5,875 of 6,265 passwords stopped, 94%; the lowest ways are the next line with 87% and "login" with 92%, for the years. No harmless text refused, nothing looser of 8,830, CredData without a difference. A note at most 0.68 ms longer, one with the word 1.52 ms, 200 KB of documents faster than r in every job. These sentences had been read by then, so the count will be lower.
- **Against 0.2.138** in the same run, `turns.py` on two of GitHub's Macs, seeds 43 and 44: the middle text 10.0 and 8.6% faster, the slowest 7.1% faster and 3.3% slower (noise 0.9 and 1.5%). In the second r, whose code v shares, was 3.9% slower than 0.2.138 on that text as well. With the same seed on Linux v was the fastest in that text and in all but one of the 16; 0.2.138 differed from itself by 2.8% there. So the slower one is most likely that machine, and it is not proven; condition 9 decides on the quiet Mac.
- **The checks** on the trial's commit ([run](https://github.com/koenrohrer/self-improve/actions/runs/51925863646)): 65 of 66 jobs green, `docs` red over the number of checks in the changelog alone.

## Not tested

A real session, a real Copilot chat, Windows 10 and 11, texts in other languages than English.
