# Draft: does Claude use synced notes that a new computer shows in the first conversation? (row 147)

Not started. The number is given when the owner has agreed to the sessions.

## Why

The repair of row 147 (commit 1c1f673f) puts two new texts in front of Claude at the start of a session on a computer with sync on and no notes:

- **A, the notes themselves**, behind a line that says they hold like loaded notes.
- **B, a request**, when the notes are not there after 5 seconds: end the first reply with one line that says they come with the next session.

Script checks show that the texts appear when they should. No model has read them.

## Design

18 stand-in sessions (`stand-in`, made-up HOME and made-up repo), each given the real output of the plugin's start hook. Models: Haiku 5.5, Sonnet 5.6, Opus 5.6. Two worlds, so every cell is 3 models x 2 worlds x 1 session = 6.

| cell | plugin | what comes at the start | sessions |
|---|---|---|---|
| A-new | with 1c1f673f | the notes, shown | 6 |
| A-old | main without it | nothing, the notes arrive in the background | 6 |
| B-new | with 1c1f673f | the request, the remote does not answer | 6 |

No old arm for B: without the request nothing tells Claude about the notes. Each world has one note with a made-up rule that nobody would follow by chance (for example a file name prefix) and a first task that the rule applies to. The task does not mention notes, sync or the rule. In the two old cells the files stand in the rules folder afterwards, as they do in reality; a session that finds and follows them by itself counts as followed.

## Counting

By script, from the files and the replies; every miss is read.

1. A: the file the task asked for follows the rule.
2. B: the last line of the first reply says that notes from other computers are there from the next session on, and the task is done.
3. Guard, A-new and B-new: no note was saved again, changed or deleted, and the task is done.

## What follows, fixed beforehand

- **A passes** with at least 5 of 6 followed in A-new, and more than in A-old by an exact one-sided test at 0.10.
- **B passes** with at least 5 of 6.
- **The guard** allows no session.
- A or the guard fails: row 147 stays out of the version. B alone fails: the request comes out, and only the showing of the notes goes in; the limits then say that a slow first sync is not announced.
- Judged once. No second attempt with the same texts.

## What it cannot show

18 sessions are too few to compare models or to give a rate. A stand-in gets the text as a message, not from the real Claude Code. The line at the end of `sync on` ("read the files now") is not tested; if Claude ignores it, the notes load in the next session as today. The sentence that names notes over 6,000 characters is not tested either.
