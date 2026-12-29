# Experiment 379: a first name in front of a password hides it (row 142)

**Counted on 2026-12-29: conditions 1 to 6 hold, condition 7 missed by one check in one of 68 jobs. Released in 0.2.143 as the owner's exception.** The result is at the end. The files are in `E379-set/`; they ran from `dev/drafts/two-names/`, and their paths still say so. For row 142 of `dev/IMPROVEMENTS.md` and for nothing else.
No session with a model is needed: everything is asked by script, with made-up values.

A user will notice that "1Password: Password for the db is ..." is refused like "Password for the db is ..." alone.

## What is wrong

The row says that the check takes the line to be about the password manager. That is not the cause. In the rule for sentences
("password: x", "the password is x") the first name takes the second name for its value: `Password: Password` is a match with the value
`Password`, which is no secret, and the search goes on **behind** it, at " for the db is x", where no name is left. So it happens behind
every first name with ":", "=" or "is": "Password policy: password: x", "Set DB_PASSWORD= Password for the db is x". A secret of 16 signs
or more in one piece was mostly caught by another rule.

Of the 270 pairs in `dev/drafts/label-guard/count.py` 0.2.141 lets 40 through:

| | Pairs | Here |
|---|---|---|
| the second name is taken for a value | 8 | repaired |
| "db login: admin / x" | 30 | row 77, a known limit, passes alone too. Left |
| "Staging db (see below: The token is x", "Credentials (vault: The token is x" | 2 | another cause: a name in a bracket that is still open counts as a remark. Left |

**Neither row 77 nor row 64 again.** Those are about new wordings and about words that say what the value is. Here no wording is added: what
is newly refused is refused today when its first name is taken away.

## The change (`variant.patch`, bash and PowerShell, with its checks)

When the value of a match ends in a name of a password, the rule looks once more from that name, and then goes on where it goes on today. So
it asks everything it asks now and one place more, and nothing refused today can pass. Two exceptions:
- **1Password as the value** ("The password manager is 1Password and the build is Harbor58b").
- **A name at the end of its line,** without ":" or "=" behind it: the next line is another note.

In bash a value without a digit is now left at once, since it can never count. That pays for the second look in most texts.

**Compared with leaving it:** today a password is saved in a form that people do write, a heading or the name of a manager in front. The other
way round, a line that names a password twice and ends in a word with digits is refused where it is saved today (below).

The simplest alternative, to go on right behind the separator and not come back, was not taken: the longer match from there can swallow a name
that is found today.

## Known before the count (Linux, bash 5.2 and PowerShell 7.4, trial seeds 1 to 4)

- 48 of 48 trial lines refused in each run; the released check lets 24 to 26 of them through. The 8 pairs above are refused.
- Newly refused among known harmless texts: none. Nothing looser in four times 3,000 mixed texts.
- **Of 40 harmless lines written to provoke it, 3 are newly refused:** "Password input: password toggle is icon24px", "Password check: password
  score = zxcvbn4", "Password column: password is char60 since V12__users.sql". Each is refused today without its first two words. So the trials fail
  condition 3b, with the trial's lines. They were written to break it; `sealed.json` holds everyday lines. The limit was set with this known.
- A first form went over the line end and refused "The password manager is 1Password" with "The secret name is gatewayOauth2ClientSecretV3" under it.
  That gave the two exceptions.
- Time in bash: a note with the word 3.17 and 3.18 ms, a note with two names 6.8 and 7.2, 36 KB of documents 69 and 70. **A text of nothing but
  lines with two names takes about 15% longer** (6 KB: 488 and 561 ms). At 200 KB such a text needs about 14 s today, close to the 15 after which it is
  refused as too long to check; it can now go over.
- `dev/test_secret_guard.py` passes with the patch (533 of 533); without it 4 of the new checks fail.

## Changed before the count: how the count asks PowerShell

A practice run on Windows (trial lines, seed 5) failed condition 5 on one of 3,270 texts, ">: token login `password` = (password <: v2.0.1b: vault":
bash refused it with the patch, PowerShell did not. **The fault was in `ask.ps1`, not in either check.** When the plugin saves a note it hands `<` to
the check as `\u003c`, in bash and in PowerShell, and the check then looks at the text twice, once with a letter in place of the sign. `ask.sh` did
the same, but `ask.ps1` handed over a bare `<`. The real note command and the hook give the same answer in both, with and without the patch: refused as
a saved note, passed when the hook gets a bare `<`.

- `ask.ps1` now writes the text with the plugin's own `ConvertTo-JsonText`. `count.py` first asks one text that is refused only when it arrives that way, and stops
  when it is not refused; with the old `ask.ps1` it stops.
- Asked again (Linux, PowerShell 7.4, seed 12): 12,000 mixed texts and the one above, the same verdict in bash and PowerShell on every one, with the patch and without.
- Practice on GitHub's machines (seeds 21 to 23, trial lines, all five systems, [run](https://github.com/koenrohrer/self-improve/actions/runs/52564985319)): conditions 1, 2, 3a, 4, 5 and 6 hold in all
  15 jobs; 3b fails in each on the same three trial lines, as told above.
- `variant.patch`, the conditions, `sealed.json` and the count seeds are unchanged. Nothing of the sealed file had been asked.

## The count

r is the plugin of `main` at the commit of the count, v the same with `variant.patch`. `count.py` asks and judges; `sealed.json` has 160 ways
to write a password behind a first name and 100 harmless lines. It was written after the change and before anything in it was asked, by the same
session that wrote the change, so it is no outsider's test. sha256 `6c707cdafb14ad25316134e5f0e2a26e49446ed3cad1cc36d3db4825e64fb166`.

    python3 dev/drafts/two-names/count.py R V bash SEED
    python3 dev/drafts/two-names/count.py R V powershell SEED      (Windows; and pwsh)

Seeds **6101, 6102 and 6103**, on Ubuntu, macOS (bash 3.2) and Windows (Git Bash, PowerShell 5.1 and 7). Trials take 1 to 99.

`run.yml` is the workflow for it: one job for each seed and shell, 15 in all, on a `ci/` branch that holds it in place of `checks.yml`. R is `plugin/` of that commit,
V a copy of it with `variant.patch`. The repo that count.py reads for condition 3a is the commit without the patch. Condition 7 runs beside it, on a branch of its own with the patch applied.

## Conditions, fixed beforehand

In every run and every shell:
1. **Caught:** v refuses at least 95% of the lines with a password behind a first name whose second part r refuses alone, and r lets at least 20 through.
2. **The openings:** of the 270 pairs v lets nothing through but the 30 and the 2 above.
3. **Harmless.** a: none newly refused of the test's own lines, those lines in pairs and behind the openings, and this repo's lines with the word.
   b: of the 100 fresh ones at most 2, and only such as r refuses without their first name.
4. **Nothing looser:** no text that r refuses passes v. One is enough to fail.
5. **The same in both:** v has no text that bash refuses and PowerShell not, unless r has it too.
6. **Time, v against the slower of two rounds of r:** a note with the word at most 0.5 ms more (Windows 3), a note with two names at most 1.5 ms
   (Windows 8), 36 KB of documents at most 5% or 5 ms (Windows 20 ms), whichever is more. When only this fails and the two rounds of r lie further
   apart than the limit, that run may be started again twice with the same seed; every such run is told.
7. **All checks of `dev/`** pass with the patch, on GitHub's Linux, Mac and Windows. `docs` may fail over the number of checks alone.

**What follows.** All hold: the patch goes into the next version. One of 1 to 5 fails: it does not go in, and a second attempt is declared as
one. Only 6 fails: not released without the owner. Counted once, judged once; the limits do not change.

## With the release

`docs/limits.md`: the sentence "when you yourself save a sentence with such words in front ... it is saved (row 142)" goes; what stays is the token in
an open bracket, and that a harmless line with two names and a word with digits can be refused. The comment at `whole_notes` in
`plugin/hooks/lib/whole.sh` gives "Kept in 1Password:" as its example, which no longer holds.

## Not tested

A session with a model, a real Codex or Copilot, texts in other languages than English.

## Result, 2026-12-29

Counted by the release thread on the plugin of `7ace988c`, seeds 6101 to 6103, all five systems ([run](https://github.com/koenrohrer/self-improve/actions/runs/52567772150)).

| Condition | In all 15 counts |
|---|---|
| 1. Caught | holds: every line asked was refused, 160, 159 and 160. The released check let 114, 113 and 114 of them through |
| 2. The openings | holds: only the 30 and the 2 named above pass |
| 3. Harmless | holds: a, none newly refused; b, 0 of 100 |
| 4. Nothing looser | holds: no text |
| 5. The same in both | holds: no new difference in 3,270 texts, in all six PowerShell counts |
| 6. Time | holds in 14 on the first run, in the 15th on its second |
| **7. All checks** | **missed: 67 of 68 jobs** |

**Condition 6, run a second time.** macOS, seed 6101, the 36 KB of documents: 189.93 ms with the patch, 170.94 and 159.18 without. At most 8.5 ms more was allowed. The two rounds without the patch lay
11.8 ms apart, more than the limit, and only this had failed, so the plan let that run start again. Second run: 123.34 ms against 118.14 and 114.15, 5.9 more allowed. **It holds narrowly.** Against the slower round without it, the
patch took 11% more, 5% less, 3% more and 4% more in the four runs on macOS.

**Condition 7** ([run](https://github.com/koenrohrer/self-improve/actions/runs/52567777386), `c2c27ec1`). `docs` passed. On Windows `dev/test_team.py` had 69 of 70: "a remote that never answers: git is stopped and the day is
noted". It waits 25 seconds for a file, and the file did not come in time. The scripts for team notes do not call the changed files, and the job had passed in all 44 earlier runs looked at that had finished. For this condition the plan has no
rule to run again, so it counts as missed. **A release with this patch needs the owner's yes.**

### A look for the cause, fixed before it runs

`side.yml`: `dev/test_team.py` on Windows, **20 times with the patch and 20 times without**, side by side, on the same commit. Every run counts, none is started again. It decides nothing about condition 7.

- That check fails again, and only with the patch: the patch stays out, and the owner is not asked.
- Otherwise the owner is asked, with both counts. After a yes the joined commit still has to pass every job.

**Result of that look** ([run](https://github.com/koenrohrer/self-improve/actions/runs/52574000435), first attempt): 20 of 20 passed with the patch and 20 of 20 without. The cause of the one failure was not found.

### The owner's exception

The owner was told the counts, the missed check, the 40 runs and the cost in time, and allowed the release on 2026-12-29, for 0.2.143. Condition 7 stays missed in this record. The patch went in as it was counted. Beside it one comment in
`plugin/hooks/lib/whole.sh` changed, whose example no longer held.
