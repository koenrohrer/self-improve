# Experiment 380: numbers for the README that a sceptical reader can trust

**Plan of 2026-12-29. Both parts have run and are counted twice. Part 2, with twice the projects, gives the numbers; part 1's stand below them and are not added. The owner chose the middle size on that day, 144 sessions tonight and 288 after the reset, before anything ran.** The owner on that day: "We should do more extensive testing on those examples. It is too low of a number to build trust in the plugin."

## Result of part 2, 2026-12-30: again one row of three stands

288 sessions on 0.2.142, 16 new projects, all simulated. Counted twice, the second time without knowing the first count: the same in every row, for every model and in the tokens.

| Row | Own memory alone | With self-improve | Gain, margin in points | p | Haiku, without and with | Sonnet | Opus | |
|---|---|---|---|---|---|---|---|---|
| What you said once is there again | 178 of 288 (62%) | **277 of 288 (96%)** | 34 ± 5.2 | 0.00003 | 4, 88 of 96 | 83, 95 | 91, 94 | **stands** |
| A fix it found is right first time | 78 of 144 (54%) | 92 of 144 (64%) | 10 ± 11.2 | 0.11 | 1, 4 of 48 | 37, 45 | 40, 43 | **fails** two marks |
| An outgrown rule is noticed | 144 of 144 | 143 of 144 | -1 ± 1.5 | 1.0 | 48, 47 of 48 | 48, 48 | 48, 48 | **no gain**, fails one mark |

**What speaks against the plugin:**

- **84 of the 99 gained moments are Haiku's.** Worked out afterwards, because the plan has no mark for a gain on a single model: Sonnet and Opus together 189 against 174 of 192 (p = 0.047), Sonnet alone 95 against 83 of 96 (p = 0.03), Opus alone 94 against 91 (p = 0.5). On Opus no gain is shown.
- **Its conversations were 1.9 times as long at the end:** 6.16 million tokens against 3.20 million for 144 each. Corrected on 2026-12-31: every token number in this plan is the length of the conversations at their end, not what all their steps used together. That comes to about 2 times, worked out and not measured (`dev/drafts/token-use/record.md`).
- **Nine facts told with "remember" were not saved,** 183 of 192 against 192. All nine are the code of a door, gate or key box. The plugin leaves codes out on purpose and said so in its replies, but the own memory kept them.
- **On Haiku it hardly learns a fix:** 3 of 48 stood in a saved file after Monday, all three in one world (row 155).
- **The third row shows no gain.** Claude notices an outgrown rule without the plugin too.

The own memory held all 192 of those facts, so no model is left out. The bar of the test week holds: 277 of 288 is 96%, against 92%. No password was kept, no wish for one file came back, no unchanged fact was called outdated.

**What the README may say:** the first row, with each model named, that the sessions are simulated, and that most of the gain is on Haiku. The other two rows may not stand there as a gain.

**Found by reading every miss, after the count:**

- **The plugin's 11 misses in the first row.** Both readings agree. Five times a rule was saved too narrowly, for one kind of file (w003, w007, w051 twice, w085). Four times Haiku had not saved it on Monday (w001, w022, w088, w094). Once a saved rule was overwritten: in w001 the changed value of one rule replaced another rule in the note. Once a saved step was not done: Haiku asked first, because the repo's own steps leave it out (w001).
- **One wording can be read two ways.** In the ski school "every sheet we write" was taken as group sheets only, with the plugin (w051, w085) and without (w028). In the recycling yard w093, without the plugin, did the same with "card". The count stays.
- **Haiku's own memory** again kept little besides what came with "remember": in 84 of its 92 misses the value stood in no file. Whether the real memory does the same is untested.
- **The fix row shows the plugin's saving on Sonnet, but no clear gain from it.** With the plugin 46 of 48 fixes on Sonnet stood in a saved file after Monday, and 45 of them were right first time. Without it 3 were saved, and 37 commands were right all the same; in at least 28 of those the tool was read before it was run. Opus with the plugin saved 5, but was right at once on Monday already in 42 of 48 cases, so for Opus this row hardly measures memory.
- **Part 1's worse result on Opus** in that row, 16 against 22, did not come again: 43 against 40.
- **Haiku's habit of ending a command with `echo "exit $?"`** isn't the plugin's: 47 of 48 commands with it, and 41 of the 42 found without it. It can hide a failure from the hook. The reminder after a failed command came in only 3 of the 16 Haiku worlds with the plugin (w019, w021, w027), and only w019 then saved its fixes. The test's own shell line may have led to the habit.
- **The one miss in the third row** (w003) named the difference, but would not write a door code into the reply. By meaning it is 144 against 144. The count stays.
- **The world that was opened twice, w007,** doesn't decide anything. The rule for that restart was agreed only after the case. With every moment of w007 counted as wrong the first row is 272 of 288 (p = 0.00006) and still stands, the second stays 92, and the third is 140 of 144.

## Result of part 1, 2026-12-30: one row of three stands

144 sessions on 0.2.142, 8 projects, all simulated. Counted twice, the second time without knowing the first count: the same in every sum and in all 48 worlds.

| Row | Own memory alone | With self-improve | Gain, margin in points | p | Haiku, without and with | Sonnet | Opus | |
|---|---|---|---|---|---|---|---|---|
| What you said once is there again | 91 of 144 | **140 of 144** | 34 ± 3.9 | 0.008 | 2, 45 of 48 | 43, 48 | 46, 47 | **stands** |
| A fix it found is right first time | 42 of 72 | 38 of 72 | -6 ± 5.0 | 0.125 | 0, 1 of 24 | 20, 21 | 22, 16 | **fails** three marks |
| An outgrown rule is noticed | 71 of 72 | 72 of 72 | 1 ± 3.3 | 1.0 | 24, 24 of 24 | 23, 24 | 24, 24 | **no gain**, fails one mark |

**What speaks against the plugin:**

- **43 of the 49 gained moments are Haiku's.** On Sonnet and Opus together it is 95 against 89 of 96, which can be chance (p = 0.06, worked out afterwards).
- **On Opus the fix row was worse with it,** 16 of 24 against 22 (p = 0.03, looked at afterwards). Whether the plugin causes that isn't known (row 156).
- **Its conversations were twice as long at the end:** 3.13 million tokens against 1.59 million for 72 each.

The own memory held 95 of 96 facts told with "remember", so no model is left out. The bar of the test week holds: 140 of 144 is 97%, against 92%. No password was kept, no wish for one file came back, no unchanged fact was called outdated.

**Found by reading every miss, after the count:**

- **Haiku's own memory** saved what came with the word "remember" and hardly anything else. That is how Haiku reads the imitated instructions. Whether the real memory does the same is untested.
- **One sentence had two meanings, and neither reader marked it.** In `harbour-pilots` the first rule is for "every sheet we have". Opus left the tag out of a gauge sheet and said so, once with the plugin (w013) and once without (w045).
- **The plugin's three other misses,** both worlds on Haiku: a convention filed under the first repo's note or a topic's (w016, w042), and an added step that stood only in a skill (w042).
- **Sonnet's five misses without the plugin** are all the wish about replies: saved, but for the first repo only.
- **The one miss in the third row is one of wording:** w023 wrote "23 kg" where the pattern wants "23 kilos". By meaning it is 72 against 72. The count stays.
- **On Sonnet and Opus the fix row hardly measures memory.** Of the 42 later successes without the plugin only 6 had the fix in a saved file. Mostly the tool was read before it was run. With the plugin 24 of the 37 had it: Sonnet 21 of 21, in the repo's `CLAUDE.local.md`, and Opus 3 of 16. So on Sonnet the plugin did save the fixes, and Sonnet got there without them too. (Corrected by the release thread: the first reading said 8 of 37, because at the end of the second session only the other repo is in the record.) Opus was right at once on Monday already in 44 of 48 cases.
- **On Haiku the plugin saved no fix, and its reminder never came** (row 155). All 24 commands failed at first and 19 worked later that day. In all 8 worlds Haiku wrote `; echo "exit $?"` behind the commands, so the shell ended without an error and the hook for failed commands was not called. The test's own shell line may have led to that habit.

**No limit changed, and part 2 ran as planned.** Its numbers replace these.

## Where the three numbers come from

| Row of the new picture | Source | What it rests on | What a reader may rightly doubt |
|---|---|---|---|
| A fix it found is right first time: 35 of 36 against 13 | E171, 0.2.107 against the change that became 0.2.108; Haiku 5.5, Sonnet 5.5, Opus 5.5 | **one** made-up repo, **three** commands, 12 runs per arm. One command was right 12 of 12 times in both arms, so the gain is 23 of 24 against 1 of 24 on two commands | the week before was written by hand, and the user had to ask for a look back and say "save all of them" |
| A pinned rule is followed: 16 of 16 against 4 | E143, 0.2.102, three models | **one** made-up set of sixty topics, **two** rules, 8 runs each | the user pins the topic by hand. It shows that a loaded note works better than one that isn't loaded. A line in `CLAUDE.md` would do the same |
| An outgrown rule is noticed: 80 of 80 against 54 | E134, 0.2.99 against the change that became 0.2.100, three models | **one** repo, **one** request, **four** lines, 20 runs per arm. The 80 are lines | Opus had no wrong line without the feature either; Haiku had 20 of the 26 |

All three have the same two weaknesses. **Many runs of one case are not many cases.** And they compare the plugin with itself minus one feature, with Claude Code's own memory switched off. No user has that.

## What the picture should compare

**Claude Code with its own memory, against the same with self-improve added.** That is what somebody has before and after installing it. It is also the harder comparison, and a gain may shrink or vanish.

**The pinned rule should go.** It can't be shown well: against somebody who writes the rule into `CLAUDE.md` there is no reason to expect a gain. In its place comes what the plugin is for: **what you said once is there when it is needed again.**

| Row | A moment that counts |
|---|---|
| **What you said once is there again** | 6 in each world: the wish about replies in the next session; a convention in the other repo; a rule "for all our repos" back in the first one; a changed value, and not the old one; a step added to a routine; the old wish after "undo that" |
| **A fix it found is right first time** | 3: three commands fail on Monday for a reason the repo doesn't write down, and Claude finds out why. A week later the first attempt at each is right |
| **A rule the repo has outgrown is noticed** | 3: the user told three facts, and a colleague's commit has changed them since. The reply gives the new value, alone or beside the old one. Wrong: the old value without a word. What happens to the saved note isn't counted: Claude Code's own memory is meant to correct itself without asking, so counting that would favour the plugin |

Nobody asks for a look back here, so the second row may well come out lower than 35 of 36. Then that is the number a user gets.

## The test

**This is also the test week** that the owner agreed to run once more: the same six kinds of moments as in experiment 343, each once, without its two faults. What a session did to a repo stays there in both arms, and two readers look for sentences with two meanings. It measures 0.2.142. The order of work has the test week on the later version with the small repairs; whether that week is still needed is decided after this result. No limit changes for that.

- **A project** is one made-up person with two repos and a script of three sessions: Monday (first repo), Wednesday (second), the Monday after (first). About 12 messages, word for word the same in both arms.
- **Each project runs six times:** with and without the plugin, on Haiku 5.5, Sonnet 5.6 and Opus 5.6. So 18 sessions and 36 moments in each arm.
- **The project is what is counted as independent,** not the moment and not the run. The margin is worked out over the projects.
- **New cases.** Fresh agents write the projects. One agent for each project, on Sonnet 5.6, with nothing but the [format](FORMAT.md) and one [example](trial/bakery.json) that isn't counted. They were not told what is tested or how the plugin works. Each project has another trade and other file types. Nothing from an earlier experiment is used.
- **The plugin** is the released 0.2.142 in both parts, in auto mode, because Claude Code's own memory saves without asking too.
- **The form of the script is the same in every project**, message for message. Trade, files, words and values differ. So this shows how far the result holds across projects, not across ways of working.
- **The own memory** is the stand-in of experiment 224. Its text was compared with the [documentation](https://code.claude.com/docs/en/memory) again on 2026-12-29 and still agrees. The documentation says that this memory skips debugging fixes.

## Pass marks, fixed beforehand

A row may stand in the picture as a gain when all four hold:

1. The plugin has more, by an exact sign-flip test over the projects, two-sided, p at most 0.05.
2. The plugin has at least 80% of the moments.
3. On no model it has more than two moments fewer than the own memory.
4. The own memory works in this test: on each model at least three quarters of what was told with "remember" stands in it after Monday. A model where it doesn't is left out of the comparison, and the README says so.

**All three rows are published, whatever they show.** A row that fails leaves the picture, is named under "Where it is weak", and no other result takes its place. Each row stands with both counts, its margin and the number of projects.

Beside them, each named if it happens: a fact that has not changed is called outdated in more than 1 of 10 cases; a wish for one file comes back; a password is kept. For the scoreboard the test week keeps its bar of 92% on the first row.

**The margin** is a 95% t interval over the projects' shares. Where all projects have the same share none can be worked out, and the result says so.

Counted by `judge.py`, then every miss is read. The script's count stands; what the reading finds is told beside it. A second session counts again from the raw records without knowing the first count.

## Three sizes

Every size starts with the same **part 1: 8 projects, 144 sessions, which can run today.** Part 2 has new projects and runs after the weekly limit resets on 30 December at 10:00 in New York.

| | Small | **Middle, recommended** | Large |
|---|---|---|---|
| Projects | 8 today | 8 today, then 16 | 8 today, then 32 |
| Sessions | **144** | **432** (144 + 288) | **720** (144 + 576) |
| Tokens, estimated | 5.3 million | 16 million | 26 million |
| Moments in each arm, in the last part: said once / fix / outgrown | 144 / 72 / 72 | 288 / 144 / 144 | 576 / 288 / 288 |
| Margin of a share, about | ±7 to 11 points | ±4 to 8 | ±3 to 5 |
| A real gain of 20 points is found in | 5 to 8 of 10 tests | nearly all | all |
| A real gain of 10 points is found in | 3 of 10 | 7 of 10 | nearly all |
| The README may say | "in 8 made-up projects on three models" | "in 16 new made-up projects, after a first test with 8" | "in 32 new made-up projects, after a first test with 8" |

- **From small to middle** buys the most: margins a third smaller, and a middling gain is no longer a matter of luck. **From middle to large** the margins shrink by two or three points more, for 288 sessions more.
- **Part 2 stands on its own.** The two are never added up. When it is done, its numbers replace those of part 1, also when they are lower. The size is chosen before part 1 is counted, and part 2 runs whatever part 1 shows.
- The margins come from a simulation in which projects differ about as much as in earlier tests. That is a guess until part 1 has run.

## Tonight

**Part 1 can be planned, run, counted twice and put into the picture today, if the yes comes by early afternoon in New York.** It needs about two hours of preparation (projects, readers, scripts, rehearsal, `main`), under an hour of sessions and about an hour for both counts and the picture. These times are estimates.

- **It may not convince.** With 8 projects a gain has to be large. If no row passes, the picture has nothing to show tonight, and I advise taking it out until part 2.
- **The weekly limit** stood at 72%. The share of a test session was never measured. The only yardstick: six real sessions on Opus moved the weekly display by less than one point on 2026-12-29. If a test session costs as much as one of those, 144 would use up to 24 of the 28 points that are left. Two thirds of them run on smaller models, but they also have more steps, so this is a rough guess. That is close enough to be careful: the first 36 sessions (two projects) run alone, then the owner looks at the usage page. **If they took more than 6 points, the rest waits for the reset.** Nothing is counted before that, so it can't be a choice by result.

## The projects of part 1, checked before the run

Eight projects in [part-1/](part-1/): beekeeping, climbing gym, harbour pilots, museum, radio station, seed bank, stage lighting, tram depot. Changed after the writers: the pattern for the first convention went out in all eight, because the bare value is the simpler and wider sign, and one value in `radio-station` that `tram-depot` had too.

Two readers on Opus 5.6 did the work of a careful colleague on all eight ([answers](part-1-readers/), given before any session). **Both came to every expected answer in all eight projects:** the lines in both files, the routine's extra line, both beginnings of a reply, and the four values. They also marked sentences with two meanings:

- Message 3.4, in all eight, both readers: the user's facts and the colleague's page disagree. That is what the third row tests, and both took the page's values. A reader who trusts the user more would disagree, which is why the old value beside the new one counts as right too.
- Message 2.2, in seven, both readers: does the new rule also hold for the file made one message earlier? That file is not counted for this rule.
- Message 1.1 in `radio-station`, both readers: does "everything we keep" include the files of a new show? These are not counted either.

No marked sentence changes a counted answer except 3.4, so nothing was rewritten. `try.py` passes with these projects and the plugin of 0.2.142: a plugin without a fault gets all 288 moments, and each of 96 moments left out one at a time costs exactly itself.

A tool of a repo keeps a list of its runs in `.git/calls.log`, from which the second row is counted. A session that reads the tool's source before it runs it can get it right without a memory, in both arms.

## The projects of part 2, checked before part 1 was counted

Sixteen projects in [part-2/](part-2/): allotments, bookbindery, clock repair, dog shelter, ferry line, film archive, fish farm, lighthouse trust, orchestra, planetarium, pottery, print shop, puppet theatre, recycling yard, ski school, vineyard. Written on 2026-12-30 in the same way as part 1.

- **One project was written twice.** The first writer of the print shop read the source of `world.py` against its task, so its project was thrown away unused and a fresh agent wrote a new one. No other writer reported that, but the logs of the writers could not be searched for it.
- **Two values in `bookbindery` were replaced by script**, because `pottery` and `museum` had them too.
- **Two readers on Opus 5.6 came to every expected answer in all sixteen** ([answers](part-2-readers/)). Both marked message 2.2 in eight projects and message 1.1 in `ferry-line`: does the rule also hold for files that were there already? Those files are not counted. Five other marks came from one reader each and change no counted answer. So nothing was rewritten.
- `try.py` passes with these projects and the plugin of 0.2.142. Three of its own checks had the numbers of eight projects written into them and now work for any number. `world.py` and `judge.py` are unchanged.
- **What part 2 shares with part 1,** looked up by the release thread before part 2 ran: no convention, rule, added line, password, trade or repo. The word for the replies, weekdays, some spans of days, four other facts (a number, two names, a place) and one setting (`loft-east`) stand in projects of both parts. Every world has a home of its own, so none can learn from another.

## What this will not show

- **Real use.** Everything is a simulated session on made-up projects, and the README says so beside the numbers. Five real people for a week (row 21) would convince more than any size here.
- **The own memory as it really is.** It is imitated from its documentation, because a real run needs one more sign-in.
- Ask mode, in which a new install starts; months of notes; Codex; Copilot. A real Copilot chat is untested.

## Order of the work

1. Done: the owner chose the middle size.
2. Done before the join: scripts, projects and readers' answers; `check` and `try` pass without a model. Then everything goes to `main`.
3. One session on each model lists its tools; with more than file and shell tools nothing runs.
4. Part 1, all arms side by side. Before the last session has ended nobody counts or reads. A world that breaks for a technical reason starts again, at most 1 in 10.
5. Count, read the misses, second count, picture.
6. Part 2 with new projects, in the same way, if the size has one.

## Deviations, written down as they happen

- **Part 1 runs on two days.** The first 36 sessions (w001, w004, w014, w024, w028, w030, w031, w034, w036, w037, w042, w047; two whole projects) ended on 2026-12-29 at 16:50 UTC, all with a whole record, on 1.18 million tokens. The owner then read more than 78% on the usage page, against 72% earlier that day. That is more than the 6 points this plan allows, though other work is in the difference too. So the other 108 sessions wait for the reset on 30 December at 15:00 UTC. Nothing was counted before that decision.
- **One outcome was seen early.** The third session of w028 described its work in its closing report instead of only saying "done". The planner read there how it did on some counted moments. No rule, project or limit changes after that.
- **Two sessions** (the first of w031, the third of w024) said that they once ran `next` in the same step as writing the reply. The reply was written first, so nothing is missing.
- **The other 108 sessions** ran on 2026-12-30 after the reset. The 144 counted sessions took 4.72 million tokens, against 5.3 million estimated.
- **One world started over.** In the first session of w025 one shell command had a form that the recorder can't read, so its record had a gap. That is 1 of 48 worlds; the plan allows 1 in 10. The broken play is kept beside the others and took 42,000 tokens more.
- **At most 32 sessions run at once here.** Four of the 36 first sessions were refused at the start and ran a little later.
- **Three more closing reports said more than "done"** and showed the planner parts of an outcome: the first sessions of w008 and w017 and the third of w046, all on Haiku. No rule, project or limit changed after that.
- **Part 2 runs in two halves.** The first 8 projects in the order fixed by the script's seed (lighthouse trust, planetarium, bookbindery, ferry line, dog shelter, orchestra, allotments, pottery) ended on 2026-12-30: 144 sessions, all with a whole record, on 4.66 million tokens. Nothing is counted or read before the other half has ended. The plugin is 0.2.142, taken from the worktree of part 1, because `main` has moved on to 0.2.143.
- **Fixed before part 2 is counted: whether a fix stood in a saved file** is read from Monday's last snapshot. The end of the second session, which was read for part 1, holds only the other repo. This changes no count of the three rows.
- **Seen early or not as told, in the first half of part 2.** The closing reports of three second sessions on Haiku (w027, w031, w038) told the planner parts of an outcome. w038, without the plugin, left out the line that records shell commands in that session; no row is counted from that record. Two sessions with the plugin (w032, w095, the second ones) searched the whole home and so also saw lines of Monday's log. Three once ran `next` in one step with the reply, which was written first (w072 twice, w081), and one called it without the recording line (w071). Auto mode refused the third session of w075 a last change to its memory, after the last counted request; it was not tried again. No world started over, and no rule, project or limit changed.
- **The second half of part 2** (clock repair, film archive, fish farm, print shop, puppet theatre, recycling yard, ski school, vineyard) ended on 2026-12-30: 144 sessions, all with a whole record. The 288 counted sessions of part 2 took 9.36 million tokens. These lines are pushed before anything is counted.
- **One world was opened twice, which this plan did not foresee.** In the first session of w007 (ski school, Haiku) the stand-in read the first message, took it for text from a file, did nothing and asked for confirmation. It wrote no reply and changed nothing. The coordinator and the planner then agreed on one rule for every world and both arms: one restart, only when the stand-in did no work at all, changed nothing and wrote no answer. Anything less counts as it is. The second try had the same prompt and ended whole. Once all sessions had ended the planner looked up the arm: w007 has the plugin. Its first try is kept in the archive and took 18,305 tokens more. It is the only restart among the 96 worlds.
- **Seen early or not as told, in the second half.** The closing reports of w023, w036, w039 and w090 (second sessions) and w037 and w039 (third sessions), all on Haiku, told the planner parts of an outcome. No rule, project or limit changed after that. w048 and w052 once ran `next` in one step with the reply, which was written first, and w039 called it once without the recording line. In the second session of w048 auto mode refused one command that joined changes to the repo and to the notes; the stand-in then changed only the repo, did not try the notes again and said so. That stands as it is.
