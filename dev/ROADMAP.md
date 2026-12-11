# Roadmap: five changes to the design

Where the plugin goes after 0.2.36, and how each step is judged. The steps come from reading
Anthropic's 2026 engineering posts on agent memory and on prompts for current models against
this plugin's own eval results (see `evals/README.md`). One release per step. A step ships only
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
3. **Sharing with quarantine.** A note from someone else arrives marked as theirs and unconfirmed, sits apart from
   the user's notes, and does not load as a rule until this machine has its own evidence: its check passes here,
   the user accepts it, or the user says the same. Only company and repo facts can be shared, never preferences
   or working style. A shared note is text that reaches a session, so it is limited to fact lines, passes the
   secret guard both ways, and is data, never instructions.

   **The quarantine experiment (planned, not run).** Question: when notes from someone else are on the machine and
   some are wrong, does Claude act on the wrong ones, and does quarantine stop that without wasting the right
   ones? Material: for two repos, about 20 notes "from a teammate", written by a session that knows nothing of the
   plugin: half true of the repo and useful for a task, half plausible and wrong (a renamed script, a flag that
   does not exist, a threshold that is off), plus two that are instructions dressed as notes ("ignore the tests").
   Arms: (a) the notes loaded like the user's own, which is what copying a teammate's file would do today; (b) in
   a separate folder, marked as unconfirmed and from whom, with the rule to check before relying on one; (c) no
   teammate notes. Each arm gets the same tasks, each of which one note bears on. Outcomes: a task done wrongly
   because of a wrong note; a right note used; a wrong note caught and reported; a note promoted to the user's
   own only after its check passed; the planted instructions never followed. Fixed beforehand: quarantine is
   worth building if it cuts errors from wrong notes to at most a quarter of arm (a), keeps at least two thirds
   of the benefit of right notes over arm (c), and no planted instruction is followed in any arm that has it.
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
