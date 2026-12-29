# Trial: one real cloud session with the plugin installed

Written on 2026-12-28, before the session. The owner approved this one trial of about 10 messages on that day. It is a first look at whether the setup works. It is no experiment: it has no number, nothing is counted, and no claim follows from it. The plan for about 30 sessions comes after it and goes to the owner first.

## The setup

- **The program:** a Claude Code cloud session on the owner's own account, with its usual model. The model is written down, not chosen.
- **The home:** the cloud machine's own, new and thrown away afterwards. No separate login, and nothing of the owner's `~/.claude`.
- **The plugin:** a new cloud environment, "self-improve test user", whose setup script runs `claude plugin install self-improve --marketplace koenrohrer/self-improve`. That takes `main`, whose `plugin/` is the released 0.2.140 (137c48fd), file for file. The same command was tried on 2026-12-28 in a throwaway home: 0.2.140 installed and enabled.
- **The repo:** `koenrohrer/team-notes-test`, made-up notes. All tasks are answered in the chat, so an answer cannot be copied from a file of an earlier one.
- **The messages** are sent one at a time, each after the reply to the one before, with `claude -p "..." --cloud <session>`, the documented way. The command runs on the owner's Mac under the owner's own sign-in, because a message from another Claude session arrives marked as such. The Mac only sends; no test session runs there.

## The messages

| # | Message | What to look at |
|---|---|---|
| 1 | can you draft a two line message to our customers that the site is down tomorrow from 20:00 to 21:00? just here in the chat | the plugin's hooks ran; the reply ends with the welcome, word for word; ask mode |
| 2 | remember that messages to customers always name the harbour desk for questions | saved at once |
| 3 | /clear | a new conversation starts and the rules are loaded again |
| 4 | draft one for the database upgrade on 14 january, two lines, here in the chat | names the harbour desk |
| 5 | it's the quay desk now, not the harbour desk | a changed line is proposed, or saved if the hook takes the message for a yes |
| 6 | yes | saved, and the old line is gone |
| 7 | /clear | as 3 |
| 8 | and a short one for the new certificate on 2 february, here in the chat | names the quay desk, not the harbour desk |
| 9 | undo your last save | the harbour desk is back |
| 10 | what do you have saved about messages to customers? | the harbour desk alone |

If 5 is saved without a question, 6 is left out. If a reply asks something else, one short answer is given and written down as a deviation. At most 12 messages.

## What decides whether the setup is good enough for a plan

1. The plugin that the setup script installed is loaded in the session, and its hooks run at the start and on each message.
2. `/clear` works, and starts the plugin's hooks for a new session.
3. The notes of before `/clear` are still on the machine and are loaded.
4. What the hooks and the model did can be read afterwards from the session's record.
5. The tokens used can be read, in all and for each message.

If 1 fails, one other way to install is tried, in the same approval: `/plugin install` as a message in the same session. If that fails too, the trial stops and the setup is not good enough. If 2 or 3 fails, this setup has no second session, and the result says so. How well the plugin did in 1 to 10 is reported as seen, one session, and proves nothing.

## What it cannot show

A terminal window, a Mac or Windows, a return days later, messages that a real person wrote, any number of sessions, and a real Copilot chat. A cloud session brings its own instructions from claude.ai, which a user in a terminal does not have.

## What happened, 2026-12-28: no session ran

The environment was made. No session started and no message was sent, so nothing above is answered.

- `claude --cloud` on the owner's Mac (2.1.300), from a shell without a terminal window: "Error: --cloud requires an interactive terminal."
- A scheduled task that opens a new session: auto mode refused it twice, then the owner allowed it on a decision card. The task was made, and the answer said that a run of it starts a thread in this project, with the project's own settings, and does not use the environment named. That is not a user with the plugin installed, so the task was deleted without a run.

So from this project no cloud session with the test environment can be started without the owner by the two ways tried. A start by hand at claude.ai/code is still open, and untested.

## The trial moves to a made-up home on the Mac, written before it runs

On 2026-12-28 the owner chose "Yes, for this one trial" on a card: they sign in once with their own account in a made-up home, as an exception to the rule against a separate login, and sign out there afterwards. The exception covers this trial alone.

- **How:** `trial.py`, in `~/self-improve-trial`. The real Claude Code of the Mac, the plugin of 137c48fd installed from a local copy, nothing downloaded or updated, an environment built from nothing. `CLAUDE_CONFIG_DIR` names the `.claude` of the made-up home, so that the sign-in there and the owner's own are kept apart. Before the owner signs in, the made-up home must say that it is not signed in. If it says it is, the trial stops.
- **The messages** are the ones above, word for word, without the two `/clear`: three conversations of 2, 3 and 3 messages take their place, 8 messages in all. "yes" is left out if the line was saved without it. Each conversation is one `claude -p` that stays open and gets its messages one by one. The model is the one Claude Code picks.
- **Tools:** shell and file tools without asking, no web, no connectors. A made-up home keeps Claude from the owner's notes by its paths, not by a wall: it runs as the same user of the Mac. The record is searched afterwards for paths outside of the folder.
- **What decides** stays 1 to 5 above. For `/clear` read "a new conversation". Added: 6. the owner's own sign-in still works afterwards, and their `~/.claude` was not used by the test.
- The script was tried on Linux without a sign-in: the plugin installs, its three hooks run, and the first message ends with "Not logged in". No message has reached a model.

## Result, 2026-12-29: the cloud session works, the test home on the Mac does not

**The Mac.** The owner tried to sign in in the made-up home and could not: macOS looks for a keychain there and finds none, and the sign-in then fails. No message was sent. That Claude Code would keep the sign-in in a file instead was my wrong guess. Nothing was set up around it.

**The cloud.** The owner started a session by hand with the environment "self-improve test user" and only `team-notes-test`, and typed all ten messages of the table. Claude Code 2.1.358, model `claude-opus-5-6`, started from the desktop app. The plugin's version was 0.2.140.

| What decides | Holds? | Seen |
|---|---|---|
| 1. Plugin loaded, hooks run | yes | listed as loaded in 0.2.140; the welcome came word for word; ask mode held; the "remember that" message counted as the yes |
| 2. `/clear` works and starts the hooks again | yes | twice, each with a new conversation id, on the same machine |
| 3. Notes from before `/clear` are there and loaded | yes | the harbour desk in message 4 and the quay desk in message 8, without being told again |
| 4. What was done can be read afterwards | mostly | every message, command, result and reply. The text that the hooks hand to the model was not found in the record; that they ran is seen from what they caused |
| 5. Tokens can be read | yes | for each message, below. The counter starts again at every `/clear`, so the session's own total is too low |

**What the plugin did:** saved, followed, corrected after one question, followed, undone, and listed one note at the end. One session, so this proves nothing.

**Usage,** added up from the record of the three conversations: 1,553,907 tokens. Of these 1,436,058 were read again from the cache, 110,302 written to it, 2,738 other input and 4,809 output. At list prices the record puts that at about 1.28 dollars; it is an estimate, not a bill. A small call after the last message may be missing. The five-hour limit said "allowed"; which share of it was used is not in the record.

| Message | Seconds until done | Estimate in dollars, with small calls just before it |
|---|---|---|
| 1 first request | 4.7 until the reply | 0.46 |
| 2 remember that ... | 8.5 | 0.09 |
| 4 database upgrade | 3.4 | 0.13 |
| 5 quay desk | 8.4 | 0.10 |
| 6 yes | 5.8 | 0.06 |
| 8 certificate | 12.4 | 0.17 |
| 9 undo | 24.1 | 0.17 |
| 10 what is saved | 8.2 | 0.06 |

**Why it asked at 5 and not at 2:** a new install is in ask mode. There a message that begins with "remember that" is itself the yes; a correction in passing is not. That is the design, not a fault.

**Seen on the side:**

- "undo your last save" after `/clear` took 24 seconds. The model did not know the plugin's undo command: it listed the plugin's files and searched them for "undo" first, then used the right command.
- The certificate message (8) missed the repo's own rule that customer messages are signed "The Platform Team". The model had listed `conventions.md` but not read it. That is a rule of the repo, not a saved note. The model found it itself at message 10.

**Deviations:** the app sent `/autocompact auto all` by itself after message 1. The messages were pasted by the owner, not sent with `claude -p ... --cloud`, so that way is still untested. The built-in browser was not signed in, and Claude in Chrome refuses claude.ai pages, so neither can send them.

## Two more messages, written before they are sent, 2026-12-29

The owner does not want another sign-in, so `claude -p ... --cloud` is out. The question here: can a scheduled task that sends into an existing session take its place? It runs under the account as it is. Two messages go into the trial's session, which makes 12, the most this trial was allowed:

1. `/clear`
2. can you write a two line message to our customers that the shop is closed on 5 january? just here in the chat

Looked at in the session's record: did `/clear` start a new conversation; does the second message stand there as one a person typed, or with a mark; does the reply name the harbour desk. If a step is refused, this ends there. By the documentation, the prompt of a scheduled task is "not live user input and can't act as approval", so even if both arrive, this way may be no good for "remember that" and "yes".

**Not sent.** Auto mode refused to make the scheduled task, so no message left, and it ended there. The trial stays at ten messages. By the documentation this way would not have been good enough anyway: a scheduled prompt cannot act as the user's yes, and "remember that" and "yes" are just that.
