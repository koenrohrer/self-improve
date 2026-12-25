# Experiment 289: in ask mode only the user's own messages and replies count

Draft. Written on 2026-12-24, before any trial and any counted run. It is about row 59 of `dev/IMPROVEMENTS.md`. Done when: "nothing passes on a message that Claude Code or another session sent, or on a question that is called like a reply, and what the user said last still counts after one".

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

r: `2f6c770c`, the released 0.2.135. v: `4e4bd748`, r with this change (`plugin.patch`; its checks are `tests.patch`).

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
- **The PowerShell part has not run anywhere.** There is no PowerShell on that Mac.

## Not tested

- **A real session:** the forms of the messages were not recorded from the real app for this. They are those of experiment 278 and the one that was seen on 2026-12-24. A form that is not on the list still counts as a message of the user's.
- **A message of the user's own that begins or ends like one of these,** for instance a pasted one, counts as none now, in the lock as in the hook.
- **A notification appended to the user's own text in one string** is read as part of the user's message, as before.
- **A message that ends in `</side-sessions-event>` and is longer than 20,000 bytes,** when it does not begin with a tag: the lock reads the first 20,000 bytes of a row and does not see that end.
- **The new form split into two parts** (the first words in one, the tag in the next): its text does not count, but the first words hide what the user said last, and the change is refused.
- A `response` that stands in front of the answers: the real app writes it behind them (experiment 276).

## To build the trial

On a branch `ci/...` from this one, the jobs of `run.yml` go behind those of `checks.yml`, with the commits and seeds filled in:

```
sed -e 's/R_COMMIT/2f6c770c/; s/V_COMMIT/4e4bd748/; s/\[SEEDS\]/[1, 2, 3]/' dev/drafts/own-messages/run.yml >> .github/workflows/checks.yml
```

Then the logs of the whole run go into one folder, and `SEEDS="1 2 3" python3 dev/drafts/own-messages/judge.py <folder>` judges them.
