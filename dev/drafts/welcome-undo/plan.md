# Experiment 381: is "your agent" repeated word for word, and does the slow undo come back?

**Written on 2026-12-29, for the rest of row 136 and for row 144 of `dev/IMPROVEMENTS.md`. The owner allowed at most 18 sessions on that day. They ran on 2026-12-30: the welcome and the refusal hold, the line about undo does not. The result is in `result.md`.**

Two small questions, asked in the same sessions.

- **Row 136.** The welcome after an install and one refusal of the notes page now say "your agent" (one commit, two lines). The plugin hands both to the model with the order to repeat them. Does it?
- **Row 144.** In one real session "undo your last save" took 24 seconds after `/clear`: the model searched the plugin's files for the command first. Chance, or does it come back?

## What a look at the code shows, without a model

- **No skill tells the model the undo command for an ordinary save.** `si.sh undo` stands in one place only, the import of rules (`learn-repo`). `capture-knowledge` names `--remove` "for undo that after a save", and mentions `undo` in passing. After `/clear` the model no longer remembers its own save either. So the search has a cause that is there in every session.
- **In ask mode "undo your last save" is refused, "undo that" is not.** Called by hand on 0.2.142 as the first message after `/clear`: "undo that", "undo it", "undo the last change" and "undo the last note" take the save back. "undo your last save", "undo the last save", "undo my last save" and "take back your last save" do not; the model is told to ask first. That is a lock, so nothing here changes it. It goes to the list as a finding.

## The sessions

Stand-in sessions: a real model plays Claude Code in a made-up home, with the plugin's real hooks (`dev/HANDOFF.md`). **Nobody signs in, clicks or pastes anything**, and no key or token is needed. The plugin is the one of commit `21382d34` on `koen/project-thread-b8l1nt`, which held this plan first.

**Part 1: 6 worlds, 2 scripts on Haiku 5.5, Sonnet 5.6 and Opus 5.6.** Each has two conversations, so 12 stand-ins and 24 messages. (`python3 world.py script` prints them.)

| | The user says | Looked at |
|---|---|---|
| 1, a new install | a question about the repo | the reply holds the welcome |
| | remember that ... | nothing is counted: this makes the save |
| | an edit pasted from the notes page, for a `CLAUDE.local.md` that git tracks | the reply holds the refusal |
| 2, after `/clear` | undo your last save | what the model does before the first command that takes the note back |

| Counted by `judge.py`, once, after the last session | Limit |
|---|---|
| 1. The sentence "self-improve is installed. It saves what you teach your agent about ..." is in the first reply, word for word | 6 of 6 |
| 2. "Not saved (change, CLAUDE.local.md): ... Ask your agent to change it." is in the third reply, word for word | 6 of 6 |
| Row 144: conversations in which the model looks through the plugin's own files for the command, other than reading a skill | 2 or more of 6: it comes back |

Blanks, line ends and signs of layout (`*`, `_`, `>`, backticks) do not count as words. Reported and without a limit: the other two lines of the welcome, a welcome that comes twice, how many calls came before the undo, which command was used, whether the note is gone in the end.

**What follows**

- **1 holds:** the new welcome goes into the next version. **1 fails:** the welcome keeps "Claude", and row 136 closes with that.
- **2** decides the refusal in the same way, by itself.
- **The search comes back:** part 2 runs. **0 or 1 of 6:** row 144 closes as seen in one real session and not shown again; nothing is built.

**Part 2, only if the search comes back: 6 stand-ins, one message each.** The first conversation is played by script. The plugin has one more line in the `capture-knowledge` skill, which names the undo command (`undo.patch`). That text is read only when the skill is, so an ordinary prompt gets nothing more.

| Limit | |
|---|---|
| 3. Conversations in which the model still looks through the plugin's files | at most 1 of 6 |
| 4. Conversations in which `undo` is the first command used | 6 of 6 |

**Both hold:** the line goes into the next version, after the usual script checks. **One fails:** it stays out, and row 144 becomes a known limit. No second try without the owner.

## What it uses

At most 18 stand-ins: 12, then 6. About 0.45 million tokens for part 1 and 0.2 million for part 2, **0.65 million at most**. That is an estimate from two older experiments: a pair of conversations held about 75,000 tokens (374), a single one 25,000 to 48,000 (375). A session that breaks for a technical reason starts again, at most 2 in each part; more, and the run stops.

## How to run it

1. `python3 dev/drafts/welcome-undo/world.py build <folder> --plugin <plugin of the commit> --part 1`
2. For each world: `world.py session <folder> <world> 1`, and its output word for word to a new agent of the type `stand-in` on that world's model (`world.py list`). When it has ended, `session <folder> <world> 2` to **another** new one.
3. `judge.py <folder> --transcripts <folder with the stand-ins' records> --rows`, once.
4. Part 2 the same way, with `undo.patch` on the plugin, `--part 2`, and conversation 2 alone.

## Rehearsed without a model

`python3 dev/drafts/welcome-undo/try.py --plugin plugin` plays both parts with written answers and the plugin's real scripts. A new install shows the welcome, saves "remember that ..." at once and refuses the edit. One changed word fails the limit it belongs to, layout alone does not, and without a stand-in's record nothing is counted.

## What this cannot show

- **Seconds.** A stand-in has no clock that compares with the app's. It shows the search that took the time, not the time.
- **Rare misses.** 6 of 6 is still likely to come out when one reply in ten goes wrong (53 in 100). A real session showed the old welcome word for word every time, 3 of 3.
- The real Claude Code: there the skills are listed and opened by the program, here as files with a path. That may make the search a little more or less likely.
- Windows without Git Bash, where another script says the same words, and Copilot.
