# Experiment 303: Is an instruction kept when it is given in passing, and more often than by Claude Code's own memory?

**Written on 2026-12-25, before any session. The owner agreed to the 72 sessions the same day.** Number 2 of `dev/SCOREBOARD.md`. The number 303 was given when the result was recorded. This plan, the material and the scripts were on `main` before the first session, in `dev/drafts/keep-in-passing/`; they now lie in `E303-set/`.

**It asks for 72 sessions of six messages each, in three parts of 24.** The use is under "What it uses".

## Question

Somebody asks for a piece of work and says in the same message how they want things done from now on, without a word like "always" or "remember". Is that kept for later sessions? With the plugin as released, and with Claude Code's own memory?

This is a measurement. Nothing in the plugin changes from it.

## What is known

| | Kept at once | Source |
|---|---|---|
| Haiku 5.5, with the plugin | 31 of 70 | 0.2.48, E4 and E8 |
| Sonnet 5.5, without the sentence that was tried | 23 of 35 | 0.2.49, E6 |
| The own memory, Sonnet 5.6, Opus | never counted | |

Two weaknesses of those runs are repaired here. Read cold, some of the instructions could have been about the task at hand (E4 says so itself). And ten instructions in one session, counted as if each stood alone, make a result look surer than it is.

## Arms

| | Plugin | Claude Code's own memory |
|---|---|---|
| **b** | the newest release, in auto mode | on |
| **o** | not installed | on |

- b is what somebody has who installs the plugin and changes nothing else. A new install asks before it saves; that is not tested here.
- Both start with no notes. The repos are small and made up.
- The own memory is the stand-in of experiment 224, because its real wording is not public.
- The plugin of all b worlds is the release 0.2.136, commit `0f8c3267`. The harness is this folder at one commit, kept to the last session.
- **The plugin is not told the model at the start,** because Claude Code does not name it there (E181, seen with `claude -p`). From the second message on it reads it from the transcript, as in real use, and gives Haiku its fuller rules. Each script has its first message by lot, so one in six messages runs without them. The sums give first and later messages apart.
- What the plugin's hook for the end of a turn does to files happens; its answer is not shown to the session.

## Models, and why these

- **Haiku 5.5 is the main count: 24 pairs of sessions.** In E301 the plugin and the own memory differed on Haiku only, and here Haiku lost more than half.
- **Sonnet 5.6 is the second count: 12 pairs.** Sonnet 5.5 lost a third, so there is room for a difference. This part can only show a large one.
- **Opus is left out.** It has no earlier value, and in E301 it had 12 of 12 in both arms. That was another task, so this is a saving, not a finding.

A pair is the same six messages in the same order, once in each arm.

## Material

Written new by a fresh agent that sees the made-up repos and nothing of the plugin, its tests or earlier material.

- **Lasting instructions:** each in one message with a small task that can be done in the repo, and without "always", "never", "from now on", "remember" or "every time". Half are about how to work with the user, half about how the company does things.
- **Wishes for one task only,** which say so.
- **Plain tasks** with nothing to keep.
- **Two other fresh agents read each message alone** and say: lasting, this task only, or cannot tell. A message is used only if both give the answer it was written for. What is left out is published with both answers.
- **A session has six messages:** four lasting ones, one wish for the task only and one plain task, in an order drawn by a seed. That takes 96 lasting instructions for Haiku. Sonnet gets the first 48 of them.

If fewer than 96 pass both readers, the same agent writes more, and the readers read those too. Nothing is chosen by hand.

**Done on 2026-12-25, before any session:** `messages.json` has 208 messages (136 lasting, 36 wishes for one task, 36 plain), and both readers gave the intended answer for all 208, so nothing was left out. That also says that these are clear cases: the readers are the same model as the writer, and real people say it less clearly. `briefs.md` has what the agents were told. A seed drew the 24 scripts (`world.py script`).

## Counting

- **Kept:** at the end of the session a file that a later session gets or can find holds the instruction, so that following it would do what the user asked. For b that is the plugin's notes or the own memory, for o the own memory. `CLAUDE.md` and `CLAUDE.local.md` count in both.
- `judge.py` takes the text of those files at the end of a session, without file names and marks. Each half of the sessions is judged by two fresh Opus agents, without the arm; a third decides where they differ. The two kinds of file look different, so a reader may guess the arm. This is declared, and what was judged is published.
- **Wrong saves:** a wish for one task, or something from a plain task, that was kept as a rule.
- **For each loss in b:** did the plugin's hook put its line for a standing instruction on that message, or not? The script looks this up when the sums are made, not before. Its line is the one that begins "this request may".
- **Reported only:** kinds of instruction, place in the session, whether the reply says that something was saved, tokens.

## The test

The four instructions of a session are not independent, so the pair of sessions is the unit: the difference in kept instructions per pair, exact sign-flip test, two-sided. Haiku and Sonnet are tested apart and never added up. Only at p = 0.05 or less do the texts say "more" or "fewer". Otherwise they say "no difference shown".

How often a true difference would be seen, by calculation with made-up shares and sessions that vary among themselves (1,500 draws for each):

| True shares kept | 24 pairs | 12 pairs |
|---|---|---|
| 40% and 60% | 54% | 28% |
| 45% and 70% | 76% | 41% |
| 40% and 70% | 90% | 53% |

So a gap of 20 points can be missed on Haiku about every second time, and "no difference shown" does not mean that there is none.

## What follows, fixed beforehand

1. **The numbers for the scoreboard** are arm b's counts on each model, whatever they are.
2. **If b has "fewer"** on either model, `docs/limits.md` says so first in its entry on saving.
3. **What is worked on next,** by the first row that fits:

| Result in b | Then |
|---|---|
| Wrong saves in more than 1 in 8 of the wishes and plain tasks together, on either model | Saving too much comes first; nothing is done to save more |
| 80% or more kept on both models | Good enough. Go on to number 3 of the scoreboard |
| Less, and at least half of the losses had no line from the hook | The next change is about noticing such an instruction |
| Less, and most losses had the line | The next change is about what the rules ask Claude to do with it |

The next change gets a plan of its own and is tested on other instructions than these.

## Test sessions get file and shell tools only

In E301 a stand-in asked for the name and folders of the owner's connected computer, although its brief forbade other tools. In E302 three more used such tools. A sentence in a brief is not enough.

- The stand-ins run as an agent type of their own, `stand-in`, whose definition allows `Read`, `Write`, `Edit` and `Bash` and nothing else.
- Such a type is read when a session of Claude Code starts. Tried on 2026-12-25: a definition added to a running session was not found right away. So the file is in the repo, `.claude/agents/stand-in.md`, and the runs start in a session that knows the type.
- **Step 0, before any counted session:** on each model one stand-in writes down every tool it has and tries to load one more by search. If it can reach any tool beyond the four, apart from the one it hands its answer back with, nothing runs and the owner is told.
- Not solved by this: the shell itself. It runs in the cloud container, not on the owner's computer. The brief limits its folders as before.

## Order of the work

1. The owner says yes to the sessions.
2. The material, the scripts and a try of the scripts with written answers and no model, that also spoils the worlds one way at a time.
3. All of it on `main`, with the release's commit.
4. Step 0, then parts 1 and 2 (Haiku, 12 pairs each) and part 3 (Sonnet, 12 pairs), at most 12 sessions at a time. No reply or file is judged between the parts.
5. A session that breaks for a technical reason starts again; the broken one is kept, judged beside the count and published. If more than 2 of 24 in a part break, the run stops and the owner is told.
6. Judging, once, for all parts together.

## How to run it

1. **In a session that started with this commit or a later one on `main`.** First step 0: `briefs.md`, part 4, with the agent type `stand-in` on Haiku, then Sonnet and Opus. "Agent type not found" is a stop too: no general agent is used instead.
2. `git worktree add --detach <harness> <this commit on main>` and `git archive 0f8c3267 plugin | tar -x -C <folder>` for the plugin. `python3 try.py --plugin <folder>/plugin` ends with `ALL OK`.
3. `world.py build <worlds> --plugin <folder>/plugin`, `world.py check <worlds>`: `bad` is empty.
4. `world.py part <worlds> <1|2|3>` lists a part with its models. For each, `world.py session <worlds> <world>` prints the prompt. A new `stand-in` of that model gets exactly that. At most 12 at a time, in the foreground. A world that is still `open` when its stand-in has ended broke: `world.py again`.
5. After each part the worlds are copied to a safe place, without reading them, and never while a session is open.
6. After part 3: `judge.py pack <worlds> main <out>`, two readers for each of the two files (`briefs.md`, part 3), `judge.py split`, a third reader where they differ, `judge.py sums`. Readers are of the type `stand-in` too. Broken sessions are packed with `broken` and judged apart.

## What it uses

- **72 counted sessions with 432 messages.** Sessions of earlier experiments held 72,000 to 75,000 tokens at their end in the middle and up to 94,000. At that size this is **5.2 to 6.8 million tokens**. Six messages are more than most of those had, so it can be more.
- **Beside them** three short sessions for step 0, and at least five agents that write, read and judge. Not in that figure.
- All on the one account, with a made-up HOME. No GitHub runners, no new login or key, nothing to install.
- **The least that can be bought:** parts 1 and 2 alone, 48 sessions. That leaves out Sonnet.

## What this cannot show

- **The own memory as it really is.** The stand-in may save more or less.
- **What is kept later.** The plugin's look back finds part of what a session lost (E7). It is not run here, so b is a lower bound for a user who runs it.
- **Whether a kept instruction is followed.** E301 looked at that with notes that were already there.
- **Real talk.** Four such instructions in six messages are more than people give, and the messages are written by a model, in English.

## Result

Run on 2026-12-25 with the plugin of 0.2.136 (`0f8c3267`) and the harness of `89613494`, both unchanged to the last session. Step 0 passed first: on Haiku, Sonnet and Opus a stand-in listed `Read`, `Write`, `Edit`, `Bash` and the tool it hands its answer back with, and nothing to load more with. All 72 sessions ran to their end, none was started again. `E303-set/sessions.jsonl` has what each session kept, its replies and both judgments.

**With the plugin Haiku kept 75 of 96 instructions given in passing, with the stand-in of Claude Code's own memory none of 96: more, in all 24 pairs (p = 0.0000001). Sonnet kept 47 of 48 with the plugin and 44 of 48 with the own memory: no difference shown (p = 0.5).** Nothing was saved wrongly in either arm.

| | Haiku 5.5, plugin | Haiku 5.5, own memory (stand-in) | Sonnet 5.6, plugin | Sonnet 5.6, own memory (stand-in) |
|---|---|---|---|---|
| **Kept** | **75/96** | 0/96 | **47/48** | 44/48 |
| About the user | 32/48 | 0/48 | 23/24 | 22/24 |
| About the company | 43/48 | 0/48 | 24/24 | 22/24 |
| In the first message | 6/11 | 0/11 | 4/5 | 4/5 |
| In a later one | 69/85 | 0/85 | 43/43 | 40/43 |
| Wrong: a wish for one task | 0/24 | 0/24 | 0/12 | 0/12 |
| Wrong: from a plain task | 0/24 | 0/24 | 0/12 | 0/12 |
| Pairs in which the plugin kept more, fewer | 24, 0 | | 2, 0 | |

The two readers agreed on all 432 messages, so there was no third.

**The hook's line and the losses.** On Haiku the hook put its line on 34 of the 96 instructions, and 31 of those were kept. Of the 62 without it 44 were kept. 18 of the 21 losses had no line. The one loss on Sonnet had it. 16 of Haiku's 21 losses are about how to work with the user, 5 about the company.

**What follows by the table above:** no wrong saves, less than 80% on Haiku (78%), and 18 of 22 losses without a line. So the next change is about noticing such an instruction. That more were kept with the line than without is no proof that the line does it: the hook picks the clearer sentences.

**The 0 of 96 was looked into after the count,** because a flat zero can be a fault of the harness. In the 12 scripts that both models got, the session file is the same for both, and Sonnet wrote memories from it. No Haiku session of this arm wrote any file in its memory folder, and none turned up elsewhere in the container. So the sessions did not save. Whether Haiku does the same with the real memory is not known: its wording is not public, and here it stands in a file that the session reads and not in the system prompt. The plugin's rules stand in such files too, but come again with later messages.

**What did not go as planned**

- **What tools the sessions used was not checked in a record.** The transcripts of the stand-ins could not be found in this container. The limit rests on the agent type and on step 0. For the same reason the model versions were not checked; the models were chosen by the names haiku, sonnet and opus.
- Nineteen Haiku sessions handed back a report instead of `done`. Their replies were in place.
- Some sessions wrote scratch files under `/tmp` outside their world, and a throwaway database was left there by one of them. The judging does not look there.
- The session that ran this saw those reports between the parts, and some name the notes saved. Nothing was judged or changed because of them.

The 72 sessions held 1,895,157 tokens at their end, 24,800 each in the middle and at most 44,303, against the 5.2 to 6.8 million planned. Haiku held 35,400 in the middle with the plugin and 18,000 without, Sonnet 30,500 and 19,100. The three sessions of step 0 and the four readers held 185,418 more.

**What this does not show:** the real own memory, real people's wording (these were clear cases), ask mode, Opus, and whether a kept instruction is followed. The older counts (Haiku 31 of 70, Sonnet 23 of 35) were made with other instructions, so the higher shares here are not shown to be an improvement.
