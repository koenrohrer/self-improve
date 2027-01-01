# Scoreboard: one number per feature

**Draft of 2026-12-25, for the owner.** Written at 0.2.135 from results already recorded, and brought up to 0.2.136 the same day; nothing was run for that. Experiments 301, 303 and 310, runs it asked for, 309, 311 and 312 were added the same day. E143 means experiment 143, in `evals/analysis/experiments/`.
A value holds for the version beside it, not for today's: most were counted with stand-in sessions on made-up repos, and none with real users. "By script" means that no model took part.

## The board

| Feature | The number: what the user gets | Last value | Version, source | Best tried, and what did not work |
|---|---|---|---|---|
| **Saving notes** | Of lasting instructions given in passing with a task, without a word like "always": how many are kept at once | Haiku 5.5: 75 of 96. Sonnet 5.6: 47 of 48. Opus: not counted | 0.2.136: E303 | A stand-in of the own memory: Haiku 0 of 96, Sonnet 44 of 48 (no difference shown on Sonnet). Older counts with other instructions: Haiku 31 of 70, Sonnet 5.5 23 of 35 (E4, E6, E8). One more sentence helped Haiku then (31 against 22 of 70); two other wordings did nothing (E5). Released in 0.2.138 (E312): the hook's line on every task with a second sentence; of 96 instructions that 0.2.136 does not notice, Haiku kept 86 instead of 66. The number on the left was not counted again since |
| | *Must not get worse:* notes saved where nothing was a rule | 0 of 72 messages; on Haiku with longer plain tasks 1 of 72 | 0.2.136: E303, E310 | 4 of 28 sessions on harder cases (0.2.92, E123), 11 of 28 before that |
| | When Claude found the fix of a failure that its own command had hidden: sessions that save it | Haiku 5.5: **8 of 8**, 0 of 8 before. Sonnet and Opus: not counted | 0.2.146: E385 | Simulated sessions right after the fix. How often real sessions meet the case, and whether a later session uses the note, is not known |
| **Bringing notes back** | With 30 topics and 120 notes, a request that shares no word with its note: is the note followed | 32 of 36 (Haiku 5.5 8 of 12, Sonnet 5.6 12 of 12, Opus 5.6 12 of 12) | 0.2.136: E301 | A stand-in of the own memory: 29 of 36, no difference shown. With no memory 0 of 12 |
| | With sixty topics and 720 notes, without example requests | 4 of 16 (Haiku 0 of 6, Sonnet 2 of 6, Opus 2 of 4) | 0.2.102: E143 | Pinned topics: 16 of 16, but the user has to pin them. Not counted again in this form; the next row has example requests |
| | With sixty topics and 240 notes with example requests, where the hook names nothing | 19 of 24 (Haiku 5.5 4 of 8, Sonnet 5.6 7 of 8, Opus 5.6 8 of 8) | 0.2.136: E316 | With the three nearest topics named: 20 of 24, no difference shown, dropped. Not comparable with the row above: fewer notes, other requests |
| | In an ordinary week, two repos and four sessions: how often something said once is there when it is needed again, without being said again | **71 of 90, under the bar of 83:** Haiku 5.5 20 of 30, Sonnet 5.6 25, Opus 5.6 26 | 0.2.138: E343 (`dev/drafts/ordinary-week/plan.md`) | Worst: a convention said in passing in one repo is missing in the next, 2 of 9. Nine of the 19 misses come from the test itself; with them given back it is 80, still under the bar. No comparison with the own memory: the stand-in did not reach the points the plan asked for |
| | In a week with three sessions in two repos (simulated): how often something said once is there when it is needed again, against a stand-in of the own memory | **277 of 288, 96%, over the bar of 92%:** Haiku 5.5 88 of 96, Sonnet 5.6 95, Opus 5.6 94 | 0.2.142: E380, part 2 (`dev/drafts/readme-numbers/plan.md`) | **Not the 71 of 90 above grown to 96%:** other scripts, and two faults of that test are gone, so the two can't be compared. The own memory alone: 178 of 288 (Haiku 4, Sonnet 83, Opus 91), so 84 of the 99 gained moments are Haiku's. In the same sessions no gain is shown for a fix being right the first time a week later (92 of 144 with the plugin, 78 without, p = 0.11) and none for an outgrown rule being noticed (143 and 144 of 144). The conversations with the plugin were 1.9 times as long at the end. Part 1, 8 other projects: 140 against 91 of 144 |
| | Seven rules said in one repo without saying how far they reach: how many end up in the right repos | 41 of 56 (Sonnet 5.6): company rules followed in the next repo 13 of 24, wishes 8 of 8, rules for one repo right 20 of 24 | 0.2.138: E346 and E348 (`dev/drafts/which-repo/plan.md`) | One line in `~/.claude/CLAUDE.md` without the plugin: 45 of 56, no difference shown. A repair brought 24 of 24 company rules over, but 15 of 24 rules for one repo too, and is not released |
| | In one long session of 24 messages: replies that follow a saved wish, and new files that follow a saved rule needed for the first time early or late | 288 of 288 and 96 of 96, the same in the first and the last six messages (Haiku 5.5, Sonnet 5.6, Opus 5.6) | 0.2.137: E342 (`dev/drafts/long-session/plan.md`) | Nothing to change. Not in the count: "in under ten words", a part of the same wish, was missed in 34 of 96 replies on Haiku, 3 of 96 on Opus, none on Sonnet |
| | *By script:* of 100 requests that share no word with their note, how many bring it up | 60 to 69 with Opus's examples, 66 to 73 with Sonnet's | 0.2.134: E272, E273, E280 | Three more tries missed their bar; that line is closed (row 7) |
| | *By script, with more topics:* of 1,600 such lookups, how many name the right topic | 1,004 with 30 topics, 953 with 60, 884 with 120, 866 with 180 | 0.2.136: E315 | Where nothing is named with 60 topics, the right one is among the three nearest in 438 of 560; giving those three did not help (E316) |
| **Skills** | Of the steps a user added to a routine, how many are done the next time | 22 of 24; with nothing kept 7 of 24 | 0.2.90: E121 | 23 of 24 with the change that became 0.2.91 |
| | Repeated requests that become a skill | **11 of 12**: Haiku 5.5 5 of 6, Sonnet 5.6 6 of 6; Opus not counted again | the repair in 0.2.138: E317 | On other routines, with 0.2.136: 9 of 18, Haiku 2 of 6, Sonnet 1 of 6, Opus 5.6 6 of 6 (E311). In only three of the 12 sessions the repair decided. Without the trial of new skills, with 0.2.136: 16 of 18 (p = 0.014, one-sided). 19 of 19 on each of three models in 0.2.82 (E99), before the trial and on other routines |
| **Secret guard** | Of credentials written the way an assistant notes them, how many are refused | 200 of 205 | 0.2.105: E153 | 169 of 205 before |
| | *Must not get worse:* harmless lines about ids refused | 0 of 241, and 8 of 245 where the id is a UUID | 0.2.105: E153 | |
| | On public code (CredData, held-out half): credentials caught, harmless lines refused | 2,628 of 5,398, and 608 of 19,716 | 0.2.136: E293 | 2,609 and 608 before. Since then a few harmless ids behind forms like `id/uuid` are refused (row 69). Not released: passwords in round brackets (E290), a password behind a login id (row 35) |
| **Ask mode** | Changes to a told line that went through without a yes | 0 of 6,576, 0 of 5,904 and 0 of 6,252, by script; 0 of 108 sessions | 0.2.136: E288, E289, E294; sessions: E286 | 5,754, 2,602 and 1,198 before. These are the cases somebody had thought of: rows 65 to 67 name others that still get through. In 0.2.140 also a `>` into a quoted path with a blank: 0 of 3,100 went through, 2,457 before, and 0 of 3,100 harmless commands more were refused (E362) |
| | *Must not get worse:* agreed changes that were refused | 0 of 2,877, 0 of 3,936 and 0 of 3,456, by script | 0.2.136: E288, E289, E294 | |
| **Notes page** | Does somebody who looks for a note find it there, and change or remove it | *By script, not a person,* 236 notes: with two or three remembered words the note comes on the screen in **105 of 110** searches; when the words may be missing in the note, 29 of 118. With the first words of a request, 240 notes: **53 of 60**, on a phone's screen 42 | 0.2.138: E340; 0.2.139: E341 | 0.2.137: 15 of 110 and 8 of 118. The first try with 360 other notes gave 157 of 167 (33 before) and 50 of 180 (9 before), and one of eight conditions failed, on a search with one word in two forms (E330); the second try leaves such searches out. On top of it, in 0.2.139: the nearest notes when no note has every word (E341), 53 instead of 7 of 60 with the first words of a request, 51 instead of 0 of 60 with the whole question. The price: for something no note covers, three words show notes in 43 of 60 searches, a whole question in 10 of 60. 1,180 edits on the page gave the same files as the commands (0.2.132, E241). Nobody was ever watched using it |
| **Speed** | How long an ordinary request waits for the plugin, median | Owner's Mac: 14 ms, and 30 to 37 ms with 300 remembered requests. GitHub's Windows: 64 and 139 ms | 0.2.132: E244 | 321 ms before, with 300 on that Mac. Worst case, 300 requests all of one kind: about 342 ms on that Mac, 717 on Windows. 0.2.136 changed this on Windows only: 24 to 51 ms less without Git Bash, 1 to 2 ms more with it (E292) |

## Three things the board shows

**1. The large gains were measured against having no memory at all.** Claude Code has a memory of its own, on by default. The runs in this table had it switched off:

| What was tried | With the plugin | With nothing | Version, source |
|---|---|---|---|
| Things said in passing, followed the week after a look back | 6.8 of 7 | 1.6 of 7 | 0.2.90, E118 |
| Conventions of one repo used in the next | 10.5 of 15 | 0.1 of 13 (another pair of repos, E111) | 0.2.88, E115 |
| A colleague using what was shared with the team | 10.5 of 15 | 0 of 15 | 0.2.90, E119 |
| Steps added to a routine, done the next time | 22 of 24 | 7 of 24 | 0.2.90, E121 |

**2. Against that own memory there are five comparisons, the largest in the board above (E380).** In all of them the own memory was played from its documentation, so this is not the real one. The first is E224 (0.2.125, Sonnet 5.6, 40 stand-in sessions each):

| | Own memory | Plugin |
|---|---|---|
| A rule followed in the same repo, without saying it again (**the main count**) | 48 of 48 | 48 of 48 |
| A correction replaces the old rule | 22 of 32 | 32 of 32 |
| "Undo that" takes it back | 27 of 32 | 32 of 32 |
| The rule in another repo | 6 of 16 | 16 of 16 |
| An older value put back days later | 5 of 8 | 8 of 8 |

No difference is shown on the main count. The other rows lean to the plugin, but no test was planned for them. The misses in corrections, undo and the other repo all come from 5 of 8 worlds in which Claude asked a question that the scripted user never answers; a real user would have answered. The last two rows are things the own memory is not built to do.

**The second comparison** (E301, 0.2.136, three models, 36 stand-in sessions each) asked whether one of 120 notes comes back when a request needs it: 32 of 36 with the plugin, 29 of 36 with the own memory. No difference is shown.

**The third** (E303, 0.2.136) asked whether an instruction given in passing is kept. On Haiku 5.5 the plugin kept 75 of 96 and the own memory 0 of 96; on Sonnet 5.6 it was 47 and 44 of 48, no difference shown.

**The fourth** (E309, 0.2.136, Sonnet 5.6, 24 stand-in sessions each) went from one repo to the next and back. The user had answered whatever Claude asked:

| | Own memory | Plugin |
|---|---|---|
| **What was said in one repo, followed in the next (the main count)** | 17 of 32 | 29 of 32 (p = 0.016) |
| the user said "in all our repos" | 16 of 16 | 16 of 16 |
| the user did not say how far it reaches | 1 of 16 | 13 of 16 |
| A correction made there, followed in the first repo | 15 of 16 | 16 of 16, no difference shown |
| Meant for one repo, followed in the other | 0 of 8 | 0 of 8 |

**So a benefit over Claude Code as people have it is shown in two places, with a stand-in for its memory:** Haiku keeps what is said in passing, and on Sonnet rules reach the next repo without the user saying that they should. Somebody who says "in all our repos" does not need the plugin for that. **On Sonnet, somebody with one line in their own `CLAUDE.md` does not clearly gain from it either:** no large difference, 41 of 56 with the plugin and 45 with the line (E346); Haiku was not compared. Corrections: no difference shown. Routines were not compared. The team was not either, and needs no run: the own memory is a folder in one person's home.

**3. Daily use: over the bar in the last test week, under it in the one before.** On 0.2.142 it was 277 of 288, 96% (E380, 16 projects, 144 simulated sessions with the plugin). The older week below is another test, so nobody knows how much of the difference is the plugin's. Both are scripts, not real use. The last full scripted week before this one ran on 0.2.82 to 0.2.84 (E99, E100, E103), on Haiku 5.5, Sonnet 5.5 and Opus 5.5. A fresh one with 60 sessions ran on 0.2.138 on 2026-12-26 (E343, `dev/drafts/ordinary-week/plan.md`): 71 of 90, the bar was 83. It does not show whether daily use became worse, because the scripts and the models are others. The worst place is a convention of the team, said in passing in one repo and needed in the next: 2 of 9, mostly because it was saved for the one repo alone. Four tests of a changed text did not pass (E348, E365, E374, E377), and the owner accepted it as a known limit on 2026-12-29 (row 106 of `dev/IMPROVEMENTS.md`). No password was kept, and nothing meant for one file came back.

## The first three to work on

In this order. Each starts by measuring today's version, with Claude Code's own memory (the stand-in) as a second arm, so that the first run also answers point 1.

1. **Bringing notes back. Measured (E301): 32 of 36, over the bar of 29 that was set before, so nothing is changed and number 2 is next.** What stays open: Haiku misses a third, and with sixty topics half (4 of 8, E316, only requests where the hook names nothing). Naming the three nearest topics did not help and is dropped.
2. **Keeping what is said in passing. Measured (E303): Haiku 75 of 96, Sonnet 47 of 48, no wrong saves.** Haiku is just under the bar of 80%, and 18 of the 22 losses had no line from the hook, so by the rule set before the run the next change is about noticing such an instruction. **Tried (E310), not released:** Haiku kept 138 instead of 115 of 144 that the hook does not notice today, but saved something from 5 instead of 1 of 72 messages with nothing to keep, one more than allowed. Those were facts that the task itself had just put into the repo. **Second try (E312), passed:** with a sentence against that, Haiku kept 86 instead of 66 of 96, and saved something from 1 instead of 0 of 96 with nothing to keep. It is in 0.2.138. What Haiku still loses is all about how to work with the user (10 of 48).
3. **Skills from repeats. Measured (E311): 9 of 18, under the bar of 17; without the trial 16 of 18.** The trial that came with 0.2.132 refuses skills with the right steps, because it compares commands word for word: Claude's co-author lines in the session's commit explain two of the six losses with a right draft, a call that also held a text over several lines two more. The next change is to that comparison (row 76 of `dev/IMPROVEMENTS.md`); a first repair failed one of its checks without a model and stayed out (E314); with sessions it passed, 11 of 12 on Haiku and Sonnet (E317), and is in 0.2.138. In only three sessions the repair decided. On Windows, and on Linux without `bwrap`, no step is tried since 0.2.138 (E323).

**Not now:** the secret guard, ask mode and speed. They have the best values, and most of their open rows are already in work for the next versions. **The notes page** has a value by script, and its search, the weak spot in E330, is better since 0.2.138. Whether people get along with the page still needs a person to watch; the owner is the only one there is (row 21).

## Rules for this page

- A value changes only with a recorded result, and carries its version and source.
- "Best" is the version that is released. A try that failed is named in the last column with its number.
- A new try is judged on cases that were not used to build it, and its plan is on `main` first (`dev/RELEASING.md`).
