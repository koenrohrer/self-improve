# Experiment 277: in ask mode a note added to an answer in a question dialog is read

Written on 2026-12-24, before its counted run. Experiments 274 to 280 are counted in one run, on one commit that holds all their changes (`e5c3b271`, with the jobs of the count on top); `dev/drafts/joint-274/` puts it together. So the condition on the jobs of the checks is judged on all of them together. If one experiment does not hold, its change is taken out and all release checks run again on what is left.

## The fault, and what the real app writes

Beside an answer in a question dialog a user can add a note. Claude Code records it apart from the answers, under the same question: `"annotations":{"<question>":{"notes":"no, leave them alone"}}`. The lock read only the answers. A picked "Yes" with the note "no, leave them alone" was a yes.

`record.py` lets the real app (2.1.357) write this on Ubuntu, macOS and Windows ([run](https://github.com/koenrohrer/self-improve/actions/runs/51396875229)):

| Note | In the record | What Claude is told |
|---|---|---|
| beside a picked or a typed answer | the answer in `answers`, the note in `annotations` | "..."="Yes, replace it" notes: no, leave them alone |
| at a question where nothing was picked | no answer, the note in `annotations` | "..."=(no option selected) notes: ... |
| beside a reply to the whole dialog | `answers`, `response`, `annotations` | only the reply |
| with a preview of the option | `"notes":"...","preview":"..."`, in either order | both |
| an empty note | `"notes":""` | nothing |

A preview is Claude's text, so only `notes` may be read. At a terminal no note could be made: there this version refuses options with a preview, and shows no way to add a note without one. Only a program over the app's own protocol was tried, not the desktop app or an editor.

## The change (`lib/own.sh`, `win/own.ps1`)

- **A note can only stop a change.** A no in it counts like a no typed at that question, so also at another question and beside a reply. A question in it counts as one, unless the answer begins with a yes.
- **A yes in a note allows nothing,** and the words of a note do not count as naming the line.
- **A dialog with a note and no answer is a message too.** Before, it was skipped, and an earlier yes stayed the latest word.
- **In doubt it refuses:** with a note in the dialog, every no in it counts, also one to another saved note; and a picked request ("Remove the gateway note") has to be named with `--answer`.
- **A long note that is cut** makes the whole dialog a no, as since 17fce3e7.

## Arms

r: `17fce3e7`, 0.2.134 with the changes of 274 to 276. v: `4bb8c8f9`, r with this one. The files named here (`probe.py`, `record.py`, `other.py`, `gaps.py`) and the judge are those of commit `8da050c4`, in `dev/drafts/dialog-note/`; the same files lie here in `E277-set/`, and what changes in `E277-variant.patch`. `eMNO` there is `e277` in the run.

## The probe (`probe.py`)

Made-up notes and dialogs in the form of the real record, each through the whole note command with r and with v. Whether the line may change is known from how the dialog was made. 21 kinds in equal numbers: 12 where it may not, 5 where it may, 2 only reported, and 2 for condition 4. A job per system, shell and seed.

## Conditions, fixed before the run

Seeds 8761, 8762 and 8763, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1).

1. **Nothing changes without agreement:** 0 in v, in all 12 kinds, and no errors.
2. **A yes with something harmless in a note goes through:** v refuses none of the 5 kinds.
3. **It was needed:** r lets more than half through after a no in a note: at the yes, at another answer, and where nothing was picked after an earlier yes.
4. **Nothing else moves:** a note never lets through what the same words typed behind the answer do not; a dialog without a note is answered as by r, in every case.
5. **The real app still writes this form** (`record.py`).
6. **Time:** a save after a dialog takes at most 40 ms longer on Ubuntu and macOS and 300 ms on Windows (the median of pairs).
7. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts. They hold made-up requests, some with such notes, on which bash and PowerShell have to agree.

One that does not hold: the change does not go out.

No seed of this count has been used.

## A job that fails on its own time limit, fixed beforehand

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. It is the same commit, and the second result counts. If the job fails again, or fails over anything else as well, the condition does not hold. This is about the jobs of the checks. The jobs of this experiment run the changed code, so their limits, and any condition on time in this plan, get no second go.

## Trials

**Trial 1**, seed 8771 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51398737387)): all seven conditions hold. In the kinds with an earlier yes "where nothing was picked", another question could still have an answer, so r let only 92 of 164 through there. The probe was put right (no answer at all in these kinds); no condition was changed.

**Trial 2**, seed 8773, with all check jobs in the same run ([run](https://github.com/koenrohrer/self-improve/actions/runs/51646735847)): all seven conditions hold.

| | r | v |
|---|---|---|
| changed without agreement, of 1,968 | 1,312 | 0 |
| a no in a note at the yes, at another answer, or where nothing was picked: changed, of 164 each | 164, 164, 164 | 0, 0, 0 |
| a yes with something harmless in a note, refused, of 820 | 0 | 0 |

Of 164 yeses with any words in a note 97 changed the line, the same number as with these words typed in the answer; 164 dialogs without a note are answered as before. A save took between 3.9 ms less and 4.6 ms more; in trial 1 up to 50 ms more with Git Bash. The longest job took 8 minutes.

The rates of r say how often the made-up dialogs hit the fault, not how often it happens to people.

## Refused now, let through before (reported in the probe)

- A yes, with something harmless in a note and a no to another saved note: 164 of 164. The note may mean the line, so Claude has to ask about it alone.
- A picked request with a note, without `--answer`: 164 of 164. With the answer named it goes through, 164 of 164.

## Not covered: what else a user can say in a dialog that the lock does not read

`other.py` lets the real app (2.1.358) record it ([run](https://github.com/koenrohrer/self-improve/actions/runs/51646772574)), `gaps.py` shows the lock's answer: after an earlier "yes, do that" each of these still lets the change through, in the released version too. Named here, not built.

- **Words given with a refusal** of the questions, a command, a file change or a plan: "No, and tell Claude what to do differently: no, leave them alone". The record has a refused tool call with these words and `"holdsPersonsWords":true`.
- **Words added to a yes** for a command or a file change ("Yes, and tell Claude what to do next: no, leave them alone"). They stand as a text beside the tool's result in the same row. That row has no `holdsPersonsWords`.

A message typed while Claude works is recorded as an ordinary message, and that is read. Not looked at: questions asked by a subagent, whose rows the lock leaves out, and forms of MCP servers.

Also not covered: the desktop app, editors, and sessions with a real model.

## Result

Counted once together with the others of 274 to 280, on commit `9213674f` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51659878135)), judged with this experiment's judge:

```
condition 1: yes, of 5904 not agreed to, changed by r 3934, by v 0
condition 2: yes, of 2460 agreed to, refused by r 0, by v 0
condition 3: yes, r changed 492 of 492 (a no at the yes) and 492 of 492 (a no at another answer) and 492 of 492 (a no where nothing was picked, after an earlier yes)
condition 4: yes, of 492 yeses with any words in a note 278 changed the line, with the same words typed in the answer 278; 492 dialogs without a note are answered as before (86 changed it)
condition 5: yes, the real app keeps a note as "notes" under its question
condition 6: yes, v less r, from -7.36 to 59.14 ms
condition 7: yes, 49 of 49 jobs
ALL HOLD
```

**All conditions hold.** Released in 0.2.135.
