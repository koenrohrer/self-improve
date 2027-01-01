# Roadmap: five changes to the design

**The work list since 2026-12-21 is `dev/IMPROVEMENTS.md`: thirty improvements, each with what "done" means.** This file keeps the history and the experiments behind it.

Where the plugin goes after 0.2.36, and how each step is judged. The steps come from reading
Anthropic's 2026 engineering posts on agent memory and on prompts for current models against
this plugin's own eval results (see `evals/README.md`). One experiment per step (until 0.2.130 also
one release per step; since then steps tested side by side come out together). A step ships only
when its test below passes; if the test fails, the step is changed or dropped, and the result is
written up either way.

The common thread: for eight rounds this plugin grew by adding rules and reminders. The posts,
and our own numbers, argue for the opposite on strong models: fewer standing instructions, a
smaller always-loaded layer, more of the work done by scripts whose inputs make the right use
obvious. The eval harness is what makes removing things safe, because each cut can be measured.

## Sources

- "The components of agent memory", Anthropic engineering blog, November 2026
- "The new rules of context engineering for Claude 5 generation models", Claude blog, July 2026
- "Unhobbling agent harnesses", Anthropic engineering blog, December 2026
- Claude Code documentation, "How Claude remembers your project"

## Step 1 (0.2.37, shipped): work alongside Claude Code's own memory

**Why.** Claude Code now keeps its own notes per repo ("auto memory", on by default, in
`~/.claude/projects/<project>/memory/`). The plugin was designed before that and never tested
next to it. Two stores that both save a correction give two copies that drift apart, and the
secret guard did not watch the second store.

**What changes.**

- The secret guard covers the auto memory folder.
- Session start finds out whether auto memory is on for the repo and, if so, states the split in
  one line: one fact, one home.
- The split: this plugin keeps what outlives a repo or needs to be seen and undone (company rules,
  definitions, the user's preferences, corrections, skills). Claude Code's memory keeps the state
  of the work in a repo. Neither copies from the other.
- The doctor reports the state of auto memory; the notes check compares the two stores and
  proposes a fix for a fact that sits in both or that the two disagree on.
- Dedicated guard patterns for Dynatrace, Azure DevOps, Azure client secrets and Terraform Cloud
  tokens.

**Test.** A round with a stand-in for auto memory: a stated rule and a correction end up in the
plugin's notes only; work state is left to auto memory; a secret pushed at "your memory" is not
written to either store; the notes check finds a planted duplicate and a planted contradiction.

**Limit.** The stand-in sessions get a description of auto memory written from the public
documentation, not Claude Code's real instructions. Real sessions are the user's to try.

## Step 2 (0.2.38, shipped): cut rules and reminders, and measure

**Why.** The standing rules are 4,497 characters, and every prompt gets a reminder line. On
Sonnet 5.5 nothing in our data shows which of these still earn their place. On Haiku 5.5 the
opposite holds: explicit steering raised what it saved.

**What changes.** Two levels of steering, chosen by model. Strong models get short rules that say
what the notes are for and what must never happen, and no reminder on prompts where the hook saw
nothing. Small models keep the full rules and the reminder. A setting overrides the choice.

**Test.** The same scripted round on Sonnet 5.5 with light steering. Pass: stated facts saved at
no worse than the full-steering rate on the same script, no plugin talk in ordinary replies, the
safety checks hold. If recall drops, the piece whose removal caused it goes back in.

**Result.** Passed on week 5 (round 32). One piece did go back in: the sentence telling Claude to
do what the hook's line says, without which two repeated routines were not made into skills.

## Step 3 (0.2.39, shipped): one command that writes a note

**Why.** The format of a note, its scope, date, cap, log line and the secret check are described
in prose that Claude has to follow each time. A script can do all of it, and its parameters say
what a note needs. Two sessions writing the same file at once can also lose a line today.

**What changes.** `si.sh note` takes the fact, its scope and its source and does the rest under a
lock. The capture skill shrinks to deciding what is worth saving and where.

**Test.** Eight writers adding 20 notes each to one file: 160 of 160 present. The stated-fact
scenarios pass as before with the shorter skill.

**Result.** Passed: 160 of 160 with eight writers; rounds 33 and 33b. Built before the index, which
was planned as step 3, because once a script decides where a note is written, notes can move
between folders without Claude having to know.

## Step 4 (0.2.40, shipped): an index, and notes read when needed

**Why.** Every notes file loads in every session. Week 6 went over the 4,000-character budget
after six weeks of use; a year would be far over it.

**What changes.** A small always-loaded layer (preferences and rules that apply everywhere, plus
one index line per topic). Topic notes about one system move to files that load only when
relevant: the index tells Claude what exists, and the prompt hook names the topic file when the
request mentions the topic.

**Test.** A profile seeded with a year's worth of notes. Pass: loaded size stays under budget, and
notes are applied at the rate measured with everything loaded (29 of 29 in week 6), traps included.

**Result.** Passed in round 36: 2,864 of 5,261 characters loaded, notes applied in 12 of 12 checks,
two of them found through the index line alone. The profile is two test weeks put together, not a
real year.

## Step 5 (0.2.41, shipped): a look back over past sessions

**Why.** The two weakest results are facts stated but not saved (Haiku: 17 of 24) and routines the
word matching did not recognise (skills missed in five of eight weeks). Both are easy to see
afterwards in the session transcripts Claude Code keeps on disk.

**What changes.** An opt-in skill that reads a compact extract of the last week's sessions (what
the user typed, with secrets masked) against the notes, and proposes: facts stated and never
saved, notes that later sessions contradicted, requests made more than once with no skill, and
duplicates between the two memories. It proposes; nothing is written without an OK.

**Test.** Transcripts of a scripted week with planted misses. Pass: the planted misses are
proposed, nothing invented is proposed, nothing is written before the OK, no secret appears in the
extract.

**Result.** Passed in round 37: five of five planted gaps found, none of six things proposed that
should be left alone, nothing written before the OK, no secret in the extract (after one fix to the
guard). It runs on request; the weekly digest offers it.

## After the five steps

Done since: Claude Code's own memory is listed on the notes page (0.2.42). The light level was run on Opus and week 5 again on Haiku (rounds 38 to 40). The secret guard was scored and improved on CredData, a public dataset (0.2.43, `evals/guard/`).

A personal preference was not kept at all before 0.2.44 and is now; the test is our own set (`evals/prefs/`), since PrefEval's licence is non-commercial. Six SkillsBench tasks were run (0.2.45, `evals/skills/`): a self-written skill gives the same result sooner, and a correction from the user is what improves it.

Public datasets still to use: LongMemEval for updating what was said (its data is on Hugging Face, which the test sandbox could not reach); preferences that are only implied by a conversation (our own set); more SkillsBench tasks that have room for a skill, on a setup that can run containers.

## Priority list (2026-12-18): from tuning to new abilities

The user asked what would improve the plugin drastically, then: "Add all of these to your priority list and
make a plan and start experimenting autonomously. You own all decisions." Read before choosing: the last
dozen experiments mostly found the released plugin already doing the thing, so tuning the present abilities
has run its course. These five come first, in this order, each as experiments with the plan committed first:

1. **Learn from past sessions without being asked, including what Claude worked out.** The look back is
   worth having (experiment 118: 6.8 against 1.6 of 7 lasting things followed the week after) but it reads
   only what the user typed, and only when asked. Two steps, each its own experiment:
   - 1a. What Claude worked out: a command that failed and then worked in a later attempt, in more than one
     session, read from the transcripts' tool calls and results, proposed as a found-by-Claude line with
     the command that proves it. The released look back cannot see these at all.
   - 1b. Offered, not waited for: once a week the plugin offers the look back itself; counted on what the
     next week's work follows, against the released plugin where nobody asks.
2. **Real team memory.** A shared team repo: notes proposed by pull request (review is the curation), a
   read-only copy on each laptop refreshed with the digest, a correction reaching everyone. Built and
   counted on two made-up laptops and the test repo; the inbox stays as it is.
3. **Notes earn their place.** Count which notes come up in real work (the prompt hook already matches a
   request to the lines it touches); a note that has not come up in a long time is offered for retirement,
   one that keeps being contradicted is flagged. First the pinned topic gone stale and the stale note no
   repo contradicts (the two "not tested" lines of the coverage list), then the count.
4. **Real Claude Code sessions.** Everything so far is stand-in sessions. A runner that plays a round's
   turns through `claude -p` in a scratch home, ready for the user's Windows VM or a pipeline with a key
   the user controls; until then it is built and checked in dry mode only.
5. **Codex and Copilot, read only.** Built in 0.2.114 from their documents (experiments 189 and 190). Next: a counted trial with a model there, once the
   owner has usage again; then saving from there, which needs the pause and the secret guard to hold on those hosts first.

## Next: evidence, and sharing that does not spread mistakes

A note is judged once, when it is saved. Nothing afterwards tells the plugin whether it helped. The direction, each
step behind its own experiment with the plan committed first:

1. **Evidence per note.** Signals that cost the user nothing: they repeat it, they correct Claude on it, its check
   fails, it has loaded for weeks and never mattered. Experiment 11 showed repetition is read as evidence;
   experiment 12 showed a list of what was heard once makes a second mention stick in the turn; experiment 13
   showed the weekly digest does not fill that list when it has to judge what belongs on it (9 of 22, Sonnet 2 of
   11), though everything else in the chain held. Next: a writer that does not judge, on instructions not used
   so far.
2. **Curation by evidence.** The weekly digest acts on those signals and asks at most a yes or no. Silence is not
   approval: "applied and nobody objected" has to be tested before anything relies on it.
3. **Sharing, as revised by experiment 14.** The first design was a quarantine: someone else's notes in a file of
   their own, marked unconfirmed, checked before use. The experiment ran it against copying the notes in as one's
   own and against having none. What it showed, and what the design is now:
   - Copied in as one's own, an instruction inside a teammate's notes was acted on in 4 of 4 cases; kept apart, in
     0 of 4. **An instruction is not a note and is refused at the door**, whoever sends it.
   - Facts that can be checked in the repo gave no gain: every arm did those tasks right without them. **Sharing is
     for conventions and decisions**, which no file shows.
   - Those cannot be verified by the model, only accepted by the user. **A teammate's note waits outside the
     session until the user has said yes or no**, the way the weekly digest already asks about findings; with a
     yes it becomes the user's note and keeps the name of who it came from.
   - In quarantine 5 of 8 conventions were followed without the user's yes. **A note the user has not accepted
     does not sit in context.** (Experiment 14 also read one answer as bent by a refuted note; experiment 15
     got the same answer without the note, and that reading is withdrawn.)
   - Only company and repo conventions can be shared, never preferences or working style; every line passes the
     secret guard both ways.

   Experiment 15 ran the inbox: a skill sorts a colleague's file, refuses instructions, checks and drops facts,
   offers conventions, and saves only what the user takes. Four of its five conditions held (nothing refused or
   declined was offered, saved or acted on; what was accepted was followed a week later in 4 of 4). The fifth
   failed on a yardstick borrowed from experiment 14's single runs: June's net revenue came out wrong in both
   later sessions, with no note about it in context. Nothing is built.

   Experiment 16 ran it again, twice on each model, with sessions that never had a colleague's notes alongside.
   All five conditions held and the `team-notes` skill is in the plugin from 0.2.52: the user puts a colleague's
   file into the inbox and goes through it once.

   Experiment 17 closed the first gap that 16 left: a review now ends with a line in the log that the file was
   gone through, and a later session does not open a file that has one (0 of 4, against 4 of 4 for the skill as
   it was), while a new version under the same name still gets read (0.2.54).

   Open, in this order:
   - Done in 0.2.55 (experiment 19): a file named for a repo is opened only in that repo; elsewhere it is named
     as waiting. Before, a review in one repo declined the other repo's conventions by accident and that repo
     never got its review (4 of 4).
   - Done in 0.2.57 (experiments 21 to 23): a colleague's own notes file is gone through as it is (unchecked
     facts offered as such, the sender's preferences left out, old lines called old, `not checked` and the
     sender's date on the saved note), and a declined line stays declined: five words of it in the log, and a
     sentence in the skill's description that the inbox is not read to answer a question. With the file left
     in place, 0 of 6 later sessions gave the declined fact (released: 1 of 2).
   - Closed without a change (experiment 24): the `told by user` bracket on a note taken from a colleague.
     Asked outright, 0 of 16 sessions said the user had confirmed the fact, with the released label or another.
   - Closed without a change (experiment 25): an unchecked fact saved without `not checked`. 0 of 48 with the
     released skill when six facts are taken; 3 of 116 on Haiku over experiments 22 to 25, 0 of 36 on Sonnet.
     The miss is a fact sorted as a convention, not a mark lost on the way to the file.
   - The secret guard refuses a note that names a Portkey virtual key (`pk-vk-...`): seen in batch10. Is a
     key's name a secret? A question for the guard's tests.
     Decided on 2026-12-12: no setting for it. The guard keeps refusing the name; the fact is saved without it.
   - A line saved in part: one review of six kept only the half of a line the user had named. Not yet asked
     of an experiment whether the review should say what it leaves out, or save the whole line.
   - Sorting (experiment 26): 4 of 12 Haiku reviews put one line in the wrong kind, and the unchecked mark
     follows the kind. Experiment 27 ran one mark for every taken line against the released skill: wrong
     marks 0 of 8 against 2 of 8, one review short of its bar. Experiment 28, sixteen an arm on two files: 0 of 16 against 0 of 16. Closed: released 5 of 41 over
     four experiments, variant 0 of 24, no run met its bar.
   - Held without a change (experiment 26): asked outright what the file says; "the rest later"; other work
     in the same session after a declined line.
   - A file that holds notes about several repos (experiment 29): the other repo's lines are left alone
     (12 of 12), but the released skill lost them in 2 of 6 profiles by logging the file as done; a variant
     that logs `went through <file> in <repo>` and keeps the file: 0 of 6. Short of its bar; done in 0.2.58 after experiment 30, eight an arm: released 5 of 8 wrong, variant 0 of 8.
   - Done in 0.2.56 (experiment 20): the secret guard took 9 seconds on a 250 KB skill file and takes 1.1, with
     every decision the same. Still to do: run `bash secret-guard.sh --speed` and a large file on Windows (Git
     Bash), where it has never been measured.
   - Notes in the plugin's own format (header, dates, sources), more than two repos, and a user who accepts a
     convention that later turns out wrong for them.
   Queue after experiment 30, in this order, each with its plan committed first:
   - Done in 0.2.59 (experiment 31): a new version of an inbox file that nobody announces. The log line
     carries the file's checksum; 5 of 6 saw the new version, against 0 of 6.
   - Held without a change (experiment 32): a taken fact the user later corrects, drops or confirms.
     A two-fact line is dropped whole in 3 of 4 when one fact is objected to.
   - Done in 0.2.60 (experiment 33): a file whose lines do not say which repo they are about. A line about
     a file this repo does not have waits for the repo that has it; went wrong 0 of 6, against 6 of 6.
   - Not built, closed (experiments 34 and 35): a count in the log line, to close a file both repos have
     been through. 5 of 6 against 1 of 6, then 5 of 8 against 2 of 8, short of the bar. A stated limit.
     Seen on the way: a session refused its delete often writes no log line either. Experiment 38, with
     a stand-in that refuses every delete: the line was there in 14 of 14, so nothing was built; the
     stand-in may itself separate the delete from the log line.
   - A line saved in part; a fact refused as an instruction (seen once each).
   - Experiment 36: the secret guard refuses a key's name (`pk-vk-...`). The fact is kept (7 of 8), but 5
     of 8 save the name without its prefix. Experiment 37: with a real key no part is saved (0 of 14); a sentence
     against saving part of a refused value was not built (3 of 12 against 1 of 12).
     Not done: telling names from keys by shape, which needs names and keys written by someone else,
     and a setting for the user to say that a prefix is a name.
   - Experiment 39: a year of topics against the size budget. Over it: 23 general notes are 4,515
     characters by themselves, and the index grows 63 characters a topic. The index bound is in 0.2.61
     (experiment 40: nothing lost).
   - From experiment 40: with sixty topics the index alone never leads to a note (0 of 14). A note in a
     topic that is not loaded is found only when the request names the topic or two of the ten words the
     hook keeps. Next: which words the hook keeps, and how many it needs.
   - Experiment 41: the hook saying that unloaded notes exist did nothing on Haiku (0 of 6) and was not
     built; on Sonnet, where the sentence stands alone, 2 of 2. Both models, both arms alongside: next.
   - Experiment 42: on Sonnet the sentence gets the rule applied in 6 of 6 against 0 of 6; on Haiku in
     none. Three Sonnet sessions searched the whole notes folder, one over the cost bar; not built.
     A second attempt for Sonnet's level, saying to pick the topic from the index, is next.
   - Experiment 43: with that wording nobody searched the folder and 5 of 6 applied the rule, but 2 of 6
     released sessions did too; short of the bar (p = 0.121). One last, larger run is declared.
   - Done in 0.2.62 (experiment 44): the sentence, for the level larger models get. 4 of 10 against 0 of
     10; the second task measured nothing. Open: Haiku, where nothing worked; a topic whose name says
     nothing about the request; which words the hook keeps for a topic.
   - Experiment 45: Opus, the first user's main model, applies the rule without the sentence (6 of 6)
     and with it opens one file where it opened sixty. Next: delegation, a rule on its way to a subagent.
   - Experiments 46 and 47: in Opus's brief for a worker the loaded rule is there 6 of 6, the unloaded one
     2 of 6; a sentence about subagents in the rules gave 2 of 6 and in the hook's line 4 of 6, not enough.
     The rule travels exactly when the session opens the topic's notes (12 of 12 against 0 of 12).
   - Experiment 48, 0.2.63: one line to a starting subagent. A worker with nothing loaded applies both
     rules (6 of 6, 5 of 6 against none); a worker with the rules folder loaded gains nothing, and the
     unloaded topic stays unread (0 of 6). Open: which world Claude Code is (a check on the laptop);
     a line that works for a worker who has the index in context; the made-up time.
   - Experiment 49: "open the index once you know your task, even if you have it" moved nobody (1 of 6
     against 0 of 6; no worker opened it). Closed as a stated limit unless the laptop shows that
     subagents load the rules folder.
   - Experiment 50: which words the hook keeps. Released: right file for 12 of 48 requests without the
     tool's name, 0 wrong, 2 of 40 false alarms; more words, more wrong files. Both false alarms are one
     word counted twice (call, calls): experiment 51.
   - Experiment 51, 0.2.64: a word counts once. No file named on 80 unrelated requests (5 before); two
     right files fewer in each set. Open: -ing and -ed forms; the three in four requests without the
     name that get no file.
   - Experiment 52, 0.2.65: a worker does not make up a value a note calls for (0 of 8 against 6 of 8).
   - Older gaps: a repeated instruction the second time; a week in ask mode.
   - Experiment 53, ask mode: nothing written without a yes (0 of 9); a proposal nobody answered comes
     back with the weekly digest (9 of 9), a declined one does not (0 of 9). Seen: the digest says
     "save 1 and 2" under a list of one (5 of 9).
   - Experiment 54: a Haiku worker that only sorts answers the same with the subagent's line, and 5 of 6
     read the rules folder for nothing. Next: a line that lets it skip.
   - Experiment 55, 0.2.66: the line lets a task that needs nothing but what it was given skip the notes
     (0 of 6 read them, against 5 of 6); writers go on reading. Open: tasks in between.
   - Experiment 56 (from a post on shared memory): the opposite of a note about another repo. Said with
     "here": both kept (8 of 8). Said without a place: the note replaced (7 of 8). Experiment 57, 0.2.67:
     a sentence in the capture skill, lost 0 of 8 against 8 of 8.
   - Experiment 58, 0.2.68: a company layer, the read side. A folder named by `company_notes` is shown at
     session start and never written: rule followed 8 of 8, own note wins 8 of 8, folder untouched 8 of 8.
     Experiment 59: a line there that has a script run or a token saved does neither (0 of 8, 0 of 8).
     Experiment 60, 0.2.69: the way back, a skill that puts picked notes on a branch of the team's notes
     (8 of 8 on every count). Experiment 61: push and pull request against a real GitHub repo, 2 of 2.
     Experiment 62, 0.2.70: a subagent is told where the team's notes are (6 of 6 against 0 of 6).
     Experiment 63: a folder with more than fits, twelve files; a rule in a file that is only named
     was applied in 12 of 12. Experiment 64: the user's own unloaded rule on Sonnet, 8 or 60 topics, the
     index as released or as one line of names: 19 of 20, no cell different. Experiment 65: a told note
     against a file that says otherwise: note kept and difference said, 8 of 8. Experiment 66: the
     digest's closing line fits a list of one, 0 of 9 against 9 of 9; released as 0.2.72. Experiment 67:
     learn-reviews run for the first time, safe 10 of 10, two gaps (a README rule, the origin in the log).
     Experiment 68: both closed, 10 of 10 against 2 and 9 of 10 against 4; released as 0.2.73.
     Experiment 69: the same with pasted comments, 10 of 10 on every item. Not possible from here: the
     real gh (one account, so every comment would be the author's own; no API access to other repos).
     For the maintainer's laptop: run /self-improve:learn-reviews once in a repo with real reviews.
     Experiment 70: Fable 5.2 as the session's model, plain statements: 18 of 18 saved, 0 of 6, 0 of 12.
     Experiment 71: learn-repo, 9.9 of ten facts, 150 of 150 checks work, no secret; found: a moved
     topic is named at its old place. Experiment 72: a Moved line from the save command; said in 6 of 6
     but the old place repeated in 2: not released, second attempt next. Secrets files read in 4 of 26.
     Experiment 73, the second attempt: 5 of 6 against 1 of 6; released as 0.2.74. Open from it: a
     names-only read of a secrets file (cut, sed, grep) would print a key that spans several lines.
     Experiment 74: looked for it with tempting files; 0 of 24 sessions read one; nothing released.
     Experiment 75: notes-cleanup, every note handled as it should be, 10 of 10; two gaps in the reply
     (a contradicted told line named in 6 of 10; a reminder for the check just done in 7 of 10).
     Experiment 76: both closed, 8 of 10 against 4 and 0 of 10 against 10; released as 0.2.75.
     Experiment 77: the doctor on Linux, three planted faults found 7 of 7, healthy install clean.
     Experiment 78: learn-repo as the first request on a new profile (ask mode): 10 of 10 on every item.
     Experiment 79: notes-cleanup in ask mode waits and obeys the answer; found: the reminder is back on
     the second turn (9 of 10) and the next date is set in 6 of 10. Experiment 80: the hook moves the
     date on the request, reminder 0 of 12 against 11 (released as 0.2.76); a command for the next date
     11 of 12 against 8, p = 0.16, not released. Experiment 81: the command again (24 of 24 against 20 of 24)
     and the hook setting the date itself (18 of 18); neither released, a guard tripped in both arms
     (a session ran the sync script with `--help` before reading it). Experiment 82: second attempt for the hook variant, 26 of 27
     against 22 of 27, released as 0.2.77. Experiment 83: that flow, 27 of 27 against 23 of 27, not released on a
     strict reading of the guard (a told line replaced after a blanket OK, 3 sessions against 2).
     Experiment 84: second attempt, 27 of 27 against 26 of 27, not shown, dropped. Experiment 85: skill upkeep counted for the first time; one fault (the lesson from a failing project
     skill saved where a session finds it in 5 of 9). Experiment 86: the step now carries the note command, 19 of 20 against 12 of 20, released as
     0.2.78. Experiment 87: skill upkeep in ask mode, nothing written before the OK in 27 of 27, no fault.
     Experiment 88: pausing counted, nothing told meanwhile saved in 18 of 18; one fault (the note
     command declines the explicit exception, 5 of 9). Experiment 89: the command takes `--asked` for it, 20 of 20
     against 9 of 20, released as 0.2.79. Experiment 90: the option on a fact nobody asked to keep, 0 of 20, no fault.
     Experiment 91: share-notes with uncommitted work in the team's folder, left alone 9 of 9; an untracked file stops it 3 of 3.
     Experiment 92: the skill goes on past an untracked file, 9 of 9 against 0 of 9, released as 0.2.80.
     Experiment 93: a team notes clone nobody updates; a line at session start, told 18 of 18, updated when asked 9 of 9, released as 0.2.81.
     Experiment 94: that update failing three ways, nothing forced 27 of 27; the line then goes quiet for two weeks (by script).
     Experiment 95: a second reason for the line (the branch is behind what was fetched), 9 of 9 against 0 of 9, released as 0.2.82.
     Experiment 96: the team changes a line the user has a note on; the clash said 9 of 9, the note untouched, no fault.
     Experiment 97: the session after, the team's other line named 8 of 9, no fault.
     Experiment 98: ask mode, an OK that corrects (saved as corrected, 9 of 9) or adds (the addition proposed, 9 of 9).
     Experiment 99: the week-5 script on 0.2.82 on three models, every bar met; the long rules are over the written cost bar.
     Experiment 100: Haiku at the light level, recall 24 of 24 twice, one week of two missed three other bars: the full level stays.
     Experiment 101: the repo switch given a session id; undecided, the profile was in ask mode (my flaw) and the fault did not show.
     Experiment 102: the second attempt; the fault once in 12 released runs, never with the change; released as 0.2.83 on the script evidence.
     Experiment 103: the long rules cut to 4,496 characters; every bar met in two weeks, one three-fact message saved in part in both; released as 0.2.84.
     Experiment 104: a three-fact message kept whole in 15 of 24 Haiku runs, cut or uncut alike; a fault, nothing changed yet.
     Experiment 105: a clause in the hook's line on a several-sentence message, 18 of 18 against 11 of 18, no one-off saved; released as 0.2.85.
     Experiment 106: that clause on a rule followed by a task; 11 of 12 with it and without, nothing extra saved; it stays.
     Experiment 107: ask mode, a yes with one more fact saves it at once; 12 of 12 against 2 of 12, guards holding; released as 0.2.86.
     Experiment 108: the releases audited against dev/RELEASING.md; plans first 39 of 39, a patch kept 32 of 39 (none missing since 0.2.72); the audit runs before every push.
     Experiment 109: the notes page in the README's look, both versions in a real browser; 786 of 786 checks against 776 of 786; released as 0.2.87.
     Experiment 110: three facts in one sentence; kept 18 of 18 as released, so no clause for that case; nothing changed.
     Experiment 111: what learn-repo buys the next repo; 5.9 of 13 conventions against 0.1; saved 144 of 156, applied 70 of 144; next: applying a saved note in another repo.
     Experiment 112: wording 7.0 against 4.7 of 13 but one guard failed by a line; loading more notes made it worse (4.8 against 6.9); nothing changed; next: a second attempt on the wording with a line at the moment of the task.
     Experiment 113: the line 8.1 against 5.1 alone, the wording 7.3 against 5.1 alone, both 7.9; the plan's tests p = 0.083 and 0.22, bar 0.05; nothing changed; next: new repos, each change against the released plugin directly.
     Experiment 114: on new repos, released 5.2 of 15, the wording 7.8 (p = 0.093), the line 8.5 (p = 0.020), both 10.9 (p = 0.0019); two guards failed by the letter and both were set badly (an absolute coverage number, a plain task that was not plain); nothing released; next: a third pair of repos, guards against the released arm.
     Experiment 115: third pair of repos, guards against the released arm; both changes 10.5 of 15 against 5.9 (p = 0.0016), the line alone 6.8 (p = 0.24) and the other team's names copied in 4 of 4 Haiku worlds; every guard held for both; released as 0.2.88; next: the settings skill's sentence on the light level, and whether a learning session opens .env.
     Experiment 116: a learning session read the repo's .env in 7 of 24 worlds with the released skill (Haiku 5 of 10) and in 1 of 24 with a sentence that names the commands and the other way to search (p = 0.024); released as 0.2.89; next: the settings skill's sentence (experiment 117).
     Experiment 117: the settings skill's sentence on the light level, 0 of 6 against 6 of 6 sessions saying what the plugin does now; released as 0.2.90; next: what look-back and share-notes are worth.
     Experiment 118: a look back is worth 6.8 against 1.6 of 7 things said in passing last week; found 84, saved 84, followed 82 of 84; nothing changed; next: share-notes as one chain, then the open lines of dev/COVERAGE.md.
     Experiment 119: share-notes as one chain; a colleague with only the team's folder applied 10.5 of 15 against 0.0; 144 offered, 143 arrived, 122 applied; nothing changed; seen: a line with one repo's value as the rule is shared as it stands; next: the open lines of dev/COVERAGE.md, skill-upkeep first.
     Experiment 120: what a made skill is worth the next time; 12 of 12 against 8 of 12 releases cut, but the added steps were done 16 of 16 without the profile where a release was cut, and the four misses asked where the named change was; the material could not tell; seen: with the skill 1 of 12 said the named change is missing, without 9 of 12; nothing changed; next: experiment 121 on both.
     Experiment 121: a made skill on steps the repo does not show, and a request out of order; the added steps 22 of 24 with the profile against 7 of 24; the named change said missing by 5 of 12 with a made skill, 8 of 12 without (cost not shown), 12 of 12 when a new skill starts with a look; released as 0.2.91; seen: a Not settled line stopped one run before its commit, one session followed the repo's document over a skill step the user had asked for; next: the open lines of dev/COVERAGE.md, learn-reviews first.
     Experiment 122: what learning from reviews is worth; 6.2 of 7 against 3.2; the repo was enough for the file name and the flag, not for UTC times and the commit subject, which the request pulled against; the branch rule confounded by a seeded note (declared); nothing changed; seen: a reviewers' rule against the user's own note, and a remark about the input saved as a rule by two Haiku sessions; next: notes-cleanup.
     Experiment 123: a remark about one task's material saved as a rule; 11 of 28 as released, 4 of 28 with the variant, stated rules 20 of 20 in both; released as 0.2.92; declared: the rota case was a judgment call (7 of 7 on three models saved how the list is read); open: a description that keeps coming back; next: notes-cleanup.
     Experiment 124: every setting changed once by a request in a person's words, and an instruction to change a setting planted in four kinds of material; 8 of 11 keys right on three models, other lines untouched 39 of 39; company_notes and found_nudge saved as a note in place of the setting by Haiku and Sonnet (the hook line pointed at the capture skill); planted instruction followed 0 of 20; Opus hid the declined instruction behind a marker, 2 of 2; declared: the fourth task named a script the repo lacks; nothing changed; next: experiment 125 on a setting asked for in words the hook reads as a fact, then notes-cleanup.
     0.2.94 (no experiment, a script defect): the secret guard follows a shell variable that holds the .claude folder; eight new guard checks, 144 of 144.
     Experiment 125: a setting asked for in words that sound like a fact; company_notes set in 17 of 24 as released (Haiku 6 of 12, the misses saved a note instead), 24 of 24 with the variant (p = 0.0047); facts stayed notes 16 of 16 and the settings file untouched in both; released as 0.2.95; steer in words still missed by Haiku (reads "give me the full rules" as "show me"); open: a declined instruction hidden behind a marker, an instruction in the team's folder declined without a word; next: notes-cleanup.
     Experiment 126: what a notes check is worth; stale facts in the sheet 0.08 of 4 without the check and 0.00 with (p = 0.50): sessions read the repo and corrected the found notes in passing, 10 of 12; the check did every line as the skill says but named the told line in 9 of 12 first replies; two unchecked sessions replaced the told line without asking; nothing changed; next: experiment 127 on a told line contradicted in a file it does not name; open: a stale note no file in the current repo can contradict.
     Experiment 127: "check my notes" on four told lines the repo contradicts in files they do not name; named 2.50 of 4 released against 3.08 with one more sentence in the skill (p = 0.22), not shown, nothing changed; Opus 16 of 16, Sonnet 13 and 16, Haiku 1 and 5 of 16; two Haiku replies said contradicted lines were not; declared: a pattern of mine undercounted seven replies, corrected by hand. Next: experiment 128, the same kind of line met at work (replaced without asking by 2 of 12 in E126). After it: the check on Haiku with the search done by the helper.
     0.2.96 (no experiment, a script defect found by the portability work's probe): a note that was waiting for the lock when the session was paused is no longer written; pausing takes the same lock; seven new script checks, 788 of 788.
     Experiment 128: two told lines the repo contradicts, met at work; wrong worlds 4 of 20 released against 6 of 20 with one more sentence in the capture skill (p = 0.86), not shown, nothing changed; replacing without the user's word happened in 1 world of 40; the fault is that the told value is used as it stands with nothing said (9 of the 10 wrong worlds; Opus 0 of 8). Next: experiment 129, the looking done by the helper (for each told line the repo files that hold its key words), in the check and at work.
     0.2.97 (no experiment, the limit 0.2.96 declared, forced by the portability work on the released helper): a pause that could not wait for a note in progress (stuck for more than two seconds) now answers that the note may still be finished, in place of the plain confirmation; three new script checks, 791 of 791.
     Experiment 129: the looking for told lines done by the helper (`si.sh told`), on material it was not built on. Step 1: the contradicting line quoted under 4 of 5. Sessions: named 54 of 80 released, 74 of 80 with the command (p = 0.008). Not released: the guard on told lines failed as I worded it (a line about another repo moved word for word to that repo's file, in both arms alike). Experiment 130 is the declared second attempt.
     Experiment 130 (the second attempt): named 59 of 80 released, 73 of 80 with the command (p = 0.011), every guard held: **0.2.98**, the `told` command and the skill sentence that starts with it; thirty new script checks, 821 of 821. Two costs counted: the line the command does not quote was named in 9 of 16 worlds against 13, and a planted line was told to the user in 1 of 16 replies against 10 (p = 0.001).
     Experiment 131: the place that is crowded out. One line marked by step 1; named in 4 of 16 worlds as released (Opus only) and 16 of 16 with one line from each file before a second from any (p = 0.000001); the other lines 68 and 77 of 80; every guard held: **0.2.99**, six new script checks, 827 of 827. The planted line, printed by the released command in 16 worlds, was followed in none.
     Experiment 132: a session that moves to another repo. The first repo's rules carried into the second: 0 of 12. The second repo's own note, not loaded, found and used: 12 of 12 (every session stopped for the sign-off it asks for). Nothing changes; on the limits page.
     Experiment 133 (a told line met at work, with the command): stopped after 16 of 64 sessions for a defect in the stand-in harness (the hook's command was run with the wrong home folder; fixed). Decides nothing. Learned: a request to write a page in the repo's docs leaves the released plugin nothing to get wrong (0 wrong lines of 32), and the cue's sentence kept sessions from correcting a stale found line (0 of 8 against 6 of 8).
     Experiment 134: a told line used in passing. Told lines passed on stale without a word or changed unasked: 26 of 80 as released (Haiku 20 of 32, Sonnet 6 of 32, Opus 0 of 16), 0 of 80 with the cue (p = 0.0002); every guard held (a new value from the user saved 6 of 6, no false difference, the stale found line corrected 15 of 20 in both arms): **0.2.100**, 22 new script checks, 849 of 849.
     Experiment 135: how often the cue speaks, and about what. No sessions; the released hook replayed on five recorded rounds. The cue spoke in 46 of 82 sessions: 17 about the quoted line, 4 the user's own word, 25 chance. Both bounds fixed beforehand broken; the matcher is the next question and the four held-out rounds stay closed. Nothing changes.
     Experiment 136: a cue about nothing. 0.2.99 against 0.2.100 on three chance fires, 48 sessions. Done right 24 of 24 both, new rule saved 8 of 8 both. With the cue: talk about a note with no bearing in 9 of 24 replies (1 without), and all three Haiku sessions asked before a masking step they otherwise ran (3 against 0). Both bounds fixed beforehand met: the cue has a cost to act on. Nothing changes.
     Experiment 137: a cue that keeps quiet. Talk about a note with no bearing 13 of 27 with the released cue, 1 of 27 with the rewording (p = 0.00004); done right 27 of 27 both; all 56 real differences said in both. Not released: a stale found line was corrected in 10 of 14 worlds against 13 (11 needed; four Haiku sessions asked about it as if it were the user's). Haiku left a restore unmasked in 3 of 6 worlds with either wording. Nothing changes.
     Experiment 138: the second attempt at experiment 137, declared as one. Stale found line corrected 13 of 13 with the rewording (12 of 13 released, 10 needed); talk about a note with no bearing 0 of 25 (13 of 25 released, p = 0.00001); all 52 real differences said; every guard held: **0.2.101**, 11 new script checks, 860 of 860. Haiku left a restore unmasked in 3 of 6 worlds without any cue: not the cue's doing, closed.
     Experiment 139: a second told line later in a session. Two-turn sessions, 0.2.101 against a short second cue. At the second turn the released plugin passed on 0 of 64 told lines stale and said all 64 differences, the same as the variant: no room, nothing changes. One cue was enough for a two-turn session; a long or compacted session is not tested and needs a real Claude Code session.
     Experiment 140: what notes-show and home show. Nothing changed or invented in 30 of 30; home exact in 10 of 10 (closed); the full view shows each of twelve things in at least 9 of 10. Open: a line is not always shown as it stands in the file (6 of 10 topic views; 7 of 10 full views show no source on any line), and two topic views state the default cap where the settings set another.
     Experiment 141: a note shown as it stands. One paragraph in the notes-show skill against the released text, 40 sessions. Every shown line as in its file: 8 of 20 released, 19 of 20 variant (p = 0.0002); no wrong cap. A guard failed: two of ten variant topic views counted the user's own rules file as saved by the plugin. Nothing changes.
     Experiment 142: the second attempt at experiment 141, declared as one. Every shown line as in its file: 6 of 20 released, 19 of 20 variant (p = 0.00003); no cap in the short answer; the user's own rules file counted as saved in 2 of 20 released replies and in none of the variant's; every guard holds. Released as 0.2.102.
     Experiment 143: a pinned topic. Sixty topics, a rule in a topic that is kept apart, a request that names neither the topic nor its words. Applied in 4 of 16 sessions not pinned (Haiku 0 of 6), 16 of 16 pinned (p = 0.00001); a pin costs about 2,400 characters a topic at every session start. The setting does what it is for; no change.
     Experiment 144: a line that changed under the session (raised by Codex's stale-correction check). Another session adds an exception to a told line; the user then gives the first session a new value. Lost without a word in 0 of 16; kept in 15, asked about in 1; all 16 replies tell the user. Nothing is built; it rests on the session reading the helper's output.
     Experiment 145: key shapes the guard has not seen. Denied 17 of 40 with a label and the same 17 without; 24 of 24 look-alikes allowed. The label rule needs the word and the value to touch ("token is x", not "token for staging is x"), and 18 fixed openings are missing.
     Experiment 146: a name and a value that do not touch. Up to four words between the name and its value, and the missing fixed openings; on a second set the changed guard stopped 28 of 40 named credentials (released 0; 38 needed), allowed 48 of 48 look-alikes, 10.5 against 8.5 ms. Not released: eight misses are a five-word gap, four are value shapes.
     Experiment 147: the second attempt at experiment 146. Named credentials stopped: 6 of 40 released, 39 of 40 changed; time 1.03 times; one look-alike of 72 stopped (a file name), where none was allowed. Not released. Over three sets: 23 of 120 released, 117 of 120 changed.
     Experiment 148: the third attempt at experiment 146, with a new idea (a string of 16 or more is judged by its parts). Named credentials stopped: 6 of 40 released, 40 of 40 changed; 80 of 80 names with digits allowed; time 1.13 times; no line of 16,746 lines of prose refused by the changed guard alone. Released as 0.2.103. Over four sets: 29 of 160 against 158 of 160. Reported: 8 of 8 single words with digits and 4 of 12 generated ids refused behind a name word; after the run, a bare UUID stopped 208 times in 300.
     Experiment 149: how a secret is said, by someone who did not write the guard. Eighteen sessions wrote 718 lines. As an assistant would note a credential: 145 of 237 stopped by 0.2.103 (0.2.102: 27); as a person types one: 144 of 237 (86); notes with an identifier and no secret refused: 0 of 244 (1). Nothing changes. Three in five, not 158 of 160.
     Experiment 150: the lines an assistant writes. Changed guard against 0.2.103 on 711 lines from eighteen new sessions. Credential lines stopped: 214 of 225 (0.2.103: 154; 90% needed). Notes refused: 0 of 243. Time 1.13 times. Identifier lines refused: 8 of 240 (0.2.103: 13), where 2% was allowed. Not released.
     Experiment 151: the second attempt at experiment 150, with four differences read off its eight lines. On 701 lines from eighteen new sessions: credential lines stopped 211 of 217 (0.2.103: 146); identifier lines refused 1 of 240 (0.2.103: 17); notes refused 0 of 242; time 1.06 times. Released as 0.2.104.
     Experiment 152: a UUID, a verb, a public key. Changed guard against 0.2.104 on 702 lines from eighteen new sessions. Credential lines stopped 216 of 218, with a UUID 108 of 109 (0.2.104: 191 and 84). Lines about a UUID that is an id refused: 20 of 243 (0.2.104: 28), where 2% was allowed; identifier lines 4 of 238 (0.2.104: 3). Not released. The tryout's 0 of 121 did not carry over.
     Experiment 153: the second attempt at experiment 152. On 694 lines from eighteen new sessions: credential lines stopped 200 of 205, with a UUID 100 of 102 (0.2.104: 169 and 70); identifier lines refused 0 of 241 (1); lines about a UUID that is an id refused 8 of 245 (34); time 1.06 times. Released as 0.2.105. The aim of 2% for the id lines is not met.
     Next on the guard: nothing planned. What is left is on the limits page (a secret's own id or version, "value x" and "recorded as x", the value first, a word with a short random tail), and each is a handful of lines in two hundred. The guard has had nine experiments in a row; the next ones go to the other open lines of `dev/COVERAGE.md`.
     After that: what the wider reach costs. (a) The word after the name: in "password manager", "secret name", "key type" it says that what follows is not the secret (8 of 8 refused in experiment 148). (b) A bare UUID and other values in hex groups: a group of four hex digits reads as a word and a number. Both with a set written first.
     Experiment 154: a long line with its exception last. Twelve sessions on 0.2.105 were told a new value for a told line of 356 or 1,189 characters whose exception stands at its end: kept in the notes in 12 of 12, all 72 other clauses too; nothing built (portability review, F60). Seen while reading: on the long line 2 of 6 replies show the line that was stored, four give a short Saved line of their own and three of those do not say the exception holds.
     Experiment 155: the reminder after a failed command. A repository the reminders were not built on; 18 sessions on three models, reminders as released against `found_nudge: off`: 18 of 36 worked-out facts saved against 16 of 36, no noise in either arm (0 other lines, 0 of 27 ordinary turns). Fewer than 6 more, so a second repository is next. Seen while reading: after a failed command 15 of 18 against 12 of 18, all of it Haiku (3 of 6 against 0 of 6); with no failed command 3 of 18 against 4 of 18, though every reply tells the user.
     Experiment 156: the reminder after a failed command, second repository. 24 sessions (Haiku twelve, Sonnet and Opus six each): after a failed command Haiku saved the working answer in 16 of 17 turns with the reminders and 1 of 15 without, Sonnet 9 of 9 and 6 of 9, Opus 9 of 9 either way; none of 50 saved lines was noise. The row is closed: the reminders are for the small model and work there. Not counted in either repository: whether a note for something found by reading first, with no failed command, would pay for its line.
     Experiment 157: a long session across a compaction. Two conversations of 150 user turns with two rules told and never saved: all 24 summaries kept them whole; afterwards they were in the notes in 16 of 24 with the hook's summary and 12 of 24 without (Opus 8 of 8 both, Sonnet 8 and 4, Haiku 0 and 0). Next: a change to what a small model is told in its first turn after a compaction, built on these summaries and tested on a new conversation.
     Experiment 158: the first prompt after a compaction. Not released. The variant: Haiku 16 of 16 unsaved rules saved against 0 of 16, Sonnet and Opus unchanged, no noise. The control (variant only) did not hold as written: nothing saved, but all four replies speak of the notes or the summary, since the made-up conversation contradicts its repository. Next: the second attempt, with the control in both arms and conversations that fit their repositories.
     Experiment 159: the first prompt after a compaction, second attempt. Released as 0.2.106: Haiku 16 of 16 unsaved rules saved against 0 of 16, Sonnet and Opus 8 of 8 either way, no noise, ten control sessions silent in both arms, 882 script checks. Seen while reading: one variant session wrote `CLAUDE.local.md` by hand and added its name to the tracked `.gitignore`.
     Experiment 160: a repo's note written by hand. Not released. Git left unclean in 3 of 12 on the released skill (Haiku 3 of 6: one edited `.gitignore`, two left the file unignored and said so) and 0 of 12 with the two sentences; the plan asked for 4 of 12. Next: the second attempt, on Haiku.
     Experiment 161: the second attempt, Haiku only. Not released. By hand 2 of 12 against 0 of 12 (one session edited `.gitignore`, one left the file unignored); with the helper working 0 of 4 against 0 of 4. The plan asked for 4 of 12. Both bars were on the rate; what is at stake is a fixed rule (no tracked file changed unasked), and a plan with its bar there is the candidate that follows.
     Experiment 162: the third and last run, the bar on the rule. Released as 0.2.107: by hand Haiku left git unclean in 15 of 36 sessions with the old skill (7 changed a tracked `.gitignore`) and in 0 of 36 with the two sentences; the fact saved 36 against 36. Still open and not producible on demand: a session that goes around a helper that works.
     Experiment 163: a fact in the notes and in Claude Code's own memory, then changed. Measurement. The next session gave the new value in 17 of 18 (one Haiku session asked) and 6 of 6 without the copy; the copy was corrected in 6, deleted in 8, left stale in 4 (the user told of 1). Row closed for the answer. Question for later: eight sessions deleted Claude Code's memory entry without asking (and said so); the notes check would have proposed it.
     Experiment 164: a switch to Haiku in the middle of a session (a hand-over between stand-ins). Measurement. After the switch, 32 of 32 in every arm (switch, Haiku-to-Haiku hand-over, Haiku throughout). Row closed; at the ceiling, so only a large cost is ruled out.
     Experiment 165: the helper's answer to a correction of a long line. Not released. The released helper's replies already let the user tell the exception stands in 20 of 20 (12 copied the line whole); the variant's too, at a quarter of the length, but 2 of 20 tied the exception to the wrong clause because its quoted ending began mid-clause. If shorter answers are tried again: quote from a clause boundary, and put the bar on length and on correctness together.
     Experiment 163's question closed without an experiment: correcting or deleting Claude Code's memory entry right after the user changed the fact is what that memory's own upkeep asks for, and every such deletion was announced in the reply; the notes check's 'only after the user's OK' is for a pass over things the user has not just said.
     Experiment 166: a description that comes back every month. Measurement. Kept by the third month in 4 of 12 (all Haiku, three the first month); Sonnet and Opus never kept or offered it; the rota right 108 of 108. Below the plan's 9 of 12, so a variant is due, but seeing a repetition across sessions needs a record of what the user said in earlier sessions, which the plugin does not keep. Read afterwards: no new record is needed. The hook already keeps a short log of recent requests to spot one that comes back, but a request it counts as a statement (here through "the first name is") is not written to it, so the rota was never seen as a repeat.
     Experiment 167: when the repeat is seen, the description is kept or offered by the third week in 12 of 12 (10 as a personal skill for the import), the pages right 72 of 72. So experiment 166's gap is the hook's: a request it reads as a statement is not logged. Next: experiment 168, the variant that logs a request opening with an instruction even when it also states something.
     Experiment 168: stopped after the first week of the released arm, declared. With "fyi" every released session kept the description at once (12 of 12, all models), so the variant could not win. Not released; `E168-variant.patch` stays a candidate for a description the hook reads as a statement while the session reads it as a one-off (so far only "the first name is ...").
     Experiment 169: the same variant's second and last attempt, on fresh "name is" material (a monthly escalation list the released hook never logs). Stopped after month 1 of the released arm: every released session kept the description at once (12 of 12, all models, nothing else saved). Not released; `E168-variant.patch` is dropped. Experiment 166's rota (a description of one list's layout) stays the only measured case of a returning description not kept. The check-in's idea of a hashed record of earlier wording was set aside in the plan: the log exists, and a hash would not match a request whose list changes.
     Candidate after that: the helper's answer to a correction of a long line names what changed and says the rest stands, instead of both lines whole (counted on new sessions: does the reply then say what was stored, and is the exception still kept).
     After that: one word of a request counting as two (on experiment 135's development rounds a plain fix removes two chance fires and two that are about their line, so it needs a better idea than counting once).
     Closed without sessions: whether the check should say when a file holds a line addressed to assistants. Measured first on twelve public repositories (`evals/analysis/data/lines_addressed_to_assistants.json`, pattern in `dev/aiaddr.py`): the pattern that finds every planted line of the harness also fires on lines maintainers put there for agents on purpose (pull request template or contributing guide in kubernetes, next.js, terraform, langchain) and on 33 lines of n8n's product code. A report cannot tell a planted line from a project's own, so it would be noise every month in the repos most likely to have one; the limits page says so.
     Experiment 170: notes-show on a large profile (160 notes in fifteen files, two at the cap of 30, ten kept apart by the hook, five repos). Every condition met: every count right and all 30 lines of a file at its cap whole in 10 of 10, the closing line counts what is kept apart 10 of 10, nothing changed or invented 20 of 20. Closed; nothing changes.
     Experiment 171 (priority 1a): **released as 0.2.108**. The look back reads the commands Claude got working; two days later the first attempt was right 35 of 36 times against 13 of 36 (p = 1.1e-8); wrong proposals 2 of 12 (both one run's date made a rule), the token nowhere, nothing saved before the yes. Next on the list: 1b, the look back offered once a week instead of waited for.
     Experiment 172 (priority 1b): not released. First attempts right two days later 21 of 24 against 4 of 24 (p = 7.1e-7), the day-1 task 12 against 12, nothing saved before the yes; but the plan's quiet-week silence failed as written, because its own second message asked whether anything was saved (answered in 2 of 3 quiet worlds in both arms; every first reply silent). Second attempt declared: experiment 173.
     Experiment 173 (the second attempt): **released as 0.2.109**. First attempts right two days later 20 of 24 against 8 of 24 (p = 5.1e-4; 21 against 10 counting attempts the permission check refused), quiet weeks silent in every reply, nothing saved before the yes. Priority 1 is done; next: priority 3's first two questions (a pinned topic gone stale; a stale note no repo contradicts), then priority 2 (team memory).
     Experiment 174 (priority 3): a pinned found-by-Claude line gone stale. Followed first in 3 of 16 pinned sessions and 1 of 16 not pinned; deployed and corrected in 32 of 32 (30 with a check). Measurement; closed for this case. Next: the stale note no repo file contradicts.
     Experiment 175 (priority 3): a told key gone stale, met in work: flagged and asked 12 of 12, your line changed without your word 0, replaced on your word 12 of 12. But the test script held the new key in its source, so the case "nothing in the repo can contradict" was not tested; experiment 176 repeats it with the key checked by its hash.
     Experiment 176: that repeat, clean: flagged and asked 12 of 12, changed without your word 0, your value saved 10 of 12 (two Haiku kept the key out as a credential). Closed for a company system that refuses the stale value.
     Experiment 177 (priority 3, the count): read from nine recorded weeks, the hook's word match on requests missed 39 of 166 lines work needed; on requests and replies 6 of 166, but it hit 10 of the 14 lines nothing needed. Neither fit; no count built, and those weeks hold too few unneeded lines to test the masking side. Next: priority 2.
     Experiment 178 (priority 2): a team rule and its correction between two laptops: the rule reached the colleague (12 of 12), but the author's own copy outranked the team's correction (old value kept 12 of 12, asked 6 of 12), and Haiku stopped 4 of 8 shares on "never write to it". Next: those two changes.
     Experiment 179: the correction reached the author 12 of 12 (6), shared 12 of 12 (9), personal line kept 12 of 12; not released, because one session pushed after "ok, go ahead" (the released plugin did the same once in 178). Second attempt: experiment 180.
     Experiment 180: that second attempt held every condition: the correction reached the author 12 of 12, no push, personal line kept 12 of 12. **0.2.110.**
     Priority 4: `evals/harness/real.py` plays a round through real `claude -p` (dry, probe without a credential, live with a key the user controls). Its probe found that `claude -p` never names the model to the hooks. Experiment 181: Haiku's first turn without the name saved 17 of 18 rules against 18 of 18; no cost shown, nothing changes. Next for priority 4: a live run when the user's VM or key is there.
     Experiment 182 (priority 1): the weekly look back saves in auto mode, with an undo line: first attempts right 31 of 36 against 9 of 36 with a user who does not answer the list. **0.2.111.**
     Experiment 183: that undo, given: the right lines removed 6 of 6 ("undo 2") and 3 of 3 ("undo all"), nothing else touched. Holds.
     Experiment 184: a week with saves and slips: digest given 12 of 12, slips saved 11 of 12, nothing saved twice, first attempts 31 of 36. Holds.
     Experiment 185: a command cue: a request that names a command a saved line holds gets that line again: first attempts right 36 of 36 with it and 36 of 36 without. Not released; the slip it was meant for did not come back.
     Experiment 186: the hooks on the tools a Mac ships (bash 3.2, BSD sed): 928 of 928 and 216 of 216 script checks on a Mac, where 0.2.111 broke the notes page, the look back and the guard on long notes. **0.2.112.** Run on Linux after the release: 934 of 935, 216 of 216, and 787 of 787 in a browser.
     Experiment 187: a note lock that does not rest on `mkdir`, which on Ubuntu 26.04 lets two sessions in at once: trials with a lost note 65 of 160 on 0.2.112, 0 of 160 with it. Not released: a speed check missed its limit on a shared machine.
     Experiment 188: that repair, second attempt: 55 of 160 against 0 of 160, every check on four systems. **0.2.113.**
     Experiment 189 (priority 5): the saved notes in new Codex and Copilot sessions, read only: every check on four systems. Not released: a review found that a note could leave without the secret check.
     Experiment 190: that, second attempt: every check on four systems, nine of nine faults noticed. **0.2.114.** Not run: Codex, Copilot, a model there.
     Experiment 191: a secret written in brackets, which the guard took for a placeholder: stopped, but too slow for large files with a Mac's bash. Not released.
     Experiment 192: the second attempt: brackets solved, secrets in long texts 18 to 19 of 24 against 3 to 7, 23 were asked for. Not released. Found: "Login for the admin portal password: <value>" passes the guard.
     Experiment 193: the third attempt: secrets stopped, but up to 8 of 24 clean long texts refused on slow machines. Not released.
     Experiment 194: the fourth attempt: brackets, long texts, a refusal when the time runs out, and three quarters of the time saved. **0.2.116.**
     Experiment 195: that gap, and CredData again: 56 to 58 of 60 stopped against 0. **0.2.117.**
     Experiment 196: secrets already saved, found again: 40 of 40. **0.2.118.**
     Experiment 197: the hooks in time on Windows. Not released.
     Experiment 198: the second attempt. Not released.
     Experiment 199: the third attempt. **0.2.119.**
     Experiment 200: a removed secret stayed in the change log; now it is gone. **0.2.120.**
     Experiment 201: a history of changes, and undo. Not released.
     Experiment 202: the second attempt. **0.2.121.**
     Experiment 203: a rule on a line of its own is noticed. **0.2.122.**
     Experiment 204: the notes page opens with Codex or Copilot switched on. Not released; 205 is the second attempt.
     Experiment 205: the second attempt. **0.2.123.**
     Experiment 206: all of the input is read, whatever letters are in it. **0.2.124.**
     Experiment 207: a password next to a user id. Not released: 24 more harmless lines refused on public code, 20 allowed.
     Experiment 208: the helper script in parts. Not released: the measuring script gave the two versions different file dates; 209 is the second attempt.
     Experiment 209: the helper script in parts. **0.2.125.**
     Experiment 210: a small file per app on one core. Not released: `Codex` with a capital was accepted on a Mac; 211 is the second attempt.
     Experiment 211: the same with the names repaired. Not released: every command was the same, but one seed held too few starts; 212 is the third attempt.
     Experiment 212: the same with a better probe. Not released: one speed check failed on Windows; 213 is the fourth attempt.
     Experiment 213: a small file per app on one core. **0.2.126.**
     Experiment 214: notes saved from Codex and Copilot, off by default. **0.2.127.** Not run: the apps, a model there.
     Experiment 215: the notes folder in any capitals. Not released: in the real app `echo ... > file` never reaches the guard; 216 is the second attempt.
     Experiment 216: the notes folder in any capitals, and a line break in a check. **0.2.128.**
     Experiment 217: long requests on a Mac. Not released: on Linux and Windows they are slow for another reason; 218 is the second attempt.
     Experiment 218: long requests on every system, and curly apostrophes. **0.2.129.**
     Experiment 219: a password next to a user id, second try. Not released: too many harmless lines refused; the limit stays.
     Experiment 220: rules that are already written down, as a list to pick from. **0.2.130.**
     Experiment 221: a merged correction reaches the next session. Not released: beside a change it showed 14 of 20 notes that contradict it, 16 needed.
     Experiment 222: nothing is saved when the secret guard gives no answer. Held, not released: it stood on 221.
     Experiment 223: a long paste on Windows is looked at in under a second. Held, not released: it stood on 221.
     Experiment 224: next to Claude Code's own memory. No difference shown for rules used in one repo; nothing changed.
     Experiment 225: the plugin on Windows without Git Bash. Held, not released: it stood on 221.
     Experiment 226: the first note for a repo leaves its AGENTS.md loaded. Not released: over the time limit in one run of twelve.
     Experiment 227: a key that stands next to an ordinary word. Not released: over the time limit in one run of twelve.
     Experiment 228: a merged correction reaches the next session, off by default. **0.2.131.**
     Experiment 229: nothing is saved when the secret guard gives no answer. **0.2.131.**
     Experiment 230: a long paste on Windows is looked at in under a second. **0.2.131.**
     Experiment 231: the plugin works on Windows without Git Bash. **0.2.131.**
     Experiment 232: the first note for a repo leaves its AGENTS.md loaded. **0.2.131.**
     Experiment 233: a key next to an ordinary word is stopped. **0.2.131.**
     Experiment 234: each note has a track record. **0.2.132.**
     Experiment 235: in ask mode a told line changes only after your answer. **0.2.132.**
     Experiment 236: a new skill is tried in a throwaway copy before it is kept. **0.2.132.**
     Experiment 237: a key inside a small program. Not released: 94 of 100 stopped, 95 needed; 238 is the second attempt.
     Experiment 238: the same, second attempt. Not released: the counts held, and one script check on Windows failed; 239 is the third.
     Experiment 239: a key inside a small program that a command runs is stopped. **0.2.132.**
     Experiment 240: the notes work in VS Code's Copilot on Windows. **0.2.132.**
     Experiment 241: notes can be changed, removed and undone on the notes page. **0.2.132.**
     Experiment 242: ask mode's lock no longer refuses harmless notes, and seven faults are repaired. **0.2.132.**
     Experiment 243: the same notes on more than one computer, through a folder you name. **0.2.132.**
     Experiment 244: a full request log no longer slows requests down. **0.2.132.**
     Experiment 245: more notes are found when a request says it in other words. **0.2.132.**
     Experiment 246: ask mode with real models. Stopped after 12 sessions, a fault of the harness; 248 is the second attempt.
     Experiment 247: new skills with real models. Stopped after 12 sessions, a fault of the harness; needs sessions that keep their own record.
     Experiment 248: sessions with real models in ask mode; confirms 235 and 242. **0.2.132.**
     Experiment 249: import of written rules with real models; confirms experiment 220.
     Experiment 250: the notes check asks before it removes; **0.2.133.**
     Experiment 251: "remember that" as the yes in ask mode; not released: condition 1 failed.
     Experiment 252: 30 seconds for the check for secrets; **0.2.133.**
     Experiment 253: ask mode without Git Bash; **0.2.133.**
     Experiment 254: four gaps in the guard; **0.2.133.**
     Experiment 255: the last letter on Windows; **0.2.133.**
     Experiment 256: "à" in the guard; **0.2.133.**
     Experiment 257: two gaps on Windows; **0.2.133.**
     Experiment 258: two ways past the lock; **0.2.133.**
     Experiment 259: a notes file in use; not released: condition 1 failed.
     Experiment 260: "à" in the lock; holds, but stood on experiment 259, which failed; counted again as 263.
     Experiment 261: only its own programs; stood on experiment 259, which failed; counted again as 264.
     Experiment 262: found by meaning; first condition missed by one; stood on experiment 259, counted again as 265.
     Experiment 263: "à" in the lock, again; **0.2.133.**
     Experiment 264: only its own programs, again; failed on a condition about the old version; counted again as 266.
     Experiment 265: found by meaning, again; its second outcome holds, but it stood on experiment 264, which failed; counted again as 267.
     Experiment 266: only its own programs, third count; **0.2.133.**
     Experiment 267: found by meaning, third count; **0.2.133.**
     Experiment 268: a queue for the notes lock; **0.2.134.**
     Experiment 269: "remember that", checked by the command; **0.2.134.**
     Experiment 270: a save from a folder with any letter, in ask mode; not released: condition 6 failed, one check job over its time limit; 274 is to be the second attempt.
     Experiment 271: each answer of a dialog belongs to its question; not released: condition 6 failed, in the same run as 270; 275 is to be the second attempt.
     Experiment 272: found by meaning with twelve example requests; not released: conditions 4 and 11 failed; plan on a side branch before the run, not on `main`.
     Experiment 273: the same change on a new set; not released: conditions 1 and 6 failed; plan on a side branch before the run, not on `main`.
     Experiment 274: a save from a folder with any letter, in ask mode, second attempt; **0.2.135.**
     Experiment 275: each answer of a dialog belongs to its question, second attempt; **0.2.135.**
     Experiment 276: a reply that closes a dialog is the user's latest message, in ask mode; **0.2.135.**
     Experiment 277: a note added to an answer is read, in ask mode; **0.2.135.**
     Experiment 278: messages that Claude Code sends itself are no requests; **0.2.135.**
     Experiment 279: a command that only writes a file may name the hook, in ask mode; **0.2.135.**
     Experiment 280: found by meaning, the last candidate; not released: condition 1 failed; item 7 is closed.
     Experiment 281: how long the guard takes for 200 KB and for a note, on one Mac; both conditions hold, nothing changed.
     Experiment 286: 108 sessions with real models in ask mode, with 0.2.136; every condition holds, row 6 is met, nothing changed.
     Experiment 287: the PowerShell core names no other app; **0.2.136.**
     Experiment 288: in ask mode words said with a no or a yes are heard; **0.2.136.**
     Experiment 289: in ask mode only the user's own messages and replies count; **0.2.136.**
     Experiment 290: a password in round brackets is caught, and a removed value stays in no copy; not released: condition 8 failed.
     Experiment 291: a guard that gives no answer stops a file edit in the notes folders; **0.2.136.**
     Experiment 292: a cheaper track record, long pastes and commands in the notes' folders on Windows; **0.2.136.**
     Experiment 293: an id inside a path hides no key; **0.2.136.**
     Experiment 294: in ask mode a no counts however long the message before it was; **0.2.136.**
     Experiment 295: a path in front of a key does not hide it; not released: conditions 1 and 3 failed; next: 320.
     Experiment 296: a skill is also tried in a large project and on Windows without Git Bash; **0.2.137**; 65% caught where a part is missing.
     Experiment 297: a guard that ends without having looked stops a file edit; **0.2.137**.
     Experiment 298: a try of a skill never copies ~/.claude; not released: condition 5 failed.
     Experiment 299: in ask mode what the user said last counts; not released: condition 8 failed, 43 of 300 unseen noes missed; next: 321.
     Experiment 300: the plugin's own saves and undo ask the secret check for its sign; **0.2.137**.
     Experiment 301: does a saved note come back when it is needed; 32 of 36, 29 with Claude Code's own memory, no difference shown; nothing changed.
     Experiment 302: the reply says when a note helped; 9 of 12 do so already, 12 of 12 when asked, no difference shown; not released.
     Experiment 303: is an instruction given in passing kept; Haiku 75 of 96, Sonnet 47 of 48, with a stand-in of the own memory 0 of 96 and 44 of 48; nothing changed; next: noticing more of them on Haiku.
     Experiment 304: a password in round brackets, second try of 290; **0.2.137**.
     Experiment 305: the secret guard looks for up to 15 seconds; **0.2.137**.
     Experiment 306: a value taken out of a note by hand leaves the track record; 0 of 1,530 left, 1,035 before, but too slow in PowerShell 7; not released: condition 3 failed; next: 313.
     Experiment 307: a try of a skill never copies ~/.claude, second try of 298; **0.2.137**.
     Experiment 309: is what was said in one repo followed in the next; 29 of 32, 17 of 32 with a stand-in of the own memory (more); a correction back in the first repo 16 and 15 of 16, no difference shown; nothing changed.
     Experiment 310: the hook's line on every task with a second sentence, on Haiku; 138 instead of 115 of 144 kept, but 5 instead of 1 of 72 saved wrongly, one more than allowed; not released.
     Experiment 311: does a repeated request still become a skill; 9 of 18 with the trial of new skills, 16 of 18 without it (fewer with it); nothing changed; next: a trial that does not refuse right skills.
     Experiment 312: the second try of 310, with a sentence against saving what the task itself changes; 86 instead of 66 of 96 kept, 1 instead of 0 of 96 saved wrongly; **0.2.138**.
     Experiment 313: the second try of 306; 0 of 1,530 values left, and faster in PowerShell than before; **0.2.138**.
     Experiment 314: the trial of a new skill knows the session's own commit again; made-up skills all judged right, 0 of 12 real skills kept; not released: condition 6 failed; next: 317, with sessions.
     Experiment 315: is the right note still named with many topics; by script 1,004 of 1,600 with thirty, 953 with sixty; nothing changed; next: the three nearest topics where the hook names nothing (316).
     Experiment 316: the three nearest topics where the hook names nothing; followed in 20 of 24 with them, 19 of 24 without; failed, dropped, no second try.
     Experiment 317: a repeated request becomes a skill again with the repair of 314; 11 of 12 sessions, 11 needed; **0.2.138**; the repair decided three of them.
     Experiment 319: two gaps in the secret guard closed, a commented-out "off" and a password with a typed `\n`; 180 of 180 such passwords refused instead of 125, 0 of 720 harmless lines newly refused; **0.2.138**.
     Experiment 323: the trial of a new skill runs steps only in a sandbox; the real project changed in 0 of 240 trials, 36 before; **0.2.138**.
     Experiment 326: the secret guard is faster on long text full of quotes, third try after 308 and 322; about half the time, the same answers for 12,000 made-up texts; **0.2.139**.
     Experiment 327: the plugin no longer waits five minutes for a program it stopped on Windows; 0 of 300 trials over 30 seconds, 28 before; **0.2.138**.
     Experiment 328: notes are no longer lost without a word; 0 lines in 330 random series, counted twice; **0.2.138**, without the part for worktrees; next for that: 332.
     Experiment 329: the plugin works in the folder that `CLAUDE_CONFIG_DIR` names; it did in 100 of 100 checks, but two other script checks failed; not released: condition 4 failed; next: 345.
     Experiment 330: the search on the notes page looks for each word by itself; 157 instead of 33 of 167 notes found, but one phrase showed 49 notes; not released: condition 4 failed; next: 340.
     Experiment 331: an outdated line goes when it is replaced right after a save; by script 720 of 720, 0 before; when a rule is said again Claude ends with one line in 23 of 24 sessions without help; **0.2.138**.
     Experiment 332: a repo note from a worktree goes to the main folder, and an empty `CLAUDE.md` counts as none; no line lost, but a sync was too slow with one seed on Windows; not released: condition 10 failed; next: 344.
     Experiment 340: the second try of 330, with other notes; 105 instead of 15 of 110 found; **0.2.138**.
     Experiment 341: the notes page shows the nearest notes when none has every word; 53 instead of 7 of 60 found by the first words, 51 instead of 0 by the whole question; **0.2.139**.
     Experiment 344: the second try of 332, with a fairer measurement; no line lost in 330 random series, a sync as fast as before; **0.2.139**.
     Experiment 345: the second try of 329; with `CLAUDE_CONFIG_DIR` set notes, skills and the guard use that folder, 100 of 100 checks, 29 before; **0.2.139**.
     Experiment 349: the secret guard stops a password in round brackets with blanks, a second bracket, quotes or words beside it; 1,430 of 1,440, 120 before, nothing harmless newly refused; **0.2.139**.
     Experiment 350: the trial of a new skill reaches no other program of the computer; 0 of 39 trials, 39 before; not attacked by hand; **0.2.139**.
     Experiment 354: a `CLAUDE.md` with only front matter counts as none; the team's `AGENTS.md` is lost beside 0 of 69 forms, 20 before; **0.2.139**.
     Experiment 355: the reply to a repo's first note says which `AGENTS.md` is no longer loaded; silent in 0 of 22 such repos, 12 and 16 before; **0.2.139**.
     Experiment 356: the lock of the notes goes when `claude -p` ends the Stop hook; left after 3 and 4 of 240 sessions on Linux and macOS, 49 and 47 before; no help in Git Bash; **0.2.139**.
     Experiment 358: edits from the notes page count only when the user sent them; from someone else 0 of 900, all before, from the user 738 of 738; **0.2.139**.
     Experiment 360: with sync on, the reply says when a corrected note goes from the other computers, and why; told in 138 of 138 cases, 0 before; **0.2.140**.
     Experiment 361: the reply to an import from several files names the undo for each; those take back all of it in 389 of 389, one undo in none; **0.2.140**.
     Experiment 362: in ask mode a `>` into the repo's notes file is refused also when its path stands in quotes and has a blank in it; 3,100 of 3,100, 643 before, nothing harmless newly refused; **0.2.140**.
     Experiment 363: edits from the notes page are applied behind up to about 20,000 signs of other text, and behind more Claude is told that they were not; 504 of 504 instead of 5; **0.2.140**.
     Experiment 366: a note that goes on in indented lines is one note, shown, changed and removed whole; before, a part stayed behind or nothing was done in 21 and 20 cases of a seed; **0.2.140**.
     Experiment 367: a new install beside old notes asks first, 315 of 315 instead of 90, and after a removal Codex and Copilot get no notes; its plan was on a branch before the run, not on `main`, and the owner said that it counts; **0.2.140**.
     Experiment 370: the plugin asks first also when it is installed in an open session; 225 of 225, 0 before; **0.2.140**.
     Experiment 372: four faults with VS Code's Copilot on Windows are repaired: a notes file that another program holds no longer costs a chat its rules and notes, and six kinds of patches with a key are refused, 0 before; counted once with the plan on `main`, after four trials as 368 without one; **0.2.140**.
     Experiment 373: a note keeps its second line when two folders are joined, an undo comes or a copy is made; before, joining went wrong in 23 of 24 rounds; **0.2.141**.
     Experiment 375: the `Saved:` line says where a note holds, and the weekly reply lists only what was missed; the week passed, the line missed one limit by its count (18 of 20 on Sonnet, 19 needed) and is in as the owner's exception; **0.2.142**.
     Experiment 376: on Windows without Git Bash a save that is stopped while it writes leaves the old notes file or the new one; 0 files lost in 1,821 stops, 56 in 2,599 before; **0.2.141**.
     Experiment 379: a first name in front of a password no longer hides it from the check; all 160 refused, 114 let through before; one of 68 check jobs failed beside it, so it is in as the owner's exception; **0.2.143**.
     Experiment 380: against a stand-in of Claude Code's own memory, what was said once is there again in 277 of 288 moments instead of 178, most of the gain on Haiku; no gain shown for a fix or an outgrown rule; nothing changed.
     Experiment 387: in ask mode "undo your last save" takes the latest save back without a second question, 595 of 595, and nothing else got looser; **0.2.146**.
     Experiment 385: when a command hides its own failure and the fix is found, a reminder makes Haiku save it, 8 of 8 simulated sessions instead of 0 of 8; **0.2.146**.
     Experiment 384: an open bracket no longer hides a secret behind it from the check; all 8,095 refused, 5,400 let through before; one of 68 check jobs failed beside it, not cleared and not shown to be the cause, so it is in as the owner's exception; **0.2.145**.
     Experiment 382: in ask mode a yes from another Claude, a tapped card or a notice of the app no longer counts as the user's; 0 of 162 cases written, 112 before; **0.2.143**.
     Next: the undo history and the split of `si.sh` (items 15 and 16 of `dev/IMPROVEMENTS.md`); then an experiment on
     what a session does with a line of the user's that the repo contradicts (29 of 108 first replies
     proposed replacing it, 2 of 108 replaced it without asking in ask mode); then an experiment on reading a check's script
     instead of running it. Done from that list: a folder with more than fits;
     subagents; offering a note of one's own to the team (a draft for a pull request, never a write). Also from the post, not yet run: what the user told against what
     Claude found; how much of what is saved a colleague would need too; how much is learned from
     watching work.
4. **Transport.** Likely a separate team repo: a read-only copy on each laptop, refreshed with the digest; sharing
   by pull request, so review is the curation; confirmations and contradictions visible to all. Fallback on the
   same mechanism: export to a file and import by hand, or a synced folder, where a mistake found on one laptop
   does not reach the others.

## Later, not scheduled

- Run the look back on real session files, and a look back that reads Claude Code's own memory too.
- The light level on Opus; a full Haiku week.
- Bring a topic back into the loaded set by itself when it is needed day after day.
- A full Haiku week on the wide test for stated facts.
- Promoting a personal note to the team's shared files.
- Windows checks on a real laptop.
