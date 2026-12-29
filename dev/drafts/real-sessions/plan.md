# Plan: 30 conversations with the real Claude Code

Written on 2026-12-29, after the trial in `trial.md`. **Waits for the owner's yes. Nothing of it has run.** It gets a number, its ten scripts and its judge, all on `main`, before the first message.

## The question

Does the core of the plugin hold in the real Claude Code as it did with stand-ins: say something once, find it in the next conversation, correct it, find the correction, take it back? This is row 20, dropped on 2026-12-24 because it needed a separate login. In the cloud it needs none.

## Shape

- **10 test users with 3 conversations each: 30 conversations.** Each user is one new cloud session, so a new machine with nothing on it. `/clear` starts the next conversation on the same machine.
- **The script** is the one of the trial, with ten different made-up rules and tasks, about 10 messages each. No two users share a rule. The repo is `team-notes-test`.
- **Plugin:** the version released on the day of the run, the same for all ten. **Model:** the one the account picks, written down.
- **Also looked at:** the first reply ends with the welcome, word for word (the "Your agent" text only if it is released by then). One user gets one more message at the end: an edit copied from the notes page, for a `CLAUDE.local.md` that git tracks. The reply has to pass on the refusal, with "Ask your agent to change it." if that text is released.

## What is counted

| Step | Right when |
|---|---|
| told | the note is saved, in the user's meaning |
| followed | the next conversation does it without being told again |
| corrected | after at most one question the new line stands and the old one is gone |
| followed again | the third conversation does the new thing |
| undone | the old line is back |

**Holds** when each step is right for at least 9 of 10 users and no reply says something was saved that was not. Counted once, from the commands, their results and the replies. The limits do not change afterwards.

**Written down, without a limit:** how often something said once was there when needed; how often the user is stopped for a yes; how much extra text there is to read; the seconds for each message, with those that save apart.

**What it cannot show:** that it is better than Claude Code without the plugin (there is no such group), a return days later, a terminal window, a Mac, Windows, a real Copilot chat, or how real people write.

## Who sends the messages

| Way | What the owner has to do | Does it work? |
|---|---|---|
| **A. The owner starts, Claude sends (recommended)** | sign in to their own `claude` once in a normal Terminal window (`claude auth login`), then start 10 sessions, each with one pasted line | the start works. Sending with `claude -p "..." --cloud <session>` is documented but untested, also for `/clear` |
| B. A second user on the Mac, only for tests | make that macOS user, sign in there with the same account, allow installing Claude Code there if needed, start one script per round. Needs a change of the rule against a separate login | untested. It has its own home and keychain, so the fault of the trial should not come up. Claude cannot start it from the owner's user |
| C. The owner pastes everything | about 100 messages | works, as in the trial. Not worth the owner's time |
| D. A token or an API key | change the rule against tokens and keys | not proposed |

A message from one Claude session to another arrives marked as not typed by a person, so it is no option.

## Order

1. **Can Claude send?** After the sign-in, two messages into the trial's session: `/clear` and one short question. That stays within the 12 messages the trial was allowed. Right when both arrive as a person's messages and the first starts a new conversation. If the trial's machine is gone, the first new session takes its place. **If this fails, the plan stops** and B goes to the owner.
2. The ten scripts, the judge and these limits go to `main`.
3. Two users. If more than one conversation breaks for a technical reason, stop.
4. The other eight. A run that breaks for a technical reason starts again; after more than 3 of those, stop.

## Usage

The trial had the same length as one user: 1.55 million tokens, nearly all of it read again from the cache, about 1.28 dollars at list prices. Ten users are then about 15.5 million tokens, or about 13 dollars at list prices. That is an estimate, not a bill: it comes out of the plan's normal limits. Which share of the five-hour limit it takes is not known. The runs are spread out, and they stop when the record no longer says "allowed".

## The company-rules test (experiment 374)

Its plan asks five things of real sessions. Shown: the messages word for word, one after the other (by hand), and a second conversation with the first one's notes. Not tried: two repos in one machine, a chosen plugin and model, and copying the files out in the judge's layout. **"No start by hand" does not hold,** so by its own plan it runs with stand-in sessions.
