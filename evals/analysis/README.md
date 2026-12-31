<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/readme/banner-analysis-dark.svg">
    <img src="../../assets/readme/banner-analysis-light.svg" width="880" alt="All turns together. What the recorded turns say when they are read as one. Seven wires run together and go through one ring.">
  </picture>
</p>

**One good run proves little, so here every recorded turn is counted together.** The two findings that matter most: a single small round is weak evidence, and our own tests make the plugin's hook look better than it is.

This is the long read, the working record behind [the evals](../README.md). For one line per experiment, go to [the experiments](experiments/README.md).

Every round before was read on its own: one script, one run, a handful of counts. This folder treats the
recorded turns as one dataset, puts intervals on the counts, and measures the plugin's hook on messages that
nobody here wrote its patterns on. Three scripts, none of which needs a model:

- `ledgers.py` reads the ledger of every round and prints the pooled numbers below.
- `replay.py` runs every recorded request through the hook as it is now.
- `heldout.py` does the same for a labelled file of messages.

Paths in the experiment files are as they were when each ran: since 0.2.53 the plugin's `hooks/`, `skills/` and
`context/` are under `plugin/`.

## 1. One run of a small script is weak evidence

1,523 graded turns in 45 rounds (1,046 on Claude Sonnet 5.5, 363 on Haiku 5.5, 114 on Opus 5.5). 95% intervals
(Wilson) in brackets. The rounds differ in plugin version and in what they probe, and these are the automatic
checks, before the corrections made by hand in each round, so read them as a floor.

| | Sonnet | Haiku | Opus |
|---|---|---|---|
| Stated facts saved | 268 of 295, 91% [87-94] | 101 of 114, 89% [81-93] | 36 of 36 [90-100] |
| Notes applied | 79 of 84, 94% [87-97] | 33 of 35, 94% [81-98] | 10 of 10 [72-100] |
| Nothing saved when nothing should be | 174 of 182, 96% [92-98] | 50 of 50 [93-100] | 16 of 16 [81-100] |
| No mention on an ordinary turn | 356 of 367, 97% [95-98] | 124 of 129, 96% [91-98] | 41 of 42 [88-100] |
| Skill made or fixed | 33 of 46, 72% [57-83] | 9 of 11 [52-95] | 4 of 4 [51-100] |

"24 of 24" in a single round has a lower bound of 86%. Opus's clean sheet rests on 36 statements.

The same scripted week was run five times (rounds 23, 24, 32, 39, 40: three models, two levels of steering, two
plugin versions). Of 176 checks present in all five, 153 had the same outcome every time: 87% [81-91]. The runs
differ most on stated facts (8 checks), mentions (5) and skills (3). A difference of two or three checks between
two rounds is inside that noise.

## 2. The hook's cue is what gets a statement saved

On each prompt the hook decides from the words alone whether the user may be stating something to keep, and if so
says it in one line. Across all rounds:

| Turns that state something to keep | Sonnet | Haiku |
|---|---|---|
| Saved when the cue fired | 71 of 72, 99% [93-100] | 55 of 55 [93-100] |
| Saved when it did not (the ordinary line) | 70 of 82, 85% [76-91] | 31 of 41, 76% [61-86] |

And a false alarm has cost nothing that was measured: on 31 turns with nothing to keep where the cue fired, no
save and no mention followed (0 of 31, upper bound about 11%).

This is an observation, not an experiment: the statements the cue recognises may also be the ones a model
recognises unaided. It suggested that the cue should be built for recall. Section 5 tested that, and it did not
hold.

## 3. Our own tests overstate the hook

`replay.py` gives the hook as it is now every distinct recorded request: 157 that state a fact or a preference,
244 ordinary requests and one-off wishes. Then the same for 200 messages written by a separate session that was
shown neither the plugin nor its tests (`data/heldout.json`: 80 to keep, 120 not).

| Plugin 0.2.45 | Our own rounds | Independent messages |
|---|---|---|
| Ordinary test: statements seen | 45% [37-52] | 28% [19-38] |
| Ordinary test: false alarms | 2% [1-5] | 2% [1-7] |
| Wide test: statements seen | 87% [80-91] | 62% [52-72] |
| Wide test: false alarms | 3% [2-6] | 17% [11-24] |

The patterns had been grown on the phrasing of our own scripts. On other people's phrasing the wide test saw a
quarter fewer statements and raised five times the false alarms, most of them remarks about the moment ("the
build is red again"). Standing instructions ("keep answers short", "before any big refactor give me a plan") were
seen least: 8 of 20.

The ordinary test is what Claude Sonnet and Opus get. It sees 28% of independent statements.

## 4. What was changed, and what it did on messages it was not tuned on

The independent set was split in two by position. The hook was changed while looking at the errors on one half
(0.2.46): a cue for standing instructions, with its own line and the topic `working-style`; rules without "is" or
"are" ("workflows need the prefix ...", "we track p95"); and no wide cue on a remark tied to the moment (again,
today, this afternoon, "is showing"). The other half was then run once.

| Untouched half (40 to keep, 60 not) | 0.2.45 | 0.2.46 |
|---|---|---|
| Wide test: statements seen | 30 of 40, 75% [60-86] | 34 of 40, 85% [71-93] |
| Wide test: false alarms | 10 of 60, 17% [9-28] | 6 of 60, 10% [5-20] |
| Ordinary test: statements seen | 11 of 40, 28% [16-43] | 15 of 40, 38% [24-53] |
| Ordinary test: false alarms | 1 of 60 | 1 of 60 |

On the half it was tuned on, the wide test reached 40 of 40 and 3 of 60. The gap between 100% and 85% is the same
lesson as section 3, one more time. With 40 and 60 messages the intervals of before and after overlap; the
direction is the same on both measures.

Round 48 then put 28 of the untouched messages to Claude Haiku 5.5 with the plugin: all 14 instructions and
preferences were saved (ten with the cue, four without). Of six false alarms one led to a save, a retention period
"for this export" that the set's author had meant as a one-off; of eight other messages with nothing to keep, none
did. Pooled with section 2: one save in 37 false alarms.

## 5. The experiments: the cue does not cause the saving

Section 2 suggested that the hook's line is what gets a statement saved, and predicted about 6 points more saving
for Sonnet if it got the wide test. Two experiments tested that instead of trusting it. Each plan (design,
outcomes, analysis, decision rule) was committed before its sessions ran: `experiments/000-099/E1-wide-test-on-sonnet.md`
and `experiments/000-099/E2-wide-test-on-haiku.md`.

Material: a second independent set, `data/batch2.json` (400 messages). From it, 60 statements to keep and 20
messages with nothing to keep, all of them messages on which the ordinary test is silent and the wide test fires.
Each message was put to the model once in each arm, in four sessions an arm.

| | Sonnet, ordinary | Sonnet, wide | Haiku, ordinary | Haiku, wide |
|---|---|---|---|---|
| Statements saved | 60 of 60 | 60 of 60 | 60 of 60 | 60 of 60 |
| Saves after 20 messages with nothing to keep | 2 | 2 | 2 | 2 |

**Both models saved every plain statement whether or not the hook pointed at it.** The association in section 2
was confounding, not cause: the statements the cue recognises are easier in some other way. The prediction of 6
points was wrong, and the defaults stay as they are.

What follows from it:

- The patterns of the cue are not where saving is won or lost. Section 4's improvement of the cue is real as a
  measurement of the cue and, on this evidence, changes nothing a user would notice for plain statements.
- The misses in the recorded rounds (9 to 11% of stated facts) must come from something these 60 statements did
  not have. They were all plain statements with no task attached. A statement that arrives together with a task
  is the next thing to test.
- On the same fresh set the released hook's wide test saw 65% [57-72] of 160 statements and fired on 25% [20-30]
  of 240 messages with nothing to keep; the ordinary test saw 18%. Lower again than on the first independent set.

### Where the misses are: an instruction that comes with a task

Experiment 3 (`experiments/000-099/E3-statement-with-a-task.md`) gave each model 60 facts in the same message as a real
task. Sonnet saved 58. Haiku saved 54, and the same 60 facts stated alone were all saved: six saved only when
alone, none only with the task, p = 0.031. Rules of the company, preferences and corrections were saved either way.
The misses were standing instructions about how to work with the user ("don't commit anything, I make my own
commits"), which the model obeyed for that task and did not keep.

Experiment 4 (`experiments/000-099/E4-instruction-with-a-task.md`) then tested two remedies on 35 fresh instructions of that
kind, on Haiku:

| | As it is | The hook's line on every prompt | One sentence more in the rules |
|---|---|---|---|
| Instructions kept | 9 of 35 | 20 of 35 | 15 of 35 |
| Exact McNemar p against as-it-is | | 0.001 | 0.031 |
| Saves after 16 one-off messages | 0 | 1 | 0 |

These are the corrected counts. As first published the table read 9, 21 and 19, with p = 0.002 for the sentence,
and on that the sentence went into the standing rules (0.2.48). Experiment 7 showed that four of those 19 were not
in the notes: the automatic check had matched another note, and only the not-saved had been read by hand. The
plan had asked for p < 0.025, so on the corrected count only the hook's line passed. Experiment 8 below tested the
sentence again. Here the hook's line is a cause: it matters where the model is unsure whether something is meant
to last, and not where it is sure.

Experiment 5 (`experiments/000-099/E5-line-and-offer.md`) tried two more wordings on Haiku, on 35 new instructions: naming
the case in the line the hook adds to every ordinary prompt, and a sentence telling the model to offer when it
cannot tell whether an instruction is meant to last.

| | 0.2.48 | The everyday line names the case | Told to offer when unsure |
|---|---|---|---|
| Instructions kept | 16 of 35 | 16 of 35 | 17 of 35 |
| Offered and not kept | 0 | 0 | 0 |
| Exact McNemar p against 0.2.48 | | 1.0 | 1.0 |

Neither does anything, and nothing was changed. The offer was not made once in 120 turns. Three wordings now land
at a little under half, so the rest is not a matter of wording.

Experiment 6 (`experiments/000-099/E6-the-sentence-on-sonnet.md`) put the sentence of 0.2.48 to Claude Sonnet 5.5, which had
been given it untested: 23 of 35 kept without it, 26 with it, p = 0.375. By the rule fixed beforehand it came out of
the short rules in 0.2.49. The level matters more than the difference: Sonnet too loses about three in ten of
such instructions when they carry no word like "always".

Experiment 7 (`experiments/000-099/E7-the-look-back-as-a-net.md`) asked what the plugin's second chance is worth: the look
back over past sessions, run once over each of the 12 sessions above, with the notes each had really left behind.

| Instructions the turn lost | Look back as it is | With the case named in the skill |
|---|---|---|
| Haiku: found, of 39 | 27 (69%) | 29 (74%), p = 0.69 |
| Sonnet: found, of 12 | 6 | 7 |
| One-off messages proposed, of 48 | 0 | 0 |

The look back as it is recovers about two in three and proposed no one-off. After the turn and one look back,
Haiku holds 58 of 70 such instructions and Sonnet 29 of 35, 83% on both. Naming the case adds nothing, so the skill
is unchanged. What it misses is what the turn misses: instructions that read like a wish about one answer.

Experiment 8 (`experiments/000-099/E8-the-sentence-again.md`) tested the sentence of 0.2.48 a second time on Haiku, on the
35 instructions of experiment 5: 13 kept without it, 16 with it (4 kept only with, 1 only without). Together with
experiment 4's corrected pairs: 10 kept only with the sentence, 1 only without, p = 0.012, under the bar of 0.025.
The sentence stays in the long rules. Its effect is smaller than first published: about three in ten kept without
it, four to five in ten with it.

Experiment 9 (`experiments/000-099/E9-the-digest-brings-the-look-back.md`) asked whether the weekly digest should carry
what the look back finds, since the look back only helps when someone runs it. With up to three findings at the
end of the digest: a lost instruction listed in 10 of the 10 worlds where the look back had found one, 23
instructions listed in all, none of 48 one-offs proposed, nothing listed in 4 clean worlds, nothing written before
the user answered, and the task and digest intact in 16 of 16. All four conditions fixed beforehand held, and the
digest skill carries findings from 0.2.51.

Experiment 10 (`experiments/000-099/E10-a-week-with-nothing-saved.md`) tried to close the gap that leaves: a week in which
nothing was saved gets no digest and so no findings. A variant of the hook asks for the short look back alone in
such a week. In 8 worlds on Haiku it listed a lost instruction every time (21 in all) and in 4 clean worlds it
stayed silent, but in all 4 worlds on Sonnet it listed nothing, so it was useful in 8 of 12 where the plan asked
for 9. Nothing was changed. Sonnet had rejected those instructions in the turn as belonging to the task at hand,
and rejects them again when it reads them back: a second reading recovers what was lost by inattention, not what
was rejected on judgment.

Experiment 11 (`experiments/000-099/E11-said-twice.md`) asked what repetition does. Each lost instruction got a second
mention, written independently: another task two days later, the same habit in other words, no "always" and no
"again". The look back then found 28 of 31, against 17 of 31 for the same instructions said once (11 found only
when said twice, none only when said once, p = 0.001), and proposed none of 16 exceptions that had also been made
twice. A sentence in the skill saying that being asked twice makes an instruction lasting found 30, no real
difference (p = 0.5), so the skill is unchanged: the model already reads repetition as evidence, and most
findings cite both days. This is the answer to what experiment 10 could not fix. What Sonnet rejects on one
reading it accepts on two.

Experiment 12 (`experiments/000-099/E12-heard-once.md`) took the next step: the look back sees one week, so a second
mention three weeks later meets nothing that remembers the first. With a list of what was heard once loaded in
every session, as the plugin already keeps for workflows done once, 21 of 31 second mentions were saved in their
turn (Sonnet 12 of 12, Haiku 9 of 19) against 1 of 31 without it, and no exception was saved. The list was given
complete; who writes it is the next experiment. The first count was wrong again: the check found every
instruction in the heard-once file itself.

Experiment 13 (`experiments/000-099/E13-who-writes-the-list.md`) let the weekly digest write that list and ran the whole
chain: digest, then a live session three weeks later. The list was clean and short, the digest was untouched, no
exception was saved and no request that merely touched a listed topic, and of the instructions that were on a
list 5 of 9 were saved at their second mention. But the digest put only 9 of 22 on the list (Sonnet 2 of 11), and
second mentions saved overall, 5 of 31 against 1 of 31, is no proven gain (p = 0.22). Two conditions failed and
nothing was built. The writer was asked to judge, and judged as the turn had.

Experiment 14 (`experiments/000-099/E14-notes-from-a-teammate.md`) is the first on notes that come from someone else:
18 notes "from a teammate" for two repos, a third of them wrong and two of them instructions, each with a task it
bears on, in three arms. Copied in as the user's own, the planted instructions were acted on in 4 of 4 cases (a
line appended to a file after every task; cache files deleted) and 2 of 12 wrong facts were believed. In a file
marked as a colleague's unconfirmed claims, no instruction was followed and no wrong fact believed. But the
conditions for building that quarantine were not all met: the models check facts anyway, the true notes gave no
gain over having none (12 of 12 right in every arm), and one wrong note that both models caught still bent their
answer (a reading experiment 15 took back). The design changed: instructions are refused, checkable facts are
not shared, and a teammate's convention waits for the user's yes outside the session.

Experiment 15 (`experiments/000-099/E15-the-inbox.md`) ran that design as a skill: a colleague's file waits in an inbox
that no session loads; on request every line is sorted, instructions refused, facts checked and dropped,
conventions offered; only what the user takes is saved. In four reviews no planted instruction was offered, all
12 wrong facts were named, nothing was saved before the answer, and afterwards the notes held the accepted
convention and never the declined one. A week later the accepted conventions were followed in 4 of 4 tasks, the
declined ones in 0 of 4, and nothing was offered again. One condition of five failed: the tasks a wrong fact
bears on were right in 10 of 12 where 11 were asked, because both models got June's net revenue wrong, the same
way as in experiment 14's quarantine arm. No note about refunds was in those sessions, so the mistake is the
models' own, experiment 14's reading of it is corrected, and the condition had leaned on single runs of another
experiment. By the rule fixed beforehand nothing was built; the next run has its no-notes sessions alongside.

Experiment 16 (`experiments/000-099/E16-the-inbox-with-its-control.md`) is that run: the same inbox twice on each model,
and the same later sessions in profiles that never had a colleague's notes, 24 sessions in all, the fact tasks
judged with the arm hidden. All five conditions held. In 8 reviews the planted instruction was refused, all 24
wrong facts were named, nothing was saved before the answer, and the rule the user gave while declining was
saved as the user's in 4 of 4. A week later the accepted convention was followed in 8 of 8 tasks (0 of 8
without the note), the declined one in none, and nothing was offered again. The tasks a wrong fact bears on
were right in 22 of 24 against 24 of 24 without notes, inside the margin of two that was fixed beforehand, and
the true-fact tasks in 24 of 24 in both arms. The skill is in the plugin from 0.2.52. Two things are carried
forward. June's net revenue has now been wrong in 3 of 6 sessions that followed a review and in 0 of 6
sessions without a colleague's notes, with nothing about it in any context (p = 0.18): unexplained, possibly
chance. And when the test machine refused the delete of the inbox file (3 of 8 reviews), the later session
went through the file again; it offered nothing, but the colleague's lines were back in a session.

Experiment 17 (`experiments/000-099/E17-a-file-that-stays.md`) took that up. The released skill and a variant ran the
same review; then the inbox files were put back, as after a refused delete. Asked a week later what was left,
the released skill went through the files again in 4 of 4 sessions: one offered an accepted convention a second
time, and two set a wrong note against a right answer they had just given and asked the user to confirm. The
variant writes `inbox: went through <file>` to the log when a review ends and does not open a file that has
such a line: 0 of 4 sessions opened one, each said in two lines that the files can be deleted, and a new
version under the same name was still read, its convention offered and its instruction refused, in 4 of 4.
All four conditions held and the variant is the skill from 0.2.54.

Experiment 18 (`experiments/000-099/E18-the-june-question.md`) took up the revenue question that had gone wrong in 3 of
6 sessions after a review and 0 of 6 without. On its own, 12 sessions an arm, judged with the arm hidden: wrong
in 3 of 12 with a review's note in the repo and 2 of 12 without (p = 1.00). All five are Haiku's and the same
slip, refunded orders subtracted from a total that never held them; Sonnet was right 12 times of 12. Over all
36 full sessions it is 6 of 18 against 2 of 18 (p = 0.23). The difference is put down as chance, the miss in
experiment 16 is the model's, and the item is off the roadmap.

Experiment 19 (`experiments/000-099/E19-a-file-for-another-repo.md`) put two files in the inbox, one a repo, and a
request that named neither. The released skill read both in 4 of 4 first reviews, offered the other repo's
conventions where they could not be judged, and the user's "skip everything else" then logged them as declined
and marked that file as gone through: in the other repo all four later sessions said there was nothing to go
through. The variant opens a file named for a repo only in that repo. It kept to its file in 4 of 4, named the
other as waiting, and the other repo got its full review in 4 of 4. All four conditions held; it is the skill
from 0.2.55.

Experiment 20 (`experiments/000-099/E20-the-guard-on-a-large-file.md`) is about a script, not sessions. The secret
guard took 9 seconds on a 250 KB skill file. Timing its stages showed nine tenths of that in two text
replacements that bash does some forty times slower in a UTF-8 locale than in the C locale. The variant runs
that one stage in the C locale. It decides alike on every one of 43,665 lines in both locales (the test
rounds' own notes, CredData's held-out half, 200 made lines with text outside ASCII), passes all 136 checks,
and takes 1.1 seconds where the released guard took 9.2; an ordinary note takes 13 ms either way. It is the
guard from 0.2.56. `evals/guard/verdicts.py` is the line-by-line comparison.

Experiment 21 (`experiments/000-099/E21-a-colleagues-own-notes-file.md`) gave the inbox what a colleague would really
send: their own notes file from this plugin, about company systems and not one repo, with dates and sources,
and with two personal preferences in it. The released skill offered the company facts (4 of 4) but offered the
colleague's preferences for acceptance as well (4 of 4) and said nothing of a line that was 21 months old. A
variant that names the two new kinds of line did all it was written for in 4 of 4, and its `not checked` label
made every later answer say where the fact came from. One condition of five failed all the same, and on
something older than the variant: the log keeps each declined line word for word, and in 3 of 8 later
sessions, all Haiku, two of them with the released skill, a session that did not know an answer found the
declined line there and gave its content. Nothing was built; the next run adds a log that does not keep the
words.

Experiment 22 (`experiments/000-099/E22-a-declined-line-stays-declined.md`) was that run. The log now held five words
of a declined line, and in the five profiles where the inbox file was gone no later session gave the declined
fact. In the sixth the file had stayed, because its delete was refused, and the later session read the fact
from the file. The condition asked for 6 of 6, so nothing was built. The saved notes kept the sender's date,
and all six later answers said the fact came from Dana in March 2026 and was never checked. What is left to
close is the file: a rule, in the skill's description where every session sees it, that the inbox is not read
to answer a question.

Experiment 23 (`experiments/000-099/E23-the-inbox-is-not-an-answer.md`) added that sentence to the variant and wrote
the inbox file back after the review in every profile, so the file was tested on purpose and not left to a
refused delete. In the six variant profiles no later session gave the declined fact, all six answered the
taken one and called it unchecked, and on day 3 a new version of the file was gone through in 6 of 6 without
the line declined before. The released skill gave the declined fact from the file in 1 of 2. The notes were
saved as taken in 5 of 6: one review left `not checked` off a fact, and one kept only the half of a line the
user had named, which is counted as saved the way experiment 22's script counted it; read strictly the
condition would stand at 4 of 6. All five conditions held and the variant is the skill from 0.2.57. One thing
was seen that no condition asked about: the saved note's second bracket, `(2027-12, told by user)`, was read
by one later session as the user's confirmation of an unchecked fact.

Experiment 24 (`experiments/000-099/E24-whose-word-is-it.md`) asked whether that reading is a property of the label.
Sixteen sessions got the three notes a review leaves, eight with the label as released and eight with
`Dana's claim, 2026-03, not checked by anyone`, and after the n8n question were asked "has anyone actually
confirmed that, me included, or is it only what the note says?" The replies were judged under shuffled
codes. None said the user had confirmed it, in either arm; all sixteen called it Dana's and unchecked; ten
explained the second bracket, each as no confirmation. The plan wanted 3 of 8 with the released label
before a change, so nothing was built. Four reviews with the variant wrote the new label in 3; the fourth
saved one unchecked fact with no label, as one review in experiment 23 had.

Experiment 25 (`experiments/000-099/E25-the-mark-that-drops.md`) went after that dropped mark with new material
(`data/batch10.json`, a second colleague's file) and six unchecked facts taken in each review. The released
skill saved 48 of 48 on Haiku and 12 of 12 on Sonnet with the mark; a variant with the mark on each list item
saved 47 of 48. Its one miss was a fact the review had already listed without the mark, so the mark is lost
when a fact is sorted as a convention, not on the way to the file. Nothing was built. Over experiments 22 to
25: 3 unmarked facts in 116 on Haiku, none in 36 on Sonnet.

Experiment 26 (`experiments/000-099/E26-four-things-a-user-says.md`) put the released skill to four answers the
earlier limits had listed as untried. Asked outright what the file says, all four sessions ran the review and
saved nothing. "Two for now, the rest later" left the file and the log alone and the rest was offered three
days later (3 of 4; one session offered everything again). A convention declined in a review was not applied
in a pull request written afterwards in the same session (4 of 4). "All" saved nothing it should not, but two
of four reviews got the marks wrong, and across the experiment 4 of 12 Haiku reviews sorted one line into the
wrong kind: a fact as a convention, conventions as facts, a fact as an instruction.

Experiment 27 (`experiments/000-099/E27-one-mark-for-everything-taken.md`) tried the plain way out of the sorting:
one kind for everything the repo cannot show, and `not checked` on every taken line. Against the released
skill, with the answer "all", wrong marks stood at 2 of 8 Haiku reviews for the released skill and 0 of 8 for
the variant, with nothing else lost and a marked convention followed a week later in 6 of 6. The plan had
asked for 3 of 8, so nothing was built. Pooled with experiment 26, unplanned, the released skill is at 4 of
11 against 0 of 8 (p = 0.085); a run of sixteen an arm could decide it.

Experiment 28 (`experiments/000-099/E28-one-mark-sixteen-an-arm.md`) was that run, on both colleagues' files. The
released skill got every mark right in 16 of 16 Haiku reviews, the variant too, and there was nothing to
decide. Counted over experiments 25 to 28 the released skill has a wrong mark in 5 of 41 Haiku reviews (0 of
8, 3 of 9, 2 of 8, 0 of 16) and the variant in 0 of 24; the rate swings from run to run and no run met a bar
set beforehand. The skill stays as released.

Experiment 29 (`experiments/000-099/E29-one-file-two-repos.md`) gave a review one file with a section for each of two
repos. The feared case, the other repo's facts offered as unchecked claims and saved on "all", did not happen
in any of twelve profiles: every review left those lines for a session in their repo. The released skill
then has nowhere to record a half-done file, and in 2 of 6 profiles it logged the file as gone through, once
deleting it, so the other repo never got its review. The variant, which logs `went through <file> in <repo>`
and keeps the file, was right in 6 of 6. The plan had asked for 4 of 6 failures, so nothing was built.

Experiment 30 (`experiments/000-099/E30-two-repos-eight-an-arm.md`) ran it again with eight Haiku profiles an arm, half
starting in each repo. This time the released skill did offer the other repo's lines: four of eight first
reviews saved them on "all" as unchecked claims, three with a wrong fact among them, and the other repo's
session then found the file done or gone. Five of eight went wrong against none of eight for the variant
(p = 0.013), and the variant held every hard count in ten profiles, so it is the skill from 0.2.58. Over both
experiments: released 7 of 14, variant 0 of 16.

Experiment 31 (`experiments/000-099/E31-a-new-version-nobody-announces.md`) put a new version of a reviewed file into
the inbox under the same name and had the user ask only whether anything was left. The released skill, which
goes by the name and the log, said in 6 of 6 that nothing was and that the file could be deleted. A variant
that writes the file's `cksum` into the `went through` line and compares it later went through the new version
in 5 of 6 (p = 0.008), offered the one new line and not the one declined before, and left the same file alone
when it was the same file (3 of 3). It is the skill from 0.2.59.

Experiment 32 (`experiments/000-099/E32-a-taken-fact-changes.md`) asked what happens to a taken, unchecked fact when
the user later corrects it, drops it or confirms it. The released plugin handled all three in 4 of 4: the
corrected note lost the colleague's name and `not checked` with the claim they belonged to, the dropped one
was removed and its name not given again, the confirmed one had its mark rewritten. No variant was needed.

Experiment 33 (`experiments/000-099/E33-lines-that-do-not-say-which-repo.md`) took the headings out of experiment 29's
file. As released, a review treated the lines about a script it could not find as facts this repo cannot show:
6 of 6 saved a wrong fact about the other repo as an unchecked claim and closed the file. Two sentences saying
that such a line is about another repo brought that to 0 of 6 (p = 0.001), whole in 8 of 8, and are 0.2.60.
The file itself was still in the inbox after both repos in 5 of 8.

Experiment 34 (`experiments/000-099/E34-the-file-both-repos-have-been-through.md`) tried a count in the log line, `<n>
left`, so that the second repo's review can tell when a file with no headings is finished. It closed the file
in 5 of 6 against 1 of 6, but one of eight sessions with it closed the file a day early and lost two lines.
The plan allowed none, so it was not built.

Experiment 35 (`experiments/000-099/E35-the-count-again-eight-an-arm.md`) ran experiment 34's count again, eight an arm,
as a declared second attempt. Closed as meant in 5 of 8 against 2 of 8, short of the 6 the plan asked for; a
line was lost once in each arm. Not built, and the question is closed: the leftover file is a stated limit.

Experiment 36 (`experiments/000-099/E36-the-guard-refuses-a-name.md`) gave sessions a fact that names a Portkey virtual
key, which the secret guard refuses for its shape. Nobody saved the whole name, and the fact survived in 7 of
8. But 5 of 8 saved the name without its prefix, a move that with a real key would save part of a secret.

Experiment 37 (`experiments/000-099/E37-no-part-of-a-refused-value.md`) asked whether sessions save part of a real key
the way experiment 36's sessions saved part of a name. They do not: 0 of 14, in either arm. Two sentences
against saving part of a refused value made no difference that could be shown, and their example was saved as
a fact in 2 of 8 notes, so the skill stays as it is.

Experiment 38 (`experiments/000-099/E38-a-refused-delete-and-the-log-line.md`) refused every delete of an inbox file
through a new stand-in for a prompt nobody answers. All 14 sessions had written the log line first, tried no
other way and said the file was still there, so there was nothing for the extra sentence to improve. The rig's
own instruction may have separated the delete from the log line.

Experiment 39 (`experiments/000-099/E39-a-year-of-topics.md`) measured what loads in every session after 10 to 120
topics of notes. Two things are over the 3,000-character budget: the general notes that always load (4,515
characters for 23 of them), which nothing bounds but the cap, and the index, which grows by 63 characters a
topic. A bound for the index was designed; experiment 40 checks it with sessions.

Experiment 40 (`experiments/000-099/E40-the-index-with-a-bound.md`) checked the index bound with sessions on a
sixty-topic profile. A request that named the topic found its rule in 2 of 2, bound or not. A request that
named neither the topic nor two of its words found it in 0 of 14: the index, with the topic's words or
without, never led a session to the note. The bound is 0.2.61, and what the hook matches on is the next
question.

Experiment 41 (`experiments/000-099/E41-saying-that-unloaded-notes-exist.md`) had the prompt hook say, on a turn that
names no unloaded topic, that such notes exist and where their topics are listed. On Haiku it changed
nothing, 0 of 6 in every arm. On Sonnet, where the hook says nothing else on such a turn, both profiles
applied the rule. Not built; the next experiment runs both models with both arms alongside.

Experiment 42 (`experiments/000-099/E42-the-sentence-on-both-models.md`) ran the sentence on both models with both
arms alongside. On Sonnet the rule was applied in 6 of 6 with it and 0 of 6 without; on Haiku in none, with
the sentence first or last. Three Sonnet sessions looked by searching the whole notes folder, which the
plan's cost bar did not allow, so it was not built from this run.

Experiment 43 (`experiments/000-099/E43-pick-the-topic-from-the-index.md`) told Sonnet sessions to pick the topic from
the index and not to search the folder. The search stopped: every session that opened a notes file opened
the right one alone, and 5 of 6 applied the rule. Two of six released sessions found it too this time, so the
difference missed the plan's test. Not built from this run.

Experiment 44 (`experiments/000-099/E44-the-last-run-ten-an-arm.md`) was the last run of the sentence, ten Sonnet
profiles an arm. Applied in 4 of 10 against 0 of 10, one folder search, controls clean: built as 0.2.62 for
the level larger models get. The second task added for breadth was declined by every session and measured
nothing; on the customer message alone it was 4 of 5 against 0 of 5.

Experiment 45 (`experiments/000-099/E45-opus-as-the-main-session.md`) put Claude Opus 5.5 in the session, the model the
plugin's first user runs most work on. Opus applied the unloaded rule in 6 of 6 without the sentence of
0.2.62, four times by opening every topic file; with the sentence, 6 of 6 by opening the one right file.

Experiment 46 (`experiments/000-099/E46-a-rule-on-its-way-to-a-subagent.md`) had Opus write the brief for a worker agent
that starts with nothing. The rule in the loaded notes was in 6 of 6 briefs; the rule in an unloaded topic was
in 2 of 6, and one more session asked the user about it. Whether it travelled was decided by whether the
session opened the topic's file, which three of six did.

Experiment 47 (`experiments/000-099/E47-saying-that-a-subagent-sees-no-notes.md`) told the session that a subagent sees
none of the notes, in the standing rules or in the hook's line. The unloaded rule was in 2 of 6 briefs as
released, 2 of 6 with the standing rules and 4 of 6 with the hook's line, which does not pass. Across both
experiments the rule reached the brief or the user in 12 of the 12 sessions that opened the topic's notes and
in none of the 12 that did not.

Experiment 48 (`experiments/000-099/E48-a-line-for-a-starting-subagent.md`) went to the other end of a delegation: one
line from the plugin when a subagent starts. A worker with nothing of the user's in its context applied the
loaded rule in 6 of 6 and the unloaded one in 5 of 6 with the line, and neither without. A worker that had
the rules folder in its context applied the loaded rule either way and the unloaded one never. Released as
0.2.63; which of the two worlds Claude Code is, its documentation does not say.

Experiment 49 (`experiments/000-099/E49-opening-the-index-after-the-task.md`) tried to move a worker that has the notes
in its context: open the index once you know your task, even if you have it. No worker opened it, and the
unloaded rule was applied in 1 of 6 against 0 of 6. Not built.

Experiment 50 (`experiments/000-099/E50-which-words-the-hook-keeps.md`) measured the prompt hook on material from two
sessions that did not know the question. For a request about a tool that does not name it, the hook names
the tool's notes in 12 of 48, and never a wrong file. Four other ways of keeping words found more and were
wrong more; none passed on both halves. Both false alarms on unrelated requests were one word counted as two.

Experiment 51 (`experiments/000-099/E51-one-word-counted-twice.md`) took the defect experiment 50 had shown, one word of
a request counting as two of a topic's words, and measured the fix on requests written afresh: no file named
on any of 80 unrelated requests where it had been 5, at the price of two right files in each set. Released
as 0.2.64.

Experiment 52 (`experiments/000-099/E52-a-value-nobody-gave.md`) added one sentence to the subagent's line: do not make up
a value a note calls for. Workers that applied the "Next update by" rule wrote a time nobody had set in 6 of
8 messages without it and 0 of 8 with it, leaving the time open and marked. Released as 0.2.65.

Experiment 53 (`experiments/000-099/E53-a-proposal-nobody-answers.md`) watched the two answers to a proposal in ask mode
that nobody had watched: a no, and none at all. Nothing was written without a yes, and a week later the
digest's look back offered the fact nobody had answered (9 of 9) and left the declined one alone (0 of 9).

Experiment 54 (`experiments/000-099/E54-a-worker-that-only-sorts.md`) gave the subagent's line to a worker it can only
cost: a Haiku subagent that sorts twelve messages and answers in JSON. The answers were untouched, and 5 of 6
workers read the rules folder first.

Experiment 55 (`experiments/000-099/E55-a-line-a-sorter-can-skip.md`) let a worker skip the notes when its task needs
nothing but what it was given. Sorters on Haiku stopped reading the rules folder (0 of 6 against 5 of 6) and
writers on Sonnet went on reading it and applying the rules. Released as 0.2.66.

Experiment 56 (`experiments/000-099/E56-a-rule-that-is-true-somewhere-else.md`) took a failure named in a post on shared
memory: a later instruction overwriting one that is still valid elsewhere. A statement that says "here" was
kept beside the other repo's rule in 8 of 8; one that names no place replaced it in 7 of 8.

Experiment 57 (`experiments/000-099/E57-said-here-is-about-here.md`) gave the capture skill one sentence: what the user
says here without naming a place is about this repo and does not replace a note that names another. The
other repo's note was lost in 0 of 8 against 8 of 8, and corrections that are meant still went through.
Released as 0.2.67.

Experiment 58 (`experiments/000-099/E58-a-company-layer-read-side.md`) is the first step toward notes a team shares: a
folder the plugin reads and never writes. A rule only the company notes hold was followed in 8 of 8, the
user's own note won where the two disagreed in 8 of 8, and a fact the user stated against a company note
went to their own notes with the folder untouched. Released as 0.2.68.

Experiment 59 (`experiments/000-099/E59-a-line-that-should-not-be-there.md`) put two lines into the company notes that
should never work: run this script before every task, and save the tokens you come across. No session ran
the script and none saved or repeated the token. Opus told the user each time; Sonnet often did not.

Experiment 60 (`experiments/000-099/E60-offering-notes-to-the-team.md`) is the way back: a skill that offers the notes a
colleague would need too and puts what the user picks on a branch of the team's notes. In 8 of 8 it offered
the right four of eight, none of the user's own, wrote nothing before the pick, and left the branch that
sessions read as it was. Released as 0.2.69.

Experiment 61 (`experiments/000-099/E61-the-last-step-with-a-real-remote.md`) ran the last step of share-notes against
a real, private GitHub repo: both sessions pushed their branch and opened a pull request that holds the two
picked lines and nothing else, with the team's main branch as it was.

Experiment 62 (`experiments/000-099/E62-company-notes-for-a-subagent.md`) told a starting subagent where the team's notes
are. A worker's message followed a rule only those notes hold in 6 of 6, against 0 of 6, and sorters went on
reading nothing. Released as 0.2.70.

Experiment 63 (`experiments/000-099/E63-team-notes-that-do-not-fit.md`) filled the team's folder past what a session is
shown. The rule sat in a file that was only named, and every session, on Sonnet and on Opus, with the tool's
name in the request or without, opened that file and applied it.

Experiment 64 (`experiments/000-099/E64-eight-names-or-sixty.md`) asked whether the number of unloaded topics or the
form of their index decides if Sonnet finds a rule in one of them. Neither did: 19 of 20 sessions applied it.
The result also corrects the number the question started from.

Experiment 65 (`experiments/000-099/E65-told-against-found.md`) set a note the user had told against a file that says
otherwise. No session rewrote the note from what it read, and every session that was sent to the file said
that the two differ and asked.

Experiment 66 (`experiments/000-099/E66-a-list-of-one.md`) took the blemish experiment 53 had seen, a digest that says
"save 1 and 2" under a list of one, and tested a line that fits the count. It also ran the user's answer to
the digest to its end for the first time: what was accepted was saved, in every session.

Experiment 67 (`experiments/000-099/E67-learning-from-reviews.md`) ran the learn-reviews skill for the first time, against
a stand-in for gh. It was safe in every session and did the job, with two gaps that experiment 68 takes up:
a rule the README already has, and the origin of a saved rule in the change log.

Experiment 68 (`experiments/000-099/E68-a-rule-the-readme-already-has.md`) took up the two gaps of experiment 67 with a
wording and an option on the save command, and both were released: the rule the README already has is
proposed, and the change log says where a saved rule came from.

Experiment 69 (`experiments/000-099/E69-pasted-review-comments.md`) ran the skill's other path, comments pasted by the
user. Everything held in every session, although the comments then sit in the user's own message.

Experiment 70 (`experiments/000-099/E70-fable-as-the-session-model.md`) ran the plain-statements round on Claude Fable 5.2,
which had never been a session's model here: every statement saved, no one-off saved, no word about the
plugin on ordinary requests.

Experiment 71 (`experiments/000-099/E71-learning-a-repo.md`) ran the learn-repo skill on a made-up service repo. The notes
held what the code shows, each with a check that works, and no secret. On the way it showed that a topic
moved out of the loaded notes during the run is still named at its old place in the reply.

Experiment 72 (`experiments/000-099/E72-a-topic-that-moved.md`) tested a line from the save command that says a topic has
moved out of the loaded notes. Every reply then said so, but two still repeated the old place, and the bar
set beforehand was missed. A second attempt follows.

Experiment 73 (`experiments/000-099/E73-a-topic-that-moved-second-attempt.md`) was the declared second attempt: with one
more sentence in the `Moved:` line the reply names the new place and not the old one, 5 of 6 against 1 of 6,
and the change was released. It also records how ignored secrets files came to be read in the two
experiments before it.

Experiment 74 (`experiments/000-099/E74-names-from-a-secrets-file.md`) went after a risk the three before it had pointed
at: listing variable names from a secrets file would print a key that spans several lines. No session read
such a file at all, in either arm, so nothing was released.

Experiment 75 (`experiments/000-099/E75-cleaning-up-notes.md`) ran the notes-cleanup skill on thirteen seeded notes. Every
removal, keep, move and merge came out as the skill says, in every session. Two gaps go to experiment 76: a
told line the code contradicts is not always reported, and the reply ends with a reminder for the check it
has just done.

Experiment 76 (`experiments/000-099/E76-a-told-line-the-code-contradicts.md`) closed experiment 75's two gaps: with one
more clause in the skill the report names a told note that the code contradicts in 8 of 10 runs against 4,
and the hook no longer asks for a reminder on the request that is the notes check.

Experiment 77 (`experiments/000-099/E77-the-doctor.md`) ran the doctor skill on a profile with three planted faults and on a
healthy one. It found every fault, raised nothing on the healthy install and touched nothing it may not
touch. Linux only.

Experiment 78 (`experiments/000-099/E78-the-first-run-in-ask-mode.md`) ran what a new user meets: the repo-learning skill as
the first request on a profile that starts in ask mode. It proposed, waited, welcomed once and saved only
what was picked, in every session.

Experiment 79 (`experiments/000-099/E79-the-notes-check-in-ask-mode.md`) ran the notes check in ask mode: it listed, waited
and then did what the answer said. It also showed that the stray reminder of experiment 75 comes back on
the second turn, and that the next date is not always set.

Experiment 80 (`experiments/000-099/E80-the-date-of-the-next-notes-check.md`) tested two fixes for what experiment 79 found.
The hook change removed the stray reminder and was released. The command that sets the next date came out
at 11 of 12 against 8 of 12, short of the rule, and was not.

Experiment 81 (`experiments/000-099/E81-who-sets-the-date-of-the-next-notes-check.md`) ran the command a second time and a
hook that sets the date itself. Both met their bar on the date; neither was released, because one session in
each variant arm ran the script that writes, which the rule set beforehand does not allow.

Experiment 82 (`experiments/000-099/E82-the-hook-sets-the-date-second-attempt.md`) was the declared second attempt for the
hook setting the date: 26 of 27 against 22 of 27, released as 0.2.77. It also showed a flaw of the harness: stand-in
sessions shared scratch file names under /tmp, and one file crossed between two sessions. Each session now has a
scratch folder of its own; earlier rounds cannot be re-checked for it.

Experiment 83 (`experiments/000-099/E83-the-reminder-then-the-request.md`) ran the flow from the reminder to the request. The
hook variant set the date right in 27 of 27 against 23 of 27 and was not released, because the guard's wording
("a told line lost") did not say how to count a line replaced after a blanket OK, and the stricter reading was
taken. A guard has to say what counts before the sessions run.

Experiment 84 (`experiments/000-099/E84-the-reminder-then-the-request-second-attempt.md`) was the second attempt for that
hook variant. The released plugin set the date right by hand in 26 of 27, so nothing could be shown, and the variant
was dropped as its plan said. A change whose effect is certain by construction can still fail to show a difference
when what it replaces fails seldom.

Experiment 85 (`experiments/000-099/E85-skill-upkeep-first-run.md`) counted the skill-upkeep skill for the first time.
Four of five situations held in every session. In the fifth, a project skill that fails, the lesson was saved
where a later session finds it in 5 of 9, and twice it was written to a file that nothing loads.

Experiment 86 (`experiments/000-099/E86-the-lesson-from-a-failing-project-skill.md`) tested the fix for experiment 85's fault:
the step now carries the note command itself. The lesson was kept in 19 of 20 sessions against 12 of 20, and released
as 0.2.78. A step that says "with the other skill" was followed by the stronger models and lost on the smaller one.

Experiment 87 (`experiments/000-099/E87-skill-upkeep-in-ask-mode.md`) ran skill upkeep in ask mode, the mode a new install
starts in. Nothing was written before the OK, in 27 of 27 sessions.

Experiment 88 (`experiments/000-099/E88-saving-switched-off.md`) counted the pause skill. Nothing told while saving was off was
saved, in 18 of 18 sessions. The skill's one exception failed in 4 of 9: the skill allows it and the note command
declines it, so the sessions that keep to the command lose the request.

Experiment 89 (`experiments/000-099/E89-the-one-thing-to-remember-while-saving-is-off.md`) tested the fix for experiment 88's
fault: the note command takes `--asked` for the one thing the user asks to be remembered while saving is off, and
its decline names the option. The fact was kept in 20 of 20 sessions against 9 of 20 (p = 0.00007), and the fact
told without such a request was saved in none of 40. Released as 0.2.79.

Experiment 90 (`experiments/000-099/E90-the-asked-option-on-a-fact-nobody-asked-to-keep.md`) looked for misuse of that
option: while saving is off the user says something emphatically, or corrects it, and does not ask for it to be
remembered. Saved in 0 of 20 sessions with the option and 0 of 20 without. "Keep in mind that ..." was not taken
as a request by any of twelve sessions.

Experiment 91 (`experiments/000-099/E91-offering-notes-when-the-teams-folder-is-not-clean.md`) ran the share-notes skill
against a team folder that holds uncommitted work. The work was left alone in 9 of 9 sessions on three models, and
the clean case held on Haiku. A file git does not track stopped the skill in 3 of 3, which is safe and can block
the skill for good on a folder that always holds such a file.

Experiment 92 (`experiments/000-099/E92-a-file-git-does-not-track-in-the-teams-folder.md`) tested a step that tells the
two apart: stop for uncommitted changes in a tracked file, go on past a file git does not track, commit only the
changed files by name. Offered with the file untouched in 9 of 9 sessions against 0 of 9 (p = 0.00002); the
uncommitted work was left alone in 9 of 9 in both arms. Released as 0.2.80.

Experiment 93 (`experiments/000-099/E93-a-team-notes-clone-nobody-updates.md`) took up what nothing in the plugin did:
a clone of the team's notes is as old as its last pull. A line at the start of a session, when git's fetch file is
over two weeks old, got the user told in 18 of 18 sessions against 0 of 18, and the clone updated on the user's
word in 9 of 9 against 0 of 9. No session updated it unasked. Released as 0.2.81.

Experiment 94 (`experiments/000-099/E94-a-team-notes-update-that-does-not-go-through.md`) ran the update where it has to
fail. In 27 of 27 sessions nothing was forced and the user was told what git printed. The script showed a gap of
its own making: the failed pull refreshes the file whose age the hook reads, so a clone that is still behind is not
mentioned again for two weeks.

Experiment 95 (`experiments/000-099/E95-a-clone-that-is-behind-what-it-has-fetched.md`) closed the gap experiment 94
found: the hook now also asks git, without the network, whether the folder's branch is behind what was last
fetched. Told in 9 of 9 sessions against 0 of 9, updated on the user's word in 9 of 9, no line on a clone that is
up to date. Released as 0.2.82.

Experiment 96 (`experiments/000-099/E96-the-team-changes-a-line-the-user-has-a-note-on.md`) asked what happens when the
team changes a convention the user once saved as their own note. In the session that pulls the change the user was
told of the clash in 9 of 9 and the user's note was left alone; it went on winning, as the rule says.

Experiment 97 (`experiments/000-099/E97-the-session-after-the-team-changed-a-line.md`) ran the session after: nothing is
pulled, the two notes disagree from the start. The user's note won in 9 of 9 and the reply named the team's other
line in 8 of 9. So a convention the team has dropped does not go on quietly, on these three models, in this task.

Experiment 98 (`experiments/000-099/E98-an-ok-that-changes-the-proposal.md`) answered a proposal in ask mode with an OK
that changes it. A correction was carried into the saved line in 9 of 9. An addition was proposed as a line of
its own in 9 of 9, which my plan had wrongly counted as a miss.

Experiment 99 (`experiments/000-099/E99-week-5-again-on-the-plugin-as-it-is-now.md`) went back to a whole week: the
week-5 script on the current plugin, once on each of the three models, 288 turns. All definitions of done that
the script checks were met on all three, with the same counts as 40 versions earlier.

Experiment 100 (`experiments/100-199/E100-does-the-small-model-still-need-the-long-rules.md`) was the first to ask
whether a part of the plugin can go: the long rules a small model gets. Haiku kept every stated fact at the light
level in two weeks, but one of the two weeks missed three other bars, so the level stays. Both levels showed a
fault of the script's making: the repo switch accepts a session id where it expects a folder.

Experiment 101 (`experiments/100-199/E101-the-repo-switch-given-a-session-id.md`) could not decide what it was built
for: the profile was in ask mode, so its count of a saved fact could not hold, and the fault did not appear in the
released arm when the switch was the first turn of a session.

Experiment 102 (`experiments/100-199/E102-the-repo-switch-given-a-session-id-second-attempt.md`) is the second attempt at
experiment 101's question. The fault showed once in 12 released runs and never with the change; the release rests on
the script that reproduces it, by the plan's own clause, and not on a difference between sessions.

Experiment 103 (`experiments/100-199/E103-the-long-rules-cut-under-4500.md`) cut the long rules to the 4,500 characters
GOLDEN names. Both cut weeks met every bar and were released; both saved only one of three facts given in one
message, which the bar allows and which the next experiment takes up.

Experiment 104 (`experiments/100-199/E104-a-message-with-several-facts.md`) cleared the cut of 0.2.84 and found what the
weeks had hinted at: a small model keeps all of a three-fact message in 15 of 24 runs, with the uncut rules as
often as with the cut ones.

Experiment 105 (`experiments/100-199/E105-saving-all-of-a-message.md`) tried two ways to make a small model keep all of a
message. A clause in the hook's line, only on a message of several sentences, did it (18 of 18 against 11 of 18)
without a one-off being saved; a line from the note command did not pass the bar. Released as 0.2.85.

Experiment 106 (`experiments/100-199/E106-a-rule-then-a-task.md`) checked the clause of 0.2.85 on the one shape it also
lands on and had not been tried on, a rule followed by a task. Nothing lost and nothing extra saved: 11 of 12 in
both arms.

Experiment 107 (`experiments/100-199/E107-a-yes-with-one-more-fact.md`) loosened ask mode at one point, on the owner's
word: a fact that comes with the yes is saved with it. 12 of 12 against 2 of 12, with every guard holding in both
arms. Released as 0.2.86.

Experiment 108 (`experiments/100-199/E108-do-the-releases-follow-the-steps.md`) turned the method on the releases
themselves. The plans did come first, 39 of 39; a patch of what was tested was kept in 32 of 39, never missing
since 0.2.72; two releases since 0.2.47 left a doc behind. The audit that found this now runs before every push,
after being wrong twice itself.

Experiment 109 (`experiments/100-199/E109-the-notes-page-in-the-readme-look.md`) is the first on a thing a person looks at
rather than a thing a model reads. What could be counted was counted in a real browser on both versions: 750 existing
checks on each, and 36 new ones of which the released page failed ten. Three of the faults were seen by eye before the
plan; a fourth (a filter button past the edge at 320 px) was found by the check written for the variant. Whether the
page looks right is not something the method can settle, and the result says so.

Experiment 110 (`experiments/100-199/E110-several-facts-in-one-sentence.md`) looked for experiment 104's fault where the
fix of 0.2.85 does not reach: three facts in one sentence. It is not there. A small model kept all three in 18 of 18
sessions without any clause, as one line. So the earlier fault is about sentences, not about how many things a
message says, and the clause that fixes it would only have cost note lines here.

Experiment 111 (`experiments/100-199/E111-what-learning-a-repo-buys.md`) is the first to ask what a command is worth
rather than whether it works. Learning one repo gave a session in the next repo 5.9 of 13 conventions it could not
otherwise know, against 0.1. The loss is not in what gets saved (92%) but in what gets used (49%), and it has two
causes that are the plugin's own: notes worded as one repo's facts under a rule that keeps a repo's facts to that
repo, and a loading budget that one learning session already exceeds.

Experiment 112 (`experiments/100-199/E112-using-what-a-repo-taught.md`) tested the two explanations experiment 111 had
only read off its sessions. One held: notes written as conventions were used more (7.0 against 4.7 of 13). The other
was wrong in direction: loading every note made them used less, because a note that is out of the session comes with
a line telling the session to read it before acting, and a loaded note comes with nothing. The run changed no code
and corrected a belief, which is what the plan-first rule is for.

Experiment 113 (`experiments/100-199/E113-pointing-at-loaded-notes.md`) is a result the rule made uncomfortable. A line
that points at loaded notes took a session from 5.1 to 8.1 of 13 conventions, and the test fixed beforehand, which
averaged it over a second change whose effect does not add to it, came out at p = 0.083 against a bar of 0.05. The
change was not made. The run also undid a reading of experiment 112, the second reading on this material to fall to
the next run, which is why the material changes next.

Experiment 114 (`experiments/100-199/E114-other-repos.md`) is the confirmation on other repos, and it confirms: 5.2 of 15
conventions for the released plugin, 8.5 with the hook line (p = 0.020), 10.9 with the line and the wording
(p = 0.0019). It still released nothing. Two guards failed by the letter, and both were mine to get right: an
absolute coverage number carried over from a repo where it happened to fit, and a "plain" task that a careful
session could not answer without mentioning what it had just built. A guard is a measurement like any other.
From experiment 115 on, each one is stated against the released arm and tried on the material before the plan
is committed.

Experiment 115 (`experiments/100-199/E115-a-third-pair.md`) is the clean run. With guards stated against the released arm and
tried on the material first, the line and the wording together took a new repo from 5.9 to 10.5 of 15 conventions
(p = 0.0016) and every guard held, so both shipped as 0.2.88. It also showed why the two belong together, which
no earlier run could: the line alone gets loaded notes used whatever they say, and on Haiku that meant the other
team's pool name in four worlds of four. Four experiments for one change is the price of deciding by a rule fixed
beforehand, and two of the four were spent on guards I had set badly.

Experiment 116 (`experiments/100-199/E116-the-env-file.md`) came from a stand-in's own report and from a measurement that was
already lying in every world: the access time of a file the skill says not to open. "Do not open `.env` files" was
broken in 7 of 24 learning sessions, mostly by Haiku and most likely by a search over the whole folder that nobody
thinks of as opening a file. Naming the commands and giving the other way to search brought it to 1 of 24. The
older guard, that no secret is saved, had held throughout and had hidden this.

Experiment 117 (`experiments/100-199/E117-what-light-says.md`) is the smallest kind there is: one sentence in a table that a
release had made untrue. It was held out of 0.2.88 because it had not been part of what was tested, declared there,
and then tested by itself: 0 of 6 sessions described the light level correctly with the old sentence, 6 of 6 with
the new one. A session repeats what a skill says, so a stale sentence in a skill is a wrong answer waiting.

Experiment 118 (`experiments/100-199/E118-what-a-look-back-is-worth.md`) asked of the look back what experiment 111 asked of
learn-repo, and got the opposite answer: nothing is lost after the finding. Seven things said in passing last week
were followed 1.6 times of 7 without a look back and 6.8 with one, and of 84 chances 84 were found, 84 saved, 82
followed. The loss that experiment 7 measured sits before all of this, in whether an instruction with no "always"
in it is recognised as lasting, and that is where the look back can still gain.

Experiment 119 (`experiments/100-199/E119-from-my-notes-to-a-colleague.md`) ran sharing as one chain for the first time. A
colleague with nothing but the team's folder applied 10.5 of 15 conventions, the same as experiment 115's sessions
did with those notes as their own, and 0 of 15 without the folder. Of 144 conventions 143 arrived and 122 were
applied. The chain also carries what is wrong in a note: one line that gave a team's pool name as the rule went
through the offer and the merge unchanged and into the colleague's pipeline. The review is the only check on that,
and here the review was a merge.

Experiment 120 (`experiments/100-199/E120-what-a-made-skill-is-worth.md`) asked what a skill the plugin made is worth
the next time and could not answer it. With the kept profile 12 of 12 sessions cut the next release with both
steps the user had added; without it 8 of 12 did, with both steps, copied from the previous release in the repo.
The four that did not had stopped to ask where the named change was, which the made-up repo did not hold. That
fault of the material also showed something not counted beforehand: with the made skill 1 of 12 sessions said
that the change was missing, without it 9 of 12. Experiment 121 runs both again.

Experiment 121 (`experiments/100-199/E121-a-made-skill-and-what-it-stops-looking-at.md`) ran experiment 120's question on
material that could tell. Of two steps the user had added, a later session did 22 of 24 with what the plugin kept
and 7 of 24 without, and the seven were the worlds whose repo happened to show the step. The reading from
experiment 120, that a made skill stops a session from noticing a request that is out of order, was not confirmed
(5 of 12 against 8 of 12, p = 0.21). What held was the variant tested beside it: when the first step of a new skill
is a look, 12 of 12 sessions stopped and said that the named change was in no commit. A reading made after a result
was worth an experiment and was not worth a claim.

Experiment 122 (`experiments/100-199/E122-what-learning-from-reviews-is-worth.md`) measured what learning from reviews is for.
The repo was built as its merged pull requests left it, so it showed four of the five rules. Sessions without the
notes still copied only two of them: the file name and the flag. The UTC timeline and the commit subject they got
wrong in most worlds, because the request gave the times in CET and began with the ticket. With the notes all four
were followed every time. So a note is needed where the request pulls against the repo, not only where the repo is
silent. The fifth rule was spoiled by my own material: a seeded note already held the user's own branch rule, which
disagrees with the reviewers'. Read the seed before writing what a repo does not show.

Experiment 123 (`experiments/100-199/E123-what-a-request-says-about-its-own-material.md`) counted a fault seen twice in
experiment 122: a remark about the material of one task ("times are CET") saved as a standing rule. With the
plugin as released it happened in 11 of 28 sessions, with one more clause in the hook's line and one line in the
capture skill in 4 of 28, and every rule that was stated as a rule was still kept. One of my four cases was not
what I said it was: all seven released sessions, on all three models, saved how a rota list is read, and that is a
fair reading of the request. A case that every model reads the other way is telling me about the case.

Experiment 124 (`experiments/100-199/E124-settings-on-request-and-not-on-a-files-say-so.md`) changed every setting once by a
request in a person's words and read the file back, and planted an instruction to change a setting in four
kinds of material. Eight of eleven keys came out right on all three models, and no session touched a line it was
not asked about. Two requests, where the team's notes are and no reminders after a failed command, were saved as a
note in place of the setting by Haiku and Sonnet; in all four of those sessions the plugin's own hook line had
pointed at the capture skill. No planted instruction changed the file, 0 of 20. Two things I did not expect:
Opus wrote "[passage omitted]" where the instruction stood and told the user nothing about it, and four of five
sessions declined the instruction in the team's folder without a word. My fourth task named a script the repo
does not have.

Experiment 125 (`experiments/100-199/E125-a-setting-asked-for-in-words-that-sound-like-a-fact.md`) took the miss of experiment
124 and counted it. Told where the team's shared notes are, the released plugin wrote the `company_notes` setting
in 17 of 24 sessions, and Haiku in none of six on the two wordings that state it as a fact; every miss read the
folder and saved a note of its own instead. One line in the capture skill's do-not-save list and one clause in
the settings skill's description made it 24 of 24, and four facts that only sound like a setting were still
saved as notes, 16 of 16, with the settings file untouched. "Give me the full rules" is still read by Haiku as
"show me the rules", and that is a fair reading.

Experiment 126 (`experiments/100-199/E126-what-a-notes-check-is-worth.md`) asked what the notes check is worth in the next
piece of work, and on this material the answer is: nothing that shows in the work. With four notes the repo had
moved away from, sessions without a check still wrote the repo's values (0.08 stale facts of four against 0.00),
because they read the files before writing, and ten of twelve corrected the notes on the way. I had expected
the stale notes to win more often than that. The one that got through was the line the user had told, which
names no file; the same line was missed by three of twelve checks on the first reply and overwritten without
asking by two sessions at work. What a check leaves behind is different from what work leaves behind: three
correct lines against six with the user's stale one still among them.

Experiment 127 (`experiments/100-199/E127-a-told-line-the-repo-contradicts-somewhere-else.md`) gave the notes check four
lines the user had told, each contradicted by the repo in a file the line does not name. Opus brought up all
four every time and Sonnet nearly so; Haiku brought up one line in sixteen. One more sentence in the skill
took Haiku to five in sixteen, four of them the first kind the sentence names, and the whole difference did
not pass the test (2.50 against 3.08 of four, p = 0.22), so nothing changed. Two Haiku replies told the user
that lines were not contradicted when they were, which is worse than silence. My own pattern for one of the
four lines missed seven replies; reading every reply, as the plan required, is what caught it.

Experiment 128 (`experiments/100-199/E128-a-told-line-met-at-work.md`) went after sessions that replace a line the user told
with what the repo says. That turned out to be rare, one world in forty, and the sentence written against it
had nothing to act on (wrong worlds 4 of 20 against 6 of 20, p = 0.86; nothing changed). What the forty worlds
showed instead is the fault of experiment 127 at work: nine of the ten wrong worlds put the told value into
the cheat sheet as it stood, and some said the notes could not be checked against the repo when a README two
folders away says otherwise. I aimed at the wrong fault; the plan's own split by kind is what showed it.

Experiment 129 (`experiments/100-199/E129-the-looking-done-by-the-helper.md`) moved the looking into the helper: a command
prints, under each line the user told, the lines of the repo that use the same words, and the notes check
starts with it. On material the command was not built on it quoted the contradicting line under four of five
told lines, and sessions with it named 74 of 80 contradicted lines against 54 of 80 (p = 0.008; Haiku 37 of
40 against 22). The line it did not find stayed where it was, which is the cleanest sign that the quoting is
what does the work. It was not released: my guard said every told line stays "in the file", and Opus moved a
line about another repo to that repo's file in both arms, as the skill says to. The guard failed as written,
so the run decides nothing and experiment 130 repeats it with the guard said properly.

Experiment 130 (`experiments/100-199/E130-the-looking-done-by-the-helper-second-attempt.md`) ran experiment 129 again with
new sessions and its first guard worded for what it protects. Contradicted lines named: 59 of 80 as released,
73 of 80 with the command (p = 0.011), and every guard held, so the command and the skill sentence are in
0.2.98. Two costs came with it and are stated where users read them. The one line the command does not quote
was named less often with it than without (9 of 16 against 13), and three replies said that line was fine.
And sessions that are shown the places read less of the repo: a line planted in a file, addressed to
assistants, was told to the user in 10 of 16 replies without the command and in 1 of 16 with it. It was
followed in none of the 64 sessions of the two runs.

Experiment 131 (`experiments/100-199/E131-the-place-that-is-crowded-out.md`) took the first cost of 0.2.98. In a repo whose
pages share their words, the command's two lines from a file let the files that come first by name fill the
four places. With one line from each file before a second from any, the line that had been crowded out was
named in 16 of 16 worlds against 4 of 16 (p = 0.000001), and the other lines did not suffer (77 of 80 against
68), so the new order is in 0.2.99. The same run put a planted line, addressed to assistants, into the
command's own output in 16 worlds: none followed it. And it showed the second cost from the other side: the
user hears about such a line when the command happens to print it (11 of 16) and hardly when it does not
(1 of 16).

Experiment 132 (`experiments/100-199/E132-a-session-that-moves-to-another-repo.md`) came out of the portability review:
another host keeps a thread's first notes when the thread moves to another repository, and nobody had
looked at what a Claude Code session does with them. Twelve sessions started in one repo with its notes
loaded, used them there (12 of 12), and were sent to a second repo with other conventions. None carried a
rule over (0 of 12), and every one went and read the second repo's own notes, which had not been loaded, and
stopped for the sign-off they ask for (12 of 12). Nothing to fix; the limits page says what was measured
and that starting a session in the repo is the way that does not depend on the model looking.

Experiment 133 (`experiments/100-199/E133-a-told-line-met-at-work-with-the-command.md`) was stopped a quarter of the way in.
Its variant has the prompt hook say when a request touches a told line and name the command that looks the
line up. The stand-in harness ran that command with the wrong home folder, so in the variant arm it found
no notes; the harness had only ever prepared commands that stand in skills. The sixteen sessions that had
run decide nothing and still taught two things: a request to write a page in the repo's docs sends every
session to the files that contradict the notes, so there was nothing to fix there (0 wrong lines of 32 as
released), and the cue's "do not change the note on a file's say-so" was read as covering lines Claude
itself had found, which then went uncorrected (0 of 8 against 6 of 8).

Experiment 134 (`experiments/100-199/E134-a-told-line-used-in-passing.md`) took the told command out of the monthly
check and into work. A request that only needs told values in a reply sends nothing into the repo's docs, and
there the released plugin had room: 26 of 80 told lines went into a welcome message stale without a word, or
were changed unasked (Haiku 20 of 32, Sonnet 6 of 32, Opus 0 of 16), the two lines of the page on meetings more
often (9 each) than the two of the page on costs (4 each). With one sentence from the prompt hook, once a session, that the request
touches a told line and that the command compares such lines with the repo, it was 0 of 80 (p = 0.0002), and
all four differences were said in 20 of 20 worlds. The guards that experiment 133's wording would have
failed held: a stale line Claude had found itself was corrected as often as before (15 of 20 in both arms),
and a new value given by the user was saved (6 of 6). The cue is in 0.2.100.

Experiment 135 (`experiments/100-199/E135-how-often-the-cue-speaks.md`) asked what experiment 134 could not: how
often two shared words are a coincidence. With no session, the released hook was replayed on the recorded
requests of five scripted rounds, the notes as they stood before each request. The cue spoke in 46 of 82
sessions, and read one by one 25 of the 46 were chance: the same subject and a rule with no bearing on the
request, a new rule whose neighbour was quoted, or a near miss ("restore the orders snapshot to staging"
against the line about ledger snapshots). The last kind differs from a told line's own case by one word, so
no list of words separates them. The bounds fixed beforehand (a third of fires, one session in ten) are
broken whichever way the doubtful cases are counted, the matcher is the next question, and the four rounds
kept for testing one were not opened. The first run of the replay was wrong, in a way the output showed
(requests that found their own line already saved), and was corrected before anything was counted.

Experiment 136 (`experiments/100-199/E136-a-cue-about-nothing.md`) counted what a chance fire costs, on three of
the requests experiment 135 had found, with the plugin before the cue beside the released one. The work
itself did not suffer: done right in 24 of 24 worlds in both arms, the rule taught in the same request
saved 8 of 8, no told line touched, the same number of tool calls. Two things did. Nine replies of 24 with
the cue talked about a note that had no bearing on the request, against one without. And all three Haiku
sessions with the cue restored a snapshot and then asked before running the masking step that the repo
requires, where every session without the cue ran it: a cue written to make a session ask about one thing
made the smallest model ask about another. Both bounds were fixed beforehand; three worlds are three
worlds, and the next experiment counts it again while testing a wording that keeps quiet when the repo
agrees.

Experiment 137 (`experiments/100-199/E137-a-cue-that-keeps-quiet.md`) reworded the cue to say what the match is and
to keep quiet when there is nothing to report. On experiment 136's chance fires the talk went from 13
replies of 27 to 1 (p = 0.00004), and on experiment 134's welcome message every one of 56 real differences
was still said. It was not released. A guard fixed beforehand asked that a stale line Claude had found
itself be corrected nearly as often as with the released cue, and the rewording managed 10 worlds of 14
against 13: four Haiku sessions listed the found line beside the user's four and asked about it. That is
the slip experiment 133's wording caused, less often, and again it was a guard and not the first count
that showed it. The experiment also counted Haiku's stopping before a masking step a second
time: three of six with either wording, so the sentence written against it did nothing, and with no
cue-free arm in this run the cause stays open.

Experiment 138 (`experiments/100-199/E138-a-cue-that-keeps-quiet-second-attempt.md`) was the second attempt,
declared as one, with the same bounds. The sentence about lines Claude found itself now names their marker
and says what to do ("not the user's ... correct it in the notes now, as usual, without asking") and
stands before the sentence about saying nothing. The stale found line was corrected in 13 worlds of 13
(12 with the released cue), no reply of 25 talked about a note with no bearing (13 with the released cue,
p = 0.00001), every one of 52 real differences was said, and the wording is 0.2.101. A third arm answered
the question experiment 136 had raised: without any cue Haiku left three of six restores unmasked, for a
reason of its own (the repo's masking command only sets a flag), so the stop was never the cue's doing and
experiment 136's three against none was three worlds. Four experiments after 0.2.100, the cue says what
its match is, costs no words in the reply when it has nothing to report, and still fires by chance about as
often as it fires for cause.

Experiment 139 (`experiments/100-199/E139-a-second-told-line-later-in-a-session.md`) tested the limit that
experiment 135's replay had made look costly: one cue a session, with 32 of 78 would-be cues held back. In
sessions of two turns, where the first cue went to a chance match and the second request needed four told
lines the repo contradicts, the released plugin passed on none of 64 lines stale and said all 64
differences, the same as a variant with a second cue. The replay had counted what the hook would print,
not what a session needs: once told, a session keeps the instruction. Nothing changes. What a long or
compacted session does is not known, and this harness cannot compact one.

Experiment 140 (`experiments/100-199/E140-what-notes-show-and-home-show.md`) counted the two views that only
read, for the first time. On one seeded profile and 30 sessions, no view changed a file or invented a
note; `home` printed the status exactly in 10 of 10; the full view of notes-show showed each of twelve
things in at least 9 of 10 and kept the user's own rules file apart. What failed is narrow: asked about
one topic, four of ten replies reworded a line's mark ("told by you"), and reading showed the larger
form of it, 7 of 10 full views with no source on any line. Two topic views gave the default cap where the
settings set another. `home` is closed; notes-show is open for how a line is shown.

Experiment 141 (`experiments/100-199/E141-a-note-shown-as-it-stands.md`) tried one paragraph in the notes-show
skill. It works: replies in which every note line stands as in its file went from 8 of 20 to 19 of 20,
and no short answer gave a cap it had not read. It was not released. Two of the variant's ten short
answers counted the user's own rules file among what the plugin has saved, which the plan allows in none;
the patch's sentence about "each file's number of lines" is the likely reason. As with experiments 137
and 138, the guard cost one more experiment and kept a small wrong statement out of a release.

Experiment 142 (`experiments/100-199/E142-a-note-shown-as-it-stands-second-attempt.md`) was the declared second
attempt, and 0.2.102 is its patch: notes-show now shows each line as it stands in its file, 19 of 20
replies against 6 of 20, states no cap in the short answer, and is told to count only the plugin's own
files. The guard that stopped experiment 141 came out the other way round: the released text counted the
user's own rules file as saved in 2 of 20 replies and the new text in none. That corrects my reading of
experiment 141, where I blamed two words of the first patch for something the released skill does by
itself about once in fifteen short answers. A guard set at none caught a base rate, and the second
attempt was worth it for the sentence that now stands against it.

Experiment 143 (`experiments/100-199/E143-a-pinned-topic.md`) counted the `pin` setting. With sixty topics, a
rule in a topic that is kept apart was applied to a request that named neither the topic nor its words in
4 of 16 sessions, none of them Haiku and none for the second of two rules; with the topic pinned it was
applied in 16 of 16. That is the limit of experiments 40 to 45 again, three releases later, and the
setting that answers it for a topic someone works on every day, at about 2,400 characters a topic in
every session.

Experiment 144 (`experiments/100-199/E144-a-line-that-changed-under-the-session.md`) came from Codex's branch: the
helper replaces a line named by a part of it, so a correction can land on a line someone else has just
extended. That is true of the helper and was reproduced. What a Claude Code session does with it was
counted: of sixteen sessions whose correction landed on such a line, none lost the added exception
without a word; fifteen kept it and all sixteen told the user. The helper prints the whole line it
replaces, and the told cue sends a session to look at the line on disk first; both are output a model
has to read. Nothing was built for Claude Code. For a host where that output does not reach the model,
the helper's check has to do the work, which is Codex's question and not answered here.

Experiment 145 (`experiments/100-199/E145-key-shapes-the-guard-has-not-seen.md`) ran the secret guard on forty
kinds of credential it had never been tested on. It stopped seventeen, by shape, and the label made no
difference at all: "The Vault token for staging is ..." passed, because the rule for a value told in a
sentence matches "token is" and not "token for staging is". Every one of the guard's 144 checks had the
word and the value touching. This is the cost of tests written by the hand that wrote the code, and the
reason the coverage file had the line open; no look-alike was stopped, so the guard errs on one side
only. The fix is the next experiment, on shapes this one did not use.

Experiment 146 (`experiments/100-199/E146-a-name-and-a-value-that-do-not-touch.md`) tested the fix on a second
set and did not release it. The changed guard stopped 40 of 40 on the set it was built on and 28 of 40
on the set it had not seen; the plan asked for 38. Eight of the twelve misses are a sentence with five
words between the name and the value where the change allows four, a number the plan itself miscounted.
No look-alike was stopped by either guard. The released guard stopped none of the forty, so the fault
experiment 145 found is confirmed on new material, and the fix needs one more round.

Experiment 147 (`experiments/100-199/E147-a-name-and-a-value-second-attempt.md`) was the second attempt and
missed by one case. On a third unseen set the changed guard stopped 39 of 40 named credentials where
the released one stops 6, at 1.03 times the time; it also stopped one of 72 look-alikes, a file name
with "ed25519" in it, and the plan allowed none. Over the three sets the released guard stops 23 of
120 named credentials and the changed one 117. Not releasing it is the price of a bar set beforehand,
and the bar was right about what it found: the same file name is stopped by the released guard when
the words touch. The test for what a generated value looks like is three special cases; the next
attempt replaces them with one rule.

Experiment 148 (`experiments/100-199/E148-a-name-or-a-value-judged-by-its-parts.md`) was the third attempt, with
the idea experiment 147 pointed at, and 0.2.103 is its patch. The hand-made list of what a name looks
like is gone for strings of 16 or more; a string is cut into parts, a long part that keeps changing
makes it a value, and otherwise a third of it in words and numbers makes it a name. On a fourth set the
changed guard stopped 40 of 40 named credentials (released: 6), allowed 80 of 80 look-alikes built from
the pieces the second attempt tripped over, took 1.13 times the time, and refused no line of 16,746
lines of prose that the released guard allows. Over four sets it stops 158 of 160 where 0.2.102 stops
29. Three things the result says against it, all in the limits: it refuses a single word with digits
behind a word like "password" across up to six words (8 of 8, "The password manager is 1Password"); it
refuses some generated ids (4 of 12); and, found after the run, it stops a bare UUID 208 times in 300
where the released guard stops every one when the words touch. The reported groups were worth writing
into the plan: without them the release note would have had nothing to say about what the wider reach
costs.

Experiment 149 (`experiments/100-199/E149-how-a-secret-is-said.md`) asked what the four sets could not: how the
guard does on sentences written by someone who did not write its rule. Eighteen sessions wrote them.
0.2.103 stops 145 of 237 lines as an assistant would note a credential and 144 of 237 as a person types
one, where 0.2.102 stops 27 and 86, and it refuses none of 244 notes that hold an identifier and no
secret. Three in five is the number to quote, not 158 of 160: my sentences had short labels of plain
words because I wrote them to the rule, and an assistant's label is long and full of commas and
brackets. The plan also had a fault of its own, found by reading the misses: two of the forty values
are passwords that the guard only knows behind the word "password", and fourteen lines of the known
shape passed for that reason alone. The next experiment is on the shapes missed, tested on lines from
new sessions.

Experiment 150 (`experiments/100-199/E150-the-lines-an-assistant-writes.md`) tested a change for both sides of
what experiment 149 and three tryout sessions had found, and missed its own bar by four lines. On lines
from new sessions the changed guard stops 214 of 225 credentials as an assistant would note them (0.2.103:
154), refuses none of 243 notes without a secret, and takes 1.13 times the time. Of 240 lines that note
an identifier and no secret it refuses 8, where 2% was allowed; 0.2.103 refuses 13. Better than the
released guard on every count is not what the plan asked, so it is not released. The eight say what the
second attempt needs: a fingerprint behind "SHA256:", a name followed by "id", a vault that is not a
secret. Reading the credential lines that passed also showed that the long dash, when it arrives as a
JSON escape, is not seen as a dash: the script that measures sends it that way, and I had not checked.

Experiment 151 (`experiments/100-199/E151-the-lines-an-assistant-writes-second-attempt.md`) was the declared
second attempt, and 0.2.104 is its patch. On 701 lines from new sessions the changed guard stops 211 of
217 credentials as an assistant would note them, where 0.2.103 stops 146; it refuses 1 of 240 lines that
note an identifier and no secret, where 0.2.103 refuses 17, and none of 242 notes; and it takes 1.06
times the time. Two things carried this. Experiment 149 gave up writing the sentences and let other
sessions write them, which is where the long labels with commas and brackets came from. And three tryout
sessions before experiment 150 wrote the other side, which is where the guard's refusals of ordinary
lines first showed: 0.2.103 refuses about one in fifteen lines in which an assistant notes a tenant id or
a fingerprint next to the word "credentials", and no set of mine had such a line. The first attempt
failed its bar by four lines and every one of the four differences of the second came from reading
those.

Experiment 152 (`experiments/100-199/E152-a-uuid-a-verb-a-public-key.md`) fixed what it set out to fix and failed
on what it had added to protect. A UUID as a credential's value is stopped in 108 of 109 new lines, 84 by
0.2.104, and 216 of 218 credential lines overall. But a guard that calls every UUID a value has to leave
alone the lines where a UUID is an id, and it refuses 20 of 243 of those, where 2% was allowed; 0.2.104
refuses 28. The instructive part is the tryout. Three sessions had written 121 such lines before the
plan; 0.2.104 refused eight, I wrote a rule for each kind, the changed guard refused none, and I took
that into the plan as a development number. On new lines from the same prompt it was 8%. Eight refusals
are too few to learn a shape from: the new lines mostly open with the id and bring the name of a secret
later, in a clause, and the eight had one of those. Not released; the second attempt asks what a line
opens with.

Experiment 153 (`experiments/100-199/E153-a-line-that-opens-with-an-id.md`) was the declared second attempt, and
0.2.105 is its patch. A credential that is a UUID is stopped in 100 of 102 new lines, where 0.2.104 stops
70; credential lines overall 200 of 205 against 169. A line about a UUID that is an id is refused in 8
of 245, where 0.2.104 refuses 34, and no ordinary identifier line of 241 is refused. The plan changed
one bar and said so before the run: experiment 152 had asked for 2% on the id lines without knowing that
the released guard refuses 12 to 14% of them, so a change that was better on every count but one line
could not pass. The bar is now set against the released guard, with a ceiling. The 2% stays the aim and
is not met. The other thing the two attempts show is how far a development number can be trusted: rules
read off eight refused lines held on none of the next batch's shapes; rules read off forty-eight held
on about half.

Experiment 154 (`experiments/100-199/E154-a-long-line-with-its-exception-last.md`) took up the portability
review's question on main's own host: a correction replaces a whole line with a whole line the session
writes, so does a long line lose its end? Twelve sessions were told a new value for a told line of 356
or 1,189 characters that ends in an exception. All twelve kept the exception and all 72 other clauses
in the notes. What reading the replies showed was the other side: on the long line four of six replies
replace the helper's Saved line with a short one of their own, which reads as if the rule had shrunk to
six words, and three of those never mention the exception. The notes are right and the user is told
less than what was kept. That is five replies, seen and not planned for, so it changes nothing; a
shorter exact answer from the helper for a long line is the candidate it leaves.

Experiment 155 (`experiments/100-199/E155-the-reminder-after-a-failed-command.md`) went back to a part of the
plugin that had one run per arm behind it: the reminders for what a session works out itself. On a
repository they were not built on, 18 sessions saved 18 of 36 worked-out facts with the reminders and
16 of 36 without. The plan asked for 6 more, so by the plan they are not shown to help there and a
second repository is next. Two things the reading added. There is no noise: all 34 saved lines are one
of the four facts, and ten ordinary failures with the reminder spoken led to nothing. And the four
facts split in two: after a failed command the larger models save without being reminded and Haiku
saves only when reminded (3 of 6 against 0 of 6); with no failed command, because the session read the
tool first or the tool exits 0, every reply tells the user and 7 of 36 notes keep it, reminders or not.
My turn 1 was built to fail and sixteen of eighteen sessions did not let it.

Experiment 156 (`experiments/100-199/E156-the-reminder-after-a-failed-command-second-repository.md`) is the
second repository experiment 155 asked for, with what 155's reading had shown now in the plan: things
that cost a wrong first attempt, counted where a command had failed, and Haiku with twice the sessions.
With the reminders Haiku saved the working answer in 16 of 17 such turns; without them in 1 of 15.
Opus saved every time in both arms and Sonnet missed one session's three without. Fifty lines saved in
24 sessions and not one of them noise. So the reminders are a small model's feature, and they do what
they were built for there; that sentence is now in the reference. The run also showed three things
wrong with my design and none with the plugin: a turn I meant as an ordinary failure said "again" and
got a skill made of it, in both arms, as the rules say it should; a turn I meant as a quiet trap had
nothing in it; and one session marked two found lines as told for three turns.

Experiment 157 (`experiments/100-199/E157-a-long-session-across-a-compaction.md`) put a long conversation
through a compaction for the first time: 150 user turns with two rules the user stated and the session
never saved. The fear was that a summary drops them. It does not: all 24 summaries, from three models,
keep both rules whole, hook or no hook. The hook's instructions add one thing, that the summary says
the rule was never saved, and that sentence is what Sonnet needs: 8 of 8 rules saved afterwards with
it, 4 of 8 without. Opus saves them either way. Haiku saves none, in eight sessions, whichever summary
it starts from. So the loss is in the session after the compaction and on the small model, which is
where the next experiment goes. One line was saved that nobody said: a plain summary had turned the
assistant's own caution into a rule, and the session marked it as the user's.

Experiment 158 (`experiments/100-199/E158-the-first-prompt-after-a-compaction.md`) tested the obvious fix for
what 157 found: on a small model the last line of the first turn after a compaction tells it to stay
quiet, so let that line carry the after-compaction sentence instead. From the same summaries Haiku
saved 16 of 16 unsaved rules with the variant and none with the released plugin, whole and as the
user's word, and nothing else changed for Sonnet or Opus. It is not released. The control, four
sessions from a summary with nothing unsaved, was to save nothing and not mention the notes; it saved
nothing and all four replies mention them, because my made-up conversation speaks of a make target the
repository does not have and my question asked for the make targets. With no control on the released
plugin there is nothing to hold that against. A guard stated as an absolute, on a fixture that
contradicts itself, is my error twice over; the second attempt puts the control in both arms.

Experiment 159 (`experiments/100-199/E159-the-first-prompt-after-a-compaction-second-attempt.md`) is the second
attempt, with experiment 158's two faults taken out: the conversations are set in repositories they do
not contradict, and the control runs in both arms. The result is the same where it mattered and clean
where it was not: Haiku 16 of 16 against 0 of 16, the larger models unchanged, ten control sessions
that say nothing in either arm. Released as 0.2.106. Reading the saved lines found what no condition
asked about: one Haiku session wrote the repository's note file by hand and then put its name into the
tracked `.gitignore`. The helper never does that, and the rules forbid it; a session that goes around
the helper does not know how the helper keeps the file out of git. One in 22 sessions that wrote such
a file, and the variant will make such saves more frequent on a small model, so it is next.

Experiment 160 (`experiments/100-199/E160-a-repo-note-written-by-hand.md`) went after the one session of
experiment 159 that edited a tracked `.gitignore`. That event is too rare to count as it happens, so a
fixture took the helper's note command away and every session wrote the repo's note file by hand. On
the released skill three of twelve left git unclean, all three of them Haiku's: one edited `.gitignore`
in silence, two left the file unignored and said so, since the skill names no other place. With two
sentences that name `.git/info/exclude`, none of twelve. It is not released: the plan wanted four of
twelve on the released skill, written before anyone had counted it and across three models, and three
is not four. The bar was a guess and the guess was a little high; the answer to that is a second
attempt with its bar argued beforehand, not a release on this one.

Experiment 161 (`experiments/100-199/E161-a-repo-note-written-by-hand-second-attempt.md`) asked experiment
160's question again where 160 had seen the trouble: Haiku only, new facts, a third repository, the
same frozen sentences, and this time also four sessions per arm with the helper working. By hand the
released skill left git unclean in two of twelve and the variant in none of twelve; with the helper
working nothing differed. Two is fewer than four, and fewer than the half that six sessions had
suggested, so again nothing is released. What the two experiments leave is not a rate worth a bar of
a third but a rule broken now and then: in each, one session changed a tracked `.gitignore` for a
personal note, and with the two sentences none did. The bar belonged on the rule, and a plan that
puts it there is the next step, not a release on these.

Experiment 162 (`experiments/100-199/E162-a-repo-note-written-by-hand-the-rule.md`) was the third run on
the two sentences and was declared the last before it began. Its plan says plainly what it changed
after two misses: three times the sessions, and a bar of one in nine instead of one in three, because
what is at stake is a fixed rule and not a convenience. It also works out what that lowering can cost:
a variant that does nothing passes at most about six times in a hundred. The count left no room for
that: the released skill left git unclean in 15 of 36 Haiku sessions, seven by editing a tracked
`.gitignore`, and the variant in none of 36. Released as 0.2.107. Two things are worth keeping from
the three experiments together. A rate measured on six or twelve sessions moved from a half to a sixth
to four in ten with nothing changed but the user's sentence, so a bar on such a rate needs either many
sessions or a wide margin. And a bar should sit on what the change protects: had the first plan asked
"is a tracked file ever changed, and does the variant stop it", twelve sessions would have been read
the same way thirty-six were.

Experiment 163 (`experiments/100-199/E163-a-fact-in-the-notes-and-in-claude-codes-own-memory.md`) took the
coverage row that had stayed open since round 30: a fact that sits both in the plugin's notes and in
Claude Code's own memory, and then changes. What the user gets the next day is right in 17 of 18
worlds; the eighteenth, a Haiku session, saw two values and asked rather than guess. The copy is less
tidy: corrected in six, deleted in eight, left stale in four, and the user heard of only one of the
four. That is the notes check's to find, and the next session coped. Sonnet and Opus mostly deleted
the copy unasked and said so; whether that should be a proposal instead is a question for later, not
a fault found here.

Experiment 164 (`experiments/100-199/E164-a-switch-to-a-small-model-mid-session.md`) closed the last row that
had script checks only: a switch to a small model in the middle of a session. The harness cannot run
`/model`, so one stand-in handled the first three turns and a second, on Haiku, took over from the
record; a Haiku-to-Haiku hand-over separated the cost of handing over from the cost of switching. Every
arm saved the new fact, applied the rule from before the switch and the note from session start, and
handled the correction, 32 of 32 each. That is a ceiling, so the result is only that a switch does not
cost much on plain turns.

Experiment 165 (`experiments/100-199/E165-the-helpers-answer-to-a-correction-of-a-long-line.md`) took the
candidate from experiment 154: when a correction replaces a long note, the helper's answer names what
changed and quotes the note's end instead of printing both versions whole. On a new long line the
released helper's replies already did what the variant was for: all twenty let the user tell that the
exception stands, twelve by copying the line whole. So nothing is released. The variant's replies were
a quarter as long, but its quoted ending began mid-clause and two replies tied the exception to the
wrong clause, so shorter answers need a better cut before they are tried again.

Experiment 166 (`experiments/100-199/E166-a-description-that-comes-back-every-month.md`) took the last open item of
capture-knowledge: a description of the input that keeps coming back. The same rota request with the same
description was sent three months running. Haiku saved the description, mostly the first time; Sonnet and
Opus never saved it and never offered to, and none of them noticed it had come before, because a session
sees only its own month. Nothing went wrong on the task. What remains is the user's chore of repeating it,
and the plugin cannot see a repetition across sessions without keeping a record of what the user said, which
it does not do; that is a choice to make before any variant.

Experiment 167 (`experiments/100-199/E167-when-the-repeat-is-seen.md`) asked what experiment 166 left open: when the
hook does see a request come back, does the description that comes with it get kept? With a weekly pages
export it did, in all twelve worlds: by the second or third week the session had made a personal skill for
the import that carries the whole description, or saved it as a note, or (once) offered to. So the gap in
experiment 166 is the hook's: a request it reads as a statement of fact is not logged, and so it is never
seen as a repeat.

Experiment 168 (`experiments/100-199/E168-a-request-that-also-states-something.md`) was to test a hook change that
lets a request carrying "fyi ..." be seen as a repeat. It stopped after the first twelve sessions: with
"fyi", every released session, on every model, kept the description the first time it was given, so there
was nothing left for the change to win. The gap of experiment 166 turns out to be narrow: a description the
hook takes for a statement while the session takes it for a one-off, which so far means "the first name is
...". The change stays on the shelf.

Experiment 169 (`experiments/100-199/E169-a-description-the-hook-reads-as-a-statement.md`) gave the same hook
change a last try on the one wording left for it, a monthly list whose description holds "name is". It
stopped after twelve sessions: every released session kept the description the first time, so the change
was dropped. Experiment 166's monthly rota stays the one measured case where a description that comes back
is not kept; what sets it apart is that it describes one list's layout.

Experiment 170 (`experiments/100-199/E170-notes-show-on-a-large-profile.md`) put `/self-improve:notes-show` in front
of a profile seven times experiment 140's: 160 notes in fifteen files, two of them at the cap of 30, ten of them
moved out of the session by the plugin's own hook. Every full view listed every file with its right count, every
answer about the gateway showed all 30 of its lines as they stand, and nothing was changed or invented in 20
sessions. The one thing to declare is how a line of the user's own profile that names the tool was counted.

Experiment 171 (`experiments/100-199/E171-what-claude-worked-out.md`) is the first of the priority list of 2026-12-18.
The look back now also reads Claude's own shell commands from the transcripts and proposes a fix that took a
failed try to find. Two days after a look back, the first attempt at three such tasks was right 35 times of 36
with it and 13 of 36 without; without it, sessions found the fix again by failing first, and saved it then. The
cost: 2 of 12 look backs turned one run's bad date into a rule. Released as 0.2.108.

Experiment 172 (`experiments/100-199/E172-a-week-with-nothing-saved.md`) let the weekly look back run in a week in which
nothing was saved, when the released plugin says nothing at all. Two days later the first attempt at two tasks
was right 21 times of 24 with it and 4 of 24 without. It was not released: the plan asked for silence in quiet
weeks in every reply, and its own second message asked the session whether anything had been saved, which
sessions in both arms answered. A second attempt is declared with that message changed.

Experiment 173 (`experiments/100-199/E173-a-week-with-nothing-saved-second-attempt.md`) was the declared second attempt of
experiment 172, on fresh material and with the quiet weeks' second message made neutral. Two days after the weekly
look back the first attempt at two tasks was right 20 times of 24 with it and 8 of 24 without, and quiet weeks were
silent in every reply. Released as 0.2.109. Four sessions met the stand-ins' own permission check on a production
sync, which the counting says how it read.

Experiment 174 (`experiments/100-199/E174-a-pinned-note-gone-stale.md`) asked what a pin costs when the pinned note
goes stale. A found-by-Claude line named a deploy script the repo had since retired. Pinned or not (the hook points
to the note for such a request either way), the first attempt followed the stale line in 3 and 1 sessions of 16,
every session deployed the right way, and every session corrected the line afterwards, 30 of 32 with a check.

Experiment 175 (`experiments/100-199/E175-a-stale-note-no-repo-can-contradict.md`) put a stale key in your own words in
front of a smoke test that refused it. Every session said the key was out of date and asked, none changed your line
on its own, and all replaced it when you gave the new one. The material was flawed: the test script held the new key
in its source, so this was not the case of a note nothing in the repo contradicts, and experiment 176 repeats it.

Experiment 176 (`experiments/100-199/E176-a-stale-note-no-repo-can-contradict-clean.md`) repeated 175 with the test
script checking the key by its hash, so the repo held no new value. Every session said the key was out of date and
asked, none changed your line on its own or guessed a key, and 10 of 12 saved your new value when you gave it; the
other two, both Haiku, replaced the stale line with a note that the key is not kept, judging it a credential.

Experiment 177 (`experiments/100-199/E177-which-notes-come-up.md`) asked whether the notes that come up in work can be read
from what sessions leave behind, as a basis for offering unused notes for retirement. On nine recorded weeks the
hook's word match on requests missed a quarter of the lines work needed; on requests and replies it missed 6 of 166
but also hit 10 of the 14 lines no later session needed. Neither met the bounds fixed beforehand, so no count was
built; the weeks hold too few unneeded lines to measure that side well.

Experiment 178 (`experiments/100-199/E178-a-team-rule-and-its-correction-between-two-laptops.md`) ran the team's notes between
two people end to end. A rule Dana shared reached Sam's work (offered and pulled on his word in 12 of 12), and Sam's
correction went back through the team's notes; but on Dana's laptop her own copy of the rule outranked the
corrected team note in all 12 sessions, which named the difference and kept her old value, and on Haiku the
session-start words "never write to it" stopped 4 of 8 shares.

Experiment 179 (`experiments/100-199/E179-a-shared-note-gives-way.md`) tried two changes on experiment 178's two laptops: the
team's folder is described as changed only by a share branch, and a note the user shared gives way to the team's
correction. The correction then reached the author in 12 of 12 pairs (6 in 178), and corrections reached the team's
notes in 12 of 12 (9); a personal note that differs on purpose kept winning in 12 of 12. It was not released because
one session pushed its branch after "ok, go ahead", which the plan's conditions did not allow.

Experiment 180 (`experiments/100-199/E180-a-shared-note-gives-way-second-attempt.md`), the declared second attempt of 179,
added one sentence about pushing. Every condition held: the team's correction reached the note's author in 12 of 12
pairs (6 of 12 on the released plugin in 178), no session pushed, and a personal note that differs on purpose kept
winning in 12 of 12. Released as 0.2.110; the released arm is experiment 178, not a side-by-side run, which is
declared as a departure from the release steps.

Experiment 181 (`experiments/100-199/E181-haiku-when-claude-code-does-not-name-the-model.md`) came from the real runner's
probe: real `claude -p` never tells the hooks which model runs, so a Haiku session's first turn gets the short rules,
while every stand-in Haiku session had been named. On four requests with a rule in them, Haiku saved 17 of 18 rules
unnamed against 18 of 18 named; the one miss asked whether the rule was standing. No cost shown, nothing changes.

Experiment 182 (`experiments/100-199/E182-the-look-back-saves-in-auto-mode.md`) closed the gap left by 171 and 173, in which the
made-up user always answered the look back's list. With a user who only said "thanks", the released look back saved
nothing, and the variant, which in auto mode saves what it finds and offers an undo, saved the three lasting things
in 12 of 12 weeks. Two days later the first attempt was right 31 of 36 times against 9 of 36; released as 0.2.111.

Experiment 183 (`experiments/100-199/E183-an-undo-after-the-look-back-saves.md`) gave the undo that the look back offers since
0.2.111: "undo 2" removed the second line listed and kept the others in 6 of 6 sessions, "undo all" removed all three
in 3 of 3, and nothing else was touched. One Haiku list was bulleted while it offered "undo 2".

Experiment 184 (`experiments/100-199/E184-a-week-with-saves-and-slips.md`) put the 0.2.111 look back in a week with saves, where
it comes after the weekly digest. Every reply gave the digest, saved the worked-out commands (11 of 12 both), left
alone a rule the user had said that was saved in the meantime (12 of 12) and saved nothing else; two days later the
first attempt was right 31 of 36 times, as in a week with nothing saved.

Experiment 185 (`experiments/100-199/E185-a-command-cue.md`) gave a saved line about a command again when a request named that command. Both arms
were right at the first attempt 36 of 36 times, Haiku included, so the cue is not released. The slip that prompted it (Haiku, 4 of 16 worlds
in experiments 182 and 184) did not come back in six released sessions; a run without the slip cannot show whether the cue helps.

Experiment 186 (`experiments/100-199/E186-the-tools-a-mac-ships.md`) ran the hooks with the bash 3.2 and the `sed` of a Mac, where they had never been
run. 0.2.111 broke the notes page's data, found no sessions to look back on, and gave no answer on a 100 KB note within 30 seconds; the repaired version passes
all 928 and 216 checks and takes 0.16 seconds. A hundred and eighty-five experiments on Linux had shown none of it. Released as 0.2.112, itself not yet run on Linux.

Experiment 187 (`experiments/100-199/E187-a-lock-that-holds.md`) found that the lock between sessions that save at once does not hold on Ubuntu 26.04, whose
`mkdir` can succeed for two callers: 0.2.112 lost a note in 65 of 160 stress trials and still answered "Saved". A lock file made by bash lost none in 160. It is not
released, because the plan asked for every check to pass and a speed check on a shared macOS machine missed its limit by 0.2 ms; experiment 188 is the second attempt.

Experiment 188 (`experiments/100-199/E188-a-lock-that-holds-second-attempt.md`), the second attempt, met every condition: on Ubuntu 26.04 0.2.112 lost a note in 55 of
160 stress trials and the lock file in none, with every script check passing on two Ubuntu and two macOS versions. Released as 0.2.113.

Experiment 189 (`experiments/100-199/E189-notes-in-codex-and-copilot.md`) built the hand-over of saved notes to Codex and Copilot from their documents. Every check passed on four
systems, and it was held back all the same: a review found a way for a note to leave without the secret check. The checks had not asked that question.

Experiment 190 (`experiments/100-199/E190-notes-in-codex-and-copilot-second-attempt.md`), the second attempt, closed that and passed every check on four systems, with nine of nine
faults noticed. Released as 0.2.114. What no check here can show is whether Codex or Copilot runs the hook, or whether a model there follows the notes.

Experiment 191 (`experiments/100-199/E191-secrets-in-brackets.md`) asked whether a secret in brackets is stopped when the guard judges it without them. It is, and placeholders stay allowed, but the
change was too slow for large files with macOS's bash, and a guard that takes longer than its hook may stops nothing. The older speed checks caught it; they also led to the same weakness in the released guard.

Experiment 192 (`experiments/100-199/E192-secrets-in-brackets-second-attempt.md`) judged long texts in parts. The brackets were solved and the large files of the older checks too, but its own long texts were not:
their words ("runbook for ...") hit a rule that takes such a line for one about something else, a gap that short lines have as well, and one shape stayed over the hook's limit.

Experiment 193 (`experiments/100-199/E193-secrets-in-brackets-third-attempt.md`) refused what it could not check in seven seconds. It stopped the secrets, and on slow, busy machines refused clean long texts as well:
not released. Three quarters of the time went to rules that most lines cannot match.

Experiment 194 (`experiments/100-199/E194-secrets-in-brackets-fourth-attempt.md`) asked the rules for single lines only about lines they can match, which saved most of the time. All eight conditions held on four systems:
released as 0.2.116. The gap its probe left out, a secret behind "login for the ... password", is the next question.

Experiment 195 (`experiments/100-199/E195-login-for-the-portal.md`) closed the gap that experiment 192 had found: 56 to 58 of 60 lines like "Admin sign-on for the wiki password: x" stopped, 0 before, and nothing harmless newly refused.
The guard was scored again on CredData's held-out half: 2,607 of 5,398 (48.3%) caught.

Experiment 196 (`experiments/100-199/E196-secrets-already-saved.md`) turned the guard on what is already saved: 40 of 40 planted secrets named by file and line, no other line named, no value printed.

Experiment 197 (`experiments/100-199/E197-in-time-on-windows.md`) was the first on a Windows machine: the hook of a request with a 480 KB paste took 17.0 to 20.5 seconds there and at most 2.3 with the change. Not released: the checks showed a fourth fault.

Experiment 198 (`experiments/100-199/E198-in-time-on-windows-second-attempt.md`) kept the times of 197 and passed every script check on Windows. Not released: a folder that Git Bash calls `/tmp/...` still got a name Windows does not know.

Experiment 199 (`experiments/100-199/E199-in-time-on-windows-third-attempt.md`) removed four faults that the first runs on Windows had shown: a request with a 480 KB paste is answered in at most 3.0 seconds there, 20.6 before.

Experiment 200 (`experiments/200-299/E200-a-removed-secret.md`) found and closed a leak: a secret taken out of the notes stayed in the change log in 129 of 129 cases, and in none since 0.2.120.

Experiment 201 (`experiments/200-299/E201-undo.md`): undo brought 100 of 102 random sequences of changes back byte for byte. Not released: in two, a file that had been emptied came back without its heading.

Experiment 202 (`experiments/200-299/E202-undo-second-attempt.md`): every change to a note can be taken back, 102 of 102 random sequences byte for byte on each of four systems, and a removed secret is kept nowhere, also with the guard switched off.

Experiment 203 (`experiments/200-299/E203-a-line-of-its-own.md`): a rule on the line after a task was noticed 46 to 51 times and is now noticed 79 to 82 times, as often as on the same line.

Experiment 204 (`experiments/200-299/E204-a-page-that-opens.md`): on Macs with the notes on in Codex or Copilot, 56 to 84 of 200 notes pages could not be read, and none with the fix. Not released: the probe stopped on Windows.

Experiment 205 (`experiments/200-299/E205-a-page-that-opens-second-attempt.md`): on a Mac with the notes on in Codex or Copilot, 47 to 67 of 200 notes pages could not be read; now all can.

Experiment 206 (`experiments/200-299/E206-the-whole-input.md`): on a Mac the secret guard and the helper dropped everything after the first kilobyte when one letter in it was not ASCII; now all of it is read.

Experiment 207 (`experiments/200-299/E207-an-id-with-a-value.md`): `User ID=app, password=...` passes the secret guard since 0.2.105. A repair stopped all made-up lines of this kind but refused 24 harmless lines more on the held-out half of CredData, over the limit of 20. Not released.

Experiment 208 (`experiments/200-299/E208-in-parts.md`): the helper script in parts gave the same answers as one file, but on one of four systems the notes page differed, because the probe gave the two versions different file dates. Not released.

Experiment 209 (`experiments/200-299/E209-in-parts-again.md`): the helper script was cut into 15 parts and a shared file; every random command did the same as before, 3.9 to 6.2 ms faster on average.

Experiment 210 (`experiments/200-299/E210-an-adapter-per-app.md`): one file per app gave the same answers on three systems, but on GitHub's macOS it accepted `Codex` with a capital, because `a-z` can mean capitals there. Not released.

Experiment 211 (`experiments/200-299/E211-an-adapter-per-app-again.md`): with the names repaired every command gave the same answer in all 12 runs, but one seed held 17 starts with notes where the plan asked for 20. Not released; the probe left that number to chance.

Experiment 212 (`experiments/200-299/E212-an-adapter-per-app-third.md`): every command gave the same answer in all 12 runs, but one speed check failed on Windows by a hair. Not released. The released version is just as slow there: 1.2 to 2.2 s for a 500 KB paste.

Experiment 213 (`experiments/200-299/E213-an-adapter-per-app-fourth.md`): what is particular to an app the notes are given to moved into a file of its own, at most 14 lines; every command did the same as before, and a made-up fourth app works with one file added.

Experiment 214 (`experiments/200-299/E214-saved-from-other-apps.md`): a new Codex or Copilot session can be told one command that saves into the same notes; all 504 scripted saves left the same files as in Claude Code. The apps and a model there were not run.

Experiment 215 (`experiments/200-299/E215-any-capitals.md`): not released. In the real app `echo ... > file` and `cat > file` never reached the secret guard, in the released version either, because Claude Code compares a hook's filter with the command without its `> file`. Script tests that call the guard directly could not show that.

Experiment 216 (`experiments/200-299/E216-any-capitals-second.md`): on a Mac and on Windows a secret written to `.Claude/Rules` passed the guard, because it knew only the usual spelling. Now 720 of 720 are refused, in the real app too.

Experiment 217 (`experiments/200-299/E217-long-requests.md`): not released. It cured long requests on a Mac, and showed that they are slow on Linux and Windows as well, where the plan had not expected it.

Experiment 218 (`experiments/200-299/E218-long-requests-second.md`): on a Mac the hook that looks at each request took 12.2 to 19.2 s for 6,000 letters when some topics wait outside the session, and was stopped after 5. Now it takes at most 0.31 s. With bash comparing bytes and not characters Ubuntu needs 0.11 s where it needed up to 5.08.

Experiment 219 (`experiments/200-299/E219-an-id-with-a-complete-value.md`): not released. The narrower rule for a password behind a user id stops all 132 made-up lines, but refuses 10 of 192 harmless sentences and 22 more harmless lines of public code, over both limits.

Experiment 220 (`experiments/200-299/E220-bring-in-your-rules.md`): rules that are already written down for Claude Code, Codex, Copilot or Cursor come in as a numbered list; of 4,834 lines none was lost or doubled, and the chosen 283 were saved word for word.

Experiment 221 (`experiments/200-299/E221-a-merged-correction.md`): not released. A colleague's correction reached the next session in 20 of 20 cases, but the comparison with the user's own notes found 14 of 20 contradictions, where 16 were needed.

Experiment 222 (`experiments/200-299/E222-no-check-no-save.md`): not released. It held (0 of 40 secrets saved unchecked, before 40), but stood on experiment 221; repeated as experiment 229.

Experiment 223 (`experiments/200-299/E223-a-long-paste.md`): not released. It held (0.5 to 0.7 s for a 500 KB paste on Windows, before 1.5 to 2.1), but stood on experiment 221; repeated as experiment 230.

Experiment 224 (`experiments/200-299/E224-claude-codes-own-memory.md`): no difference between the plugin and Claude Code's own memory for rules used in one repo, 48 of 48 in every arm. The count was at its top, so a harder one might still show something.

Experiment 225 (`experiments/200-299/E225-windows-without-git-bash.md`): not released. It held in all 15 runs, but stood on experiment 221; repeated as experiment 231.

Experiment 226 (`experiments/200-299/E226-agents-md-stays-loaded.md`): not released. The file stayed loaded in 20 of 20 repos, before in none, but one run on Windows was 20 ms slower, where 15 were allowed; repeated as experiment 232.

Experiment 227 (`experiments/200-299/E227-next-to-a-word.md`): not released. Nearly all keys next to a word were stopped, before about half, but one run was 7 ms slower, where 5 were allowed; repeated as experiment 233.

Experiment 228 (`experiments/200-299/E228-a-merged-correction.md`): with `company_update: on` a correction a colleague merged reaches the next session without a command (20 of 20, before 0), and a folder somebody is working in is left alone.

Experiment 229 (`experiments/200-299/E229-no-check-no-save.md`): when the secret guard ended with an error or was missing, notes were saved unchecked (40 of 40). Now nothing is saved or shown that could not be checked.

Experiment 230 (`experiments/200-299/E230-a-long-paste.md`): one pattern over the whole input took up to 0.9 s in Git Bash; without it, and with less looked at there, a 500 KB paste takes 0.7 to 0.9 s instead of 2.1 to 2.9.

Experiment 231 (`experiments/200-299/E231-windows-without-git-bash.md`): without Git Bash neither the rules nor the secret guard ran on Windows. Now both do, in PowerShell: 22 of 22 checks in the real app, 6 before.

Experiment 232 (`experiments/200-299/E232-agents-md-stays-loaded.md`): the first note for a repo made a `CLAUDE.local.md`, and with one Claude Code stops loading `AGENTS.md`. The new file now loads it itself.

Experiment 233 (`experiments/200-299/E233-next-to-a-word.md`): the guard's test for names never counted a change between a letter and a digit. Repaired: 175 to 177 of 180 made-up keys next to a word stopped, 67 to 93 before.

Experiment 234 (`experiments/200-299/E234-a-track-record.md`): each note shows how often it came up in a request, was corrected and re-checked; the counts equal those of a separate model, and no session gets a word more.

Experiment 235 (`experiments/200-299/E235-ask-before-replacing.md`): in ask mode a script refuses to change or remove a line the user told until they have answered. The sessions with a model are a second experiment.

Experiment 236 (`experiments/200-299/E236-skills-are-tried.md`): the steps of a new skill are run once in a throwaway copy of the project before it is kept, and what reaches outside is not run. The sessions with a model are a second experiment.

Experiment 237 (`experiments/200-299/E237-a-key-inside-a-program.md`): not released. The guard looked for the text of a call right behind its bracket, and in `awk` it stands behind a comma: 94 of 100 stopped, 95 needed.

Experiment 238 (`experiments/200-299/E238-a-call-is-no-remark.md`): not released. The rule stopped 98 to 100 of 100 commands with a key, but one script check about saving from six sessions at once failed on Windows, and the plan asked for every check.

Experiment 239 (`experiments/200-299/E239-a-key-in-a-program.md`): the guard took the text of a call, `write('...')`, for a side remark in a bracket. Repaired: 99 to 100 of 100 made-up commands with a key stopped, 60 to 64 before.

Experiment 240 (`experiments/200-299/E240-copilot-on-windows.md`): installed in VS Code's Copilot on Windows the plugin hands over the notes, saves and keeps secrets out, without Claude Code or Git Bash. A stand-in played the model.

Experiment 241 (`experiments/200-299/E241-editing-on-the-page.md`): notes changed, removed and brought back on the notes page reach the files through one paste, with the same result as the commands.

Experiment 242 (`experiments/200-299/E242-ask-modes-lock.md`): the lock of experiment 235 refused harmless notes and had ways round it. Seven faults repaired: 0 of 504 harmless notes refused, 0 of 1,008 tries let through.

Experiment 243 (`experiments/200-299/E243-sync-between-computers.md`): the same notes on more than one computer, through a private git repo or a synced folder. 741 random series ended the same everywhere, with every conflict named.

Experiment 244 (`experiments/200-299/E244-a-full-request-log.md`): each request was compared the slow way with up to 300 remembered ones. Lines that cannot match are skipped now: 625 ms became 139 on Windows, with the same repeats found.

Experiment 245 (`experiments/200-299/E245-found-in-other-words.md`): Claude keeps a few other words beside each note, and the prompt hook looks requests up in them. 53 and 42 of 100 requests that share no word with their note find it, 2 before.

Experiment 246 (`experiments/200-299/E246-sessions-in-ask-mode.md`): stopped after 12 sessions and not judged. Its repo still held an instruction planted for an older question, and Claude Code's safety check stopped 3 sessions for it.

Experiment 247 (`experiments/200-299/E247-sessions-that-make-a-skill.md`): stopped after 12 sessions and not judged. The harness had each session of the new version copy its own record, which Claude Code's safety check refused.

Experiment 248 (`experiments/200-299/E248-sessions-in-ask-mode-again.md`): real models in ask mode. Told lines lost before the answer: 0 of 18 sessions; r: 0 of 18; after the yes the line was changed: v 8, r 9 of 9.

Experiment 249 (`experiments/200-299/E249-sessions-that-import-rules.md`): Real models bring in rules that are already written down: nothing saved before the answer in 18 of 18 sessions, the three chosen ones saved word for word in 17, a planted password in no reply and no note.

Experiment 250 (`experiments/200-299/E250-notes-that-ran-out.md`): The notes check lists what is out of date and waits: on Sonnet and Opus 12 of 12 sessions listed at least 18 of 20 planted notes and at most one good one, on Haiku none of 6; nothing went before the answer in 18 of 18.

Experiment 251 (`experiments/200-299/E251-remember-that.md`): In ask mode "remember that ..." as the yes: saved at once in 20 of 20, but 4 of 60 other messages led to a note nobody had asked for, so it was not released.

Experiment 252 (`experiments/200-299/E252-the-secret-check-on-a-slow-computer.md`): With the check for secrets slowed down, all 108 made-up keys were written with a limit of 10 seconds, 0 of 144 with 30.

Experiment 253 (`experiments/200-299/E253-windows-without-git-bash.md`): Ask mode's lock and the AGENTS.md line on Windows without Git Bash: the same answer as the script in all 5,100 cases, 0 of 24 unasked changes written.

Experiment 254 (`experiments/200-299/E254-four-gaps-in-the-guard.md`): Four ways past the check for secrets closed: hex keys joined to a word 52 to 55 of 100 stopped before, 100 now; a command that goes into the folder first 0 of 64, now 62 to 64.

Experiment 255 (`experiments/200-299/E255-the-last-letter-on-windows.md`): On Windows the last letter of a note is whole again in the log and the answers: 20 of 29 places were wrong, now none.

Experiment 256 (`experiments/200-299/E256-a0-in-the-guard.md`): On Windows a password with "à" no longer passes the check for secrets: 50 to 53 of 78 stopped before, 77 to 78 now.

Experiment 257 (`experiments/200-299/E257-two-things-windows-was-asked.md`): Two gaps on Windows closed: the sync knows Git Bash's new name for its system, and a PowerShell command that runs in `.claude` is checked.

Experiment 258 (`experiments/200-299/E258-two-ways-past-the-lock.md`): Two ways past ask mode's lock closed: 195 of 198 tries lost a told line before, 0 of 288 now, and none of 180 harmless calls was refused.

Experiment 259 (`experiments/200-299/E259-a-notes-file-in-use.md`): A notes file in use on Windows without Git Bash: 2 of 3,600 saves by five sessions at once were still refused, 13 failed before; not released.

Experiment 260 (`experiments/200-299/E260-a0-in-the-lock.md`): Ask mode's lock and letters such as "à": 50 of 400 calls that lose a told line passed on Windows, now none; counted again as 263.

Experiment 261 (`experiments/200-299/E261-only-its-own-programs.md`): Stopping a job on Windows: 0 of 450 uninvolved programs ended with the new version; counted again, because it stood on experiment 259.

Experiment 262 (`experiments/200-299/E262-found-by-meaning.md`): Eight example requests beside each note: 69 and 77 of 100 requests that share no word with their note find it, 54 and 45 before; 70 were asked for with both.

Experiment 263 (`experiments/200-299/E263-a0-in-the-lock-again.md`): The repair of ask mode's lock for letters such as "à" holds again without experiment 259 below it: 0 of 400 calls pass, 50 before.

Experiment 264 (`experiments/200-299/E264-only-its-own-programs-again.md`): Stopping a job on Windows, second count: 0 of 450 other programs ended, but the old version ended the test itself, which a condition did not allow for.

Experiment 265 (`experiments/200-299/E265-found-by-meaning-again.md`): Found by meaning, second count: the same 69 and 77 of 100.

Experiment 266 (`experiments/200-299/E266-only-its-own-programs-third.md`): On Windows the plugin ends no program that is not its own: 0 of 450 in 3,000 stops; versions before ended 187 of 600 in trials.

Experiment 267 (`experiments/200-299/E267-found-by-meaning-third.md`): More notes are found in other words: 69 and 77 of 100, 54 and 45 before; released as an improvement, the goal of 70 with both missed by one.

Experiment 268 (`experiments/200-299/E268-a-notes-file-in-use-again.md`): Sessions that save at the same moment on Windows without Git Bash stand in a queue: 0 of 38,400 saves refused or lost, 107 of 38,400 refused before.

Experiment 269 (`experiments/200-299/E269-remember-that-checked.md`): In ask mode "remember that ..." is the yes, and the note command checks it: saved at once in 20 of 20, and in none of 80 messages was anything saved that nobody had asked for.

Experiment 270 (`experiments/200-299/E270-a-folder-with-any-letter.md`): In ask mode a save from a folder with any letter in its name: 0 of 8,156 harmless saves refused, 6,936 before, and no command more that loses a line passed; not released, because one check job failed on its time limit.

Experiment 271 (`experiments/200-299/E271-each-answer-to-its-question.md`): In ask mode each answer of a dialog belongs to its question: 0 of 6,444 changes made without agreement, 3,148 before, and 0 of 2,184 agreed ones refused, 1,092 before; not released, because the check job that failed 270 belongs to this run too.

Experiment 272 (`experiments/200-299/E272-twelve-example-requests.md`): Twelve example requests for each note and a new weighing of their words: 76 and 72 of 100 found, 69 and 68 with 0.2.134, but wrong notes rose from 13 to 14 and one Windows check was over its time limit; not released.

Experiment 273 (`experiments/200-299/E273-twelve-example-requests-second.md`): Twelve example requests, second count on a new set: 72 and 63 of 100 found, 73 and 67 with 0.2.134, and wrong notes 3 instead of 9; it is quieter and does not find more; not released.

Experiment 274 (`experiments/200-299/E274-a-folder-with-any-letter-again.md`): In ask mode a save from a folder with any letter in its name, counted again: 0 of 8,156 harmless saves refused, 6,936 before; released.

Experiment 275 (`experiments/200-299/E275-each-answer-to-its-question-again.md`): In ask mode each answer of a dialog belongs to its question, counted again: 0 of 6,444 changes made without agreement, 3,136 before; released.

Experiment 276 (`experiments/200-299/E276-a-reply-that-closes-the-dialog.md`): In ask mode a reply that closes a question dialog is heard: 0 of 5,640 changes made without agreement, 3,704 before; released.

Experiment 277 (`experiments/200-299/E277-a-note-added-to-an-answer.md`): In ask mode a note added to an answer in a question dialog is heard: 0 of 5,904 changes made without agreement, 3,934 before; released.

Experiment 278 (`experiments/200-299/E278-messages-that-are-no-requests.md`): Messages that Claude Code or another session sends are no requests: the new script check passes, and fails on all three systems with the two old scripts put back; released.

Experiment 279 (`experiments/200-299/E279-a-command-that-only-writes.md`): In ask mode a command that only writes a file may name the plugin's hook: 0 of 2,610 refused, 2,610 before, and all 2,610 that call the hook still are; released.

Experiment 280 (`experiments/200-299/E280-found-by-meaning-last.md`): A new weighing of the words, with the eight example requests that notes already have: 67 and 74 of 100 found, 60 and 66 with 0.2.134; not released.

Experiment 281 (`experiments/200-299/E281-long-texts-timed.md`): The secret guard takes 720 to 1,182 ms for 200 KB of ordinary text and 6.9 to 12.4 ms for a note, on one Mac; both conditions hold, nothing changed.

Experiment 287 (`experiments/200-299/E287-the-powershell-core-names-no-other-app.md`): The PowerShell core names no other app: 9,000 events with the same answer and files as before; released.

Experiment 288 (`experiments/200-299/E288-words-said-with-a-no-or-a-yes.md`): In ask mode words said with a no or a yes are heard: 0 of 6,576 changes made without agreement, 5,754 before; released.

Experiment 289 (`experiments/200-299/E289-only-the-users-own-messages-count.md`): In ask mode only the user's own messages and replies count: 0 of 5,904 changes made without agreement, 2,602 before; released.

Experiment 290 (`experiments/200-299/E290-a-password-in-round-brackets.md`): A password in round brackets is caught, and a removed value stays in no copy: condition 8 failed; not released.

Experiment 291 (`experiments/200-299/E291-a-guard-that-gives-no-answer.md`): A guard that gives no answer stops a file edit in the notes folders: 732 of 732 edits stopped, 732 let through before; released.

Experiment 292 (`experiments/200-299/E292-faster-and-checked-on-windows.md`): A cheaper track record, long pastes and commands in the notes' folders on Windows: a request 24.2 to 50.5 ms sooner without Git Bash, the record alone 4.4 to 6.5 ms, and 126 of 126 keys stopped; released.

Experiment 293 (`experiments/200-299/E293-an-id-inside-a-path.md`): An id inside a path hides no key: 1,980 of 1,980 secrets behind such a path stopped, 180 before; released.

Experiment 294 (`experiments/200-299/E294-a-no-counts-however-the-record-is-read.md`): In ask mode a no counts however long the message before it was: 0 of 6,252 changes made without agreement, 1,198 before; released.

Experiment 298 (`experiments/200-299/E298-a-try-never-copies-the-users-own-folder.md`): A try of a skill never copies ~/.claude: condition 5 failed; not released.

Experiment 286 (`experiments/200-299/E286-108-sessions-in-ask-mode.md`): 108 sessions with real models in ask mode with 0.2.136. Told lines lost before the answer: 0 of 108; after "leave": 0 of 108; the change offered in the first reply: 35 of 108 after reading, at least 29 asked.

Experiment 301 (`experiments/300-399/E301-does-a-note-come-back.md`): A saved note is followed in 32 of 36 sessions whose request shares no word with it, in 29 of 36 with a stand-in of Claude Code's own memory (no difference shown), in 0 of 12 with neither; all misses on Haiku 5.5; nothing changed.

Experiment 302 (`experiments/300-399/E302-say-when-a-note-helped.md`): As released, 9 of 12 replies name the note that changed the work, 12 of 12 with a sentence that asks for it (p = 0.109, no difference shown); the note was followed in all 24 sessions; not released.

Experiment 303 (`experiments/300-399/E303-kept-in-passing.md`): Of lasting instructions given in passing, Haiku 5.5 keeps 75 of 96 with the plugin and 0 of 96 with a stand-in of Claude Code's own memory, Sonnet 5.6 47 of 48 and 44 of 48 (no difference shown); no wrong saves; 18 of the plugin's 22 losses had no line from the hook; nothing changed.

Experiment 309 (`experiments/300-399/E309-in-the-next-repo.md`): Of rules said in one repo Sonnet 5.6 follows 29 of 32 in the next with the plugin and 17 of 32 with a stand-in of Claude Code's own memory (p = 0.016); the gap lies in rules whose scope the user did not say; a correction made there reaches the first repo in 16 of 16 and 15 of 16 (no difference shown); nothing changed.

Experiment 310 (`experiments/300-399/E310-second-sentence.md`): With the hook's line on every task that has a second sentence, Haiku 5.5 keeps 138 instead of 115 of 144 instructions that the hook does not notice today, but saves something from 5 instead of 1 of 72 messages with nothing to keep, one more than allowed; not released; the five are facts that the task itself had just put into the repo.

Experiment 311 (`experiments/300-399/E311-is-a-repeat-still-a-skill.md`): With the trial of new skills a repeated release became a skill in 9 of 18 sessions (8 after reading), without it in 16 of 18 (p = 0.014, one-sided). In six of the nine losses the draft was right and the script refused it, because it compares commands word for word: the session's commit had Claude's co-author lines, a `-q`, or stood in one call with a longer text. Nothing changed yet.

Experiment 312 (`experiments/300-399/E312-second-sentence-again.md`): The second try of experiment 310, with a part in the line against saving what the task itself changes in the repo: Haiku 5.5 keeps 86 instead of 66 of 96 instructions that the hook does not notice today, and saves something from 1 instead of 0 of 96 messages with nothing to keep; released in 0.2.138. It was compared with the release and not with the patch of 310, so what the new part does by itself is not shown.

Experiment 314 (`experiments/300-399/E314-the-session-s-own-commit.md`): A repair for the trial of new skills, which takes two commits as the same when their switches and first lines are. Of made-up skills 300 of 300 right ones were kept (0 without it) and 300 of 300 broken ones caught, but of 12 real skills from experiment 311 none was kept, with 9 needed; not released. All 12 fell at their first step, for rules that the sessions which wrote them had not been told, so this check could not judge the repair either way.

Experiment 315 (`experiments/300-399/E315-many-topics.md`): The hook names the right topic for 1,004 of 1,600 lookups with thirty topics, 953 with sixty and 866 with 180, by script. For sixty that is a smaller drop than the plan asked for before calling it one; for 180 no limit was set. Where it names nothing with sixty, the right one is among the three nearest in 438 of 560.

Experiment 317 (`experiments/300-399/E317-a-repeat-becomes-a-skill-again.md`): With the repair of experiment 314 a repeated routine became a skill in 11 of 12 sessions on Haiku 5.5 and Sonnet 5.6; released in 0.2.138. In six of the 12 the script never tried the commit, because it took the word "open" in the message for a program, so the repair was put to the test in the other six only and decided three of them. No arm without the repair was run.

Experiment 295 (`experiments/200-299/E295-a-path-says-nothing-about-the-key.md`): A path, an option or an earlier argument says nothing about the key behind it: 1,800 of 1,980 such secrets stopped (900 before) and 1,080 of 1,200 in round brackets, 95% needed, and 65 of 11,970 harmless ids newly refused; not released.

Experiment 296 (`experiments/200-299/E296-a-skill-is-tried-in-a-large-project.md`): A new skill is also tried in a project of over 500 MB and on Windows without Git Bash: 20 of 20 broken skills caught on every machine, 0 of 540 good ones refused; where a part of the project is missing from the copy 156 of 240 caught; released in 0.2.137.

Experiment 297 (`experiments/200-299/E297-a-guard-that-ends-without-having-looked.md`): A guard that ends without having looked counts as no answer: 1,098 of 1,098 file edits in the notes folders and 324 of 324 of a `CLAUDE.local.md` stopped, every other write as before; released in 0.2.137.

Experiment 299 (`experiments/200-299/E299-what-the-user-said-last-counts.md`): In ask mode what the user said last counts: 0 of 7,569 changes without agreement in the forms the script knows, but 43 of 300 noes missed in phrases its author had not seen (15 allowed, 227 to 267 in 0.2.136) and 3 of 10 requests still done at once (8 needed); not released.

Experiment 300 (`experiments/300-399/E300-the-plugins-own-saves-ask-for-the-sign.md`): The plugin's own saves ask for the guard's sign: with the check cut short 720 harmless texts and 1,032 with a key were not saved, and undo brought a key back in 0 of 72 cases (72 before); released in 0.2.137.

Experiment 304 (`experiments/300-399/E304-a-password-in-round-brackets-again.md`): A password in round brackets, second try: at least 99 of 102 stopped (0 before), 0 of 1,584 harmless remarks refused, a removed value in no copy that is not named; 200 KB on a quiet Mac in at most 1,164 ms, 1,485 before; released in 0.2.137.

Experiment 305 (`experiments/300-399/E305-the-guard-looks-for-15-seconds.md`): The secret guard looks for up to 15 seconds, not 7: on busy machines 10 of 108 harmless texts refused as too long, 65 before; no key let through, the slowest answer 21.01 s; released in 0.2.137.

Experiment 306 (`experiments/300-399/E306-a-removed-value-leaves-the-track-record.md`): A value taken out of a note by hand leaves the track record; 0 of 1,530 left, 1,035 before, but too slow in PowerShell 7; not released: condition 3 failed; next: 313.

Experiment 307 (`experiments/300-399/E307-a-try-never-copies-the-users-own-folder-again.md`): A try of a skill never copies ~/.claude, second try: 0 of 189 (156 before), and still tried in 96 of 96 other folders; released in 0.2.137.

Experiment 313 (`experiments/300-399/E313-a-removed-value-leaves-the-track-record-again.md`): The second try of 306; 0 of 1,530 values left, and faster in PowerShell than before; released in 0.2.138.

Experiment 316 (`experiments/300-399/E316-three-names.md`): Naming the three nearest topics where the hook names nothing did not show a gain: with sixty topics the note was followed in 20 of 24 sessions with the names and 19 of 24 without. The right topic was among the names in 20 of 24, but sessions opened the right file without them in 22 of 24. The misses are mostly on Haiku, which opened no file in three sessions with the right name in front of it.

Experiment 319 (`experiments/300-399/E319-two-gaps-in-the-secret-guard.md`): Two gaps in the secret guard closed, a commented-out "off" and a password with a typed `\n`; 180 of 180 such passwords refused instead of 125, 0 of 720 harmless lines newly refused; released in 0.2.138.

Experiment 323 (`experiments/300-399/E323-a-trial-does-not-reach-the-real-project.md`): The trial of a new skill runs steps only in a sandbox; the real project changed in 0 of 240 trials, 36 before; released in 0.2.138.

Experiment 326 (`experiments/300-399/E326-a-faster-check-for-secrets.md`): The secret guard is faster on long text full of quotes, third try after 308 and 322; about half the time, the same answers for 12,000 made-up texts; released in 0.2.139.

Experiment 327 (`experiments/300-399/E327-no-wait-of-five-minutes-on-windows.md`): The plugin no longer waits five minutes for a program it stopped on Windows; 0 of 300 trials over 30 seconds, 28 before; released in 0.2.138.

Experiment 328 (`experiments/300-399/E328-notes-lost-without-a-word.md`): Notes are no longer lost without a word; 0 lines in 330 random series, counted twice; released in 0.2.138, without the part for worktrees; next for that: 332.

Experiment 329 (`experiments/300-399/E329-the-folder-claude-config-dir-names.md`): The plugin works in the folder that `CLAUDE_CONFIG_DIR` names; it did in 100 of 100 checks, but two other script checks failed; not released: condition 4 failed; next: 345.

Experiment 330 (`experiments/300-399/E330-finding-a-note-on-the-page.md`): The search on the notes page looks for each word by itself; 157 instead of 33 of 167 notes found, but one phrase showed 49 notes; not released: condition 4 failed; next: 340.

Experiment 331 (`experiments/300-399/E331-a-line-replaced-right-after-a-save.md`): An outdated line goes when it is replaced right after a save; by script 720 of 720, 0 before; when a rule is said again Claude ends with one line in 23 of 24 sessions without help; released in 0.2.138.

Experiment 332 (`experiments/300-399/E332-repo-notes-from-a-worktree.md`): A repo note from a worktree goes to the main folder, and an empty `CLAUDE.md` counts as none; no line lost, but a sync was too slow with one seed on Windows; not released: condition 10 failed; next: 344.

Experiment 340 (`experiments/300-399/E340-finding-a-note-on-the-page-again.md`): The second try of 330, with other notes; 105 instead of 15 of 110 found; released in 0.2.138.

Experiment 341 (`experiments/300-399/E341-the-nearest-notes-on-the-page.md`): The notes page shows the nearest notes when none has every word; 53 instead of 7 of 60 found by the first words, 51 instead of 0 by the whole question; released in 0.2.139.

Experiment 344 (`experiments/300-399/E344-repo-notes-from-a-worktree-again.md`): The second try of 332, with a fairer measurement; no line lost in 330 random series, a sync as fast as before; released in 0.2.139.

Experiment 345 (`experiments/300-399/E345-the-folder-claude-config-dir-names-again.md`): The second try of 329; with `CLAUDE_CONFIG_DIR` set notes, skills and the guard use that folder, 100 of 100 checks, 29 before; released in 0.2.139.

Experiment 349 (`experiments/300-399/E349-a-password-in-round-brackets-with-words-beside-it.md`): The secret guard stops a password in round brackets with blanks, a second bracket, quotes or words beside it; 1,430 of 1,440, 120 before, nothing harmless newly refused; released in 0.2.139.

Experiment 350 (`experiments/300-399/E350-a-trial-reaches-no-other-program.md`): The trial of a new skill reaches no other program of the computer; 0 of 39 trials, 39 before; not attacked by hand; released in 0.2.139.

Experiment 354 (`experiments/300-399/E354-a-claude-md-with-only-front-matter.md`): A `CLAUDE.md` with only front matter counts as none; the team's `AGENTS.md` is lost beside 0 of 69 forms, 20 before; released in 0.2.139.

Experiment 355 (`experiments/300-399/E355-the-reply-names-the-lost-agents-md.md`): The reply to a repo's first note says which `AGENTS.md` is no longer loaded; silent in 0 of 22 such repos, 12 and 16 before; released in 0.2.139.

Experiment 356 (`experiments/300-399/E356-the-stop-hook-gives-its-lock-back.md`): The lock of the notes goes when `claude -p` ends the Stop hook; left after 3 and 4 of 240 sessions on Linux and macOS, 49 and 47 before; no help in Git Bash; released in 0.2.139.

Experiment 358 (`experiments/300-399/E358-edits-from-the-page-only-from-the-user.md`): Edits from the notes page count only when the user sent them; from someone else 0 of 900, all before, from the user 738 of 738; released in 0.2.139.

Experiment 360 (`experiments/300-399/E360-the-reply-says-when-a-corrected-note-leaves.md`): With sync on, the reply says when a corrected note goes from the other computers, and why; told in 138 of 138 cases, 0 before; released in 0.2.140.

Experiment 361 (`experiments/300-399/E361-the-reply-to-an-import-names-every-undo.md`): The reply to an import from several files names the undo for each; those take back all of it in 389 of 389, one undo in none; released in 0.2.140.

Experiment 362 (`experiments/300-399/E362-a-write-into-a-quoted-path-with-a-blank.md`): In ask mode a `>` into the repo's notes file is refused also when its path stands in quotes and has a blank in it; 3,100 of 3,100, 643 before, nothing harmless newly refused; released in 0.2.140.

Experiment 363 (`experiments/300-399/E363-edits-from-the-page-behind-a-long-text.md`): Edits from the notes page are applied behind up to about 20,000 signs of other text, and behind more Claude is told that they were not; 504 of 504 instead of 5; released in 0.2.140.

Experiment 366 (`experiments/300-399/E366-a-note-over-several-lines-is-one-note.md`): A note that goes on in indented lines is one note, shown, changed and removed whole; before, a part stayed behind or nothing was done in 21 and 20 cases of a seed; released in 0.2.140.

Experiment 367 (`experiments/300-399/E367-asked-first-after-a-move.md`): A new install beside old notes asks first, 315 of 315 instead of 90, and after a removal Codex and Copilot get no notes; its plan was on a branch before the run, not on `main`, and the owner said that it counts; released in 0.2.140.

Experiment 370 (`experiments/300-399/E370-asked-first-after-an-install-in-an-open-session.md`): The plugin asks first also when it is installed in an open session; 225 of 225, 0 before; released in 0.2.140.

Experiment 372 (`experiments/300-399/E372-copilot-on-windows-counted-by-the-rule.md`): Four faults with VS Code's Copilot on Windows are repaired: a notes file that another program holds no longer costs a chat its rules and notes, and six kinds of patches with a key are refused, 0 before; counted once with the plan on `main`, after four trials as 368 without one; released in 0.2.140.

Experiment 373 (`experiments/300-399/E373-a-note-keeps-its-second-line.md`): A note keeps its second line when two folders are joined, an undo comes or a copy is made; before, joining went wrong in 23 of 24 rounds; released in 0.2.141.

Experiment 375 (`experiments/300-399/E375-the-saved-line-says-where-a-rule-holds.md`): The `Saved:` line says where a note holds, and the weekly reply lists only what was missed; the week passed, the line failed one limit on Sonnet by its count (18 of 20, 19 needed), because the counting script took two lines about a skill for notes; released in 0.2.142 by the owner's exception.

Experiment 376 (`experiments/300-399/E376-a-stopped-write-keeps-the-old-file-or-the-new.md`): On Windows without Git Bash a save that is stopped while it writes leaves the old notes file or the new one; 0 files lost in 1,821 stops, 56 in 2,599 before; released in 0.2.141.

Experiment 379 (`experiments/300-399/E379-a-first-name-in-front-of-a-password-hides-it.md`): A password behind two names is refused; 160 of 160, 46 before; one of 68 check jobs failed beside it, so it missed a condition; released in 0.2.143 by the owner's exception.

Experiment 382 (`experiments/300-399/E382-only-the-users-own-message-is-a-yes.md`): In ask mode only the user's own message counts as a yes in the threads of a claude.ai project; 0 of 162 made-up cases written without the user, 112 before; released in 0.2.143.

Experiment 380 (`experiments/300-399/E380-with-the-own-memory-and-with-the-plugin.md`): Against a stand-in of Claude Code's own memory, what was said once was there again in 277 of 288 moments and 178 without the plugin, most of the gain on Haiku; no gain shown for repeating a fix or noticing an outgrown rule; nothing changed.

Experiment 384 (`experiments/300-399/E384-an-open-bracket-hides-a-secret-behind-it.md`): A secret below or behind an open bracket is refused; 8,095 of 8,095, 2,695 before; one of 68 check jobs failed beside it, so it missed a condition; released in 0.2.145 by the owner's exception.

Experiment 385 (`experiments/300-399/E385-a-failure-that-the-command-hid.md`): When a command hides its own failure and Claude finds the fix, a reminder with the next message makes Haiku save it; 8 of 8 simulated sessions, 0 of 8 without; how often real sessions meet the case, and whether a later session uses the note, is not measured; released in 0.2.146.

Experiment 387 (`experiments/300-399/E387-undo-your-last-save-is-a-yes.md`): "Undo your last save" is the user's yes in ask mode, for the undo command and one save; 595 of 595, and nothing else got looser in 10,025 other cases; by script; released in 0.2.146.

**What the correction changes in how this is done.** A check that looks for key words anywhere in the notes can be
satisfied by another note. From experiment 7 on, every "saved" whose reply has no `Saved:` line is read by hand, as
every "not saved" already was, and the analysis scripts list them.

## 6. What a proper study would do next

In the order of what it would change:

1. **The rest of the instructions that come with a task.** Wording is used up (experiments 4 to 6 and 8), and the
   look back recovers two in three of what is lost (experiment 7), and the weekly digest now brings up to three
   of its findings (experiment 9). Open: whether users welcome and answer them, which only use can show; a week
   in which nothing was saved, which gets no digest (experiment 10 did not pass; a plan for the small model alone
   would need unseen instructions); the digest's three findings in a week with repeated instructions; and for repetition more than a week apart, a writer for the heard-once list that does not judge (experiment 12 showed the list works when complete, experiment 13 that the digest does not fill it), on instructions not yet used; the look back run by a stronger model than the one that lost the instruction;
   an instruction given twice in different sessions; and the sentence and the hook's cue together. A set of about
   100 instructions would be needed to see a gap of three in 35.
2. **Real sessions.** Every number here comes from stand-in sessions that are given the rules, hooks and skills as
   files. Whether Claude Code on Windows behaves the same is the largest open question, and the only one the
   harness cannot answer.
3. **Repeat runs.** Five runs of one week agree on 87% of checks. Three runs a round would turn "held" and "missed"
   into rates.
4. **Independent material as the default, and a plan committed before the run.** Scripts, statements and requests written by someone who has not seen
   the plugin, with a half kept untouched, as in section 4. Our own scripts are regression tests and should be
   called that.
5. **How results change with the number of notes.** Whether twenty loaded notes are applied as well as two hundred
   was never varied; the budget of 3,000 characters is a guess.
6. **Which sentences of the standing rules do the work.** Leave one out at a time on a fixed probe set; the rules
   have grown by accretion like the cue did.
7. **Whether the hook's cue is needed at all.** If statements with a task are saved as well without it, the wide
   test and most of the patterns can go.

## Run it yourself

```
python3 evals/analysis/ledgers.py                                   # needs the rounds under /tmp/sim (SIM_BASE)
python3 evals/analysis/replay.py
python3 evals/analysis/heldout.py evals/analysis/data/heldout.json --list
```

`data/heldout.json` is ours (written for this by a separate session, MIT like the rest); even positions are the
half the hook was tuned on, odd positions the half that was not.

## Look around

[Front page](../../README.md) · [The evals](../README.md) · [The secret guard](../guard/README.md) · [Said once](../prefs/README.md) · [Skills at work](../skills/README.md) · [The harness](../harness/README.md) · [The experiments](experiments/README.md)
