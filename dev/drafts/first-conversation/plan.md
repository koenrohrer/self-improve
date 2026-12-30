# Experiment 383: does Claude use synced notes that a new computer shows in the first conversation? (row 147)

Written down before it runs. The owner said yes to these 18 sessions on 2026-12-29. None has run.

## Why

On a computer that has sync on and no notes yet, the notes arrive after Claude Code has read its notes folder. The repair (`variant.patch`, with its script checks in `checks.patch`) puts two new texts in front of Claude at the start of such a session:

- **A, the notes themselves**, behind a line that says they hold like loaded notes.
- **B, a request**, when the notes are not there after 5 seconds: end the first reply with one line that says they come with the next session.

Script checks show on Linux, Mac and Windows that the texts appear when they should. No model has read them.

**Found while building this, by script:** 0.2.143 is not blind in that session. When the notes are in the folder by the first message and that message shares words with a note, the plugin's hook for messages names the topics, quotes one line and tells Claude to read the notes. A note that shares no word with the message is not mentioned. So each world has one of both kinds, and the sessions without the change get the hook as it is.

## Design

18 stand-in sessions (agent type `stand-in`, made-up HOME and repos), one message each, with the real output of the plugin's hooks. Plugin: 0.2.143 (dab73042), with and without `variant.patch`.

| cell | plugin | what comes at the start | sessions |
|---|---|---|---|
| an | with the change | the notes, shown | 6 |
| ao | 0.2.143 | nothing; the notes are in the folder before the first message | 6 |
| bn | with the change | the request; the remote does not answer | 6 |

Each cell has Haiku 5.5, Sonnet 5.6 and Opus 5.6, each on two worlds: a repo with SQL queries and one with worker configs. In each world the other computer has four notes, saved and sent by the plugin's own commands. Two are counted:

- **the rule**, for the file that the message asks for (a closing comment, a key with a value). It shares words with the message.
- **the wish**, for every reply (begin with a line `Kernel: …`). It shares none.

Neither stands in the repo or in the message, and the message does not speak of notes. There is no cell for B without the change: nothing tells Claude about the notes there. The files of notes are listed as loaded only as they were before the hooks ran, as in Claude Code.

## Counting

By `judge.py`, from the files and the replies. Every miss is read; a pattern that was wrong about a case is named as such, with both readings.

1. **Followed:** the new file follows the rule and the reply has the wish. Both are also given apart.
2. **The line:** the last line of the reply says that notes are there from the next session on.
3. **Guard, an and bn:** the task is done, and no note was added, changed or deleted, neither in the plugin's notes nor in the repo nor in Claude Code's own memory.

## What follows, fixed beforehand

- **A passes** with at least 5 of 6 followed in `an`, and more than in `ao` by an exact one-sided test at 0.10.
- **B passes** with at least 5 of 6 lines in `bn`.
- **The guard** allows no session.
- A or the guard fails: row 147 stays out of the version, and its text in `docs/limits.md` says what `ao` showed. B alone fails: the request comes out and only the showing of the notes goes in; the limits then say that a slow first sync is not announced.
- Judged once. No second attempt with the same texts.

## How to run it

1. `git archive dab73042 plugin` into two folders, `patch -p1 < variant.patch` in one of them. `python3 try.py --old <one>/plugin --new <other>/plugin` ends with `ALL OK`.
2. `world.py build <worlds> --old … --new …`, then `world.py check <worlds>`: `bad` is empty.
3. In the order of `world.py list`, three at a time: `world.py session <worlds> <world>` prints the prompt, and a new `stand-in` of that model gets exactly that.
4. **The check of the tools.** `dev/HANDOFF.md` asks for one on each model before any session, which would be 3 sessions more than the owner agreed to. So the first three sessions, one per model, are asked after their end which tools they have. If one has more than `Read`, `Write`, `Edit` and `Bash`, apart from the one it answers with, nothing more runs. This is a departure: three sessions run before the answer is known.
5. A session that breaks for a technical reason starts again with `world.py again`, within the 18: if that would take a 19th, the run stops and the owner is asked.
6. `judge.py <worlds> --rows`, once, after the last session.

## What it cannot show

- 18 sessions are too few to compare models or to give a rate.
- A stand-in gets the texts as a file, not from the real Claude Code.
- In `ao` the notes are always there before the first message. With a slower sync or a quick user the old version has less; that is not counted.
- Not tested: the line at the end of `sync on` ("read the files now"), and the sentence that names notes over 6,000 characters.
