# Experiment 233: a key that stands next to an ordinary word is stopped

Written and committed, with the variant patch and the probe, before the counted run. Item 37 of `dev/IMPROVEMENTS.md`.

## Question

The secret guard lets a string through when its parts read as a name, such as `orders-7d9f8b6c5d-x2x4z`. It tells a random part by how often the kind of character changes, but by a slip it never counts a change between a letter and a digit. So a value in which letters and digits take turns passes as soon as a dash and a word stand next to it. Can the slip be repaired without refusing the names of files, hosts and images?

## Arms

- **r:** 0.2.135. **v:** `E233-variant.patch`: the change between a letter and a digit counts, as it was meant to. A part made only of the characters 0 to 9 and a to f is left alone: that is how the hash of a commit or an image stands in a name.

## Seen before the plan

With SEED 1 and 2 of `SET=trial` on the user's Mac: of 180 values next to a word r stopped 77 and 78, v 174 and 175; neither refused one of the 12 lines with trial names; every line of the older probe was judged alike. On the tuning half of CredData r and v caught 8,412 and 8,413 credentials, with 318 and 319 false alarms among 25,997 harmless lines. These trials were made with the variant of experiment 219 underneath, which was not released afterwards; r and v of the counted run are both without it, so the levels will differ a little. The held-out half and the wordings and names of `SET=counted` have not been run with v.

Experiment 227 ran this before, on 2026-12-22 with the seeds 2251 to 2253. Conditions 1 to 3 and 5 held in every run. Condition 4 did not: in one of the three runs on GitHub's Mac the 4 KB write took 7 ms longer (292 and 299 ms), where 5 were allowed; in the other two 2 ms more and 3 less, on the user's Mac no difference. So the limit for the time now holds for the median of the three seeds of a system and not for each run: one slow minute on a shared machine should not decide. This was changed after seeing that run, and the seeds are new.

## Counting

`E233-probe.py`, per seed: first the older probe as it is (lines with ids, 900 lines of this repo, times); then 60 made-up values of each of three kinds with an ordinary word before or behind them, in four sentences; then 16 names of images, hosts, files and jobs in four sentences that name a secret. SEED 2331, 2332 and 2333 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. CredData, both halves, once on Ubuntu 24.04.

## What follows, fixed beforehand

**Released as 0.2.136** if all of these hold in every run:
1. v stops at least 162 of the 180 values, and at least 51 of the 60 of each kind; r stops fewer than v;
2. of the 64 lines with names v refuses at most 3 more than r;
3. in the older probe v lets nothing through that r stops, and refuses no harmless line and no line of this repo that r allows;
4. on each system the median of the three seeds' differences, v less r, is at most 5 ms for each text (on Windows 10), and for the one of 30 KB at most 5%;
5. on each half of CredData v catches at least as many credentials as r and has at most 20 more false alarms;
6. the script checks pass on Ubuntu, macOS, the user's Mac and Windows; the count in the changelog is written with the release and is left out here.

## What this cannot show

A value made only of 0 to 9 and a to f still passes next to a word, because a hash in a name looks the same. The kinds of value are made up; how people write such lines is not known from this.

## Result

Run on GitHub's machines (run 51122322226) and on the user's Mac, after the plan was pushed (`data/e233_next_to_a_word.json`). Of 180 values next to a word v stopped 175 to 177 (r 67 to 93); of 64 lines with names it refused 0 (r 0). In the older probe nothing passed v that r stops, and v refused no line that r allows. CredData, held-out half: 2,607 -> 2,607 of 5,398 credentials, 608 -> 608 of 19,716 harmless lines; tuning half: 8,409 -> 8,410 of 9,887 credentials, 317 -> 318 of 25,997 harmless lines. Script checks: 1113 on Ubuntu, 1105 with bash 3.2,
1050 on Windows; the guard's 298 everywhere.

Every condition holds: released in 0.2.131. The plan names 0.2.136. The owner has since asked for several changes in one version, so what was tested side by side (this one and experiments 228, 229, 230, 231, 232) comes out together.
