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
