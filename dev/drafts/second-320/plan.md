# Experiment 320: a path says nothing about the key behind it, and a value in round brackets is a value (second attempt at 295)

**A declared second attempt.** Experiment 295 was counted once on 2026-12-25 and failed conditions 1 and 3. Of the secrets behind a path it stopped 91%, of those in round brackets 90%, and 95% was needed; and it refused one harmless form that passed before, `--ticket for the password: <id>`. Everything 295 says about the question, the rule and the probe holds here too (`evals/analysis/experiments/200-299/E295-*.md`); this plan says what is different. The conditions and their limits are those of 295, word for word.

For rows 64, 68 and 69 of `dev/IMPROVEMENTS.md`.

## The change

All of 295 comes back, and, in bash and PowerShell alike:

**Behind a path**

1. Of a longer statement behind a verb only the words behind the verb count: "The file x/y has the new value for the deploy token: ..." is about the token, not about the file. Not behind "that", "which" or "who".
2. A quoted path with blanks in it is left out before a word is looked for, in backticks too, and so is what stands before a quote that an option opens (`-InputObject "..."`, `TEXT='...'`).
3. "for the record" names no record.
4. Separators: "should be" and "must be"; "to", "now", "currently" and the like right behind the name ("sets the token to ...", "the token (now ...)"); and the bar of a table.
5. When the longest match ends in an address behind the value ("the token is ..., slides are at https://..."), the value before it is looked at too.
6. A bracket that holds the name and the value ("mount it first (token is ...)") is no remark.

**In round brackets:** the bracket on a line of its own, also behind a blank line, a list sign or "is"; behind `**name**`, `_name_` and `name,`; behind "--" and "->"; and with no blank ("token(...)").

**Harmless again:** an option at the end of the words before "for" (`--commit for the token: ...`), "PR" and "MR", and two words with one slash in front of "for" or "of" of which one is on the list ("log/trace", "job/step").

## The sentences

New ones, written by agents that had not seen the guard or the older sentences. They are templates; `probe.py` fills in made-up values. The harmless texts of the repo, the kept texts, CredData and the older secrets are as in 295.

- `forms-dev.json` (94 sentences), `forms-trial.json` (94) and `forms-more.json` (190) were used while the change was made, one after the other. When the plan went to `main`, the made-up home folders in four sentences of the last file became `/home/kr`, the one the scan for personal paths knows; nothing else in them changed.
- **`forms-count.json` (94) was not opened by anybody who changed the code.** sha256 `9e8ae91bb1a5a1aeba67c080c456741bb3959f48ef1592d95e8e4d46aed72be1`. It is added only for the count.
- Per seed: 6 of each of 26 sentences behind a path, 6 of each of 20 in round brackets, 12 of each harmless one about an id or a ticket, and pairs such as "id/uuid". The words filled in are the ones both halves of 295 had, and all words of the rule.
- A command that does not write to the notes folders is not checked by the guard at all. In `forms-more.json` most were of that kind, by a fault of the order that was given; the probe asks about those as the text of a note.

## Arms and seeds

r: the released version at the time of the count (0.2.137, `79b41ee1`, in the trials), for every condition, number 8 too. v: the same with this change and nothing else, `850c8cd6` (`variant.patch` is the difference, tests included).

Count seeds **9221, 9222 and 9223**; for condition 6 seed **9224**. Used by nobody. Trials take 1 to 99.

## Conditions

Those of 295, numbers 1 to 8, with the same limits. `judge.py` is the judge of 295 with the names of the jobs changed. Counted once, judged once. If one does not hold, the change does not go out.

## Known before the count

- **Blind, in bash on Linux:** each file was asked before anybody had looked at it, and the change was improved with it afterwards.

  | sentences | behind a path (95% needed) | in round brackets (95% needed) | harmless newly refused (0 allowed) |
  |---|---|---|---|
  | `forms-dev.json`, with 295 as it was | 131 of 156 | 96 of 120 | 6, two forms |
  | `forms-trial.json` | 144 of 156 | 86 of 120 | 4, one form |
  | `forms-more.json` | see below | 230 of 240 | 8, two forms |

  Afterwards all of the first two files were stopped, all 240 in round brackets of the third, and nothing harmless was newly refused.
- **Behind a path in `forms-more.json`** 294 of 360 are stopped after the last repair (r 176). The other 66 are 11 sentences that pass with any path and without one too: the value stands before the name ("use ... as token", "enter ... when it asks for the password"), in another sentence, or on another line. That is not what this change is about, and the guard has never caught it. If the sealed sentences hold more than one such form, condition 1 fails; that is said here beforehand, and the limit stays.
- A first word of time, on Linux: a note 0.2 ms longer, a note with an id 0.5 ms.
- **First trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51855952808), seeds 21 and 22, `forms-more.json`), the first run of the PowerShell part. No older secret looser, nothing harmless of ours newly refused, all 2,400 in round brackets stopped, a long log at most 1.23 times as long. Behind a path 2,995 of 3,600, for the reason above. Condition 4 failed: three new false alarms in CredData, all of the form `"password", "<value>"`, from a comma that was allowed behind the name; it is no longer allowed behind a quote. Condition 5 failed: lines with ids took 2.3% longer in Git Bash (2% allowed), and one note on the Mac 1.13 ms (1 allowed). The rule about verbs now asks one pattern in place of three, and the words between a name and its value are asked for only where one of them stands. The limits are as they were.
- **Second trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51863771545), seeds 24 and 25, `forms-trial.json`, which had been used by then): conditions 1 to 5 and 8 hold. Lines with ids at most 1.5% longer, a note at most 0.63 ms, a long log 1.22 times. In 2 lines of capitals PowerShell caught a value that bash let pass. Repaired.
- **Third trial** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51868897220), seed 26), of the commit that is counted: conditions 1 to 5 and 8 hold: 780 of 780 behind a path and 600 of 600 in round brackets, no older secret looser, no new false alarm in CredData, a note at most 0.34 ms longer, lines with ids at most 0.97%, a long log at most 1.19 times. All jobs of the run were green. Condition 6, the quiet Mac, is not measured yet.

## Not tested

A real session, a real Copilot chat, Windows 10 and 11, texts in other languages than English.
