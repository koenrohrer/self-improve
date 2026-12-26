# Experiment 349: A password in round brackets with a blank, a quote or a word beside it

**Released in 0.2.139.** The plan was on `main` before the count, first written in `01e85799`, then in `dev/drafts/round-349/plan.md`. Its scripts and patches now lie in `E349-set/`, as they were; where they name a path, it is the old one.

For row 68 of `dev/IMPROVEMENTS.md`, and for nothing else. The owner agreed to a small repair of rows 68 and 69 on 2026-12-26. **Row 69, harmless ids that are refused, was taken out before the count:** its repair let through keys made of hex signs that are stopped today (see "Known before the count"). It is a known limit now. Experiments 295 and 320 had them together with keys behind a path (row 64), which is a known limit now. 320 caught 95% of its forms in round brackets, but took up to 5.7 s for 200 KB of ordinary text. **If this one fails, row 68 becomes a known limit too.**

## The change

One place in `plugin/hooks/secret-guard.sh`, and the same in `win/find-secret.ps1`:

A value that opens a round bracket right behind ":", "=" or "is" is looked at also when more than one blank or a line end stands before the bracket, when a second bracket stands around it, when it is in quotes, and when words follow it: `password:  (x)`, `password: ((x))`, `password: ("x")`, `password: (x, for prod)`. A hex string counts only when it stands alone, as before: "(56e33f97 was the commit)" is a remark. A key of hex signs in ticks is looked at with the ticks too, as before.

**What it leaves out,** unlike 320: a bracket right behind the name ("password (x)"), behind a dash, in bold letters or in a list line of its own. The row does not ask for them, and looking for them is what made 320 slow: it went through every bracket of a text. This change still goes through them only when one stands behind ":", "=" or "is".

## The sentences

By an agent that had not seen the guard or any older sentence: 24 with a secret (6 of each near form), 24 remarks, 20 with an id. `forms-trial.json` was used while the change was made. **`forms-count.json` was not opened by anybody who changed the code.** sha256 `d7485de75fa8495b828441585b9d2db46db9d606e1b27369096f9499f04cbad4`. It is added only for the count. Each sentence is asked four times per seed, with other made-up values and words.

## Arms and seeds

r: `0def6774`, 0.2.138 with the faster check of experiment 326, which goes out in the same version. v: the same with this change and nothing else, `0260568b` (`variant.patch` is the difference, tests included).

Count seeds **9491, 9492 and 9493**; for condition 7 seed **9494**. Used by nobody. Trials take 1 to 99.

## Conditions, fixed before the trial

On Ubuntu 26.04, macOS 15 and Windows Server 2025, there in Git Bash, PowerShell 5.1 and 7. In each run and each shell:

1. **Caught:** v stops at least 95% of the secrets in the near forms.
2. **Nothing harmless refused** by v and not by r: no remark, no id, no harmless text of the guard's own test, no line of this repo.
3. **The ids of row 69** are judged as by r, every one of them: neither refused nor let through by v alone.
4. **Nothing looser:** no secret that r stops passes v: those of the guard's own test; those beside a path, a pair or an option that holds an id, in notes and in commands; **keys of 32 and 40 hex signs and uuids,** in the six lines that let them through in the first form and in plain round brackets; and 150 texts per run and shell with a name, a sign, a bracket and a value put together by chance, hex signs, uuids and ticks among them.
5. **Time, v less r:** a note at most 1 ms (Windows 5 ms). **200 KB of the repo's own documents,** three places per seed, at most 5% of r or 5 ms (Windows 40 ms), whichever is more. This is what the jobs of 320 did not measure.
6. **CredData:** in both halves no line is decided otherwise, except a credential that v catches and r does not.
7. **The 200 KB texts of experiment 281 on a quiet Mac,** bash 3.2, seed 9494: each under 1.5 s, a note under 15 ms.
8. **All jobs of the checks pass** on the commit of the run; `docs` may fail over the number of checks in the changelog alone.

`judge.py` judges 1 to 6. Counted once, judged once, from the tree of the count. The limits do not change.

## Known before the count

- **The first try** with `forms-trial.json`, in bash on Linux, before anybody had looked at it: 92 of 96 caught, no remark refused, no id refused. The four misses were values that the guard does not stop without brackets either: a key with a "!", and keys of twelve signs, of which it asks sixteen. The probe now gives short values to passwords only, as experiment 304 did. Then, with seeds 63 to 68: 574 of 576 caught (r 48), no remark (0 of 576) and no id (0 of 480, r 247) refused.
- **Found on the way and repaired:** "see workspace/id, the token is Qw7h..." passed with the first form of the change. That is why the value has to look like an id.
- **Time,** seen before the plan ([run](https://github.com/koenrohrer/self-improve/actions/runs/51899961714), the first form of the change): `timing.py` of experiment 281 on two of GitHub's Macs, twice each by turns. The slowest of 16 texts of 200 KB took 1,456 to 1,766 ms with 0.2.138, 1,400 to 1,824 with r and 1,407 to 1,755 with v; the middle one 1,185 to 1,556, 1,187 to 1,564 and 1,192 to 1,301. So v shows no cost there, and these machines are too uneven for the limit of condition 7. On Linux v and r differ by less than 2% on each of the texts.
- **CredData** in the same run: of 25,114 and 35,884 lines none was decided otherwise.
- **First trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51903864865), seeds 71 to 73, v `e53d8640`): 1,420 of 1,440 secrets caught (r 115), nothing harmless refused by v alone, nothing looser, no line of CredData decided otherwise, times within the limits. **Condition 3 failed in PowerShell alone:** 246 of 480 ids stayed refused there. The file had a second pattern named `$RIdValue` further down, and PowerShell takes the later one. The pattern has a name of its own now, and `dev/test_secret_guard.py` looks for such double names.
- **Second trial** on GitHub, seeds 74 to 76, with `51f50e21`: 1,435 of 1,440 caught (r 120), nothing harmless refused by v alone, 0 of 1,200 ids refused (r 610), nothing looser in 3,195 texts, CredData without a difference. **Condition 5 did not hold on the Mac:** 2 of 9 long documents took 151 and 175 ms more.
- **Why, and the repair:** it was no noise. With 41 pairs each, r against itself differed by at most 21 ms, and the same two documents were again 164 and 167 ms slower. Both hold one bracket that only v looks at, and the first step for such a part, `${1//...}` over 6 KB, takes the bash of a Mac 150 ms. r pays that too, wherever it looks at a bracket. The lines are now read one by one, and which of them name a secret is told without `=~`. 24,000 made-up texts gave the same result as before, half of them in bash 3.2.
- **Third trial** on GitHub, seeds 78 to 80, with `b5f24745`: all 1,440 secrets caught (r 120), nothing harmless refused by v alone, 0 of 1,200 ids refused (r 605), nothing looser, CredData without a difference, long documents on the Mac at least 16 ms faster than r. **Condition 5 did not hold for a note on the Mac:** 1.0 to 2.1 ms more in four of nine places (limit 1), because reading line by line starts with a file.
- **The last repair:** a text of up to 600 characters is taken apart as in r, a longer one line by line; 24,000 made-up texts gave the same result as before. The times alone, on GitHub's Mac with seeds 78 to 80: a note at most 0.7 ms more, the long documents between 371 ms less and 59 ms more, 4.6% of r.
- **Fourth trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51924569393), seeds 51 to 53, v `f1a14239`): 1,430 of 1,440 caught (r 120), at least 97.9% in each run; nothing harmless refused by v alone; 0 of 1,200 ids refused (r 610); nothing looser; CredData without a difference; a note at most 0.35 ms more; every job of the checks green. **Condition 5 did not hold in one place of 27:** one long document on the Mac, 78 ms more of 1,071 (limit 5%).
- **That one was the machine.** The same document once more on GitHub's Mac ([run](https://github.com/koenrohrer/self-improve/actions/runs/51928372075)), 41 pairs, with r also against itself: v 2 ms less than r. In blocks of 9 pairs r differed from itself by up to 83 ms there. **So the probe takes 41 pairs for a long document, not 9. That is changed before the count, after four trials; the limit is the same.** With 41 pairs the two documents of the second trial still showed their 164 and 167 ms, so a real cost is not hidden by it.
- **Read by the session that joins,** with 44 lines of its own, before the count: v let through 239 of 352 values where r stops 287. All of them came from the part for row 69: a pair with an id anywhere in the line excused every value made of hex signs, such as "the workspace/id is on the card, the token is" and a key of 32. Condition 4 had asked only for values with other letters. **So that part is out, and condition 4 asks for hex signs and uuids.** The conditions are stricter than before; no limit was loosened.
- **Then a search by chance** (12,000 made-up texts, names, brackets and values put together) found one more place, in the part for row 68: a key of hex signs in ticks inside a round bracket, which r stops, passed in about 120 texts. It is repaired; after that none of 12,000.
- **The version it goes into** has changed since r: the guard there also looks for the folder that `CLAUDE_CONFIG_DIR` names, in other lines than these. `variant.patch` applies to it as it is. After the join the probe runs once more, as a check of the join and not as a second count.
- **Fifth trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51932794979), seeds 55 to 57, v `0260568b`): 1,435 of 1,440 caught (r 120), at least 99.0% in each run; nothing harmless refused by v alone; 0 of 1,200 ids judged otherwise than by r; none of 3,810 secrets that r stops passed, the six lines with hex signs among them; CredData without a difference; the long documents on the Mac faster than r; every job of the checks green. **Condition 5 did not hold in one place of 27:** a note with a remark took 1.19 ms more on one Mac, where r itself was half as slow again as on the others.
- **That one was the machine too.** Two kinds of notes on four of GitHub's Macs, twice each, 488 pairs, with r also against itself ([run](https://github.com/koenrohrer/self-improve/actions/runs/51937061057); the second time with the v of the fourth trial): v `0260568b` 0.04 to 0.19 ms more than r, r against itself -0.16 to 0.06. In blocks of 61 pairs r differed from itself by up to 1.3 ms. **So the probe takes 488 pairs for a note on Linux and the Mac, not 61. That is changed before the count, after five trials; the limit is the same.** Windows keeps 61, where the limit is 5 ms and the most was 0.5.

## Not tested

A real session, a real Copilot chat, Windows 10 and 11, texts in other languages than English.

## Result, 2026-12-26: passed

Counted once and judged once, from the tree of the count, commit `ecc12f0b` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51942050637)). No job was run again. The lines of the judge are in `count.txt`.

| Condition | Held | Result |
|---|---|---|
| 1. Caught, at least 95% | yes | 1,430 of 1,440 (today 120), at least 97.9% in each run and shell |
| 2. Nothing harmless refused | yes | 0 of 1,440 remarks, 1,200 ids, 1,680 harmless texts of the guard's own test and 27,756 lines of this repo |
| 3. The ids of row 69 as before | yes | 0 of 1,200 judged otherwise |
| 4. Nothing looser | yes | 0 of 3,795 secrets that are stopped today get through |
| 5. Time | yes | a note at most 0.17 ms more on the Mac, 0.07 on Linux (limit 1) and 0.35 on Windows (limit 5); 200 KB at most 16, 11 and 63 ms more, each within its limit |
| 6. CredData | yes | no line decided otherwise in either half |
| 7. 200 KB on the quiet Mac | yes | slowest text 871 ms (limit 1,500), slowest note 12.3 ms (limit 15). Measured by the release session, once, seed 9494, load 1.36 to 1.5 |
| 8. All jobs of the checks | yes | all 72 jobs of the run, `docs` too |

**The ten misses** are two values of one sentence, "~ old {s}, still accepted: (({v}))", with seed 9491, the same two in all five shells. Looked at afterwards, on Linux with 72 new values: in that sentence, with words between the name and the value, passwords of 12 signs, and those of 16 with a "!", pass without any bracket too, today as well as with the change. So brackets are not the cause.

**Read by the session that joins,** before the count, with 97 lines of its own in bash 3.2: nothing looser, none of 45 harmless lines refused. It did not try PowerShell with them.

The change can go into the next version: `variant.patch` for the plugin and its checks, `limits.patch` for `docs/limits.md`. For the changelog: "The secret guard also stops a password in round brackets when there are extra blanks, a second bracket, quotes or more words beside it, such as `password: (..., for prod)`."
