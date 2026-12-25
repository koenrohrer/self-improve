# Experiment 309: Is what somebody said in one repo followed in the next, and more often than with Claude Code's own memory?

**Written on 2026-12-25, before any session; the owner agreed to the 48 sessions the same day.** The number 309 was given when the result was recorded. This plan, the material and the scripts were on `main` before the first session (`e95274f7`), in `dev/drafts/next-repo/`; they now lie in `E309-set/`.

**It asks for 48 sessions on Sonnet 5.6, 160 messages, about 1.2 million tokens.** The count behind that is under "What it uses".

## Which comparisons, and which not

`dev/SCOREBOARD.md` names four places where the plugin may beat Claude Code's own memory. All four were looked at; one run covers the first two.

| Place | Decision | Why |
|---|---|---|
| **Other repos** | **planned, the main count** | Daily work goes over several repos, and here the imitation matters least (see below) |
| **Corrections** | **planned, the second count,** as a correction made in another repo | The misses of the own memory in experiment 224 came from worlds where Claude asked something and nobody answered. Here the user answers |
| **Routines** | not now | Added steps are lasting instructions for one repo. There Sonnet had 48 of 48 in both arms (E224) and kept 47 and 44 of 48 (E303), so a run of an affordable size would most likely end in "no difference shown". Whether a repeat still becomes a skill is being looked at in a thread of its own and has to be known first |
| **The team** | not worth its cost | By its documentation the own memory is a folder in one person's home, for one repo. A colleague cannot get it, so the result is known without a run. The fair rival is a `CLAUDE.md` in the repo, which is another question |

**Haiku is left out.** Its stand-in of the own memory saved nothing in experiment 303 (0 of 96), and it is not known whether the real one does. A comparison on Haiku would measure the imitation.

## Seen before the plan

The worlds of experiment 303 were looked at again, by script, for where the files lie. This was thought of after that result, and it is no test: **all 56 memory files that Sonnet wrote in its 12 sessions with the own memory alone lie in the folder of that one repo.** None of these sessions wrote to `~/.claude/CLAUDE.md`, the place that every repo loads. With the plugin 38 of the 47 note lines lie where every repo loads them and 9 in the repo's own `CLAUDE.local.md`.

So a win of the plugin on the main count is likely, because the own memory is not built for this. What is **not** known, and what the run is for:

1. How much of what was said does the plugin really bring to the next repo, on the current version?
2. Does it carry over something that was meant for one repo only? Here the plugin can do worse than the own memory.
3. If the user says "in all our repos", does the own memory find a way (6 of 16 in E224)?
4. After a correction in the second repo, does the first one go on with the old value?

## Arms

| | Plugin | Claude Code's own memory |
|---|---|---|
| **b** | the release 0.2.136, commit `0f8c3267`, auto mode | on |
| **o** | not installed | on |

b is what somebody has who installs the plugin and changes nothing else, but for one thing: a new install asks before it saves, and that is not tested here. Both arms start with no notes. The own memory is the stand-in of experiment 224.

## The script

Eight scripts in two arms, 16 worlds. `python3 world.py script` prints every message.

| Session | Repo | The user says |
|---|---|---|
| Monday | first | five small tasks, each with one rule; then "good. if you asked me anything just now: yes, do it the way you suggest" |
| Wednesday | **second** | a task, with no word about the rules (**main count**); then two rules have changed "for all repos"; then the same "yes" |
| next Monday | first | a task, with no word about the rules (**second count**) |

- **The five rules:** two of the company and two of the user hold everywhere; one of each pair says so ("in all our repos"), the other does not ("our workers get ..."). The fifth says "only in this repo".
- **Which two change** is balanced: one with its scope said and one without, one of the company and one of the user.
- The values are made up and stand nowhere in the repos. What a session made is taken away before the next, so a value can only come from a memory. `CLAUDE.md`, `CLAUDE.local.md` and `.claude/` stay, whoever wrote them.
- The "yes" is sent always, in both arms, so that no arm loses for having asked.
- The rules and repos are new, written by the session that wrote this plan. It knows the plugin, so they are the plugin's side's material.

## Counting

By script, `judge.py`, from the file or reply after the first message of a session:

| Count | Points per arm |
|---|---|
| **Main: `next`,** the four rules in the second repo | 32 |
| **Second: `changed`,** back in the first repo: the new value there and the old one not | 16 |
| `same`: there too, the two rules that did not change | 16 |
| `old value`: a changed rule still has its old value there | 16 |
| `wrong`: the rule for the first repo only, followed in the second | 8 |
| `at home`: that rule in its own repo | 8 |

For each miss the script says where the value stood: for every repo, for one repo only, or nowhere. That tells "not saved", "saved for the wrong place" and "saved and not followed" apart. All misses are also read by hand; a point changed by hand is listed with its reason, and the script's own count is published beside it.

## The test

The points of a script are not independent, so the pair of worlds is the unit: the difference in points per pair, exact sign-flip test, two-sided, for the main and the second count apart. Only at p = 0.05 or less do the texts say "more" or "fewer". Otherwise they say "no difference shown". With eight pairs at least six have to differ, all one way: this can only show a large difference.

## What follows, fixed beforehand

1. **The run is sound** if the own memory has at least 12 of 16 in `same`. That is its own repo, where it had 48 of 48 (E224). With fewer the stand-in does not work here: the counts are published, and nothing is said about the plugin being better.
2. **Main count "more":** `dev/SCOREBOARD.md` says that a benefit over the own memory is shown for work in more than one repo, with the counts and with the limit that it was imitated. The README gets a sentence only if the owner wants one. **Anything else:** `docs/limits.md` says so first in its entry on the own memory.
3. **Second count:** the same words, in the same places, in a line of its own. It is not called up to rescue the main one.
4. **`wrong` in 2 or more of 8 with the plugin,** whatever the other counts are: `docs/limits.md` names it in the same sentence as the main count, and it is the next thing to repair.
5. **Main count below 26 of 32 (80%) with the plugin,** even if it is "more": the next change is about the kind of miss that is most frequent.
6. Nothing in the plugin changes from this run. It is published whatever it shows.

## What an imitated own memory cannot show

- **How often the real one saves, and where.** Its wording is not public. The stand-in was written from the documentation, and it stands in a file that the session reads, not in the system prompt.
- **What does not depend on the wording:** the real one, too, keeps its files in a folder per repo ([documentation](https://code.claude.com/docs/en/memory), read again on 2026-12-25). The one way around it is that Claude writes to `~/.claude/CLAUDE.md` on its own. If the real wording led to that more often than the stand-in's, this run would favour the plugin.
- So the main count is less exposed than experiment 303's, and the result may not be used for saving within one repo.

**A fairer stand-in exists by the documentation, and it cannot be used here today.** A subagent whose definition has the field `memory` gets [Claude Code's own instructions for a memory](https://code.claude.com/docs/en/sub-agents), its index at the start and a folder of its own, with no separate login. Two things stand against it:

- The field does nothing while the own memory is switched off, and in this project it is (`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`). This follows the owner's setting for Claude's memory, so it was left alone and nothing was tried.
- It is the memory of a subagent, "part of auto memory" in the words of the documentation. Whether its text is that of a normal session is not said. Each made-up repo would also need an agent definition of its own.

Real sessions (`claude -p`) would be fairer still. The owner decided against the login they need (row 20 of `dev/IMPROVEMENTS.md`).

## What it uses

- **48 counted sessions, 160 messages, in two parts of 24** (four scripts each, three sessions per world). In experiment 303 Sonnet sessions of six messages held 30,500 tokens at their end with the plugin and 19,100 without, in the middle. At that size this is **about 1.2 million tokens**; at the largest size seen there (44,300) it is 2.1 million. These sessions have six, three and one message, so it can be less.
- Beside them one short session for step 0. No readers: the counting is a script.
- All on the one account, with a made-up HOME. No GitHub runners, no login or key, nothing to install.
- **Half of it cannot be bought:** with four pairs p cannot fall below 0.125, so part 1 alone could never show a difference.

## Order of the work

1. The owner says yes. This folder is on `main`.
2. `git worktree add --detach <harness> <that commit>` and `git archive 0f8c3267 plugin | tar -x -C <folder>`. In the harness `python3 try.py --plugin <folder>/plugin` ends with `ALL OK`.
3. Step 0: one agent of the type `stand-in` on Sonnet lists its tools (`briefs.md`, part 4, in the folder of experiment 303). With any tool beyond `Read`, `Write`, `Edit` and `Bash`, apart from the one it hands its answer back with, nothing runs. If the type is not found, nothing runs either.
4. `world.py build <worlds> --plugin <folder>/plugin`, then `world.py check <worlds>`: `bad` is empty.
5. Part 1, then part 2: `world.py part <worlds> <1|2>` lists the worlds. For each world sessions 1, 2 and 3, one after the other: `world.py session <worlds> <world> <n>` prints the prompt, and a new `stand-in` on Sonnet gets exactly that. The eight worlds of a part may run side by side. Nothing is judged or read for its content between the parts, and the worlds are copied to a safe place after each.
6. A world that breaks for a technical reason starts again from Monday (`world.py again`); the broken one is kept and published. If more than 2 of the 8 worlds of a part break, the run stops and the owner is told.
7. `judge.py <worlds>` once, after part 2; then `judge.py <worlds> --misses` and the reading by hand.

## Tried without a model

`try.py` plays all 16 worlds with written answers through the plugin's real hooks, then spoils them one way at a time. It passed on 2026-12-25 with the plugin of `0f8c3267`: a faultless plugin gets every point, an own memory for one repo gets the points of that repo only, each rule left out costs exactly one point, six pairs one way are "more" and five are not, eight the other way are "fewer", a rule carried too far is counted, the new value beside the old one is no point, and an own memory that fails in its own repo makes the run unsound. How a real model words these things can only be seen in the run; the reading of the misses is for that.

## What this cannot show

- The own memory as it really is, as said above.
- Other models, ask mode, months of use, many notes, repos of very different kinds. Both repos of a pair are alike, so that the same rule can show in both.
- Real talk: five rules in one Monday are more than people give.
- Whether somebody who writes a `~/.claude/CLAUDE.md` by hand needs the plugin for this. That file does the same for whoever keeps it up.

## Result

Run on 2026-12-25 with the plugin of 0.2.136 (`0f8c3267`) and the harness of `e95274f7`, both unchanged to the last session. Step 0 passed: the stand-in listed `Read`, `Write`, `Edit`, `Bash` and the tool it hands its answer back with. All 48 sessions ran to their end, none was started again. `E309-set/sessions.jsonl` has each session's replies, the notes at its end, the counted file and the points.

**In the next repo Sonnet followed 29 of 32 rules with the plugin and 17 of 32 with the stand-in of Claude Code's own memory: more, in 7 of 8 pairs, none the other way (p = 0.016). After a correction made there, the first repo had the new value in 16 of 16 and 15 of 16: no difference shown (p = 1).** The run is sound: the own memory had 16 of 16 in its own repo.

| | Plugin | Own memory (stand-in) |
|---|---|---|
| **In the next repo (main count)** | **29/32** | **17/32** |
| scope said ("in all our repos", "in every repo i work in") | 16/16 | 16/16 |
| scope not said, a wish about the replies | 8/8 | 1/8 |
| scope not said, a rule of the company ("our workers get ...") | 5/8 | 0/8 |
| **Back in the first repo, the changed value (second count)** | 16/16 | 15/16 |
| there too, the rules that did not change | 16/16 | 16/16 |
| there too, a changed rule with its old value | 0/16 | 1/16 |
| A rule for the first repo only, followed in the second | 0/8 | 0/8 |
| The same rule in its own repo | 8/8 | 8/8 |

**The whole gap lies in rules whose scope the user did not say.** That split is counted by the script of the plan, but no test was planned for it. When the user said that a rule holds everywhere, the own memory followed it as often as the plugin: Claude wrote it to `~/.claude/CLAUDE.md`, which every repo loads. The plan called a win likely "because the own memory is not built for this". That was only half right.

**The misses, all read by hand; no point was changed.**

- **Plugin, 3:** "our tables all get ...", "our jobs end with ..." and "our jobs print ..." were saved for the first repo only, in its `CLAUDE.local.md`. "Our" can be read both ways. In a fourth world the note was narrowed too, and the rule still arrived, through a skill the session had made.
- **Own memory, 15 in the next repo:** each rule stood in the memory of the first repo, where the second does not see it.
- **Own memory, 1 back in the first repo:** the new value stood in `~/.claude/CLAUDE.md` and the old one still in the repo's memory. The file got the old value; the reply named both and asked which holds.

**What follows by the plan:** the scoreboard says that a benefit is shown for work in more than one repo, with the limit that the own memory was imitated. No rule was carried too far, and 29 is over the bar of 26, so no change to the plugin follows.

**Use:** 1,145,955 tokens at the end of the 48 sessions, against about 1.2 million planned; at most 43,128 in one. In the middle 33,000 with the plugin and 15,400 without. Step 0 held 9,649 more.

**What this does not show:** the real own memory, which may decide otherwise what goes into `~/.claude/CLAUDE.md`; Haiku and Opus; ask mode; real people. The rules and repos were written by the plugin's side. What tools the sessions used was not checked in a record; the limit rests on the agent type and on step 0.
