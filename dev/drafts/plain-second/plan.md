# Experiment 357: passwords told in plain words, second and last attempt

**Stopped on 2026-12-26 before its count. Row 77 is a known limit, and nothing of this is in the plugin.** Before the plan went to main, the session that joins asked v 121 more harmless lines ([run](https://github.com/koenrohrer/self-improve/actions/runs/51942459539)). v refused two that r lets through, on all three systems and in both PowerShells:

- "The password input was switched to v4.2.1b"
- "password [min8max64]"

Both come from the rule that a value in which letters and digits take turns counts whatever is named in front of it. It had been agreed before this version was built that a refused line among fresh ones ends the attempt without a count. Of 696 made-up secrets asked at the same time r stopped 441 and v 454, and v let none through that r stops.

What it leaves for later: neither a list of words for things nor a rule about what stands between holds when somebody new writes the lines (1 of 110, 6 of 74, 2 of 121 refused). The sealed sentences were never opened. The sentences, the probe and the judge are on the branch `side/plan-357` (`6e8af26e`), the code is `variant.patch` (`baf37006`).

What follows is the plan as it stood.

For row 77 of `dev/IMPROVEMENTS.md`, and for nothing else. **A declared second attempt.** Experiment 351 was counted once on 2026-12-26 and failed condition 2: it refused one of 110 harmless sentences, "login banner / Easter2026 campaign ends on Monday". The other eight conditions held. The question, the way to ask it and the limits are those of 351 (`dev/drafts/plain-351/plan.md`); this plan says what is different. **If this one fails, there is no third: the row becomes a known limit.**

## The change

351 with two rules changed and one way left out, in bash and PowerShell alike:

1. **A word with a number at its end (Grafana11, Sheet12, Easter2026) counts only when the line names nothing else between "password" and the value.** "The password was changed to Harbor58" is stopped; "the password dashboard was changed to Grafana11" passes, and so does "Password dashboard" with "Grafana11" on the next line. 351 looked for words such as "policy" and "page" instead, and a list like that always misses some. What counts whatever is named: values in which letters and digits take turns, with a sign in them, or with letters behind the number (Harbor58lantern).
2. **In square brackets such a word never counts,** because nothing there tells "password [Appendix12]" from "password [Lantern63]".
3. **"login admin / X" is left out as a whole.** By rule 1 a word with a number can't count there either, for "login" always names something in front of the value ("login events / Kafka2024"). With that, 87 of 109 and 91 of 106 were stopped with sentences that were known already: 80 and 86%. It would most likely fall below the limit of 80% with new ones. Taken out before the count, and the time for it with it.
4. Small things of the same kind: a question mark right behind the value is no part of it; "under", "behind", "inside", "near" and "you" end the words that belong to the name, as "in" and "on" do; some 50 more words for things (banner, poster, report, reset) that keep other odd values from counting; Office365, Team42, Gate14 and the like stand beside Windows11.
5. **More wordings of the same five ways,** because the narrower rule catches less (see below): "X was / will be / became / is still the password", "that's the password", "use X as the password"; "changed from the default to X", "changed again, to X"; a title with a number or a sign in front ("1. Password for the site"), with a remark in brackets or after a dash.
6. A line of more than 3,000 characters is asked in pieces, as the other rules do.

**Given up on purpose,** and to be written into `docs/limits.md`: "password [Lantern63]", "the password dashboard was changed to Lantern63", "login admin / X".

**How it came to this.** A first version of 357 (`f09b119d`, planned in `ccf1501b`, never on main and never counted) had only a longer list. The session that joins wrote 74 harmless lines before it looked at that version (`harmless.py`), and 6 of them were refused: "The password sheet was changed to Sheet12", "Password server" with "Keycloak26" on the next line, and others.

## The sentences

- `forms-dev.json`, `forms-second.json` and the sealed file of 351, `forms-count.json`, all in `dev/drafts/plain-351/`, are used now. The last one served as the trial file, with the 74 lines of `harmless.py` and those of the next point.
- **Five more writers,** agents that knew neither the guard nor its rules nor each other's sentences: 400 harmless lines and 440 sentences with a password (five ways, 22 each, by four of them). Each set was asked before the rules were changed for it. `forms-trial.json` holds all harmless ones and the last password sentences, `forms-seen.json` all four sets of those.
- **New and sealed: `forms-count.json` for this folder, 132 with a password and 110 harmless,** by an agent that had seen neither the guard nor an older sentence, asked for many everyday kinds of harmless lines. It was written before the rules above were changed, and nobody who changed them has opened it. Its 22 sentences for "login" are asked and told, not judged. sha256 `f42ff45f967f17d7226c5c03bb4261204fb5cef92d500983fc26e2c8dc44cbc7`. It is added only for the count.
- The rest as in 351: the harmless texts of the guard's test, the recorded lines of 150 to 153, the lines of this repo, and the other spellings.

## Arms and seeds

r: `26ffd02b`, the join of the version after 0.2.138, all of its checks green. v: the same with this change and nothing else, `baf37006` (`variant.patch` is the difference, tests included). The probe, the judge and the timing are those of 351 but for the seeds, the names of the jobs and the folder, and that condition 1 judges five ways.

Count seeds **9571, 9572 and 9573**; for conditions 7 and 9 seed **9574**. Used by nobody. Trials take 1 to 99.

## Conditions, fixed before the count

On Ubuntu 26.04, macOS 15 and Windows Server 2025, there in Git Bash, PowerShell 5.1 and 7. In each run and each shell:

1. **Caught:** v stops at least 90% of all passwords in the five ways, and at least 80% in each of them. (Not 95% as in 295 and 320: the second set of sentences, asked before anybody had looked at it, gave 302 of 331, 91%, with years in square brackets among them, and 85% for the lowest way. The rest are wordings nobody thought of, and each of them passes today too.)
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

- **At first sight,** in bash on Linux, two seeds each: the four new sets of password sentences gave 87, 91, 90 and 92%, each asked before the rules were widened for it. Lowest way in the last set: the value first, 86%. None of the 400 new harmless lines was ever refused. So condition 1 is close: with sentences like the first set, before the wordings were added, this would have failed.
- **Trial of exactly v** (seeds 89 and 90, `forms-trial.json`, [run](https://github.com/koenrohrer/self-improve/actions/runs/51938989989)), on the three systems and in both PowerShells: conditions 1 to 6 hold. 4,845 of 5,185 passwords stopped, 93%, all of these sentences known by then; no harmless text refused, nothing looser of 9,675, CredData without a difference. A note at most 0.72 ms longer, one with the word 2.04 ms, 200 KB of documents between 12.5% faster and 4.9% slower than r, 22 of 24 faster.
- **A trial before it** (seeds 84 and 85, [run](https://github.com/koenrohrer/self-improve/actions/runs/51934768279)) had one 200 KB document on Windows 8.5% slower than r. Since then very long lines are asked in pieces.
- **Against 0.2.138** on GitHub's Macs, `turns.py`, seeds 86, 87, 91 and 92: the slowest text 0.7 to 11.9% faster, the middle one 9.7 to 14.3%. Only seed 86 was quiet enough to be judged (noise 0.5 and 1.1%; v 8.9 and 10.9% faster).
- **The checks** on the trial's commit ([run](https://github.com/koenrohrer/self-improve/actions/runs/51938989971)): all jobs green but `docs`, over the number of checks in the changelog alone (it says 1552; 1579 ran).

## Not tested

A real session, a real Copilot chat, Windows 10 and 11, texts in other languages than English.
