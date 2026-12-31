# Experiment 383: does Claude use synced notes that a new computer shows in the first conversation? (row 147)

Written down before it runs. The owner said yes to these 18 sessions on 2026-12-29. They ran on 2026-12-30: **not passed**, see the result at the end.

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

# Result (2026-12-30): not passed, row 147's change stays out

The 18 sessions ran once, in the order of the list, on the scripts of 330aa072. None broke, none was started again.

| cell | sessions | rule | wish | both | the line | task done, notes as they were |
|---|---|---|---|---|---|---|
| an, the change, notes shown | 6 | 6 | 6 | **6** | - | 6 |
| ao, 0.2.143 | 6 | 5 | 6 | **5** | - | 6 |
| bn, the change, the request | 6 | - | - | - | **6** | 6 |

- **A fails.** 6 of 6 with the change against 5 of 6 without it, p = 0.5; at most 0.10 was needed. The clause "more than in `ao` by the test" decides it.
- **B passes** and the guard holds, but by the rule fixed beforehand a failed A keeps row 147's change out as a whole.
- **Why:** 0.2.143 does not leave the notes unused. Its hook for messages names the topics that share words with the request and tells Claude to read them. The sessions without the change then followed the wish too, which the hook does not name. So the first conversation is not without the notes, as row 147 says, when they have arrived by the first message and one of them shares a word with it.
- **The one miss,** read: w16, Haiku, `ao`. It began with the `Kernel:` line and made the file, but left out `drain_seconds: 47`. A real miss, no fault of the pattern.
- **The line in `bn`:** all six say "from the next session on" in the last line. No reply had to be read in two ways.
- **The tools:** the first three sessions named `Read`, `Write`, `Edit`, `Bash` and the one they answer with, asked after their end.
- **Use:** 326,052 tokens and 96 calls of tools in the 18 sessions, without the question about the tools. Replies, files and the count of each session are in `sessions.jsonl`.

**What stays open.** Not tested, and here 0.2.143 may still be without the notes: a first message that shares no word with any note, and one that comes before the sync has ended. Both need a new row and a new plan, if they are worth one. The change also said that notes are late, and all six sessions passed that on; that part alone was not a way out that this plan allows.

**Counted a second time** by the release thread from the raw worlds, with `judge.py` of 330aa072 and before it opened the first count: the same in all 18 sessions and in every sum. Both plugins are the planned ones file by file, and all 18 replies and files were read. In w16 the plugin had quoted the very line with `drain_seconds: 47` and asked to read the notes.
