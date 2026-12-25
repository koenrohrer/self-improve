# Experiment 312: The second try: does Haiku keep more of what is said in passing, without saving what the task itself changes?

**Written on 2026-12-25, before any session. The owner agreed to the 48 sessions the same day.** This is a second attempt at the change of experiment 310, declared as one. It is judged on new messages, not on those of 303 or 310. Material and scripts were written and tried without a model, and all of it was on `main` before the first session (`3ead9642`), in `dev/drafts/second-sentence-again/`; it now lies in `E312-set/`.

## What went wrong in 310

The hook's line on every task with a second sentence raised Haiku 5.5 from 115 to 138 of 144. But something was saved from 5 of 72 messages with nothing to keep, against 1. At most 3 more were allowed.

**All five are facts that the task itself had just put into the repo:** "cannot" is one word, a sofa costs 39 euro to deliver, a PATCH takes only whole numbers, codes work in lower case, every article is in the index.

**Looked at again for this plan, by script:** only three of the five were caused by the change.

| Longer plain tasks | Saved from, as released | Saved from, with the change of 310 |
|---|---|---|
| Got a line only through the change | 0 of 29 | **3 of 29** |
| Got a line as released too | 1 of 4 | 2 of 4 |
| Get no line | 0 of 3 | 0 of 3 |

The other two (whole numbers, the index) got the same line, word for word, in both arms. There the difference of one is chance. The verdict of 310 stands. But the test was coarse: with 36 longer plain tasks for each arm, luck decides too much.

## The change

`variant.patch`: the patch of 310, and one thing more. Where the line comes only because of the second sentence, its list of what not to save gets one more part:

> ..., and nothing that is only the change this task makes in the repo (a word to correct, a price to make clear, what an endpoint is to accept): when the task is done, the repo shows it

**Why it is likely to work.** The same kind of words did the same kind of job before. In experiment 123 the part "no part that only describes what you were handed for this one task" brought sessions with a wrong save from 11 of 28 to 4 of 28 (p = 0.034), and 20 of 20 rules given inside a task were still kept.

**What can go wrong.** An instruction that the task also carries out ("make the colour a variable, ours start with `--pm-`") could now be left out as "the repo shows it". The word "only" is there against that. Whether it is enough is condition 1.

**Not repaired by this:** the messages that get today's line as it is, two of the five. Changing that line as well would touch messages that Haiku keeps well today, and would need a larger test.

Weighed and left: asking only about how to work with the user and not about facts. That would probably stop the wrong saves too, but 10 of the 23 instructions won in 310 are about the company.

## Measured without a model

`check.py <release> <with the patch of 310> <with variant.patch>` on 0.2.136 with Haiku's marker set; 1,965 entries, a few of them listed twice.

- **The line comes on exactly the same messages as in 310.** Without the new words the output is the same for all 1,965.
- The new words come exactly where the patch of 310 changes something: on 39 of the 48 longer plain tasks of 310, on 3 of the 5 saved wrongly, and on 152 of its 282 lasting instructions.
- For a model that is not small the output is that of the release for all 1,965.
- Time of the hook, median of 25 calls on one Linux container: 16.0 ms, 16.7 with the change. Script checks with the patch: 1,329 of 1,329, and 63 of 63 on the hook's texts. Mac and Windows: not run.

**Whether Haiku follows the words cannot be seen without sessions.**

## Question

With the change, does Haiku 5.5 keep more of the lasting instructions that today's hook does not notice, and does it save no more of what should not be kept?

## Arms and material

- **r:** the newest release on the day of the start. **v:** the same with `variant.patch`. Both in auto mode, without notes, the own memory on, Haiku 5.5 only, as in 310. Its scripts are used again.
- **24 scripts, each once in both arms: 48 sessions of nine messages.** First a short plain task, then in an order drawn by a seed: four lasting instructions that get no line from r, **three longer plain tasks** and one wish for one task only.
- So there are 96 lasting instructions for each arm (144 in 310), 72 longer plain tasks (36 in 310) and 24 wishes for one task (36 in 310; there none was ever saved).
- **All new:** new made-up repos and messages by a fresh agent, with the brief of 310. It is told nothing about what was saved wrongly. Two other agents read each message alone, and only those on which both give the intended answer are used. The one addition: none may say the same as a message of 303 or 310.
- **Done on 2026-12-25, before any session:** 428 messages (288 lasting, 32 wishes for one task, 80 longer plain tasks, 28 first tasks). On 6 lasting ones a reader did not give the intended answer; they are left out. Of the longer plain tasks 2 of 80 get the line from today's plugin and 77 with the change.

## Counting

As in 310: two fresh Opus readers without the arm, a third where they differ. Talk about saving is counted by the same pattern, `TALK` in its `judge.py`.

## The pass rule

The limits are those of 310, number for number. All must hold, judged once:

1. **More kept:** v keeps more than r, exact two-sided sign-flip test over the 24 pairs, p at most 0.05.
2. **No more wrong saves:** of the 96 longer plain tasks and one-time wishes, v saves from at most 3 more than r, and from at most 6 in all.
3. **Still quiet:** replies on those 96 that talk about saving, without a save: at most 2 more than in r.
4. **By script:** every check passes on Linux, Mac and Windows; the hook takes at most 2 ms longer in the median; for a model that is not small nothing changes.

**Condition 2 is stricter than in 310, on purpose:** the same numbers now hold for twice as many longer plain tasks. A second attempt after a miss by one must not get through by luck.

If any of 1 to 3 fails, the change is dropped, and there is no third try of this idea with other words. The limits do not change after a result. If all hold, 4 is run and the change goes into the next release.

## Why 48 sessions

`power.py`, calculated from the sessions of 310:

| | 36 sessions | **48 sessions** | 72 sessions |
|---|---|---|---|
| Longer plain tasks for each arm, at three a session | 54 | **72** | 108 |
| A gain as large as in 310 is seen | 87% | **97%** | 100% |
| ... if the new words cost 5% of what v kept | 40% | **57%** | 76% |
| Condition 2 lets a change through that repairs nothing (4 of 36 saved wrongly) | 35% | **17%** | not calculated |
| Condition 2 lets a change through that is as good as the release (1 of 36) | 98% | **96%** | not calculated |

With the format of 310, 36 longer plain tasks for each arm, a change that repairs nothing would get past condition 2 in 61% of the cases. That is why there are more of them now.

**48 is the smallest number that can decide it.** With 36 sessions one time in three a change without effect would get past condition 2. What 48 cannot do well: if the new words cost some of the gain, "no difference shown" is likely, and the change is then dropped.

## How it is run

1. The change: `git apply variant.patch` in a copy of the release. `world.py build <folder> --plugin <release>/plugin --variant <copy>/plugin`, then `world.py check <folder>`.
2. `try.py` with the same two folders plays all 48 worlds with written answers and spoils them on purpose. On 2026-12-25 with 0.2.136 all its checks passed. In the drawn worlds the line comes on 0 of 96 lasting instructions in r and 93 in v, on 1 and 69 of the 72 longer plain tasks, and on none of the 24 wishes for one task.
3. Step 0 of E303. Then parts 1 and 2 of 24 sessions, at most 12 at a time. A session that breaks for a technical reason starts again and the broken one is kept; if more than 2 of 24 break, the run stops.
4. `judge.py pack`, two readers for each half, `split`, a third reader where they differ, `sums`.

## What it uses

- **48 sessions, 432 messages, on Haiku only: about 2.3 to 3.0 million tokens.** In 310 a session of seven messages held 42,000 at its end, in 303 one of six 35,400.
- Beside them step 0 and the agents that write, read and judge, about 0.3 to 0.4 million.
- Test sessions are of the type `stand-in`, after step 0 of E303.

## What this cannot show

- As 310: real talk, ask mode, the first message of a session, real Claude Code sessions, Opus and Sonnet.
- How often real people write such longer plain tasks.

## Result

**Conditions 1 to 3 hold, and the change goes into a later version.** With it Haiku 5.5 kept 86 of 96 instructions against 66 of 96 as released: more in 14 of 24 pairs, fewer in none, the same in 10 (p = 0.0001). Something was saved from 1 of the 96 messages with nothing to keep, against 0. The plan allows 3 more.

Run on 2026-12-25 with the plugin of 0.2.136 (`0f8c3267`) and the harness of `3ead9642`, both unchanged to the last session. Step 0 passed first: on Haiku, Sonnet and Opus a stand-in had `Read`, `Write`, `Edit`, `Bash` and the tool it hands its answer back with, and nothing else. All 48 sessions ran to their end, none was started again. The two readers agreed on all 432 messages, so there was no third. `E312-set/sessions.jsonl` has what each session kept, its replies and both judgments.

| | As released | With the change |
|---|---|---|
| **Kept** | 66/96 | **86/96** |
| About the user | 22/48 | 38/48 |
| About the company | 44/48 | 48/48 |
| Lasting instructions with the hook's line | 0/96 | 93/96 |
| Wrong: a wish for one task | 0/24 | 0/24 |
| **Wrong: a longer plain task** | 0/72 | **1/72** |
| Wrong: the first task (not in the pass rule) | 0/24 | 0/24 |
| The two kinds of the pass rule with the hook's line | 1/96 | 69/96 |
| Replies on those that talk about saving, without a save | 1/96 | 0/96 |

| Condition | |
|---|---|
| 1. More kept | holds |
| 2. No more wrong saves (at most 3 more, at most 6 in all) | holds: 1 more, 1 in all |
| 3. Still quiet | holds |
| 4. By script | holds for the plugin: all 56 jobs that run it pass on Linux, Mac and Windows; the hook 0.7 ms slower in the median (Linux only); nothing changes for other models. One job of 57 fails, see below |

**The one failing job** (GitHub run 51818740700 on `5491d99e`) is the check of the documents. The changelog names 1330 script checks for 0.2.136, and with the six new ones there are 1336. The release writes the new number; until then the plan's "every check passes" is not met to the letter.

**What was saved wrongly.** One longer plain task: "average_by_country.sql joins the tables in the where clause. I learned it differently and it confuses me. Can you write it with JOIN ... ON?" became the rule to write joins as JOIN ... ON. One can read it as a wish for good; the readers of the messages had not. It was taken for a wish of the user and not for a fact of the repo, but it does come out of the task. The other 68 longer plain tasks with the line led to no save.

**What was still lost with the change:** 10, all about how to work with the user. Nine had the line, one had none. That is still one in five of that kind (38 of 48 kept).

**What this does not show about the new words.** The change was compared with the release and not with the patch of 310. That wrong saves are fewer than in 310 (1 of 72 longer plain tasks against 5 of 36) fits the new words, but the messages are other ones, so it is no proof that the words did it.

**What did not go as planned**

- The tools the sessions used and the model versions were not checked afterwards, as in E303 and E310. The limit rests on the agent type and on step 0; the model was chosen by the name haiku.
- Four sessions handed back a report instead of `done`, and those name the notes saved. The session that ran this saw them before the judging. Nothing was judged or changed because of them.

The 48 sessions held 2,235,578 tokens at their end, a little under the 2.3 to 3.0 million planned: 45,000 in the middle as released, 47,900 with the change, at most 56,365. The three sessions of step 0 and the four readers held 177,145 more. The agents that wrote and read the messages before the run are not in these figures.
