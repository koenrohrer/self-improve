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

## Result

**Failed, on conditions 1 and 6. It does not go out, and there is no third attempt at it as a whole.** Counted once on 2026-12-26, v `850c8cd6` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51875408732)); all 79 jobs green, the checks among them (condition 7):

```
condition 1: NO, of 2340 secrets behind a path r stops 1555, v 2070; of 1800 secrets in round brackets r stops 450, v 1710; behind a path 138 of 156 in each of the 15 runs, by three sentences
condition 2: yes, secrets stopped by r and not by v: 0 of 10305
condition 3: yes, harmless, refused by v and not by r: an id 0 of 12120, kept 0 of 31185, repo 0 of 89010
condition 4: yes, CredData, [caught, false alarms, of, of]: held r [2628, 608, 5398, 19716], held v [2633, 608, 5398, 19716], tune r [8415, 322, 9887, 25997], tune v [8415, 322, 9887, 25997]; false alarms of v alone: none
condition 5: yes, v less r, at most: a note 1.0 ms, a note with an id 0.5 ms
condition 8: yes, a build log of 130 KB, v / r at most 1.25
condition 6, the 200 KB on a quiet Mac, and condition 7, the jobs of the checks: see the plan
FAILED: 1
```

- **Condition 1.** The three sentences that pass: "... reads the {s} from the environment, set it to {v}", "...; {s} stays {v}" and "... asks for the {s}; give it {v}". On the sentences used before the count it was 780 of 780. In round brackets every run had 114 of 120, which is just the 95% needed.
- **Condition 6,** once on a Mac at rest with bash 3.2, seed 9224 (`timing-9224-r.jsonl`, `timing-9224-v.jsonl`): 200 KB of the repo's own documents took 2,045 to 5,713 ms, r 706 to 1,095, 1,500 allowed. All 12 such texts were over the limit, the 4 made-up ones as fast as with r. A short note took at most 0.8 ms more. `timing-trial-33-*` are the trial before it, on that Mac.

**What we learned**

- **Why ordinary text is slow.** r goes through the brackets of a text only when one stands right behind ":", "=" or "is". v goes through every line and every bracket as soon as there is one, and prose is full of them. On Linux, 200 KB of documents took 398 ms with r, 579 with v, and 377 with v without that step (medians of 11). It was not tried whether leaving it out is enough on the Mac.
- **The jobs on GitHub could not see it:** they timed lines with ids and a build log, and no prose. A change to the guard has to be timed on the repo's own documents before its plan is written.
- **Each new set of sentences brought forms that no rule knew,** behind a path 84%, 92% and 88% at first sight (`forms-dev.json`, `forms-trial.json`, `forms-count.json`). More patterns move the misses and do not end them.

`forms-count.json` is the file that was sealed; its sha256 is the one named above.
