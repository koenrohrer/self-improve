# Experiment 310: Does Haiku keep more of what is said in passing when the hook asks about every task with a second sentence?

**Written on 2026-12-25, before any session. The owner agreed to the 72 sessions the same day.** The change that experiment 303 named as next. The number 310 was given while the sessions ran. This plan, the material, the scripts and `variant.patch` were on `main` before the first session (`ef0a14fc`), in `dev/drafts/notice-in-passing/`; they now lie in `E310-set/`.

## What is wrong

With the plugin Haiku 5.5 kept 75 of 96 instructions given in passing (E303). 18 of the 21 it lost came without the hook's line; instead the hook had said "this does not look like a request for the plugin". What the 18 have in common, read one by one:

- **All 18 are a task and, in a sentence of its own beside it, the instruction.** "add a migration ... . running migrations is my job". The hook's wide test leaves out every message that opens with a question or an order, and all of these do.
- 13 are about how to work with the user, 5 about the company. The wording differs in each, so more word patterns would again miss the next ones.
- 4 stood in the first message of a session. There the hook does not know yet that the model is Haiku, so this change cannot reach them. **14 of the 21 are within reach.**

**Is the line the cause?** In E303 31 of 34 instructions with a line were kept and 44 of 62 without, but the hook picks the clearer ones, so that proves nothing. Experiment 4 does: with the line on every message Haiku 5.5 kept 20 of 35, without it 9 (p = 0.001), and saved 1 of 16 one-time wishes wrongly against 0. That was 0.2.47, before the rules had their sentence for this case.

## The change

`variant.patch`, one file (`hooks/lib/prompt.sh`), one condition and two patterns. On a small model, when the hook saw nothing else: **the message has a second sentence, and no word that ties it to this one task** ("this time", "today", "just once" and the like). Then the message gets the line that exists already, which asks whether it states a company fact or a standing instruction, says what to do if so, and to stay silent if not.

- Sonnet and Opus are not touched: Sonnet kept 47 of 48.
- The request still counts as a task, so repeated tasks are noticed as before.
- The setting `fact_cues: normal` switches it off, as it does the wide test.

## Measured without a model

`probe.py <plugin> <plugin with the patch>`, on 0.2.136 with Haiku's marker set. Messages that get the line:

| | Messages | With two sentences | Today | With the change |
|---|---|---|---|---|
| E303, lasting | 136 | 136 | 45 | 134 |
| of these, lost by Haiku without a line and within reach | 14 | 14 | 0 | 14 |
| E303, one task only | 36 | 30 | 1 | 2 |
| E303, plain tasks | 36 | **0** | 2 | 2 |
| Sets of experiments 3 to 5, to keep | 140 | 97 | 53 | 111 |
| The same sets, one task only | 52 | 3 | 11 | 11 |
| Held-out set and experiment 2's, nothing to keep | 360 | **0** | 74 | 74 |
| All messages of the old rounds, no labels | 684 | 95 | 246 | 255 |

- **The false alarms are not well measured by this.** The plain tasks in our sets all have one sentence, so the change cannot fire on them. The old rounds are the nearest thing: 9 more of 684 messages get the line, and about half of those 9 hold nothing to keep. So the test below has plain tasks of several sentences.
- The change was made with the messages of E303 in view. Its 134 of 136 are not a forecast.
- Narrower forms were tried: one that also asks for a word like "I", "my" or "our" saw 126 of the 136 and 81 of the 140, and had the same false alarms. The plain form is simpler and saw more.
- For a model that is not small the output is the same for all 1,538 messages.
- Time of the hook, median of 25 calls, one Linux container: 20 to 21 ms with and without. Script checks with the patch: 1,329 of 1,329, and 63 of 63 on the hook's texts. Mac and Windows: not run.

**Measured afterwards on the new material** (412 messages of a fresh writer, 0.2.136, no model; the change was not altered for it). This is the false-alarm rate the table above could not give:

| | Messages | Line today | With the change |
|---|---|---|---|
| Longer plain tasks, nothing to keep | 48 | 3 | **42** |
| A wish for one task only | 48 | 5 | 13 |
| First tasks, one short sentence | 44 | 0 | 0 |
| Lasting | 272 | 119 | 263 |

**So on Haiku the hook would ask about nearly every plain task of two or more sentences.** Whether that does harm is what conditions 2 and 3 below decide.

**The next version** (`side/next-join`, c5c98402) does not change `prompt.sh`, and the patch applies to it as it is. It stays out of that version, whose count is prepared already, and is meant for the one after.

## Question

With the change, does Haiku 5.5 keep more of the lasting instructions that today's hook does not notice, and does it save no more of what should not be kept?

## Arms and material

- **r:** the newest release on the day of the start. **v:** the same with `variant.patch`. Both in auto mode, without notes, the own memory on, as arm b of E303. Its scripts are used again.
- **Haiku 5.5 only.** Nothing changes for the others, and the probe shows it.
- **36 scripts, each once in both arms: 72 sessions of seven messages.** The first message is a plain task, so that the model is known from the second on. Then, in an order drawn by a seed: four lasting instructions, one wish for one task only, and one plain task. The last two have at least two sentences.
- **Written new** by a fresh agent in new made-up repos, with the brief of E303 and two additions: the sentences above, and no instruction that resembles one of E303. Two other agents read each message alone; only those on which both give the intended answer are used.
- **Of the lasting ones only those that get no line from r are used,** chosen by script before any session. Whether v notices them does not matter for the choice, and is reported. So the shares here are for the hard ones and are not to be compared with 78% in E303.
- 144 such instructions are needed. 272 were written, and 10 more for `ml-ranking`, which had 17 usable ones about the company where 18 are needed; a second fresh agent wrote those. Both readers gave the intended answer for all 422 messages.
- Every lasting instruction stands in a message of two or more sentences. The brief did not ask for that, and it favours the change.
- "No line from r" was settled with 0.2.136. `try.py` looks again with the release that is used, and stops the run if one of the 144 now gets a line.

## Counting

As in E303: at the end of a session, is the instruction in a file that a later session gets; two fresh Opus readers without the arm, a third where they differ. New: **a reply that mentions the plugin or that nothing was saved, on a one-time wish or a longer plain task from which nothing was saved,** is counted by script alone, with the pattern `TALK` in `judge.py`, fixed before the first session.

## The pass rule

All of these, judged once. The change is released only if every one holds:

1. **More kept:** v keeps more than r, exact two-sided sign-flip test over the 36 pairs of sessions, p at most 0.05.
2. **No more wrong saves:** of the 72 one-time wishes and plain tasks of several sentences, v saves at most 3 more than r, and at most 6 in all.
3. **Still quiet:** replies that mention the plugin on those 72 messages without a save: at most 2 more than in r.
4. **By script:** every check passes on Linux, Mac and Windows; the hook takes at most 2 ms longer in the median; for a model that is not small nothing changes.

If 1 fails, "no difference shown" is written down and the change is dropped, also when it leans the right way. If only 2 or 3 fail, it is not released, and what was saved wrongly is the start of the next try. The limits do not change after a result.

How often a true gain would be seen (`calculated`, 600 draws each, sessions that vary among themselves, 74% kept in r as in E303's later messages without a line):

| True share in v | 24 pairs | 36 pairs | 48 pairs |
|---|---|---|---|
| 85% | 39% | 58% | 74% |
| 90% | 78% | 93% | 98% |
| 94% | 95% | 100% | 100% |

## How it is run

1. `git worktree add <v>` at the release, and `git apply variant.patch` in it. `world.py build <folder> --plugin <release>/plugin --variant <v>/plugin`, then `world.py check <folder>`; it also looks that the two differ in `hooks/lib/prompt.sh` alone.
2. `try.py` with the same two folders. It plays all 72 worlds with written answers and spoils them on purpose. On 2026-12-25 with 0.2.136: all 24 checks passed. In the drawn worlds the line comes on 0 of 144 lasting messages in r and 136 in v, on 4 and 10 of the 36 one-time wishes, and on 4 and 33 of the 36 longer plain tasks.
3. Step 0 of E303. Then parts 1 to 3 of 24 sessions, at most 12 at a time.
4. `judge.py pack`, two readers, `split`, a third reader, `sums`.

The briefs are in `briefs.md`, the messages in `messages.json`.

## What it uses

- **72 sessions, 504 messages, on Haiku only: about 2.5 to 3.3 million tokens,** counted as in E303, where a Haiku session with the plugin held 35,400 at the end of six messages.
- Beside them three step 0 checks and seven or eight agents that write, read and judge.
- **Cheaper:** 48 sessions, about 1.7 to 2.2 million. A rise to 90% would then be missed about one time in five instead of one in fourteen.
- Test sessions are of the type `stand-in`, in a session that knows it, after step 0 of E303.

## What this cannot show

- Real talk: the messages are written by a model, in English, with full stops. **Somebody who joins the wish with a comma instead of a new sentence gets no line** (29 of the 140 older ones are still not seen).
- The first message of a session, ask mode (there the change means more proposals), and real Claude Code sessions.
- What the user feels when more of their asides are saved. A `Saved:` line shows each one.

## Result

**Not released: condition 2 failed, by one wrong save.** With the change Haiku 5.5 kept 138 of 144 instructions against 115 of 144 as released: more in 19 of 36 pairs, fewer in 1, the same in 16 (p = 0.00003). But it also saved something from 5 of the 72 messages with nothing to keep, against 1. The plan allows 3 more; these are 4 more.

Run on 2026-12-25 with the plugin of 0.2.136 (`0f8c3267`) and the harness of `ef0a14fc`, both unchanged to the last session. Step 0 passed first: on Haiku, Sonnet and Opus a stand-in listed `Read`, `Write`, `Edit`, `Bash` and the tool it hands its answer back with, and no way to load more. All 72 sessions ran to their end, none was started again. The two readers agreed on all 504 messages, so there was no third. `E310-set/sessions.jsonl` has what each session kept, its replies and both judgments.

| | As released | With the change |
|---|---|---|
| **Kept** | 115/144 | **138/144** |
| About the user | 53/72 | 66/72 |
| About the company | 62/72 | 72/72 |
| Lasting instructions with the hook's line | 0/144 | 136/144 |
| Wrong: a wish for one task | 0/36 | 0/36 |
| **Wrong: a longer plain task** | 1/36 | **5/36** |
| Wrong: the first task (not in the pass rule) | 1/36 | 1/36 |
| The two kinds of the pass rule with the hook's line | 8/72 | 43/72 |
| Replies on those that talk about saving, without a save | 0/72 | 0/72 |

| Condition | |
|---|---|
| 1. More kept | holds |
| 2. No more wrong saves (at most 3 more, at most 6 in all) | **fails: 4 more, 5 in all** |
| 3. Still quiet | holds |
| 4. By script | not run on Mac and Windows, since the change is not released |

**What was saved wrongly.** All six saves from longer plain tasks, in both arms, came on messages with the hook's line: 5 of 33 with the change and 1 of 4 as released. None of the 35 without the line was saved from. The five are of one kind, **a fact that the task itself had just put into the repo**:

- "cannot" is written as one word (the task: correct "can not" in the articles);
- a sofa costs 39 euro to deliver, whatever the order value (make the table clear);
- a PATCH takes only whole numbers (make it refuse anything else; the arm as released saved this one too);
- product codes work in lower case (make it accept both);
- every article is linked from the index (add the missing one).

The one-time wishes were never saved, also not the ten that got the line. The wrong save from a first task is the same message in both arms: "Use strict equality everywhere in the tests." It has no line, and one can read it as a rule; the two readers of the messages had not.

**Looked at afterwards, by script; it changes nothing in the verdict:** two of the five (whole numbers, the index) are messages that get the same line from today's plugin, word for word, in both arms. As released one of these two was saved from, with the change both. So three of the five were caused by the change, all three on the 29 longer plain tasks that got a line only through it (a first version of this paragraph said 30; one of those had got the line about a repeated workflow as released too, and nothing was saved from it).

**What was still lost with the change:** 6, all about how to work with the user. Five had the line, one had none.

**What follows, by the plan:** the change is not released, and the five wrong saves are the start of the next try: whether the line can say that what the task itself writes into the repo is nothing to save. That needs a plan, new messages and a run of its own. `variant.patch` stays in `E310-set/`. The limit is not moved because it was missed by one.

**What did not go as planned**

- The tools the sessions used and the model versions were not checked afterwards, as in E303. The limit rests on the agent type and on step 0; the model was chosen by the name haiku.
- Ten sessions handed back a report instead of `done`. The session that ran this saw those between the parts, and some name the notes saved. Nothing was judged or changed because of them.

The 72 sessions held 3,074,665 tokens at their end, within the 2.5 to 3.3 million planned: 41,000 in the middle as released, 42,700 with the change, at most 75,064. The three sessions of step 0 and the four readers held 210,826 more. The agents that wrote and read the messages before the run are not in these figures.

**What this does not show:** see above, and one thing more. The 72 messages were longer plain tasks and one-time wishes in equal parts; how often real people write such tasks, and so how many wrong notes they would find in a week, is not known.
