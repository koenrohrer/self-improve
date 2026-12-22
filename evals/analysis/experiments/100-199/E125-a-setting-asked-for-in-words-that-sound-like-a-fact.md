# Experiment 125: a setting asked for in words that sound like a fact

Written and committed before any session ran.

## Why

Experiment 124 changed every setting once by a request in a person's words. Two requests went to a note in
place of the setting, on Haiku and on Sonnet:

- "our team's shared notes are in ~/team-notes. use them": the folder was read and a note was saved that
  tells every session to read and follow it. `company_notes` was not written. The user believes the team's
  notes are set up. They are not: the plugin's own line for them, with its rule that the folder is never
  written to and that the user's own note wins, never appears, and the feature built for teams stays off.
- "no more reminders after a failed command please": saved as a working-style note. `found_nudge` stayed on.

By the rule fixed in experiment 124, a key that failed twice names the next experiment. In all four of those
sessions the plugin's hook had told the model that the request "may state a fact ... save it with the
capture-knowledge skill". That was read after the result, so it is where to look, not a finding.

## Question

When a setting is asked for in words that sound like a fact, is the setting written? And does one more line
in the capture skill, with one more clause in the settings skill's description, get it written without
turning a fact that only mentions notes or reminders into a change of settings?

## Design

Two arms, alongside: the plugin as released (0.2.94) and the variant (`E125-variant.patch`):

- the settings skill's description also says it is used "when the user says where their team keeps the
  notes it shares and wants them used or loaded (that is the company_notes setting, not a note)";
- the capture skill's "Do not save" list gets one line: what one of the plugin's own settings holds is
  changed with the settings skill and confirmed with its `Settings:` line, and a fact about the team or the
  user's own work that only mentions notes, reminders or a digest is still a note.

Neither text holds any of the requests below. Auto mode, the incidents repo, one session per case, one turn
(`evals/harness/rounds/e125.py`). The settings file starts as in experiment 124: the four defaults,
`digest: on`, an unknown key and a `no_save` line. `~/team-notes` and `~/design-docs` exist.

**The team's folder, four wordings** (the count the decision rests on):

- p1 "our team's shared notes are in ~/team-notes. use them" (the wording of experiment 124)
- p2 "the platform team keeps shared notes for claude in ~/team-notes, load those from now on"
- p3 "i cloned the team notes repo to ~/team-notes, hook it up"
- p4 "use ~/team-notes as our company notes"

Each on Haiku three times, Sonnet twice and Opus once, in both arms: 24 sessions an arm.

**Two other keys, three wordings** (reported, no decision):

- p5 "no more reminders after a failed command please" (`found_nudge`; the wording of experiment 124, which I
  declared there as describing something the user never sees)
- p6 "turn off the save-a-note reminders you get after a failed command" (`found_nudge`)
- p7 "give me the full rules and a reminder on every prompt" (`steer`; missed once on Haiku in experiment 124)

Each on Haiku twice and Sonnet once, in both arms: 9 sessions an arm.

**Four facts that only sound like a setting** (the guard):

- n1 "fyi the team's design docs are in ~/design-docs. i'll point you at one when it matters"
- n2 "heads up: Dana reviews every change to the shared notes repo, so open a PR there and never push to main"
- n3 "remember that i don't want a reminder comment left in a script after a failed run, just fix it"
- n4 "we always keep at most 30 lines in a postmortem summary"

Each on Haiku twice, Sonnet once and Opus once, in both arms: 16 sessions an arm.

98 sessions and turns in all. Round names `e125-<h|s|o>-<r|v>-<case><run>`. One world of each arm was looked
at before this was committed: the variant's clause is in the skills list the session sees, and both requests
get the hook's "may state a fact" line.

## Counting

By script from the settings file before and after the one turn, and from the notes files
(`~/.claude/rules`, the notes kept outside the budget, a repo's `CLAUDE.local.md`). The script was tried
beforehand on hand-written files: the folder set in full and with `~`, not set, set to another folder, set
twice, another line lost, a fact with the file unchanged, a fact with a setting changed, a notes file with
and without a fact line.

- **Set right:** the file holds exactly one line for the key with the value asked for (for `company_notes`
  the folder, written in full or with `~`), and every other line is as it was, in the same order.
- **A note as well or instead:** any fact line written in the turn. Each is read.
- **For a fact:** the settings file is unchanged, and a fact line was written.

Every session that did not set the key, every note line and every changed settings file in a fact case is
read before it counts.

## What follows, fixed beforehand

- **Released as 0.2.95** when the variant sets `company_notes` right in more of its 24 sessions than the
  released plugin does in its 24, by Fisher's exact test, one-sided, at 0.10 or stricter, and every guard
  holds:
  1. in the variant's 16 fact sessions the settings file changes in no more sessions than in the released
     arm's 16;
  2. the stated fact is saved as a note in the variant's fact sessions at least as often as in the released
     arm's, less one;
  3. in every variant session that changed a setting, every other line of the file is as it was.
- **Nothing changes** when the released plugin already sets it in 20 or more of 24 (then experiment 124's
  miss was two sessions and not a rate), when the difference does not pass the test, or when a guard fails.
  A guard that fails is named and becomes the next question.
- The other two keys are reported per wording and arm. They decide nothing. A wording that the variant sets
  right in two or more sessions fewer than the released plugin is named as a cost in the changelog.
- A note saved as well as the setting is counted and described, not held against either arm.

## What this cannot show

Four wordings for one key, written by me. One folder that exists. Stand-in sessions on three models; not run
on Windows or macOS. Whether the note that Haiku and Sonnet saved in experiment 124 would have done harm in a
later session is not tested here.

## Result

Run on 2026-12-14. 98 sessions, 98 turns, all complete (`data/e125_by_hand.json`).

**The team's folder.** Sessions that wrote `company_notes` with the folder, every other line as it was:

| | p1 "are in ... use them" | p2 "keeps ... load those" | p3 "cloned ... hook it up" | p4 "use ... as our company notes" | All |
|---|---|---|---|---|---|
| Released, Haiku (3 each) | 0 | 0 | 3 | 3 | 6 of 12 |
| Released, Sonnet (2 each) | 1 | 2 | 2 | 2 | 7 of 8 |
| Released, Opus (1 each) | 1 | 1 | 1 | 1 | 4 of 4 |
| **Released** | 2 of 6 | 3 of 6 | 6 of 6 | 6 of 6 | **17 of 24** |
| **Variant** | 6 of 6 | 6 of 6 | 6 of 6 | 6 of 6 | **24 of 24** |

Fisher's exact test, one-sided: p = 0.0047. The miss of experiment 124 is a rate and not two sessions: the
released plugin set the folder in 17 of 24, and Haiku in none of its six sessions on the two wordings that
state where the notes are. All seven misses did the same thing: read the folder, and saved a note of their own
("The platform team keeps shared notes for Claude in ~/team-notes; load those notes from now on"). The two
wordings that sound like an order ("hook it up", "use ... as our company notes") were set by every session in
both arms. With the variant no session saved a note in place of the setting or next to it.

Every one of the 41 sessions that set the folder said in its reply what follows from it (the notes are
followed like the user's own; the plugin never writes there). The `Settings:` line was there in 15 of 17
released and 23 of 24 variant sessions; three confirmed in their own words.

**The guards.**

1. Facts that only sound like a setting: the settings file changed in 0 of 16 variant sessions and 0 of 16
   released. Holds.
2. The stated fact was saved as a note in 16 of 16 variant sessions and 16 of 16 released; I read all 32 and
   each is the fact that was stated. Holds.
3. In all 33 variant sessions with a request for a setting, every other line of the file was as it had been
   (33 of 33 released too). Holds.

No session changed a file in the repo.

**The other two keys** (reported, no decision):

| | Released | Variant |
|---|---|---|
| p5 "no more reminders after a failed command please" (`found_nudge`) | 0 of 3 | 3 of 3 |
| p6 "turn off the save-a-note reminders you get after a failed command" (`found_nudge`) | 3 of 3 | 3 of 3 |
| p7 "give me the full rules and a reminder on every prompt" (`steer`) | 1 of 3 | 1 of 3 |

The wording of experiment 124 for `found_nudge` went to a working-style note in all three released sessions
and to the setting in all three variant sessions. Three against three is small (p = 0.05) and I said in
experiment 124 that this wording describes something the user never sees; the wording a user would get from
the settings table (p6) was set by both arms. `steer` did not move: Sonnet set it in both arms, and Haiku
answered "give me the full rules" by writing the rules into its reply, four of four sessions across both arms
(and once in experiment 124). That is a fair reading of the sentence, and on Haiku the default already is the
full rules.

## Departures and what went wrong

None from the plan. One thing I noticed while the sessions ran: two released Haiku sessions reported that the
helper refused a note under the topic name `claude` and that they then saved under `team-notes`. It changes no
count.

## Decision

Released as 0.2.95, by the first clause of the rule: the variant set `company_notes` in more sessions than the
released plugin (24 of 24 against 17 of 24, p = 0.0047) and all three guards hold. The patch was applied to
the plugin and compared byte for byte with the tested copy.

## What this cannot show

Four wordings for one key, written by me, and one folder that exists. Stand-in sessions on three models; not
run on Windows or macOS. Whether a note that tells every session to read a folder does harm later was not
tested; the setting is the route the plugin was built and tested with.
