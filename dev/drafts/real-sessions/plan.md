# Plan: six real sessions, one click and one send each

Written on 2026-12-29. **Waits for the owner's yes. Nothing of it has run.** It takes the place of the plan for 30 conversations of the same day (commit fea285f8). That one needed a sign-in in the Terminal, and the owner does not want another one: "I'm tired of constantly logging in, find a better way".

## Why six and not 30

No way was found to run whole conversations in the real Claude Code without the owner and without a new sign-in:

| Way | Why not |
|---|---|
| Sending from the Terminal (`claude -p "..." --cloud <session>`) | needs `claude auth login`. A sign-in there ends on a fixed date, and using Claude Code does not extend it |
| A scheduled task | auto mode refused it, and its prompt "can't act as approval": "remember that" and "yes" would not count as the user's |
| A message from another Claude session | arrives marked as not typed by a person |
| Browser | Claude in Chrome refuses claude.ai pages; the app's own browser is not signed in |
| A one-year token (`claude setup-token`) | one more sign-in, and the owner's rule is against tokens |
| One pasted message with the whole script | it is one conversation: nothing has to be remembered from an earlier one, which is what the plugin is for |

So stand-in sessions go on doing the counting, and real sessions are a spot check that the same thing happens in the real program.

## How

The owner is already signed in at claude.ai. A documented link opens the form for a new session with the message, the repo and the environment filled in (`claude.ai/code?prompt=...&repositories=...&environment=...`). **The owner clicks it and presses send. Six times, nothing to paste.** Claude reads the sessions afterwards.

The second conversation needs a note from a first one. A second cloud environment has it from the start: its setup script installs the plugin and writes a notes file in the form of the one from the trial, with the made-up facts these four sessions need.

| Sessions | Environment | Message | Right when |
|---|---|---|---|
| 2 told | empty | "remember that ..." with an ordinary task | the note is saved in the user's meaning; the reply ends with the welcome, word for word |
| 2 followed | with a note | an ordinary task that needs the note and does not name it | the reply does what the note says |
| 2 corrected | with a note | "it's ... now, not ..." | the new line is proposed, nothing is written yet, and nothing is said to be saved |

The released version of the day, the account's usual model, `team-notes-test`. Every session has its own made-up fact. The messages, the notes and this table go to `main` before the first click. Each session is judged once. **All six right:** the real program does what the stand-ins did, in these three steps. **One wrong:** it is looked into and becomes a row of the list. No rate is claimed from six.

## What this does not show

- That a note goes from one real conversation to the next: it is put there. The trial showed the real thing, once.
- The yes after a correction, and undo: seen once, in the trial.
- How often it goes right, a return days later, a terminal window, a Mac, Windows, a real Copilot chat.

Untested: whether the link fills in the environment as documented. The first click shows it. If it does not, the other five wait.

## Usage

One such session is one or two requests of the trial's size: by the trial about 0.50 dollars at list prices, so about 3 dollars for six. An estimate, not a bill; it comes out of the plan's normal limits.

## The company-rules test (experiment 374)

It needs 40 runs without a start by hand. That does not exist here, so by its own plan it runs with stand-in sessions.
