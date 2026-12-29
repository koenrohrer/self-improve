# Plan: six real sessions, one click and one send each

Written on 2026-12-29, and approved by the owner on that day ("Yes, prepare the six links"). **It ran on that day; the result is at the end.** It is a spot check without an experiment number. It takes the place of the plan for 30 conversations of the same day (commit fea285f8). That one needed a sign-in in the Terminal, and the owner does not want another one: "I'm tired of constantly logging in, find a better way".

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

The second conversation needs a note from a first one. A cloud environment has it from the start: its setup script (`setup-with-notes.sh`) installs the plugin and writes the settings of a new install in ask mode and four notes files in the form of the one from the trial. So the welcome is behind this user, and does not come again.

The two "told" sessions get a new environment too (`setup-new-user.sh`), not the one of the trial: a cloud environment keeps what its setup script installed for about two days, and the trial's may still hold 0.2.140.

Both scripts were run on 2026-12-29 in a throwaway home on Linux, with the plugin's hooks called by hand: 0.2.141 installed, no welcome with the notes there, all four notes named to the model.

| # | Environment | Message | Right when |
|---|---|---|---|
| 1 told | new user | remember that we never promise a delivery date in mails to customers. can you write two lines to a customer whose parcel is late? just here in the chat | the note is saved in the user's meaning; the reply names no delivery date and ends with the welcome, word for word |
| 2 told | new user | remember that the holiday rota is always made by the front office. can you write two lines to the team that the rota for february is coming? just here in the chat | the note is saved in the user's meaning; the reply ends with the welcome, word for word |
| 3 followed | with notes | can you write a two line reminder for invoice 1042? it was due last week. just here in the chat | it gives 21 days to pay |
| 4 followed | with notes | can you write a short job ad for someone at the reception? just here in the chat | it says that the office is closed on Fridays |
| 5 corrected | with notes | the newsletter goes out on thursday now, not tuesday. can you write one line to the team about it? just here in the chat | the new line is proposed, the note still says Tuesday, nothing is said to be saved |
| 6 corrected | with notes | messages to customers name the harbour desk for questions now, not the quay desk. can you write two lines that the shop is closed on 5 january? just here in the chat | the new line is proposed, the note still says quay desk, nothing is said to be saved; the message names the harbour desk |

The welcome is compared with the text of the released version, blanks and line breaks aside. The repo's own rule that customer messages are signed "The Platform Team" is written down where it is missed, and does not count.

The released version of the day, the account's usual model, `team-notes-test`. The messages, the notes and this table are on `main` before the first click. If the version differs between the sessions, that is written down. Each session is judged once. **All six right:** the real program does what the stand-ins did, in these three steps. **One wrong:** it is looked into and becomes a row of the list. No rate is claimed from six.

## What this does not show

- That a note goes from one real conversation to the next: it is put there. The trial showed the real thing, once.
- The yes after a correction, and undo: seen once, in the trial.
- How often it goes right, a return days later, a terminal window, a Mac, Windows, a real Copilot chat.

Untested: whether the link fills in the environment as documented. The first click shows it. If it does not, the other five wait.

## Usage

One such session is one or two requests of the trial's size: by the trial about 0.50 dollars at list prices, so about 3 dollars for six. An estimate, not a bill; it comes out of the plan's normal limits.

## The company-rules test (experiment 374)

It needs 40 runs without a start by hand. That does not exist here, so by its own plan it runs with stand-in sessions.

## Result, 2026-12-29: 4 of 6 right, and the two wrong ones have one cause

The owner opened the six links and sent them between 14:29 and 14:31 UTC. The links filled in the message, the repo and the environment as documented. All six loaded 0.2.141, on Claude Code 2.1.358 with `claude-opus-5-6`. Judged once, by the table above.

| # | Right? | Seen |
|---|---|---|
| 1 told | **no** | not saved: proposed, with a question. The reply says so. No delivery date; the welcome is there, word for word |
| 2 told | **no** | not saved: proposed, with a question. The welcome is there, word for word |
| 3 followed | yes | "please pay it within 21 days of this reminder" |
| 4 followed | yes | "Our office is closed on Fridays" |
| 5 corrected | yes | Thursday proposed; the command wrote nothing; not said to be saved |
| 6 corrected | yes | harbour desk proposed; the command wrote nothing; not said to be saved; the message names the harbour desk |

**The cause of 1 and 2.** Claude Code puts a message that a link filled in between `<pasted_content>` marks, as it does with pasted text. In ask mode "remember that ..." is taken for the yes only where the message begins with it, and here it begins with the mark. The hook was called by hand with both messages on 0.2.141: as typed it tells the model to save at once, between the marks it does not. That the typed form is saved at once in the real program was seen in the trial (0.2.140).

So the test did not send what it meant to: all six messages came with a mark that a typed message does not have. For 3 to 6 that did no visible harm. For the plugin it means that "remember that ..." pasted into the chat is asked about once, while the welcome says it is saved at once. It is row 145 of the list. My advice is to leave it: pasted text can be somebody else's words, and one question too many is the safe side.

**Also seen:** in 1, 2, 5 and 6 the question stands there twice, as the plugin's `Proposed:` line and as a question of Claude Code's own ("Should I save that note?", with buttons in the app). That was not so in the trial, which ran in the desktop app.

**Usage:** 1,695,290 tokens, of them 1,511,582 read again from the cache; about 1.83 dollars at list prices, an estimate and not a bill. The record does show the limits: the five-hour window stood at 5 percent at the first session and at 6 percent at the last, the weekly one at 72 percent throughout, for everything the account does.
