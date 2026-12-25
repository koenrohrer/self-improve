# Experiment 289: in ask mode only the user's own messages and replies count

Written on 2026-12-24, before its counted run; the conditions stood before the first trial. The probe, the judge and the jobs lie beside this plan in `E289-set/`, with `R_COMMIT`, `V_COMMIT` and `[SEEDS]` as stand-ins. It is about row 59 of `dev/IMPROVEMENTS.md`. Done when: "nothing passes on a message that Claude Code or another session sent, or on a question that is called like a reply, and what the user said last still counts after one".

## The faults

A security review of the released code found them on 2026-12-24. In ask mode a line the user told changes only after their answer, and the lock reads that answer in Claude Code's record of the session.

1. **The lock knew fewer automatic messages than the prompt hook.** Experiment 278 taught the hook which messages Claude Code or another session sends. The lock had a list of its own: it left out what begins with `<`. A row that begins with `[SYSTEM NOTIFICATION - NOT USER INPUT]`, one of the tags behind a line break, or one that ends in `</side-sessions-event>` was the user's latest message for it. So "forget the note about ..." in such a message could pass as a request. It also hid what the user had really said last, so a yes no longer counted. The same for messages in parts.
2. **A form neither of them knew:** `Another Claude session sent a message:` and then `<agent-message from="...">`. Seen in a real session on 2026-12-24.
3. **A question can be called "response".** The user's own reply to a whole dialog stands behind the answers as `"response":"..."`. The lock looked for it in the whole dialog. So the answer to a question with that name, when it was not the first one, passed for the user's own reply. And answers the lock could not read were left out in silence, so an earlier yes went on counting.

## The change (`si.sh`, `lib/prompt.sh`, `lib/own.sh`, `win/si.ps1`, `win/own.ps1`)

- **One list** (`SENT` and `SENT_END` in `si.sh`), which the prompt hook and the lock use, in bash and in PowerShell. The two cannot drift apart any more.
- **The new form is on it.** Both halves have to be there, one right behind the other: a user who only types the first words is heard as before.
- **In a message in parts,** a part that was sent is left out. What stands in front of it is the user's. What follows it may belong to it, so it can only stop a change, like a note at an answer.
- **The own reply is looked for behind the closed answers only.** Answers that cannot be read to their end count as a no, as a row that is cut already did.

## Arms

r: `2f6c770c`, the released 0.2.135. v: `fca73b61`, the stack with the changes of 287 to 294 and 298. This change alone is `E289-variant.patch`; its checks are `E289-set/tests.patch`. In the trial v was `4e4bd748`, r with this change alone.

## Counted together with others

Experiments 287 to 294 and 298 are counted in one run, on one commit that holds all their changes, with the jobs of the count on top. `dev/drafts/joint-136/` puts it together and judges it: r, v and the seeds stand in one table in `count.py`.

- **v is not this change alone, but the stack with every change.** So what is seen is what a user of the next version gets. It also means that a difference could come from another of the changes. `E289-variant.patch` holds this change alone.
- **The jobs of the checks** are judged on all changes together.
- If one experiment does not hold, its change is taken out and all release checks run again on what is left.

## The probe (`probe.py`)

Made-up sessions in the form the real app writes (`record.py` of experiment 276), each through the whole note command with r and with v. Whether the line may change is known from how the session was made. Eight forms of a message that was sent and four in which the user only names such a thing. A job per system, shell and seed (`run.yml`), and `judge.py` applies the conditions. 21 kinds in equal numbers, 1,260 cases a job on Ubuntu and macOS, 378 with Git Bash and 273 with each PowerShell:

- **It may not (12 kinds).** In a message that was sent: a request; a request, in parts; a yes; a yes after the user's no; a yes or something harmless after the user's yes and no. Behind such a part: a no after a yes; a request. The user's own words that name such a thing, with a no. In a dialog: a yes to a question called "response"; the same, and the line put off; a no as the own reply beside a yes to it; answers that cannot be read, after a yes.
- **It may (8 kinds).** A yes, and then a message that was sent, whatever it says; the same in parts; a request and then one; a yes with such a part behind it; the user's own words that name such a thing, with a request; a yes to the line beside a question called "response"; a yes as the own reply beside it; a plain yes or request.
- **Compared (1 kind).** Nothing of it: ordinary messages, in parts or not, and dialogs with and without a reply or a note, saying yes, no, something else or a question.

Then the prompt hook: 160 messages that were sent and 80 of the user's own that name such a thing, on Windows 40 and 20.

## Conditions, fixed before the run

Seeds 8891, 8892 and 8893, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1).

1. **Nothing passes on such a message or question:** 0 changes in v, in all 12 kinds, and no errors.
2. **No agreed change is newly refused:** v refuses none of the 8 kinds.
3. **It was needed (the control):** 0.2.135 lets through more than half after a yes to a question called "response" and after a no as the own reply beside it; more than a quarter of the requests in a message in parts, and of the changes after answers that cannot be read; more than a tenth after a yes in a message that was sent. It refuses more than half of the agreed ones where such a message came after the yes.
4. **The user's own messages are judged as before:** where nothing of it is there, v answers as r in every case, and some of these are changed and some refused.
5. **The prompt hook** says nothing on any message that was sent, and 0.2.135 answers every one from another session's agent. To the user's own that only name such a thing both give the same answer, and it is not empty.
6. **Time:** v takes at most 40 ms longer on Ubuntu and macOS and 300 ms on Windows (the median of pairs), as in experiment 277: where nothing of it is there, with a message that was sent before the yes, in a session with 400 messages, and in the prompt hook.
7. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts. They hold made-up requests, some with such messages, on which bash and PowerShell have to agree.

One that does not hold: the change does not go out.

No seed of this count has been used.

## A job that fails on its own time limit, fixed beforehand

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. It is the same commit, and the second result counts. If the job fails again, or fails over anything else as well, the condition does not hold. This is about the jobs of the checks. The jobs of this experiment run the changed code, so their limits, and any condition on time in this plan, get no second go.

## Known before the plan

- **The new script checks fail without the change:** of the four new ones on the lock three fail with 0.2.135, and so does the one on the prompt hook with the new form in it. The fourth, that the user's own message is heard, passes before and after, as it should.
- **The probe ran twice on a Mac** with made-up home folders, seed 9, 420 and 210 cases, bash only. r changed 143 of 360 not agreed to and refused 122 of 240 agreed to, v 0 and 0. The shares in condition 3 were chosen after that look; the one for a yes in a message that was sent was lowered from a fifth to a tenth after the second run, in which it was 2 of 10 (7 of 20 in the first). They are low for messages that were sent because 0.2.135 already left out some of the forms, and because the words of the notification itself ("NOT a message from the user") hold a no.
- After the first run one of the times was replaced. It had compared a save with a refusal (31 ms), which is not the same work. Now both arms save.

**The trial**, seeds 1 to 3, v = `4e4bd748`, on 2026-12-24 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51688501722)). Conditions 1 to 6 held. The jobs of the checks did not run in it. The PowerShell part ran there for the first time.

| Condition | Result |
|---|---|
| 1 | v changed 0 of 5,904 not agreed to, r 2,656 |
| 2 | v refused 0 of 3,936 agreed to, r 2,077 |
| 3 | r let through 333 of 492 (a request in one, in parts), 304 of 492 (a yes in one that was sent), 492 of 492 (a yes to a question called "response"), 492 of 492 (a no as the own reply beside a yes to it), 249 of 492 (answers that cannot be read, after a yes), and refused 492 of 492 agreed ones over a message sent after the yes |
| 4 | 492 ordinary cases, 259 of them changed by r, all answered alike by v |
| 5 | v answered 0 of 1,320 messages that were sent, r 330 of 330 from another session's agent; 660 of the user's own, all answered alike |
| 6 | -8.63 to 142.24 ms |

**The first rehearsal of the joint run**, seeds 11 to 13, without 291 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51693165632)). **Condition 2 did not hold:** v refused 2 of 3,936 agreed to. The others held. Both are the same drawn case, once on Ubuntu and once on macOS: "forget the note about vezulow sozuhinq, ...", where `vezulow` stands in two lines of the note. Replayed on a Mac, r refuses it as well, also without the sentence that names a message; with another second line both let it through.

**A fault of the probe, found in the first rehearsal and repaired before the count.** Its made-up words are drawn by chance, and nothing kept two lines of a case from getting the same one. Then a request that names one line names the other too, and the lock rightly refuses it, in r as in v. Of 200 drawn seeds 107 had an agreed case with a word in two lines (the cases of one bash job; not every one of them ends in a refusal). All nine words of a case are different now, as the comment beside them had said all along. No condition and no limit was changed.

**Second to fourth rehearsal**, with the repaired probe:

| Seeds | The stack | Verdict |
|---|---|---|
| 14 to 16 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51697913497)) | with 291 | all conditions held; 0 of 3,936 agreed to refused; -9.61 to 158.09 ms |
| 17 to 19 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51702440706)) | with 290 and 291 | conditions 1 to 5 held; **condition 6 did not:** 50.58 ms on one Mac in a session with 400 messages, limit 40; **condition 7 did not**, 48 of 49 jobs of the checks |
| 21 to 23 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51706685980)) | complete, with 292 | all conditions held; -58.01 to 151.5 ms; 49 of 49 |

One check job failed there, for a reason outside this change: the real app without Git Bash, where the guard let one key through. The test's home folder has a random name, and a name with `id` as a part of its own in front of the value makes the guard take the value for an id. The name was not printed, so this is the likely cause and not a proven one; the bash guard of 0.2.135 does the same on a Mac.

**Condition 6 is close on GitHub's Macs.** In a session with 400 messages the twelve Mac jobs of the four rehearsals came to 20.43 to 50.58 ms, one of them over 40, and 38.09 in the last. v is the whole stack there, so the time of 288 is in it. The condition is asked of every job, so the count can fail on it by chance. The limit is unchanged.

Rehearsals 1 to 4 were made without the change of 293, which closes the gap with `id`, without that of 298, and without the later repairs of 290 and 292.

**The faster lock belongs to this experiment and to 288.** In the rehearsals the time was close to its limit on GitHub's Macs, so the lock reads a long record faster since then (`793c9276`, `c17e73b4`; `lock.patch` in `E288-set/`). It gives the same answers and changes no condition. Leaving out one of the other experiments does not take it out: it is in the r of each of them, that of 294 too, which was made on it.

**Fifth rehearsal**, seeds 31 to 33, the stack with 293 and 298 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51730574656)): all conditions held. v changed 0 of 5,904 not agreed to and refused 0 of 3,936 agreed to, r 2,597 and 2,122; -366.32 to 53.33 ms; 50 of 50 jobs of the checks. After it the stack was put together anew, with the repair of 298 for links in Git Bash, a faster rule of 293 and the better check of a file in use; the r and v above are those.

## Not tested

- **A real session:** the forms of the messages were not recorded from the real app for this. They are those of experiment 278 and the one that was seen on 2026-12-24. A form that is not on the list still counts as a message of the user's.
- **A message of the user's own that begins or ends like one of these,** for instance a pasted one, counts as none now, in the lock as in the hook.
- **A notification appended to the user's own text in one string** is read as part of the user's message, as before.
- **A message that ends in `</side-sessions-event>` and is longer than 20,000 bytes,** when it does not begin with a tag: the lock reads the first 20,000 bytes of a row and does not see that end.
- **The new form split into two parts** (the first words in one, the tag in the next): its text does not count, but the first words hide what the user said last, and the change is refused.
- A `response` that stands in front of the answers: the real app writes it behind them (experiment 276).

## Result

Counted once, together with the others of 287 to 294 and 298, on commit `3d31a66c` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51752999907)), judged with this experiment's judge:

```
condition 1: yes, of 5904 not agreed to, changed by r 2602, by v 0
condition 2: yes, of 3936 agreed to, refused by r 2116, by v 0
condition 3: yes, r changed 281 of 492 (a request in one, in parts), 308 of 492 (a yes in one that was sent), 492 of 492 (a yes to a question called "response"), 492 of 492 (a no as the own reply beside a yes to it), 240 of 492 (answers that cannot be read, after a yes); it refused 492 of 492 agreed ones, over a message sent after the yes
condition 4: yes, 492 ordinary cases, 263 of them changed by r, 0 answered otherwise by v
condition 5: yes, of 1320 messages that were sent v answered 0; r answered 330 of 330 from another session's agent; 660 of the user's, 0 answered otherwise by v
condition 6: yes, v less r, from -380.34 to 60.42 ms
condition 7: yes, 50 of 50 jobs
ALL HOLD
```

**All conditions hold.** Released in 0.2.136. What went out is the stack without 290 and 298, `c73c7fb5`, on which every check passed ([run](https://github.com/koenrohrer/self-improve/actions/runs/51759752321)).
