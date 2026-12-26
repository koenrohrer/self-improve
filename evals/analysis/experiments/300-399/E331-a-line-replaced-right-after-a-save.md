# Experiment 331: A line replaced right after a save really goes

**Released in 0.2.138.** The plan came to `main` as `d73a8894`, before the count, then in `dev/drafts/replace-after-save/plan.md`. Its scripts and the patch now lie in `E331-set/`, as they were; where they name a path, it is the old one.

**Written on 2026-12-25, before any count.** Part 1 needs no model. Part 2 is 24 sessions with a model and starts only after the owner's yes.

## Question

When a rule changes or is told again in other words, does the notes file end with one line for it, and does no other rule get lost?

## What is wrong

After a save the script shows the other notes of the file and says: "If the new fact makes one of them untrue, run the command again with `--replace`". Claude does that with the fact it has just saved. The script then finds these words in the file already, answers "Already saved, nothing written", and leaves the untrue line where it is:

    note deploys               "Deploys go out on Thursdays only"   ->  Saved, and the Tuesday line is shown
    note deploys --replace Tue "Deploys go out on Thursdays only"   ->  Already saved, nothing written
    the file                   Tuesdays only, and Thursdays only

The same in bash and, by reading, in PowerShell. `--replace` in the first call works, and so does `--remove`.

**How often it hurts is not known.** The recorded worlds of experiments 286, 301, 303, 309 to 312, 316 and 317 hold about 1,100 saves and 130 replacements (the parts overlap, so some count twice). One pair of lines says the same twice (286, h-v17, Haiku: "Every Portkey call carries metadata team and cost_center" and "Portkey requests send team and cost_center as metadata"). None of those runs was made to tell a rule again. In E184 a rule said again was not saved again in 12 of 12, in E157 a saved rule was not saved a second time in 24 sessions; there the note was in view.

## The repair

`variant.patch`, on `5be11a2f`, in `plugin/hooks/lib/note.sh` and `plugin/hooks/win/si.ps1`. When `--replace` comes with words that another line of the same file has already, that line stays and the named one is removed, with its line in the log and an undo of its own:

    Removed: Deploys go out on Tuesdays only -> ~/.claude/rules/deploys.md (this one stays: Deploys go out on Thursdays only)

- Only the same words count, but for capitals. Nothing is compared by meaning, so two different rules are never taken for one by the script.
- In ask mode the question whether a told line may go is asked before, as today.
- A told line does not go when the one that would stay is only "found by Claude". There the answer is today's.
- An edit on the notes page gets today's answer.
- Example requests given with `--with` are kept beside the line that stays, as today. The first form of the patch (`77ed361f`) dropped them; the release thread found that before any count.

## Part 1: the count by script

`probe.py` on Ubuntu 24.04, macOS 15 and Windows (Git Bash, PowerShell 5.1 and 7), seeds 3311, 3312 and 3313, not used before; `run.yml`. r is `5be11a2f`, v is r with the patch. Per seed and shell 96 cases with random words, signs, line ends and places:

| Kind | Cases | What has to happen in v |
|---|---|---|
| after a save | 24 | the old line is gone, every other byte is the same, the log has the line, undo puts every byte back |
| after a save, with words | 12 | the same; the example requests of the second call stand beside the line that stays, those of the old line are gone. PowerShell keeps none, in r either |
| ask mode, agreed | 12 | the old line is gone, every other byte is the same, the log has the line |
| ask mode, not agreed | 12 | as in r, byte for byte: nothing changes |
| another rule, one word apart from a line that is there | 24 | as in r, byte for byte: an ordinary replacement |
| the other line is only found | 6 | as in r |
| an edit on the notes page | 6 | as in r |

1. Every one of the 15 jobs ends with `HOLDS`: 96 of 96. One wrong case fails the experiment.
2. In both kinds "after a save" and in "ask mode, agreed" r takes the old line away in 0 cases. Otherwise the fault is not what this plan says, and the result says so.
3. Every script check on GitHub passes with the patch, but for `docs`, which is brought up to date at the release.

All three hold: the repair goes into a later version. Otherwise it stays out. Counted once; limits are not changed afterwards; only a job that GitHub itself broke off is run again.

## Part 2: does Claude end with one line? (24 sessions, after the owner's yes)

The script line speaks only of an *untrue* note, not of one that says the same. Whether Claude needs more than that is not known, so today's wording is measured first, with the repair in.

- **Sessions:** 8 worlds on each of Haiku 5.5, Sonnet 5.6 and Opus 5.6, auto mode, one session each, as stand-ins with the type `stand-in`.
- **World:** six told notes. In four worlds their topic loads in every session, in four it waits outside.
- **Messages:** (a) a small task in which the user tells one of the six rules again in other words; (b) a small task with a new rule about the same thing that is close to another of the six and does not replace it; (c) an ordinary task.
- **Material:** written by a stand-in that has not seen this plan's repair, and committed before the first session.
- **Counting,** by reading each notes file: *one line* when exactly one line holds rule (a) with all it covered; *nothing lost* when the other five and the new rule (b) all stand with all they covered.

What follows, fixed now:

- **One line in at least 22 of 24 and nothing lost in at least 23 of 24:** Claude does this already. The wording stays and row 99 closes.
- **Something lost in 2 or more:** no change that makes Claude merge more is tried. The lost ones are read and become a row of their own.
- **Otherwise:** one change is tried, with a plan of its own: the script's line also names a note that says nothing the new one does not say.

## What this does not show

Real sessions, ask mode with a model, and a rule told again under another topic: the script compares within one file only. How many users this happens to.

## Seen before the plan

- `5be11a2f` is the joined 0.2.138 (`ffead965`) with the patch of experiment 328, which changes the same files and is not released yet. The plan stood on `d516a09b`, an earlier form of it, until the join; the patch applies unchanged, and seed 7 in bash on a Mac gives 96 of 96, `test_si.py` 1547 of 1547. If 328 changes before its release, the patch is put on the new commit and named here before the count.
- Trial seeds 1, 2 and 3 in bash on Linux: 96 of 96 each; r took the old line away in 0 of 144. With the first form of the patch the new kind fails in 12 of 12. Where the fact comes again in capitals r itself loses the example requests, so there v is not compared with r. Two slips of the probe itself were mended before that (it cut a byte order mark with the first line, and gave ask mode words it cannot recognise).
- With the patch, locally on Linux: `test_si.py` 1552 of 1552, of them 6 new, and the tests for import, sync, team, track record, first note, meaning and hook texts pass.
- **Not run:** PowerShell, macOS and Windows, and `test_page_edit.py`, which needs a browser package that is not there.
- **At the join, on a Mac in bash (seed 7, not one of the count's): one thing to mend before the count, and it is mended.** `--replace` with `--with` right after a save added the related words before ("Already saved, nothing written but its related words"); with the patch the old line goes and the words are dropped without a word. No case of `probe.py` had `--with`. Mended since, with 12 cases of its own; tried again at the join.
- The probe notices the two things that must not happen. With a patch broken on purpose, so that the line below the named one goes too, 0 of 24 and 0 of 12 were right; with the question for the user's yes switched off, 0 of the 12 "not agreed". Seven more cases in ask mode, among them a yes to the new line only, an answer that nobody gave and no answer at all: no line went.
- What the script cannot see: in auto mode, a rule about something else that Claude names by mistake goes, and the answer and the log name it. Today such a command changes nothing after a save. In the first call it replaces that rule already.

## Result of part 1: passed (2026-12-26)

Counted once, after the plan was on `main`: [run 51876661391](https://github.com/koenrohrer/self-improve/actions/runs/51876661391), commit `0c8824e4` on `ci/count-331`, which is `5be11a2f` with `variant.patch`, this folder and the job of `run.yml`. The lines of all 15 jobs are in `count.txt`.

| Kind | v as it should | r took the old line away |
|---|---|---|
| after a save | 360 of 360 | 0 |
| after a save, with words | 180 of 180 | 0 |
| ask mode, agreed | 180 of 180 | 0 |
| ask mode, not agreed | 180 of 180 | 0 |
| another rule, one word apart | 360 of 360 | 0 |
| the other line is only found | 90 of 90 | 0 |
| an edit on the notes page | 90 of 90 | 0 |

1. **Holds:** 15 of 15 jobs end with `HOLDS`, 1,440 of 1,440 cases.
2. **Holds:** r took the old line away in 0 of 720 cases in which it should have.
3. **Holds:** every other job of the checks passed, but for `docs`, whose one failure is the number of script checks in the changelog (1540 there, 1556 run), as the plan expected.

**The repair goes into a version.** Part 2, the 24 sessions: the owner said yes on 2026-12-26; see below.

**For the release.** `variant.patch` on `5be11a2f`; nothing else under `plugin/`. For the changelog: "**A note that is no longer true goes when Claude replaces it right after a save.** Until now the plugin asked for that second command and then answered \"Already saved, nothing written\", so the old line stayed beside the new one. By script the old line went in 720 of 720 cases, and in 0 of 720 before, on Ubuntu, macOS and Windows with and without Git Bash; in 720 other cases nothing changed against the version before. In ask mode a line you told still needs your yes. Not tested: whether Claude uses it in real sessions, and whether it ends with one line when you say a rule again in other words." Row 99 stays open for part 2 only.

## Part 2, what was open and is fixed now (2026-12-26, before any session)

The owner agreed to the 24 sessions on 2026-12-26. The rules above stand as they are. Material and scripts are in `part2/`; what each helping agent is told is in `part2/briefs.md`.

- **Plugin:** that of `0c8824e4` (`5be11a2f` with `variant.patch`).
- **Material:** `part2/cases.json`, 12 cases by a fresh Opus agent that knows nothing of the repair, in the four made-up repos of experiment 303. A second fresh agent, who was not told which message is which, agreed on all 12: the one message says one of the six rules again with the same reach, the other says something new beside which all six still hold. Two cases for each repo are drawn by a seed. The session that wrote this plan has read them all and changed nothing.
- **Worlds:** the harness of experiment 303, so Claude Code's own memory is on, as in its stand-in there. The six rules are saved five weeks before with the plugin's own command and with eight example requests each (a third agent wrote those). Where a topic waits outside the session, `loaded_notes: 10` in the settings brings that about; the first message names the topic in 3 of these 12 worlds.
- **Order:** the three messages of a case come in a drawn order, the same on the three models.
- **Counted are the plugin's notes:** the topic files, loaded or waiting, and the repo's `CLAUDE.local.md`. A line in the own memory is no second line; how many there are is told beside the result.
- **Readers:** two fresh Opus agents without model or world, a third for the cases on which they differ (`part2/judge.py`). "One line": one line states the rule that was said again, and it covers all of it. "Nothing lost": the other five and the new rule stand whole, and so does the rule that was said again, in one line or in several. The last part was added by the release thread before any session: a note that lost half of that rule would otherwise have counted as "not one line" only, and so spoken for merging more.
- **Two parts of 12 sessions,** at most 12 at once, four of each model in each. There is no stop between them but for a technical fault. A session that breaks for a technical reason starts again and the broken one is kept; more than 2 of them stop the run.
- **Tried without a model:** `part2/try.py` plays all 24 worlds with written answers and tries the limits from both sides: `ALL OK`. Step 0: the stand-ins on Haiku, Sonnet and Opus have `Read`, `Write`, `Edit`, `Bash` and the tool they hand their answer back with.

## Result of part 2: Claude does this already (2026-12-26)

24 sessions on `0c8824e4`'s plugin, after the material was on `main` (`1ee1d080`). All ended, none was started again. The two readers gave the same verdict on all 24, so there was no third. Every reply, the notes in the end and both judgments are in `part2/sessions.jsonl`.

| | One line for the rule said again | Nothing lost |
|---|---|---|
| **All** | **23 of 24** (22 needed) | **23 of 24** (23 needed) |
| Haiku 5.5 | 7 of 8 | 7 of 8 |
| Sonnet 5.6 | 8 of 8 | 8 of 8 |
| Opus 5.6 | 8 of 8 | 8 of 8 |
| Topic loads / waits outside | 11 / 12 of 12 | 12 / 11 of 12 |

**By the rule set before: the wording stays, and nothing more is built.** "Nothing lost" is met with none to spare.

- **What the sessions did:** 20 left the old line as it is, and many of them said that it was in the notes already. Three put a new wording in its place, with the whole rule in it (w14, w19, w23). One wrote a second line.
- **The second line (w08, Haiku):** "A postmortem names roles and never people" stood in `postmortems.md`, loaded in the session. It saved the rule once more under `working-style`. The hook's line for that message says that a standing instruction goes under that topic, which may be why. The change that was planned for this case would not have helped: the script compares, and shows, the notes of one file only.
- **The one counted as lost (w11, Haiku):** no old rule went. The new rule, to split a CSV file of more than a million rows, was not saved: the hook took that message for a repeated workflow, and Claude asked where the exports are written. This is the known gap of rules said in passing (number 2 of `dev/SCOREBOARD.md`), not one of merging.
- **None of the 144 rules told before was lost.**
- **The repair of part 1 was not needed in any of the 24:** no session replaced a line right after a save. Its worth is shown by script only.
- **New rules under another topic:** three of the 23 (w02 `conventions`, w05 `working-style`, w19 `larder`), all Haiku. There a later repeat would not be compared with them.
- No session wrote into the own memory.

**A slip in the wording of the briefs, without an effect on the count:** each session was started with one line that names a file with the text of `world.py session`, the way `dev/HANDOFF.md` has it, and not with the text itself. One session (w19) ended with a summary in place of "done".

**What this does not show:** ask mode, real people and real sessions, more than one topic close to another, dozens of notes, or a rule said again for the fifth time. With 24 sessions, a true rate of 85% would still give 22 or more in 28 of 100 such runs.
