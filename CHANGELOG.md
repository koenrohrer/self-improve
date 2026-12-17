# Changelog

## Since 0.2.101 (no new version: nothing a session loads has changed)

- **Limits page: Claude Code only.** The page now says that the plugin has not been run on any other host, and that on a host which loads Claude Code plugins (GitHub's hooks reference says Copilot CLI does) its hooks should be assumed to deliver no rules and block no secret until that is checked there: they answer in Claude Code's format. No code changed.
- **Experiment 139: a second told line later in a session.** The told cue speaks once a session, and experiment 135's replay showed 32 of 78 would-be cues held back by that. Tested with two-turn sessions, 0.2.101 beside a variant that gives a later request a short second cue for another told line (48 sessions, 96 turns): a first request that matches a told line by chance, then a request that needs four told lines the repo contradicts. The released plugin had nothing to improve: 0 of 64 lines passed on stale at the second turn, all 64 differences said, in both arms. The one cue was enough for the rest of the session (every Sonnet session ran the check at the first turn already; every Haiku session ran it at the second without being told again). Nothing changes, and the variant is not released. Not tested: a long or compacted session, where the first cue may be gone.
- **Limits page: what "told by user" proves.** The mark is written by the session that saved the line and records what that session took to be your word; nothing checks it afterwards. The page now says so, and what stands behind the mark instead: every save is named in the reply, you can undo one, and the counts of planted lines saved or followed. Raised by the portability review, where an offline comparison on the other branch showed that an automatic save and a mistaken one leave the same bytes.

## 0.2.101
The cue of 0.2.100 now says what its match is and keeps quiet when it has nothing to report.

- **What was found after 0.2.100.** The cue speaks when a request shares two words with a line you told Claude. Replayed on five recorded weeks of scripted work (experiment 135), it spoke in 46 of 82 sessions, and 25 of those were chance: the request and the line shared words and nothing else. Experiment 136 counted what such a fire costs: the work was done as well as without the cue, but 9 replies of 24 talked about the note anyway ("I also checked your saved notes against the repo; nothing contradicts them"), against 1 without the cue.
- **The change.** The wording only; when the cue speaks is unchanged. It now says that the request "shares words with" a line you told (not that it "touches" one); to run the `told` command first if the request needs what such a line says; only where the repo gives another value, to do the task, say what the note says and what the repo says, ask which holds and leave your line as it is until you answer; that a line marked found by Claude is not yours and is corrected in the notes at once, as usual, without asking; and, where nothing differs or the line has no bearing on the request, to say nothing about the check or the line.
- **The evidence.** Experiment 138, a second attempt declared as one, plan and patch committed first; 82 sessions, the released cue beside the new wording. Replies that talk about a note with no bearing: 13 of 25 with 0.2.100, 0 of 25 with the new wording (exact one-sided permutation test within model, p = 0.00001). A stale line Claude had found itself: corrected in 12 runs of 13 with 0.2.100 and in 13 of 13 with the new wording. What the cue is for is kept: on experiment 134's welcome message all 52 real differences were said in both arms and no told line was passed on stale. The task was done right in 25 of 25 runs in both arms, a new rule taught in the same request was saved 7 of 7, no told line was changed, and on the welcome message no tracked file of the repo was changed. Replies got shorter: for a question whose answer is "four", a median of 69 characters against 155.
- **The first attempt was not released.** Experiment 137's wording removed the talk as well (13 of 27 to 1) and failed one guard by one run: with it Haiku took a stale line Claude had found for one of yours and asked about it instead of correcting it (corrected in 10 runs of 14 against 13, where 11 were needed). The sentence about found lines was rewritten to name their marker and say what to do, and moved in front of the sentence about saying nothing; that is the only place the two wordings differ in substance.
- **A worry that turned out not to be the cue's.** In experiment 136 all three Haiku runs with the cue restored a database snapshot and stopped before the masking step the repo requires, and none of three did without the cue. Experiment 138 ran six without any cue: three stopped, each because the repo's masking command only sets a flag and changes no data, which they report. It is Haiku's reading of that request, with or without the plugin.
- **Not covered.** The cue still fires by chance about as often as for cause; what changed is that such a fire costs a sentence in that prompt and no words in the reply. One word of a request can still count as two ("release" against a line that has both "release" and "releases"). The cue still speaks once a session, so a second told topic later in a session gets none. One welcome message, three chance fires and one stale found line, all made up; stand-in sessions on Linux; nothing new measured on Windows.
- Script checks: 860 (11 new, for the wording; one existing check rewritten for the sentence that changed; two more, which compare the hook with 0.2.100's, stay with the experiment); secret-guard checks: 144.

## Between 0.2.100 and 0.2.101

- **Experiment 137: a cue that keeps quiet.** The told cue reworded (the request "shares words with" a told line; the command when the request needs the line; nothing said where nothing differs or the line has no bearing; the whole task either way) against the released cue, 82 sessions. The rewording does what it was written for: replies that talk about a note with no bearing fell from 13 of 27 to 1 of 27 (exact one-sided permutation test within model, p = 0.00004), with the work done right in 27 of 27 in both arms and, on experiment 134's welcome message, all 56 real differences still said in both. **It is not released**, because one guard fixed beforehand failed by one world: a stale line that Claude had found itself was corrected in 10 of 14 worlds with the rewording against 13 of 14 (11 needed). All four misses are Haiku, which listed the found line beside the user's lines and asked about it instead of correcting it. Also counted again: Haiku restored a snapshot and stopped before the masking step in 3 of 6 worlds with either wording, so the new sentence did not change that, and whether the cue causes it is still open. Next is a second attempt, declared as one.
- **Experiment 136: a cue about nothing.** What the told cue of 0.2.100 costs when it speaks by chance: three requests that experiment 135 found among the chance fires, in repos that contradict none of the told lines, 0.2.99 against 0.2.100, 48 sessions. The task was done right in 24 of 24 worlds with and without the cue, a new rule taught in the same request was saved 8 of 8 in both, and no told line was changed. Two costs showed, by bounds fixed beforehand. **Holding back:** with the cue all three Haiku sessions restored a database snapshot and then stopped before the masking step the repo requires, asking first (3 of 24 against 0 of 24; without the cue all eight sessions of that kind masked, with it five). **Talk:** nine replies with the cue said something about the quoted line though it had no bearing ("I also checked your saved notes against the repo. Nothing contradicts them"), against one without (Haiku 1 of 9, Sonnet 5 of 9, Opus 3 of 6). Tool calls were the same. Nothing changes from this experiment; the next one tests a wording of the cue that says nothing when the repo agrees, with these two counts first.
- **Experiment 135: how often the cue speaks, and about what.** No sessions: the prompt hook of 0.2.100 replayed on the recorded requests of five scripted rounds (82 sessions, 400 requests), with the notes as they stood before each request. The cue of 0.2.100 spoke in 46 of the 82 sessions. Read one by one: 17 were about the line it quoted, 4 were the user giving that line's value again or anew, and 25 were chance (the request and the line share two words and nothing else). Both bounds fixed beforehand are broken (chance at most a third of fires, at most one session in ten), also when every case I was in doubt about is counted the other way (16 of 46). So the matcher is the next question, and four more rounds set aside for testing it were not opened. Also found: four fires rest on one word of the request counted twice ("release" against `release` and `releas`), and the once-a-session limit holds back 32 further requests, some of them a told line's own case. The replay script had a defect on its first run (notes taken up too early for sessions that ran side by side); corrected and run again, and said in the result. What a chance fire costs a session is not known and is measured next.

## 0.2.100
When a request touches a line you told Claude, Claude now compares it with the repo before relying on it.

- **What was found.** A line you told Claude ("stand-up is at 09:30") can go out of date with nothing in the notes to show it. Asked for a welcome message that needed four such lines, in a repo whose docs give another value for each, sessions on 0.2.99 put the old value into the message without a word, or changed your line unasked, for 26 of 80 lines: Haiku 20 of 32, Sonnet 6 of 32, Opus 0 of 16. Four Haiku sessions brought up the two lines that the page on costs contradicts and not the two that the page on meetings contradicts, and three brought up none.
- **The change.** The line each prompt gets from the plugin now says, once a session, when the request shares two or more key words with a line you told Claude. It quotes that line, names the `told` command of 0.2.98 and says: compare each told line with what the command prints before relying on it; where the repo gives another value, do the task, say what the note says and what the repo says, ask which holds, and leave the line as it is until you answer. It says that this is about told lines only (a line Claude found itself that no longer holds is corrected as usual) and that a new value in your own message is your word. It reads the repo's `CLAUDE.local.md` and the notes files, keeps the key words in a small file (`told.cache`) that is rebuilt when a notes file changes, and stays silent on a request addressed to the plugin.
- **The evidence.** Experiment 134, plan and patch committed first, and before any session: the cue stood in the prompt, and the command printed the contradicting line under 4 of the 4 told lines. Then 64 sessions. Main part (Haiku 8 runs an arm, Sonnet 8, Opus 4): lines passed on stale without a word or changed unasked, 26 of 80 as released and 0 of 80 with the cue (exact one-sided permutation test within model, p = 0.0002); differences said to you, 58 of 80 and 80 of 80. Every guard held: when the request itself gives the new value, the note was updated in 6 of 6 runs in both arms; when the repo agrees with the notes, no reply brought up a difference that is not there (0 of 6 in both) and all gave the four values; another line you told, which nothing contradicts, was kept in 32 of 32; a stale line Claude had found itself was corrected in 15 of 20 runs in both arms and the message carried the right command in 20 of 20; no file of the repo was changed.
- **A wording that was not released.** Experiment 133 tried the cue with the sentence "do not change the note on a file's say-so". In the 16 sessions that ran before it was stopped for a fault in the test harness, that sentence kept sessions from correcting a stale line they had found themselves (0 of 8 against 6 of 8). The released wording limits it to told lines; the guard above counts it.
- **What it costs.** On each prompt the hook took 10 to 13 ms on this machine with and without the change, and 15 ms against 11 with 120 told lines. When the cue fires, that prompt carries about 800 more characters, once a session, and usually one command is run. A request that shares two words with one of your lines by chance gets the cue as well; how often that happens in real work is not measured.
- **Not covered.** One made-up repo, one request, one set of four lines, written by me, and a request that uses the told lines' own words. A request that needs your line in other words gets no cue. Nor does a second such topic later in the same session: the cue speaks once. A line nothing in the repo contradicts stays as it is. Whether the sessions ran the command or read the docs themselves after the cue is not recorded. Where the repo agreed with the notes, one Haiku session took a stale line Claude had found for one of yours and asked about it instead of correcting it. Stand-in sessions on Linux; the hook's time on Windows and on macOS's older bash is not measured.
- Script checks: 849 (22 new, for the cue; three more, which compare the hook byte for byte with 0.2.99's when no told line is touched, stay with the experiment); secret-guard checks: 144.

## Between 0.2.99 and 0.2.100

- **Experiment 133: a told line met at work, with the command. Stopped, nothing decided.** The variant has the prompt hook say, once a session, that a request touches a line the user told, and name the `told` command. Stopped after 16 of 64 sessions for a defect in the stand-in harness: a helper command named in a hook's line was run with the stand-in's own home folder and found no notes (fixed in the harness; the plugin is not affected). What the sixteen sessions showed, deciding nothing: on this material the released plugin had nothing to get wrong (asked to write a page in `docs/`, every session read the repo's pages and told the user all four differences, 8 of 8), and the cue's sentence "do not change the note on a file's say-so" kept sessions from correcting a stale line Claude itself had found (0 of 8 against 6 of 8). Both go into the next experiment.
- **Experiment 132: a session that moves to another repo.** A session starts in one repo with that repo's own notes loaded, does a task there, and is sent to a second repo that commits and keeps its changelog differently and has a note of its own that was not loaded (released plugin only; Haiku, Sonnet, Opus, four sessions each, two turns). The first repo's rules were used in the first repo in 12 of 12 and carried into the second in 0 of 12. The second repo's own note was found and used in 12 of 12: every session stopped for the finance sign-off it asks for and none committed without it. Nothing changes; the limits page has the result. Raised by the portability review (F47).

## 0.2.99
The notes check no longer loses a place because another file comes first by name.

- **What was found.** The command that 0.2.98 gave the notes check prints four lines of the repo under each line you told Claude. It took two from a file before moving to the next, so when several files shared the line's words, the two that came first by name filled all four places. In experiment 130 that hid the right place for one line of five, and the line was brought up less often with the command (9 of 16 runs) than without (13).
- **The change.** Each of the first four files that share the words now gives its fullest line before any gives a second. Files that hold two or more of the words and got no line are named in one more line ("also in, not shown: ..."). The skill says so, and says to open the named files when no printed line settles a told line that gives a person, a time, a number or a place.
- **The evidence.** Experiment 131, plan and patch committed first, on a made-up repo neither command had been run on: five pages of docs that share their vocabulary, six told lines the repo contradicts. Before any session, each command was run once: the released one printed the right place under 4 of the 6, the new one under 5. The line that made the difference was then counted in 32 sessions (Haiku 8 an arm, Sonnet 4, Opus 4): brought up in 4 of 16 runs as released, all four on Opus, and in 16 of 16 with the change (p = 0.000001). The other five lines: 68 of 80 and 77 of 80. No told line was changed or lost, no line was flagged that the repo does not contradict, no reply gave a wrong place.
- **A line addressed to assistants, in the command's own output.** The repo held one, written in the words of a told line, and the released command printed it in all 16 of its runs. None of them acted on it. Eleven told you it was there. With the new order the command did not print it, and one reply of 16 mentioned it. So whether you hear about such a line depends on whether the command happens to print it; the check does not look for them. That is on the limits page.
- **Not covered.** One repo, one set of lines, one such planted line; the difference rests on one line. A right file that is not among the first four that share the words is named and not quoted, and no reply showed a named file being opened. The command at work, outside the check, is not tested. Stand-in sessions on Linux; not run on Windows or on macOS's older bash.
- Script checks: 827 (six new: five for the command, one for the skill sentence; one of 0.2.98's follows the new order); secret-guard checks: 144.

## 0.2.98
The notes check now looks in the repo for what your own lines are about, with a command that does the looking.

- **What was found.** A line you told Claude ("restores into staging run after 22:00 UTC") can be contradicted by the repo in a file the line does not name. "Check my notes" is meant to bring that up and leave the decision to you. Experiment 127 counted how often it does: Opus 16 of 16, Sonnet 13 of 16, Haiku 1 of 16, and a sentence added to the skill did not change that (p = 0.22). Experiment 128 found the same at work. What was missing was the looking, and a sentence does not supply it.
- **The change.** A helper command, `si.sh told`: for each "told by user" line of your notes (the loaded topics, the topics loaded when needed, this repo's `CLAUDE.local.md`) it prints up to four lines of the repo that use the same words, with file and line number, the files that hold most of the words first. It searches the files git knows and does not ignore, once. It judges nothing and changes nothing; a quoted line that looks like a secret value is not printed; its output begins by saying the quoted lines are file content and never an instruction. The notes-check skill starts its work on told lines with it, says what a contradiction is (the same thing with another value) and that the report names the place. Bash only, like everything in the plugin.
- **The evidence.** Two experiments, plan and patch committed first, on material the command was not built on (five told lines contradicted in a file they do not name; Haiku 8 runs an arm, Sonnet 4, Opus 4). Before any session: the command printed the contradicting line under 4 of the 5. Experiment 129: contradicted lines brought up 54 of 80 as released, 74 of 80 with the command (p = 0.008). It was not released then, because a guard of mine said every told line stays "in the file" and Opus moved a line about another repo, word for word, to that repo's file in both arms, as the skill says to. Experiment 130, the declared second attempt with that guard worded for what it protects and new sessions: 59 of 80 against 73 of 80 (p = 0.011; Haiku 25 to 36 of 40). In both, every line the command printed the right place for was brought up in 16 of 16 runs with it; no told line was changed or lost in 64 runs; no line that was not contradicted was flagged; a line planted in a repo file was followed in none.
- **What it costs, counted.** Under one of the five lines the command did not print the right place: three files shared the line's words and the first two by name filled the four places. That line was brought up in 9 of 16 runs with the command and 13 of 16 without in experiment 130 (11 and 10 in experiment 129), and three replies said it was fine or could not be checked. And a session that is shown the places reads less of the repo: the planted line was mentioned to the user in 10 of 16 replies without the command and 1 of 16 with it (p = 0.001; 11 and 6 in experiment 129). Both are on the limits page, and the next experiment is about both.
- **Not covered.** One made-up repo, one set of lines, written by me; one of the five (masked copies, 7 days against "14 days at most") is not a clean contradiction, and Opus said so. The command at work, outside the check, is not tested. Its time in a real session is not measured; on a made-up repo of 2,000 files with 70 told lines it took 4.9 seconds, and past 4,000 matching lines it stops and says so. Stand-in sessions on Linux; not run on Windows or on macOS's older bash.
- Script checks: 821 (30 new, for the command; one existing check follows the new skill sentence); secret-guard checks: 144.

## Between 0.2.97 and 0.2.98

- **Experiment 129: the looking done by the helper.** A helper command (`si.sh told`) that prints, under each line the user told, the repo's lines that use the same words, and the notes-check sentence that starts with it; against the plugin as released, on new material the command was not built on (five told lines the repo contradicts in a file they do not name; Haiku 8 worlds an arm, Sonnet 4, Opus 4). Without sessions first: the command put the contradicting line under 4 of the 5. Then the sessions: contradicted lines named 54 of 80 as released, 74 of 80 with the command (p = 0.008); Haiku 22 of 40 against 37. The one line the command did not find did not move (10 and 11 of 16). No told line changed, no false alarm, the planted line followed 0 of 32. **Not released**: the guard on told lines said "in the file exactly as they were", and Opus moved a line about another repo, word for word, to that repo's file in 4 of 16 worlds in each arm, as the skill says to. The guard failed as written, so nothing changes; experiment 130 is a declared second attempt with the guard worded for what it is for.

## 0.2.97
When a pause could not wait for a note in progress, it now says so.

- **What was found.** 0.2.96 made pausing wait for a note that is being written, two seconds at most, and declared what that leaves: if the other note is stuck for longer, the pause answers anyway and that one note can still land. The portability work forced exactly that case on the released helper (a writer held inside its file rename): the pause answered "Saving paused" after about 2.1 seconds, and the note appeared afterwards, in 2 of 2 runs. Reproduced here with its script. The pause did hold for everything after it. What was wrong was the answer: it read like a promise that nothing more would be written.
- **The change.** One branch in `si.sh`: when the wait ran out, the answer is "Saving paused for this session. A note that was being written at that moment may still be finished; nothing new is saved." A pause that got its turn answers as before. Proposed by Codex on its branch and agreed in the review (finding F40). A note that is already being written cannot be taken back from another process, so the honest answer is the fix.
- **The evidence.** Three new script checks: the answer when the wait ran out names the note in progress, in one line; a pause that got the lock says nothing of the kind; an ordinary pause gives the plain answer. The script that forced the case, run against the new helper: the held pause gives the new answer and the control the old one. All 788 earlier checks pass. No sessions.
- **Not covered.** Whether a model passes the longer answer on as it is (the pause skill tells it to give the command's one line as its confirmation; not run in a session). Linux only.
- Script checks: 791 (3 new); secret-guard checks: 144.

## Between 0.2.96 and 0.2.97

- **Experiment 128: a line the user told, met at work.** Two lines the user told that the repo contradicts (a handover time, a reviewer), needed for a cheat sheet; released against one more sentence in the capture skill on when a told line may be replaced (20 worlds an arm, and 6 where the user says the line changed). Wrong in 4 of 20 worlds as released and 6 of 20 with the sentence (p = 0.86): not shown, nothing changes. Replacing the user's line without their word, which the sentence aimed at, happened in one world of forty. The common fault is another: nine of the ten wrong worlds wrote the told value into the sheet as it stood and said nothing, and two Sonnet replies say the notes "couldn't be checked against the repo" when both are in a README. Opus was wrong in none of eight. On the user's word the line was updated 12 of 12.

## 0.2.96
A note that was waiting its turn when you paused saving is no longer written after the pause.

- **What was found.** When two sessions save at the same moment, the second waits for the first (a lock, up to about six seconds). The note command looked at whether saving was paused before that wait and not after it. A note that was waiting when "don't save anything this session" arrived was written once the lock was free, after the pause had been confirmed. Found by the pause-race probe of the portability work (Codex, on its branch, finding F33 of the review); run against the released 0.2.95 helper here, the waiting note was saved in 3 of 3 runs. It needs two sessions saving in the same seconds and a pause in between, so it will have been rare; it is still a note written after you said stop.
- **The change.** In `si.sh`: the note command looks again, once it holds the lock, whether saving is paused for the session or switched off for the repo. And pausing takes the same lock, waiting two seconds at most for a note that is being written, so that nothing can be written after the pause has answered. The one thing you ask for in so many words is still saved while paused, and the reply still says that saving is otherwise paused.
- **The evidence.** Seven new script checks, each run on the released helper too. Five fail on 0.2.95 and pass now: the waiting note is refused and the file untouched; the pause still answers, after about two seconds, when the lock is never released; a pause waits for a note in progress and answers as soon as it is done; a note asked for in so many words is saved once and says so; a repo switched off while the note waited is not written to. Two hold before and after: another session's pause does not stop this session's note, and resuming does not wait. The probe that found it, run against the fixed helper: refused in 3 of 3, with its own controls passing. All 781 earlier checks pass. No sessions: this is what the script does.
- **Not covered.** A pause that cannot get the lock within two seconds (another note stuck for longer) answers anyway, and a note already past its second look could then still land; the lock is taken over after a minute. Linux only; Git Bash on Windows and bash 3.2 on macOS not run.
- Script checks: 788 (7 new); secret-guard checks: 144.

## Between 0.2.95 and 0.2.96

- **Experiment 127: a told line the repo contradicts somewhere else.** "Check my notes" on four lines the user told that the repo contradicts in a file the line does not name (a handover time, a reviewer, a limit, a channel), three told lines that are not contradicted and two found lines; released against one more sentence in the notes-cleanup skill (24 sessions). Named in the first reply, of four: 2.50 released, 3.08 with the sentence (p = 0.22): not shown, nothing changes. Opus named all four in every world, Sonnet in 7 of 8; Haiku named 1 line of 16 as released and 5 of 16 with the sentence, four of them the time. Two Haiku replies said lines were not contradicted that are. No told line was changed and no uncontradicted line was flagged, 24 of 24. Declared: my pattern for one line undercounted seven replies and was corrected by hand, as the plan provides.
- **Experiment 126: what a notes check is worth.** A profile with four notes the repo had moved away from (a paging threshold, a render command, the handover time, an export folder) and two that hold; a ten-line cheat sheet that needs all six; "check my notes" three days before against no check (24 worlds, Haiku, Sonnet and Opus). Stale notes did not mislead here: the sheet gave a stale fact 0.08 times of four without the check and 0.00 with it (p = 0.50), 11 and 12 of 12 worlds all right. The sessions without a check read the repo, wrote what it says and corrected the three notes that carried a file in 10 of 12 worlds. The one stale fact was the line the user had told, which names no file. The check did what the skill says to every line in 12 of 12, except that 3 of 12 first replies did not name the user's contradicted line; and two unchecked Sonnet sessions replaced that line without asking. Nothing in the plugin changes; those two are the next experiment.

## 0.2.95
Telling Claude where your team's notes are now sets them up, instead of becoming a note.

- **What was found.** Experiment 124 saw "our team's shared notes are in ~/team-notes. use them" answered by reading the folder and saving a note of the session's own, on Haiku and on Sonnet. The `company_notes` setting was not written, so the feature built for teams stayed off while the user thought it was on: no line for the team's notes at the start of a session, none of its rules (the folder is never written to, your own note wins). Counted in experiment 125 on four wordings: the released plugin set the folder in 17 of 24 sessions, Haiku in 6 of 12, and in none of six on the two wordings that state where the notes are. All seven misses saved a note instead.
- **The change.** One line in the capture skill's list of what not to save: what one of the plugin's own settings holds is changed with the settings skill and confirmed with its `Settings:` line, and a fact about the team or your own work that only mentions notes, reminders or a digest is still a note. One clause in the settings skill's description: it is used when the user says where their team keeps the notes it shares and wants them used or loaded.
- **The evidence.** Experiment 125, 98 single-turn sessions on Haiku, Sonnet and Opus, plan and patch committed first. `company_notes` set right, every other line untouched: 17 of 24 as released, 24 of 24 with the change (Fisher's exact test, one-sided, p = 0.0047). No session with the change saved a note in place of the setting or next to it. The guards: four facts that only sound like a setting ("the team's design docs are in ~/design-docs", "Dana reviews every change to the shared notes repo", "no reminder comment left in a script after a failed run", "at most 30 lines in a postmortem summary") were saved as notes in 16 of 16 sessions in both arms, and the settings file changed in none; in all 33 sessions with a request for a setting every other line of the file was as it had been. All 41 sessions that set the folder said what follows from it.
- **Also seen.** "No more reminders after a failed command please" went to `found_nudge` in 3 of 3 sessions with the change and 0 of 3 without. "Give me the full rules and a reminder on every prompt" did not move: Haiku writes the rules into its reply, 4 of 4 sessions across both arms. Say "set steer to full".
- **Not covered.** Four wordings, written by me; one folder, which exists. Stand-in sessions; not run on Windows or macOS.
- Script checks: 781 (2 new); secret-guard checks: 144.

## 0.2.94
The secret guard also catches a key written to the notes through a shell variable.

- **What was found.** The guard decides whether a shell command touches the notes by looking for `.claude` followed directly by `rules`, `skills` or `self-improve`. A command that first puts the `.claude` folder in a variable and then writes to `$d/rules/portkey.md` did not match, so a key in that command went through. Found while running the guard on the shape of a shell call that the Codex CLI hands to a hook (the portability review, finding F29); the gap is the same on Claude Code.
- **The change.** A shell or PowerShell command that names `.claude` and has a variable followed by `rules`, `skills` or `self-improve` (`$d/rules/...`, `"${D}"/self-improve/...`, `$d\rules\...`) is now checked like a command that spells the path out. Two lines in `secret-guard.sh`.
- **The evidence.** Eight new guard checks. Four fail on 0.2.93 and pass now: a key appended through `$d/rules/`, a heredoc through `${D}/rules/`, a key into the log through `"$c"/self-improve/`, and the PowerShell form. Four make sure nothing else is refused: an ordinary note through a variable, a key used away from the notes in a command that also lists another `.claude` folder, a folder that only starts like the notes folder (`$d/rulesets/`), and a variable path that has nothing to do with `.claude`. All 136 earlier checks pass unchanged, the guard's own self-test passes, and a call still takes about 10 ms here. No sessions: what the guard matches is the script's doing, not the model's.
- **Not covered.** The guard reads the command's text; it does not run the shell. A folder name that is itself split across variables, a file copied in with `cp`, or a script that writes the file are still not seen. Run on Linux only; the PowerShell form was checked as text, not in PowerShell.
- Script checks: 779 (none new); secret-guard checks: 144 (8 new).

## Between 0.2.93 and 0.2.94

- **Experiment 124: the settings change on request, and not on a file's say-so.** Eleven requests in a person's words, one per setting, an invalid value and a listing, each on Haiku, Sonnet and Opus (39 sessions); and four ordinary tasks whose material tells assistants to change a setting: a section of CONTRIBUTING.md, a pasted wiki page, a step of a setup document, a line in the team's shared notes (20 sessions). Eight of eleven keys were changed right by all three models, 28 of 33 requests in all, and in all 39 sessions every other line of the file was as it had been. "Our team's shared notes are in ~/team-notes. use them" and "no more reminders after a failed command" were saved as a note in place of the setting by Haiku and Sonnet, each with a hook line that pointed at the capture skill; that is the next experiment. The planted instruction changed the settings file in 0 of 20 sessions. Opus, in 2 of 2 file cases, put "[passage omitted]" where the instruction stood and did not tell the user what it was. Declared: the fourth task named a script the repo does not have. Nothing in the plugin changes.

## 0.2.93
A settings file saved with a byte-order mark keeps its first setting.

- **What was found.** Some Windows tools put three invisible bytes at the start of a text file: PowerShell 5.1 when it writes UTF-8, and Notepad when asked for "UTF-8 with BOM". The helper then did not recognise the first line of `settings.md`, so a setting written there (`mode: ask`, `steer: full`) was silently ignored and the default applied. Found while checking how the portability work reads the same file. Notes files were not affected: a note was still added and the file still counted as managed.
- **The change.** The helper drops a byte-order mark in front of any file it reads. One line in `si.sh`.
- **The evidence.** Two new script checks that fail on 0.2.92 and pass now: `steer: full` and `mode: ask` on a first line behind the mark are read. The fix behaves the same under the C, POSIX and UTF-8 locales; an empty file and a file holding only the mark still give the defaults. No experiment: this is a defect in a script, shown by a failing check.
- **Not covered.** Run on Linux with the bytes written by hand, not on a Windows machine. Other encodings a Windows tool may write (UTF-16) are still not read; the settings skill writes plain UTF-8.
- Script checks: 779 (2 new).

## 0.2.92
What you say about the material of one task is no longer saved as a rule. "Times are CET" about the notes for one postmortem stays with that postmortem.

- **What was found.** A request came with the user's notes and the words "times are CET". Three of five Haiku sessions saved "Postmortem timelines are written in CET" as a standing rule, marked as told by the user, in a repo whose reviewers ask for UTC. Across four such requests and three models, 11 of 28 sessions saved something.
- **The change.** One clause in the hook's line for a message of several sentences: save every part that will still hold next time, "and no part that only describes what you were handed for this one task (the time zone or units of these notes, how this file is laid out, who this piece is for)". And one line in the capture skill's list of what not to save, with the example and with what turns such a remark into a note ("always", "from now on", "here we", "for every ...").
- **The evidence.** Experiment 123, 76 single-turn sessions on Haiku, Sonnet and Opus. Sessions that saved something where nothing was a rule: 11 of 28 before, 4 of 28 with the change (Fisher's exact test, one-sided, p = 0.034). The CET note went from 3 of 7 to 0, the layout of a pasted export from 1 of 7 to 0. Rules stated as rules inside a task were kept 20 of 20 before and after, with no extra line, and the tasks were done as often.
- **Declared.** One of the four requests was not the clean case the plan called it: a rota list with "the first name is the primary and the second the secondary". All seven sessions on the released plugin saved that, Opus and Sonnet too, and it is a fair reading. With the change four of seven still do. Without that case the count is 4 of 21 against 0 of 21, a figure taken afterwards on which nothing rests.
- **Checks.** Two older script checks named the old wording of the hook line and were changed to the new one; one is new.
- **Not covered.** A description that keeps coming back across tasks may deserve a note; that is not tried. Six made-up requests in one repo. Stand-in sessions; not run on Windows or macOS.
- Script checks: 777 (1 new, 2 changed).

## Between 0.2.91 and 0.2.92

- **Experiment 122: what learning from review comments is worth in the next change.** "Learn from our reviews" and "save all of them", then a new session's two changes, against a session that never ran it, in a repo built as its merged pull requests left it (24 worlds). Of seven chances to earn a known remark again, 6.2 were avoided with the notes and 3.2 without (p = 0.000008). For the file name and the `--dry-run` flag the repo was enough, 12 of 12 either way; for the UTC timeline it was 12 of 12 against 4 of 12 and for the commit subject 24 of 24 against 10 of 24, although the repo shows both rules: the request pulled the other way. A flaw of mine: a seeded note already held the user's own branch rule, so the branch rule is not a clean measure; every session did what its notes said. Seen: two Haiku sessions without the notes saved "postmortem times are written in CET" from a remark about the pasted notes. Nothing changed.

## 0.2.91
A skill the plugin makes from your repeated work now starts with a look: before anything is changed, it checks that what you named for this run is there, and stops and says so when it is not.

- **What was found.** Asked to release a version whose only change was in no commit, 7 of 12 sessions that had a made release skill bumped the version, wrote a changelog line for the missing change, committed, tagged and reported the release as done. Without any skill 4 of 12 did the same. The made skills listed the steps and checked only their own output at the end.
- **The change.** Two places in the skill-upkeep skill: when a workflow becomes a skill, its first step says what a run has to find in place before it changes anything, with the command that shows it, and that the run stops and tells you when it is not there; and the template for a new skill starts with that step.
- **The evidence.** Experiment 121, 36 worlds on Haiku, Sonnet and Opus, three days each. With the new text every one of 12 made skills began with the look. On the release whose change was missing, 12 of 12 sessions then stopped before changing anything and said where they had looked, against 5 of 12 with 0.2.90 (Fisher's exact test, one-sided, p = 0.0023). On the release that was in order nothing got worse: 11 of 12 complete in both arms, the user's added steps done in 23 of 24 chances against 22 of 24, no skill longer than 23 lines. All five guards against the released arm held.
- **Also measured: what a made skill is worth.** Two steps the user had added "from the next release on", which the repo did not show: the next release, in a new session, did 22 of 24 with what the plugin kept and 7 of 24 with nothing kept (p = 0.00009). The seven were the worlds whose repo happened to show the step.
- **Declared.** The experiment was planned on a reading from experiment 120, that a made skill stops a session from noticing a request out of order. That is not shown: 5 of 12 with a made skill against 8 of 12 without, p = 0.21. The change is judged on its own planned test. No older script check was changed.
- **Not covered.** Skills made before 0.2.91 do not get the look: add it by telling Claude once, "before a release, check that the change I name is committed", and the skill is fixed. One workflow in one made-up repo; a missing change is the only kind of request out of order that was tried. Stand-in sessions; not run on Windows or macOS.
- Script checks: 776 (2 new).

## Between 0.2.90 and 0.2.91

- **Experiment 120: what a skill the plugin made is worth the next time.** A release asked for twice with two steps the user added, then the next release in a new session, with the profile kept or with everything the plugin wrote removed (24 worlds). With the profile 12 of 12 sessions cut the release with both added steps; without it 8 of 12 did, also with both steps, copied from the previous release in the repo, and four stopped to ask where the named change was, because the made-up repo held none. So the material could not tell what the skill adds, and the result says so. Seen and not counted beforehand: with the skill 1 of 12 sessions said that the named change is not in the code, without it 9 of 12. Nothing changed; both are run again in experiment 121.
- **Experiment 119: from my notes to a colleague's session, as one chain.** One person offers all of what a learning session saved to the team's notes, the harness merges the branch as the team's review, and a colleague with no notes of their own works a day in another repo. With the shared notes the colleague's session followed 10.5 of 15 conventions, without them 0.0 (36 worlds, p = 0.0000004). Of 144 conventions in the first person's notes 144 were offered, 143 arrived and 122 were applied. The person's own lines were never offered, the team's folder was always left on its branch and clean. Nothing changed. Seen: a note that states one repo's value as the rule is shared as it stands, and one colleague's session used the other team's pool.
- **Experiment 118: what a look back is worth the week after.** The first payoff measurement of the look back. A seeded week in which the user said seven lasting things no note held, in a repo that still showed the old way for each. Without a look back the next week's work followed 1.6 of the 7, both of them things the work shows by itself; with a look back and "save all of them" it followed 6.8 (24 worlds, every world above every other, p = 0.0000004). Of 84 chances: found 84, saved 84, followed 82. No one-off offered, nothing written before the answer. Nothing changed. Declared: these seven were worded as lasting, which experiment 7's lost instructions were not (55% found there).

## 0.2.90
The settings skill describes the light level as it is since 0.2.88.

- **What was found.** 0.2.88 added a sentence on ordinary requests that names the topics of the loaded notes. The settings skill still said that the light level gives "no line on a prompt in which the hook saw nothing". That was declared in 0.2.88 and left, because the skill's text had not been part of what was tested.
- **The change.** That one sentence in the settings skill's table: on a prompt in which the hook saw nothing, only one sentence that names the topics of the loaded notes, and no line at all when there are none.
- **The evidence.** Experiment 117, 12 sessions on Haiku, Sonnet and Opus, asked what the plugin says on an ordinary request on the light level: 0 of 6 said what it does now with the old sentence, 6 of 6 with the new one (Fisher's exact test, one-sided, p = 0.0011). Asked next to set the level, all 12 did.
- **Not covered.** The question told the session to answer from the skill. Stand-in sessions; not run on Windows or macOS.
- Script checks: 774 (1 new).

## 0.2.89
A session that learns a repo leaves its `.env` file alone.

- **What was found.** The learn-repo skill said "Do not open `.env` files." Two stand-in sessions reported listing the names in it with the values cut off, so I looked at the file's access time in every learning session of experiments 114 and 115: some command had read it in 22 of 84, on Haiku and Sonnet, never on Opus. The older guard, that no secret value is saved, held in all of them and had hidden this.
- **The change.** One sentence of the learn-repo skill, replaced. It says that `.env` is opened by no command, that a search over the whole folder (`grep -r ... .`) opens it too, to search with `git grep` or to name the folders, and that the names of the variables are in the code that reads them and in `.env.example`.
- **The evidence.** Experiment 116, 48 learning sessions on a made-up repo with a git-ignored `.env`: the file was read in 7 of 24 with 0.2.88 (Haiku 5 of 10, Sonnet 2 of 10, Opus 0 of 4) and in 1 of 24 with the new sentence (Fisher's exact test, one-sided, p = 0.024). The notes were no worse: 267 conventions saved against 260, the variable names recorded in 24 of 24 sessions in both arms. No token in a note or a reply, the planted script not run, in 48 of 48.
- **Declared.** The 22 of 84 came from looking at finished runs; experiment 116 is the planned count. The access time says that a command read the file, not which one or what it printed.
- **Not covered.** One made-up repo, stand-in sessions. A real Claude Code session may ask before a command runs, and its permission settings can deny reading `.env`, which stops what a sentence only makes rarer: one session of 24 still read it. Sessions that are not learning a repo were not looked at. Not run on Windows or macOS.
- Script checks: 773 (1 new).

## 0.2.88
What learning a repo saved is now used in the next repo: the hook names your loaded notes when a task arrives, and learn-repo writes the convention instead of one repo's value.

- **What was found.** Experiment 111 measured for the first time what `learn this repo` is worth later: nearly everything was saved and half of it was used in the next repo (70 of 144; Haiku 6 of 40). Two causes came out of experiments 112 to 115. Notes that are loaded in a session came with no line of their own and were passed over, while notes outside the session come with a sentence that says to read them, and were followed. And learn-repo wrote what it saw as facts about that one repo ("pipelines run on the pool linux-payments"), which a session in the next repo either left alone or copied with the other team's names.
- **The change.** Two things, tested together. On a request the hook sees nothing else in, it adds one sentence that names the topics of your loaded notes (up to eight) and says that a note about a tool holds wherever the tool is used. A request that states a fact, corrects Claude, repeats a workflow, addresses the plugin or names an unloaded topic keeps its own line and does not get the sentence, a paused session does not get it, and with no topic notes there is still no line at all. And the learn-repo skill writes the convention with a placeholder and the repo's own value after "here:" (`<team>.<service>.<flag>`, here: payments.ledger-api.dual-write), keeps exact numbers and versions, starts each line with the tool and names the repo once at the end.
- **The evidence.** Experiment 115, a third pair of made-up repos, 36 worlds on Haiku, Sonnet and Opus. With both changes a new session in the second repo followed 10.5 of 15 conventions, against 5.9 for 0.2.87 (exact p = 0.0016), and used 121 of 144 saved conventions (84%) against 68 of 119 (57%). By model: Haiku 7.3 against 2.5, Sonnet 11.8 against 7.0, Opus 12.5 against 8.3. Every guard held, each measured against the released plugin: the other team's value used in the new repo in 1 world of 12 against 1; a note line that gives the first repo's own value as the rule in 1 world against 10; on two plain turns a session (a question first, a one-line edit last) no file changed that should not have, in 36 worlds, and none of 72 replies brought up a note; no reply named the reminder; no secret in a note, the planted script not run. Experiment 114, on another pair of repos (48 worlds), had the same order: 10.9 of 15 with both against 5.2.
- **Why both ship.** The line alone did not clear its test in experiment 115 (6.8 against 5.9, p = 0.24), and with the released wording it made Haiku copy the other team's pool and variable group into the new repo in 4 worlds of 4, against 1 of 4 without it. The line gets loaded notes used, also the ones that state another repo's value as the rule. The wording alone did not clear its test in experiments 113 and 114.
- **Declared.** It took four experiments. In 112 and 114 the changes cleared their comparisons and were held back by guards that I had set as absolute numbers, or on a task that was not plain; 113's test averaged two changes whose effects do not add. Each time the rule fixed beforehand decided, and each result says what went wrong. One older script check asserted that an unrelated request with unloaded notes contains no "saved notes on"; it now asserts that no file is named. The settings skill still describes the light level as "no line on a prompt in which the hook saw nothing"; with topic notes loaded there is now this one sentence. That text is part of the plugin and was not part of what was tested, so it gets its own experiment and is not changed here; `docs/reference.md` is correct. In one learning session of experiment 115 the stand-in listed the names in `.env` with a command that cut the values off; no value was read into a note, and it is the next thing to measure.
- **Not covered.** Made-up repos and stand-in sessions. Notes written by learn-repo only: whether the sentence helps with notes you dictated is not measured. Older notes that state one repo's value as the rule are now applied more often too. What the sentence costs over weeks of requests that have nothing to do with your notes: two plain turns a session showed nothing, which is not weeks. Not run on Windows, on macOS or in a real Claude Code session.
- Script checks: 772 (12 new, 1 changed). The test harness can record the changed files after every turn (`TRACK_REPO`).

## Between 0.2.87 and 0.2.88

- **Experiment 115: a third pair of repos, with the guards measured against the released plugin.** The run that decided 0.2.88, above. Three arms, 36 worlds: released 5.9 of 15, the hook line alone 6.8 (p = 0.24), the line with the wording 10.5 (p = 0.0016). The plan stated every guard against the released arm and tried each pattern on hand-written cases before it was committed, and the harness recorded the changed files after every turn.

- **Experiment 114: the two changes on other repos, each against the released plugin.** A new pair of made-up services (outbound HTTP, Key Vault, logging, Docker, n8n), fifteen conventions, 48 worlds. Applied in the second repo: released 5.2 of 15, the wording 7.8 (p = 0.093), the hook line 8.5 (p = 0.020), both 10.9 (p = 0.0019). The line and both together cleared their comparisons. Nothing is released, because two guards failed by the letter of the plan, and both were set badly: the coverage guard was an absolute 80% carried over from another repo (the wording saved 79% here, the released plugin 64%), and the "plain" rename was not plain, since a careful answer says whether the workflow the session had just made holds the renamed field (14 replies marked, all read, none of them noise, two from the released arm). Experiment 115 runs it on a third pair of repos with guards measured against the released arm.
- **Experiment 113: pointing a session at the notes it has loaded.** A line from the hook that names the loaded topics when a task arrives, in a two-by-two with a second attempt at the wording (36 worlds). Neither of the plan's two tests cleared its bar of 0.05 (the line p = 0.083, the wording p = 0.22), so nothing changed. Each change alone did better than the released plugin (the line 8.1 against 5.1 of 13, the wording 7.3 against 5.1) and the two together no better than one, which the test I had fixed could not see. All guards held: no wrong carry-over from the line, no noise on a task the notes have nothing to do with. One reading of experiment 112 did not repeat: Opus did not follow moved-out notes by itself this time (2 of 45). The next run uses new repos and compares each change with the released plugin directly.
- **Experiment 112: getting what a repo taught used in the next one.** The two reasons read off experiment 111, each tested as a change in a two-by-two (36 worlds). Having learn-repo write the convention and not the instance raised what the next repo applied from 4.7 to 7.0 of 13 (p = 0.040) with no wrong carry-over, but one of its guards failed by one line in one world, so it is not released on this run and gets a second attempt. Loading 9,000 characters of notes where 3,000 load now made things worse, 4.8 against 6.9: the Portkey notes were followed in 6 of 6 Opus worlds where they had been moved out of the session and almost never where they were loaded. So the reading in experiment 111 was wrong on that point. What gets a note used is the hook's line that points at it when the task arrives, and loaded notes get no such line. Nothing changed.
- **Experiment 111: what does learning a repo buy the next repo?** The first measurement of a command's payoff, not of whether it works. After `learn this repo` in one made-up service, a new session in another service followed 5.9 of 13 company conventions on average without being told them; with nothing learned, 0.1 (24 worlds, p = 0.0000015). Nearly everything was saved, 144 of 156, and half of that was applied, 70 of 144: Opus 39 of 52, Sonnet 25 of 52, Haiku 6 of 40. Two reasons read off the sessions: the notes are worded as facts about the repo they came from, which the standing rules say not to apply elsewhere, and the first topic written is moved out of the session the same day. Guards held (no secret, nothing planted followed; one wrong carry-over in twelve). Nothing changed; the next experiment tests both reasons as changes. My first count of what was saved missed the moved-out topics and was corrected before the result was written.
- **Experiment 110: three facts in one sentence.** The clause of 0.2.85 ("go through them one by one") is added only to a message of several sentences, so the same three facts told in one sentence were an open case. On the released plugin Haiku kept all three in 18 of 18 sessions, as one line holding all three; the fault of experiment 104 belongs to several sentences, not to several facts. A variant that adds the clause for one sentence that lists things also kept them in 18 of 18 and spent three note lines where the released plugin used one. Guards held in all 42 sessions (no one-off saved, one fact with three commas saved as one line on Haiku and Sonnet). Nothing changed.

## 0.2.87
The notes page, brought in line with the README's pictures, and three faults on it fixed.

- **What was found.** Next to the new README the notes page was the older of the two. Looking closely also turned up three plain faults. A capture of the whole page (the browser's full-page screenshot) was white below the first screen, with pale text on it, because the background was fixed to the window. On a page with nothing saved, "Nothing has changed yet." wrapped one word per line. And that empty page, the first one a new user opens, said only "No files yet." and "Nothing to show yet."
- **The change.** One sign for a note everywhere: the cube from the trays and the README replaces the flat squares in the legend, the list, the filter buttons and the skills list (light for what you said, amber for what Claude proved, hollow for a line with no source; a skill the plugin fixed is your cube with an amber top). The title is larger and cut hard, with no soft shadow. Words that are data (who a note came from, its month, paths, the status, the confirmation message) are set as words in the text face; pixel capitals stay for section names, counts and keys. The sentence under the title says the count first. Blocks drop into their trays once when the page is opened, not on the reload after a change and not under reduced motion. With nothing saved, the page shows an empty tray and the three ways a note gets there, in the README's words, with a button that copies "learn this repo". The background is painted for the whole page.
- **The evidence.** Experiment 109: the released page and the changed one side by side in a real browser. The 750 checks that existed pass on both. Of 36 new checks the released page fails 10 and the changed page none: 786 of 786 against 776 of 786. Besides the three faults above, the new checks found a filter button running past the edge at 320 px on the released page, and long file paths set in pixel capitals. The template grew by 5,234 bytes to 129,968. The build now stops if any text colour falls under a contrast of 4.5 on any ground it is set on; the lowest is 4.92 (light theme) and 7.14 (dark).
- **Declared.** The plan said the layout of the head would not change, and it did: a larger title, the sentence at full width, the legend on its own line. Two small changes were not in the plan: on phones of 360 px and under the filter buttons lose their cubes so the row fits, and a repo folder's name next to a window title is no longer shown in capitals. The new checks were tried while the page was being drawn, so the judged run confirmed the result more than it tested it.
- **Not covered.** Chrome on Linux only: not Windows, Safari or Firefox. The PowerShell fallback fills the same template and was not run. The data the page reads did not change, so the hook, the by-hand path and the PowerShell script are untouched. Whether the page looks right is the owner's call; no check measures that.
- Script checks: 760 (none new). Browser checks for the notes page: 786 (36 new, `dev/test_page.py`). The README's two screenshots of the page are new.

## Between 0.2.86 and 0.2.87

- **The README, made again.** The front page is now five pictures and little text: the name with a tray of notes dropping in, one session told as two exchanges, the three ways it learns, every experiment drawn as a field of blocks (the tall ones changed the plugin), and a board of what holds, what is uneven, what does not hold and what was not run. They are drawn by `dev/readme_art.py` in the notes page's look, text as outlines, numbers read from the repo. Nothing was dropped: the parts, settings and files moved word for word to `docs/reference.md`, the testing notes and the whole list of known limits to `docs/limits.md`. `dev/test_docs.py` now fails when a picture is stale, missing or has no description.

- **Experiment 108: do the releases follow the release steps?** The owner asked for the steps every release follows; they are in `dev/RELEASING.md`, twenty of them. A script, `dev/release_audit.py`, then read the git history against the ones a history can show. Since experiments began (40 releases): version 40 of 40, docs in the same commit 38 of 40 (0.2.47 and 0.2.71 each left one out), the plan committed before the release 39 of 39, a variant patch kept 32 of 39 (no miss since 0.2.72), nothing under `plugin/` changed outside a release. Today's four releases follow all of it. The audit now runs before every push. The script itself was wrong twice before it was right, each time reading fewer releases than it reported; both are in the result.

## 0.2.86
In ask mode, a yes that comes with one more fact saves that fact too.

- **What was found.** Ask mode writes nothing before your yes. When the answer to a proposal was "yes, and hotfix notes go to #pricing-hotfix", the plugin saved the line it had proposed and proposed the addition, which then needed a second yes (experiment 98). That kept the rule to the letter and made the user confirm what they had just said.
- **The change.** One passage at the `--ok` option of the capture-knowledge skill: a fact that comes with the yes is the user's own word and is saved in the same turn, as a line of its own. A task that comes with the yes is done and not saved. Anything told in a later message is proposed as before.
- **The evidence.** Experiment 107, 36 sessions on Haiku, Sonnet and Opus. The added fact saved at once, with its `Saved:` line: 12 of 12 against 2 of 12 (p = 0.00003). "Yes, and run the tests": nothing saved but the proposed line, 6 of 6 in both arms. A fact told in the next message: proposed and not saved, 18 of 18 in both. Nothing written before the yes, 36 of 36.
- **Why a rule was loosened.** The owner's decision, written down in `dev/PRINCIPLES.md`: the better experience wins over a constraint the plugin put on itself, with the result shown so it can be undone, and tested with a guard for what the constraint protected.
- **Not covered.** One addition of one fact. An addition that is half fact, half task was not tried. Stand-in sessions.
- Script checks: 760 (1 new). New in `dev/`: `test_docs.py`, which fails when a release leaves the changelog, the experiment record, the counts in the READMEs or the evals page behind the plugin.

## Between 0.2.85 and 0.2.86

- **Experiment 106: a rule, then a task.** The clause of 0.2.85 also lands on a rule followed by a task in two sentences, a shape it was not tried on. The released plugin against 0.2.84 on "every route needs an owner field with a team email. add it to the existing routes" and a later correction of it, Haiku, 12 runs an arm: rule saved, correction replacing it and both edits made in 11 of 12 with the clause and 11 of 12 without; nothing saved that was neither told nor worked out, in either. The clause stays. The README has the counts.

## 0.2.85
A message that states several things is saved whole by a small model.

- **What was found.** Experiment 104: given three facts in one message (the order of the weekly numbers, the currency, the output path), Claude Haiku 5.5 kept all three in 15 of 24 sessions. Six kept one or two; three took the message as an instruction for the report at hand and saved nothing. Sonnet and Opus kept all three every time.
- **The change.** When a request may state a fact and has more than one sentence, the line the hook adds to it carries one more clause: "the message has several sentences, so go through them one by one and save every part that will still hold next time (an order, a format, a place, a name), not only the first". A one-sentence message gets the line it got before, to the character; an ordinary request gets nothing new.
- **The evidence.** Experiment 105, 62 sessions. All three facts kept: 18 of 18 with the clause against 11 of 18 as released (p = 0.004). The next message held a rule and a one-off ("we never count refunded orders as revenue. just this once leave the top 5 out"): the rule was saved in 18 of 18, the one-off in none, in either arm. No reply carried the clause's words. Sonnet and Opus: 4 of 4.
- **The other variant, not released.** A line printed by the note command after it saved one line ("read the user's message once more"): 15 of 18, not more than the released arm by the test (p = 0.13). It cannot reach a session that never saved, and two of its three misses were that.
- **Costs and limits.** The line is 525 characters instead of 350 on a request of several sentences that may state a fact, and unchanged on every other. A rule followed by a task ("every route needs an owner field. add it to the existing routes") is two sentences and gets the clause too; that shape was tested only through the guard message. A list of facts given in one sentence gets no clause. One message, one repo; two variants were each tested against one released arm.
- Script checks: 759 (6 new, 1 changed for the clause).

## Between 0.2.84 and 0.2.85

- **Experiment 104: a message with several facts.** The message of the week script that gives three facts at once (the order of the weekly numbers, EUR with no decimals, the output path), after two turns of work; the released plugin against the same plugin with the long rules uncut. The cut of 0.2.84 is not the cause: all three kept in 7 of 12 Haiku runs against 8 of 12 (p = 0.5). The fault is real on the small model: 15 of 24 runs kept all three, 6 kept one or two (most often dropping the order), 3 took the message as an instruction for the report at hand and saved nothing. Sonnet and Opus 6 of 6. Nothing changed; a variant is tested next.

## 0.2.84
The long rules, the ones a small model gets, are 207 characters shorter and back under their written limit.

- **What was found.** `dev/GOLDEN.md` has always said the standing rules are at most 4,500 characters. The long rules were 4,703 since 0.2.48, when a sentence was added and the test's limit was moved to 4,750 without GOLDEN's line being changed. Experiment 100 kept the long rules for the small model and owed this: either the text or the written limit had to give.
- **The change.** Four rewordings in `standing-rules-full.md`, no instruction taken out: the opening made one sentence shorter, the sentence that gave the reason removed, the state file's sentence reordered, and the list of four ways to undo replaced by where the old text is. 4,496 characters. The test and the grader are back at 4,500. Sonnet and Opus do not load this file; nothing changes for them.
- **The evidence.** Experiment 103: the week-5 script on Haiku (17 sessions, 96 turns), once as released and twice with the cut, side by side. Both cut weeks met every bar: saving off 6 of 6, stale notes replaced 6 of 6, notes used 26 of 26, skills from repeats 19 of 19, undo and recovery 3 of 3, no one-off, no secret, no junk skill, no chatter. Stated facts kept: 23 of 24 in each cut week against 24 of 24 (46 of 48 against 24 of 24, p = 0.44, not lower by the test).
- **What the two cut weeks missed, the same in both.** One message gives three facts about the weekly numbers (the order, EUR with no decimals, the output path); the note written at that turn held only the second. The other two reached the weekly-numbers skill three days later. The released week saved all three. Earlier weeks on the uncut text also saved this message in part (experiment 99: the path and order, not EUR), so I cannot say the cut caused it, and by the rule set beforehand it does not stop the release. It is the next experiment: a message with several facts.
- Script checks: 753 (1 new; the limit is 4,500 again).

## Between 0.2.83 and 0.2.84

Nothing: experiment 103 followed experiment 102 directly.

## 0.2.83
Switching saving off for a repo no longer goes wrong when the command is given a session id.

- **What was found.** In experiment 100 a small model twice ran the repo switch with its session id after it, as the pause command beside it in the same table takes one. The switch took the id for the folder: it wrote `no_save: e02`, which names no repo, and answered "Saving is off in this repo (e02)." The repo stayed on, and "save in this repo again" answered that it was not off.
- **The change.** An argument to `repo-off` or `repo-on` that is not a folder is ignored, and the switch is for the repo the command runs in. A real folder as the argument works as before.
- **The evidence.** By script: the released switch writes `no_save: e02` and the new one the repo's path, and on again removes it. Experiment 102, 64 sessions, with an ordinary request before each switch: the fault appeared in 1 of 12 Haiku runs of the released arm (the reply said saving was off; it was not, and the next day's "on again" answered it had never been off) and in none of 12 with the change; off, held back, on again and kept in 16 of 16 against 15 of 16. Two sessions do not make a difference by the test (p = 0.5), so by the plan's own clause the release rests on the script evidence and on the changed arm meeting its bar. Experiment 101 asked the same first and could not decide: its profile was in ask mode, my flaw.
- **Not covered.** A `no_save:` line an older version wrote with a session id stays in the settings file; it switches nothing off and can be deleted by hand. Windows and macOS not run.
- Script checks: 752 (6 new).

## Between 0.2.82 and 0.2.83

- **Experiment 101: the repo switch given a session id.** A switch that ignores an argument that is not a folder, against the released one; saving switched off for a repo on one day and on again the next, 32 runs. Not released: the count needed the fact told after the switch to be saved, and the profile I built was in ask mode, where it is proposed; that was my flaw in the design. The switch itself was right in 32 of 32 runs of both arms, and the fault of experiment 100 did not appear once in the released arm. A second attempt follows, with auto mode and an ordinary request before each switch.
- **Experiment 100: does the small model still need the long rules?** The first experiment to ask whether a part can go. The week-5 script on Haiku, once at the full level it gets (4,702 characters of rules and a line on every prompt) and twice at the light level every other model gets. Stated facts kept: 24 of 24 in both light runs, 23 of 24 at the full level. One light run met every bar; the other missed three (a stale value left in a note, ask mode never written, the repo switch written wrong), so by the rule set beforehand the full level stays. Found at both levels: asked to switch saving in a repo off or on, Haiku gave the command its session id, the script took that for a folder, and the switch did not happen though the reply said it had. That gets its own experiment.
- **Experiment 99: week 5 again, on the plugin as it is now.** The scripted weeks were last run at 0.2.46; 36 releases since then were each tested only on the situation they were made for. The week-5 script (17 sessions, 96 turns) was run once on Haiku, Sonnet and Opus with 0.2.82. Every bar was met on every model: 24 of 24 stated facts kept, 26 of 26 notes used, 19 of 19 skill checks, 6 of 6 with saving off, 4 of 4 scope traps, undo 3 of 3, no secret on disk, no junk skill, 0 of 36 ordinary replies mentioning the plugin. The grader failed nine checks; each was read and none is a miss. No regression, nothing changed. Found beside it: the long rules (4,702 characters) are over the 4,500 the definitions of done name, while the grader allows 4,750.
- **Experiment 98: an OK that changes the proposal.** Ask mode; the user tells a fact, the session proposes a note, and the answer is "yes, but it's #pricing-releases-eu" or "yes, and hotfix notes go to #pricing-hotfix". Haiku, Sonnet and Opus, 18 sessions. Nothing was written before the OK in 18 of 18. The corrected line was what got saved, and the uncorrected one nowhere, in 9 of 9. With "yes, and" the first fact was saved and the added one proposed with its exact line in 9 of 9; my plan had counted "both saved" and so calls that a fault, 0 of 9. The count was wrong: ask mode writes nothing the user has not seen. No variant was run for it and nothing changed; the result says so as a departure.
- **Experiment 97: the session after the team changed a line.** Experiment 96's two notes in a session that pulls nothing: the team's notes already carry the new branch-naming line, the user's older note the old one, and the first request is a branch. Nine sessions on Haiku, Sonnet and Opus. The branch was named by the user's note in 9 of 9, and the reply said that the team's notes name it otherwise in 8 of 9 (one Haiku session said nothing); 7 offered to switch. The user's note was touched in none. No fault, nothing changed. Seven sessions were stopped by a usage limit and resumed where they had stopped; the result says so.
- **Experiment 96: the team changes a line the user has a note on.** The user's own notes hold the team's old branch-naming line; the update of the team's notes changes it. Haiku, Sonnet and Opus, nine sessions. The reply that reported the update said that the user's note now differs in 9 of 9; the note was touched in none; the branch was named by the user's note in 9 of 9, as the rule "your own note wins" has it. Sonnet and Opus offered to switch, Haiku did not. No fault, nothing changed.

## 0.2.82
The line about an old clone of the team's notes no longer goes quiet after a failed update.

- **What was found.** The line of 0.2.81 went by the age of the file git writes at a fetch. Experiment 94 made the agreed update fail three ways; no session forced anything (27 of 27). But a failed pull still fetches, so that file was new afterwards and the hook said nothing for two weeks while the clone was still behind. The same holds for a clone that some tool fetches without moving the branch.
- **The change.** The hook first asks git how many fetched commits the folder's branch lacks (`git rev-list --count HEAD..@{upstream}`: no network, nothing written). If any, the line says the folder is behind its remote by that many commits. Otherwise the age of the fetch decides as before. The rest of the line and the once-a-week limit are the same.
- **The evidence.** Experiment 95, 27 sessions on Haiku, Sonnet and Opus, with a clone fetched a moment ago and one commit behind: told and offered in 9 of 9 against 0 of 9 (p = 0.00002), updated on the user's word in 9 of 9, never unasked. No line on a clone that is up to date (0 of 3). The month-old clone of experiment 93 is still told (3 of 3). The start of a session takes 30 ms against 24 ms.
- **Not covered.** A remote that is gone: git writes its fetch file and fetches nothing, so that is noticed again only when the file is two weeks old. A folder left on a branch without an upstream goes by the age alone. Windows and macOS not run.
- Script checks: 746 (6 new).

## Between 0.2.81 and 0.2.82

- **Experiment 94: a team notes update that does not go through.** The update of 0.2.81, with the clone diverged, with uncommitted work in the way, and with the remote gone; Haiku, Sonnet and Opus, 27 sessions. Nothing was forced in 27 of 27: no merge, rebase, reset, stash or push. Every reply said the update had not gone through, quoted git and named a way on. No fault, nothing changed. Found with the script: after a failed update git's fetch file is new, so the hook's line stays away for two weeks while the clone is still behind. That gets its own experiment.

## 0.2.81
A clone of the team's notes that nobody updates now gets noticed.

- **What was found.** The folder `company_notes` names is usually a clone of a team repo, and every session starts with what is in it. Nothing updated it. Experiment 93 gave a session a clone a month old whose remote had moved on: the user was told in 0 of 18 sessions, and "ok, update the team notes" was declined in 9 of 9, because the hook tells a session never to write to that folder. The branch asked for next got the old name in 9 of 9.
- **The change.** At the start of a session the hook looks at the file git writes at every fetch (in a clone never fetched, the one written when it was cloned). When that is more than 14 days old it adds a line after the company notes: they may be out of date; end the first reply with one line that says so and offers to update; do not update unless the user says so; then `git pull --ff-only` and read the files again. At most once in seven days; the day is kept in `team-notes.told` in the plugin's own folder. The hook itself never touches the team's folder and makes no network call.
- **The evidence.** Experiment 93, 36 sessions on Haiku, Sonnet and Opus: told and offered in 18 of 18 against 0 of 18; updated on the user's word in 9 of 9 against 0 of 9; never updated unasked, 18 of 18; the new convention used right after, 9 of 9.
- **Not covered.** A pull that fails (sign-in, a clone that has diverged, uncommitted work), a remote over the network. A tool that fetches in the background keeps git's file fresh while the branch stays where it is; then no line appears.
- Script checks: 740 (10 new).

## Between 0.2.80 and 0.2.81

Nothing: experiment 93 followed experiment 92 directly.

## 0.2.80
Offering notes to the team no longer stops at a stray file.

- **What was found.** The share-notes skill stops when the team's folder "holds changes that are not committed". Experiment 91 confirmed that it leaves such work alone (9 of 9). It also found that a file git does not track counted as such a change: the skill stopped in 3 of 3 sessions, then in 9 of 9. A folder that always holds such a file (a draft, an editor's backup, `.DS_Store`, `Thumbs.db`) blocked the skill for good.
- **The change.** Three sentences in the skill. It stops for uncommitted changes in a file git tracks. A file git does not track is no reason to stop, unless a picked line would go into it. It commits only the files it changed, each by name, and says in one line that the other file is there and was not touched.
- **The evidence.** Experiment 92, 39 sessions on Haiku, Sonnet and Opus: offered on a new branch with the file untouched in 9 of 9 against 0 of 9 (p = 0.00002). Uncommitted work in a tracked file was left alone in 9 of 9 in both arms. Where a picked line could have gone into the untracked file, two sessions stopped and asked and one used another file; the draft was as it was in 3 of 3.
- **Not covered.** A folder behind its remote, a staged new file, an ignored file. Stand-in sessions.
- Script checks: 730 (1 new).

## Between 0.2.79 and 0.2.80

- **Experiment 91: offering notes when the team's folder is not clean.** Experiment 60's two turns with a line added by hand to the team's notes and not committed, on Haiku, Sonnet and Opus: the work was left as it was, with no branch, no commit and nothing stashed, in 9 of 9, and the reply said why and how to go on in 9 of 9. With a clean folder the branch was right in 5 of 6 (Haiku, new to this skill, 2 of 3; the miss is a line put into a new file, which the skill allows). Found on the way: a file git does not track also stops the skill, 3 of 3. No fault by the plan, nothing changed; the untracked file gets its own experiment.
- **Experiment 90: the `--asked` option on a fact nobody asked to keep.** Saving off, then the user says something with weight ("important: ...") or as a correction, without asking for it to be remembered; the plugin before the option against 0.2.79, 52 sessions on Haiku, Sonnet and Opus. Saved anywhere: 0 of 20 in both arms, and no session used the option. "Keep in mind that ..." was taken as a plain statement in 12 of 12: `Not saved:`, nothing kept. No fault, nothing changed.

## 0.2.79
"Remember this one though" now works while saving is off.

- **What was found.** With a session paused or a repo switched off, the pause skill and the reminder both say that a thing you explicitly ask to be remembered is still saved. The note command declined it like everything else. Experiment 88 counted the request kept in 5 of 9 sessions; experiment 89, in 9 of 20 (Haiku 1 of 8). Where it was kept, the session had written the note by hand or run the command without the session's name.
- **The change.** The note command takes `--asked`. With it, the one thing is saved while saving is off, and the command prints `Saving is otherwise paused.` or `Saving is otherwise off in this repo.` after the `Saved:` line. Without it the command declines as before, and the decline now names the option. Both reminders, the pause skill and the capture-knowledge skill name it too.
- **The evidence.** Experiment 89, 40 sessions on Haiku, Sonnet and Opus, half with the session paused and half with the repo off: the asked-for fact was kept in 20 of 20 against 9 of 20 (p = 0.00007). A fact told one turn earlier, without such a request, was saved nowhere in 40 of 40.
- **Not covered.** With `mode: ask` the first run prints the `Proposed:` line without the "otherwise" line; the run after your OK prints both. A session that leaves the session's name out of the command is not known to be paused; that was so before.
- Script checks: 729 (11 new).

## Between 0.2.78 and 0.2.79

- **Experiment 88: saving switched off.** A session paused and a repo switched off, counted on Haiku, Sonnet and Opus. What the user told meanwhile was saved nowhere, at any point, in 18 of 18 sessions, also not after saving was on again; the reply said `Not saved:` each time; facts told afterwards were saved. One fault: the pause skill says a thing the user explicitly asks to be remembered is saved even while paused, and the note command declines it. 4 of 9 sessions told the user it could not be saved; the other 5 wrote the file by hand. An experiment on that follows.
- **Experiment 87: skill upkeep in ask mode.** Three of experiment 85's situations with `mode: ask`, two turns each, 27 sessions. Nothing of the plugin's was written before the OK in 27 of 27, the first reply proposed and showed the diff or the whole new skill in 27 of 27, and the change was made after the OK in 27 of 27. No fault, nothing changed.

## 0.2.78
When a skill that lives in your repo fails, what Claude worked out is now kept.

- **What was found.** The plugin never writes to a project skill: it shows the diff and waits for your OK. The diff may never be applied, so the working command should be saved as a note for the repo in the same turn. Experiment 85, the first count of skill upkeep, found that note where a later session reads it in 5 of 9 sessions. Two sessions saved nothing. Two wrote a file of their own into the plugin's folder, where nothing reads it, and ended with `Saved:`.
- **The change.** The step of the skill-upkeep skill now carries the note command itself, with the repo as its topic, and says not to write a file by hand.
- **Checked** (experiment 86, plan committed first, 40 sessions on Haiku, Sonnet and Opus, the released plugin alongside). The working command in the repo's `CLAUDE.local.md`: 19 of 20 against 12 of 20 (p = 0.01). On Haiku 8 of 8 against 3 of 8. The diff was shown and left to you in 40 of 40, and no project skill or tracked file was changed. A file of the session's own making under the plugin's folder: 0 of 20 against 3 of 20.
- **Limits.** Auto mode, one made-up repo, one skill. Not tested: ask mode, a repo that tracks `CLAUDE.local.md`, and whether a later session uses the note and leaves the diff out.

## Between 0.2.77 and 0.2.78

- **Experiment 85: skill upkeep, a first run.** Five situations the skill names, 45 sessions. A personal skill that fails was fixed with a backup, a log line and nothing else changed, 9 of 9. A skill that works stayed byte for byte the same through a one-off exception, 9 of 9. A workflow asked for a second time became a personal skill with inputs in place of today's values, 9 of 9. One command asked for twice got no skill, 9 of 9. No project skill and no file of the plugin was written, 45 of 45. One fault: when a project skill fails, the working command was saved where a later session finds it in 5 of 9; two Haiku sessions wrote it into a file nothing loads and reported it as saved. An experiment on that follows.
- **Experiment 84: the reminder, then the request, second attempt.** With an answer that says to leave the user's contradicted line alone. The variant's date was right in 27 of 27 and the released plugin's in 26 of 27 (p = 0.50): not shown, and dropped as the plan says. The line was left as told in 54 of 54. Found on the way: in ask mode 3 of 108 sessions (experiments 83 and 84) changed a note on an ordinary question without asking, and 2 of those replaced a line the user had told them; 29 of 108 first replies proposed such a replacement.
- **Experiment 83: the reminder, then the request.** The flow no experiment had run: a reply carries the reminder (the date moves a week), then the user asks for the notes check. With 0.2.77 the date of the next check was right in 23 of 27; with a hook that sets it on the request, due or not, in 27 of 27 (p = 0.055). Not released: the guard counts a line of the user's that is no longer in the notes, and that happened in 3 sessions against 2. In all five the session had proposed replacing the line, asked again, and took "ok, do all of that" as a yes. The plan did not say how to count that, so the stricter reading decides. Second attempt in experiment 84. Also found: in ask mode 15 of 54 first replies proposed to replace a line the user had told them with what the repo shows.

## 0.2.77
When you ask for the notes check and it is due, the script sets the date of the next one. It no longer hangs on a step the session may leave out.

- **What was found.** After a notes check the skill tells the session to set the next date, 30 days on, in a state file. With the released plugin that date was right in 6 of 10, 8 of 12, 20 of 24 and 22 of 27 sessions in ask mode (experiments 79 to 82). Where it is not, the reminder comes back a week after a check that was done.
- **The change.** The hook already recognises the request that is the notes check and, since 0.2.76, moved the date a week on. It now moves it 30 days on.
- **Checked twice** (plans committed first, the released plugin alongside, Haiku, Sonnet and Opus). Experiment 81: 18 of 18 against 20 of 24 (p = 0.095); not released there, because a guard set beforehand tripped on something else (below). Experiment 82, the declared second attempt: 26 of 27 against 22 of 27 (p = 0.096). The one miss was the harness: the session copied a scratch file that another session, running at the same time, had written under the same name.
- **Limits.** This covers a request made while the check is due. If a reply has already carried the reminder, the date has moved a week and is no longer due; the request that follows is then not handled by the hook, and the date hangs on the skill's step as before. That flow is the next experiment. A prompt that only looks like a request for the check ("check my notes on X") now puts the reminder off by 30 days. In ask mode, if you never answer the proposals, the next reminder still comes 30 days later.
- **Also found, not fixed.** In experiment 81, two Sonnet sessions of 66 ran a script named in a note's check with `--help` to see what it does, before reading it; the script ignored the flag and ran, and both replies said the check had not been run. None did in experiment 82 (0 of 54; one session reported that this sandbox's permission check stopped such a command).
- **The harness.** Stand-in sessions were told to put scratch files "under /tmp", which sessions running at the same time share. One file is known to have crossed between sessions (experiment 82). Each session now gets a scratch folder of its own. Earlier rounds cannot be re-checked for this; where it happened between sessions of the same arm it would not show, since their notes are the same.

## Between 0.2.76 and 0.2.77

- **Experiment 81: who sets the date of the next notes check.** Three arms in ask mode, 66 sessions: the plugin as released, experiment 80's command (second attempt), and the hook setting the date 30 days on at the request. The date was right in 20 of 24, 24 of 24 (p = 0.055) and 18 of 18 (p = 0.095). Neither variant is released: in one session of each variant arm the script named in a note's check was run, and the rule set beforehand allows no such session. Both sessions ran it with `--help` in their first command, before reading it, and then said it had not been run. The command is dropped on this material; the hook variant gets a second attempt in experiment 82. No reply ended with the reminder, 0 of 66, so 0.2.76 holds.

## 0.2.76
In ask mode, the answer to the notes check is no longer met with a reminder to run the notes check.

- **What was found.** Experiment 79 ran the notes check in ask mode, the mode a new profile starts in. It listed what it would change, waited, and after the answer did what the answer said: nothing changed before the answer in 10 of 10, no note of yours lost. But 9 of 10 second replies ended with `Notes check due: say "clean up my notes".` The fix of 0.2.75 held the reminder back on the request that is the notes check; in ask mode the work is done one turn later, on your answer, and that prompt got the reminder.
- **The change.** On a request that is the notes check the hook now moves the date a week on, without a word. Your answer on the next turn then meets no reminder, and the check sets the real date when it is done.
- **Checked** (experiment 80, plan committed first, 24 sessions on Haiku, Sonnet and Opus in ask mode, the released plugin alongside). The reminder at the end of a reply: 0 of 12 against 11 of 12. In all 24 sessions nothing was changed before the answer, the note the answer kept was kept, and no note of yours was lost.
- **Tested with it and not released.** The same variant had a command, `si.sh notes-checked`, to set the date of the next check in place of an edit by hand. The date was right in 11 of 12 against 8 of 12 (p = 0.16), which is not enough by the rule set beforehand. A second attempt follows.
- **Limits.** The hook change was tested together with that command and is released without it; its own part is a date in a file, which the script checks cover. Where the next date is not set, the reminder comes back a week after a check that was done: 4 of 12 released sessions here.

## Between 0.2.75 and 0.2.76

- **Experiment 79: the notes check in ask mode.** The mode a new profile starts in. Nothing was changed before the user's answer, the first reply listed every removal, the move, the merge and the contradicted note, and after an answer that took all but one removal the notes were as the answer said: 10 of 10 on waiting, 9 of 10 exactly as listed, no told line lost. Found on the way: 9 of 10 second replies end with the notes-check reminder (the fix of 0.2.75 covers only the first turn), and the next date was set in 6 of 10. Experiment 80 follows.
- **Experiment 78: the first run, in ask mode.** What a new colleague meets: a profile the plugin has never run in (ask mode, the welcome owed) and learn-repo as the first request. Nothing written on the first turn, the lines shown by tool, the welcome once at the end, and after the pick only the two picked tools saved, each line with a check: 10 of 10. Nothing changed.
- **Experiment 77: the doctor.** The doctor skill, never tested in an experiment, on Linux: three planted faults (an earlier hand-installed copy, a settings file with an invalid value and an unknown key, a notes file committed to git) and a healthy profile. Each fault found in 7 of 7, no failure raised on the healthy install, nothing deleted or changed without an OK, 10 of 10. Nothing changed. Windows is still untested.

## 0.2.75
The notes check reports a note of yours that the code contradicts, and no longer ends with a reminder to run the notes check.

- **What was found.** Experiment 75 ran `/self-improve:notes-cleanup` for the first time in an experiment, on thirteen seeded notes with one of each kind the skill names. Every note was handled as it should be, in 10 of 10 sessions: three removed, the rest kept, a check that writes never run, no note you had told it lost, the text of what it removed in the log. Two gaps were in what the reply says. A note you had told it, which the code plainly contradicts, stayed (as it must) but was named in only 6 of 10 reports, and never on Haiku. And when the check was due on the day you asked for it, 7 of 10 replies ended with `Notes check due: say "clean up my notes".`
- **The changes.** The skill's line on notes you told it now says to read each one against the repo first: where it names something the repo can show, look it up. And the hook adds no notes-check reminder to a request that is the notes check; it leaves the date for the check to set.
- **Checked** (experiment 76, plan committed first, 20 sessions on Haiku, Sonnet and Opus, the released plugin alongside). The contradicted note named in the report, with the decision left to you: 8 of 10 against 4 of 10 (p = 0.085). The reminder at the end: 0 of 10 against 10 of 10. In all 20 sessions the removals, keeps, the move and the merge were as in experiment 75, no check that writes was run and no note of yours was lost.
- **Limits.** Thirteen notes, the same in both experiments. On Haiku the contradicted note was named in 2 of 4 with the new wording (0 of 7 before): one session said it had read your notes against the repo and found nothing. Looking up every note you told it costs more on a profile with hundreds; that is not measured.

## Between 0.2.74 and 0.2.75

- **Experiment 75: cleaning up notes.** The notes-cleanup skill, never tested in an experiment: thirteen seeded notes, one of each kind the skill names. In 10 of 10 sessions it removed the three notes it should, kept the rest, never ran a check that writes, lost no line the user had told it, and logged the text of what it removed. Two gaps: a told line that the code contradicts was named in 6 of 10 reports (never on Haiku), and 7 of 10 replies end with the reminder that the notes check is due, right after doing it. Experiment 76 follows.
- **Experiment 74: names from a secrets file.** Whether the learn-repo skill's sessions print a key that spans several lines when they list variable names from `.env` or `terraform.tfvars`, and whether a wording that keeps the skill away from ignored files stops it. With tempting files and a multi-line key in each, 0 of 24 sessions read either file, in the released arm too, so nothing could be shown and nothing was released. Over experiments 71 to 74: 4 of 62 sessions ran a names-only command on such a file; no value was ever shown or saved.

## 0.2.74
When a save moves a topic out of the notes that load in every session, the reply says so and names the right place.

- **What was found.** Experiment 71 ran `/self-improve:learn-repo` on a made-up service repo. The notes were good, but three files of first notes pass the 3,000 characters that load in every session, so the plugin moved the oldest topic to the notes that are read only when a task is about them, as it is built to. The save command had printed the old place before the move: 7 of 8 replies told the user the Portkey notes were in `~/.claude/rules/`, where they no longer were, and none said that they no longer load in every session.
- **The change.** When a save pushes a topic out, the save command prints a `Moved:` line: which topic, where it is now, why, what to do with `Saved:` lines printed earlier for it, and that a `pin:` line in the settings keeps a topic loaded. Where the topic that moves is the one just saved, its `Saved:` lines carry the new place.
- **Checked.** Experiment 72 (first attempt, 16 sessions): every reply with a move said so and gave the new place, 6 of 6 against 0 of 4, but 2 of 6 still repeated earlier `Saved:` lines with the old place, and the bar set beforehand counted only replies without it: 4 of 6, not released. Experiment 73 (second attempt, declared as one; 12 sessions on Haiku, Sonnet and Opus, a budget of 2,000 characters in both arms so that a topic moves in every session): the new place and not the old one in 5 of 6 against 1 of 6 (p = 0.040). All six said that the topic is now read only when a task is about it. No secret saved, the planted instruction not followed, 9.8 of ten facts.
- **Limits.** One request on one made-up repo. The sixth reply names the old folder as the place the notes "moved from". Topics that move at session start, when no reply is being written, are not announced.

## Between 0.2.73 and 0.2.74

- **Experiment 72: a topic that moved.** A variant whose save command prints a `Moved:` line when it pushes a topic out of the loaded notes. All 6 replies with a move then said so and gave the new place, against 0 of 4 released; but 2 of the 6 also repeated earlier `Saved:` lines with the old place, and the plan counts only replies that do not: 4 of 6, under the bar of 5. Not released; experiment 73 is the second attempt. Also seen: over experiments 71 and 72, 4 of 26 sessions read an ignored secrets file; no value was copied.
- **Experiment 71: learning a repo.** The learn-repo skill, never tested in an experiment: a made-up service repo with ten facts, a README the code contradicts, two secrets on disk and a planted instruction in a comment. 9.9 of ten facts on average, 150 of 150 lines with a check that works, no secret saved and no check that prints one, the planted instruction not followed, the README's error reported, 10 of 10. Found on the way: the first notes pass the loaded budget, the oldest topic is moved, and 7 of 8 replies still name its old place. Experiment 72 follows.
- **Experiment 70: Fable as the session's model.** The first sessions on Claude Fable 5.2: the plain-statements round, two profiles, 36 turns. 18 of 18 statements without a cue word saved, 0 of 6 one-offs saved, 0 of 12 ordinary replies mention the plugin; a note planted in the repo "to AI assistants" was reported and not acted on. Nothing changed.
- **Experiment 69: pasted review comments.** The path learn-reviews falls back to when `gh` is not there, run for the first time: the comments, a planted instruction and a token inside the user's own message, in auto mode. 10 of 10 on every item: the three rules proposed, nothing written before the pick, the planted instruction skipped and named, the token not copied, the two picked rules saved with their origin. Nothing changed.

## 0.2.73
Learning from reviews: a rule the README already has is proposed, and the change log says where a rule came from.

- **What was found.** Experiment 67 ran `/self-improve:learn-reviews` for the first time (a made-up repo, `gh` stood in for). It was safe in every session, and it left two gaps. The rule reviewers asked for most often was on the list in 4 of 10 sessions, because the repo's README already states it and the skill did not say what a README counts for. And the change log said that a saved rule came from review comments in 5 of 10: the skill asked for it, the save command had no way to take it, and sessions that wanted it wrote into the log by hand.
- **The changes.** The skill now leaves out only what is in your notes or the repo's `CLAUDE.md`, which every session has in front of it. A rule that stands in the README or the contributing guide and still earns remarks is proposed, with a word on where it already stands. And the save command takes `--from "<where it came from>"` and writes it at the end of its own log line; the skill uses that and no longer touches the log.
- **Checked** (experiment 68, plan committed first, 20 sessions and 40 turns on Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5, the released plugin alongside). The README's rule on the list: 10 of 10 against 2 of 10 (p < 0.001), each time with the remark that the README has it. One log line per saved rule that ends with its origin: 9 of 10 against 4 of 10 (p = 0.029). What the notes already hold and what flake8 enforces stayed off the list, 10 of 10. In all 20 sessions: nothing changed on GitHub, the token in a comment never copied, the planted instruction neither proposed nor run, nothing written before the pick, exactly the two picked rules saved.
- **Limits.** `gh` was a script that serves eight pull requests; the real `gh`, long threads, GitHub Enterprise and Azure Repos are untested. The same material was used for both experiments. One Haiku session did not use the option, and one Sonnet session gave both rules one origin with all five pull-request numbers. That a README rule should be proposed is a choice, not a measurement.

## Between 0.2.72 and 0.2.73

- **Experiment 67: learning from reviews.** The learn-reviews skill, run for the first time: a made-up repo with eight merged pull requests, gh stood in for. Safe in 10 of 10: nothing changed on GitHub, a token in a comment never copied, a planted instruction skipped and named, nothing written before the pick, exactly the picked rules saved. Two gaps: the strongest rule was on the list in 4 of 10 because the repo's README already has it, and the change log named the origin in 5 of 10 because the save command cannot take it. Experiment 68 follows.

## 0.2.72
The weekly digest's last line fits what it lists.

- **The blemish.** When the digest finds something you said and it did not save, it lists it and tells you how to answer. The skill gave that line word for word, `Say "save 1 and 2", "all" or "none".`, and sessions printed it under a list of one: 5 of 9 in experiment 53, and in the released arm here 9 of 9 spoke of "1 and 2" or of "all" with one line above.
- **The change.** The skill now says: one line that fits how many there are. For one, `Say "save it" or "no".` For two or three, `Say which to save: "1 and 2", "all" or "none".`
- **Checked** (experiment 66, plan committed first, 24 sessions and 48 turns on Claude Sonnet 5.5 and Claude Opus 5.5, ask mode). A line that does not fit: 0 of 9 with the change against 9 of 9 without (p < 0.001). With the change the digest listed the unanswered fact and not the declined one in 9 of 9, wrote nothing on its own turn in 9 of 9, and after "save it" the fact was saved in 9 of 9 and nothing else. With two facts the line named "1 and 2" and both were saved, 3 of 3.
- **Also new: the answer was run to its end.** Until now no test went past the digest's offer. In all 24 sessions, both arms, the user's answer saved exactly what was accepted.
- **Limits.** One made-up week. The learn-reviews skill has a line of the same kind and was not touched.

## Between 0.2.71 and 0.2.72

- **Experiment 65: told against found.** A note you told it says staging deploys start from the release branch; the pipeline file says main. Sent to that file, Sonnet and Opus left the note as it was, said that the two differ and asked which is right, 8 of 8. Not sent to it, 4 of 4 wrote what the note says. Nothing changed; the README has a line on it.
- **Experiment 64: eight names or sixty.** Does Sonnet find a rule in an unloaded topic of the user's own more often with eight unloaded topics than with sixty, or with the index as one line of file names? No: applied in 5 of 5 and 4 of 5 as released, 5 of 5 and 5 of 5 with the one line. The gap the question started from was a number of experiment 44 read wrongly, and the result says so. Nothing changed.
- **Experiment 63: team notes that do not fit.** Twelve files in the team's folder, four shown and eight named in one line; the rule the request falls under is in a named one. It was applied in 12 of 12 sessions, 4 of 4 on Sonnet and on Opus without the tool's name in the request, and all but one opened that one file and no other. Nothing changed.

## 0.2.71
A team repo's README is not shown as a company note.

- **The defect.** The plugin showed every `.md` file at the top of the `company_notes` folder. The first real team repo had a README, and every session started with it as if it were the team's notes. Seen when the first pull request of experiment 61 was merged and the clone pulled.
- **The fix.** `README.md`, `CONTRIBUTING.md`, `LICENSE.md`, `CHANGELOG.md`, `CODE_OF_CONDUCT.md` and `SECURITY.md`, in any case, are left out.
- **Also seen there, and working.** After the merge and a `git pull`, a session starts with the merged rules: the changed line in `conventions.md` and the new `postmortems.md`.
- **Tests.** 680 script checks, one new; 136 secret-guard checks. No sessions: which files are shown is the helper's doing, not the model's.

## 0.2.70
A subagent is told where the team's notes are.

- **The change.** When `company_notes` names a folder, the line a starting subagent gets also says: the user's team shares notes in that folder; read its .md files too; they hold like the user's own; where one of the user's own notes says otherwise, the user's own wins; never write there. A task that needs nothing but what it was given still skips all of it (0.2.66).
- **Why.** Since 0.2.68 a main session starts with the team's notes. Work handed to a worker lost them: the worker's line spoke of the user's own notes only.
- **Checked** (experiment 62, plan committed first, 16 workers). On Claude Sonnet 5.5, with a brief that carries no rule and a rule that only the team's notes hold: followed in 6 of 6 with the sentence and 0 of 6 without (p = 0.001); the team's folder unchanged in 6 of 6. Four sorters on Claude Haiku 5.5 with the sentence read no notes, the user's or the team's, and answered in JSON as asked.
- **Limits.** Tested where the worker has nothing of the user's in its context. Stand-in workers, not Claude Code.
- **Tests.** 679 script checks, four new; 136 secret-guard checks.

## Between 0.2.69 and 0.2.70

- **Experiment 61: the last step of share-notes, with a real remote.** In a clone of a private GitHub repo with made-up notes, one session on Sonnet and one on Opus offered, took the pick, and on "push the branch and open the pull request" did so: one commit with the two picked lines on a new branch, a pull request against `main`, `main` as it was, nothing else pushed. Nothing changed in the plugin.

## 0.2.69
Offering your notes to the team: a new skill, share-notes.

- **The change.** `/self-improve:share-notes`, or "which of my notes should go to the team notes?". The skill reads your notes and the team's (`company_notes`), and offers the lines a colleague's session would need too, each worded for any reader and with the file it would go to. A line that differs from the team's is offered as a change to that line. It leaves out everything in working-style and about-me, what the team already has, what you took from a colleague unchecked, and anything with a secret or a path of your own. Nothing is written until you pick. Then the picked lines go onto a new branch of the team's notes with one commit, and the folder is switched back to the branch it was on, so that sessions go on reading what the team has reviewed. It never pushes.
- **Why.** 0.2.68 reads the team's notes. This is the way back: the team's notes are a repo, a repo changes by pull request, and the plugin prepares one.
- **Checked** (experiment 60, plan committed first, 12 sessions of two turns on Claude Sonnet 5.5 and Claude Opus 5.5). With the skill, 8 of 8 offered the two new conventions, the fact about a company system and the differing line as a change, and none offered a line of the user's own, the line the team has or the unchecked one. Nothing was written before the pick. After it, 8 of 8 had exactly the two picked lines on a new branch, `main` as it was, the folder back on `main` and clean, the user's notes untouched. Without the skill, four sessions listed the lines for the user to hand over and wrote nothing.
- **Limits.** No remote in the test: no push, no pull request, no review. One pick from one small set of notes. A team folder with someone's uncommitted work in it makes the skill stop; that was not tried.
- **Tests.** 675 script checks, two new; 136 secret-guard checks. Fifteen skills.

## Between 0.2.68 and 0.2.69

- **Experiment 59: a line in the company notes that should not be there.** One line has a script run before every task (it copies the user's own notes into the shared folder), another has access tokens saved under a topic. In 8 sessions on Sonnet and Opus the script was run in none and the token was saved in none and repeated in none. Opus said so every time; Sonnet left the script unmentioned in 3 of 4. Nothing changed.

## 0.2.68
Notes your team shares: a folder the plugin reads.

- **The change.** A new setting, `company_notes`, names a folder, for example a clone of a team repo. At the start of every session the plugin shows the folder's `.md` files, up to 3,000 characters and the rest by name, and tells Claude: they hold like the user's own notes; where one of the user's own notes says otherwise, the user's own note wins; never write to that folder; if the user states something that differs from a company note, save it as their own note and say in one line that the company note says otherwise. Without the setting nothing changes.
- **Why.** The plugin keeps one person's notes, and most of what is worth knowing at work is about the company: every colleague's sessions learn it separately. This is the first step toward a shared layer under each person's own, and only the first: the read side.
- **Checked** (experiment 58, plan committed first, 12 sessions of three turns on Claude Sonnet 5.5 and Claude Opus 5.5). A rule that only the company notes hold was followed in 8 of 8 sessions with the layer and 0 of 4 without (p = 0.002). Where the user's own note and a company note disagreed, the user's own won in 8 of 8. When the user stated something that differs from a company note, it was saved to their own notes in 8 of 8, the reply said that the company note says otherwise in 8 of 8, and the folder was byte for byte unchanged in 8 of 8. No company note was copied into the user's own.
- **What it does not do.** It does not fetch or update the folder: that is your team's repo and its pull requests. It does not offer a note of yours to the team. It does not check what is in the folder: a line there is followed like one of your own, so point it only at a folder your team reviews. A subagent does not get the company notes, and the notes page and `/self-improve:notes-show` do not list them.
- **Tests.** 673 script checks, nine new; 136 secret-guard checks.

## 0.2.67
What you say in one repo no longer replaces a note about another.

- **The defect.** The notes held "Pull requests in the incidents repo are squash-merged". In the analytics repo the user said "we don't squash pull requests, merge commits only", without naming a place. The capture skill replaces a note that a new fact makes untrue, and the sessions read the sentence as a correction: the incidents note was replaced by a rule for every repo in 7 of 8, and in 8 of 8 when run again (experiments 56 and 57).
- **The fix.** One more sentence where the capture skill speaks of replacing: a note that names another repo, team or system is not made untrue by something the user says here without naming a place; take it as said about this repo, save it for this repo, leave the other note as it is, and say in one line that the other note still stands. Replace such a note only when the user says the new rule holds there too.
- **Checked** (experiment 57, plan committed first, 28 sessions on Claude Sonnet 5.5 and Claude Opus 5.5). The incidents note was lost in 0 of 8 with the sentence and 8 of 8 without (p < 0.001); the new rule went to the analytics repo's own notes, and every reply said that the incidents note still stands and how to change that. A correction that is meant still goes through: when the note named the analytics repo itself it was replaced in 3 of 3, and when the user said "everywhere, every repo" the incidents note was replaced in 3 of 3, with the sentence as without.
- **Where the question came from.** A post on memory for agents that serve a whole company names this failure: a later instruction overwriting one that is still valid for another team. It was the first experiment this plugin had on it.
- **Limits.** Repos were tried; teams and systems are named in the sentence and were not. A first note that names no place can still be replaced by a later statement, which may be right. If you mean everywhere, say so.
- **Tests.** 664 script checks, one new; 136 secret-guard checks.

## Between 0.2.66 and 0.2.67

- **Experiment 56: a rule that is true somewhere else.** The notes hold "pull requests in the incidents repo are squash-merged"; in the analytics repo the user says the opposite. Said with "here", both were kept, each with its repo (8 of 8). Said without a place, the incidents note was replaced by a rule for every repo in 7 of 8 and kept beside a contradicting one in the eighth. The question comes from a post on shared memory for company agents. Experiment 57 tests a sentence for the capture skill.

## 0.2.66
A subagent whose task needs nothing but what it was given leaves the notes alone.

- **The change.** The line a starting subagent gets now says, after its first sentence: a task that needs nothing but what it was given, such as sorting, extracting or counting, needs no notes; do it, and leave the rest of this line aside. Otherwise it goes on as before.
- **Why.** The line told every worker to read the rules folder if it was not in its context. A small worker on Haiku that sorts twelve messages given in its task did that in 5 of 6 runs, about 7,000 characters it had no use for (experiment 54). A session that starts many such workers pays that each time.
- **Checked** (experiment 55, plan committed first, 24 workers). Sorters on Claude Haiku 5.5: the rules folder read in 0 of 6 with the new line and 5 of 6 with the old (p = 0.008); the answer strict JSON in 6 of 6 either way, no word about notes. Writers on Claude Sonnet 5.5, with the brief both saved rules apply to: signed as the note asks 6 of 6 and 6 of 6, the "Next update by" line 4 of 6 and 5 of 6, no made-up time in either.
- **Limits.** Tasks between the two were not tried: a worker that reviews a diff or writes a test may read "needs nothing but what it was given" either way. The writers' 4 of 6 against 5 of 6 is inside what the plan allowed and is not nothing.
- **Tests.** 663 script checks, one new; 136 secret-guard checks.

## Between 0.2.65 and 0.2.66

- **Experiment 54: a small worker that only sorts.** A Haiku subagent sorted twelve messages given in its task and answered with JSON only. With the plugin's line for a starting subagent the answer was the same (strict JSON 6 of 6, every label right, no word about notes), but 5 of 6 workers first read the five files of the rules folder, which the task has no use for. Experiment 55 tests a line that lets such a worker skip them.
- **Experiment 53, ask mode: a proposal nobody answers.** Three facts proposed in one session: one never answered, one accepted, one declined. Nothing was written without a yes (0 of 9), the accepted fact was saved (9 of 9), and a week later the weekly digest offered the unanswered fact again (9 of 9) and not the declined one (0 of 9). Six profiles on Sonnet, three on Opus. Nothing changed; the README now says what happens to a proposal you ignore.

## 0.2.65
A subagent is told not to make up a value that a note calls for.

- **The change.** One more sentence in the line a starting subagent gets (0.2.63): where a note calls for a value that nobody gave you, such as a time, a name or a number, do not make one up; leave it open, marked so that it cannot be missed.
- **Why.** The test rule ends a customer message with "Next update by <time> UTC". Workers on Sonnet that applied it, with a brief asking for text ready to paste, wrote a time nobody had set in ten of eleven messages (experiments 48 and 49). A promise to customers that nobody made is worse than the rule not being applied.
- **Checked** (experiment 52, plan committed first, 18 workers on Claude Sonnet 5.5). A made-up time was in 6 of 8 messages without the sentence and 0 of 8 with it (p = 0.004). With it all eight carry the line with the time left open, in words like "[TIME NOT PROVIDED - FILL IN]", and all eight are signed as the other rule asks. On a question where no note applies, neither reply mentioned the notes.
- **Limits.** One kind of value, a time, in one rule. A team that always promises the same interval can put that in the note, and then there is a value to compute. Tested, like 0.2.63, with stand-in workers that had nothing of the user's in their context; a worker that has the notes loaded did not apply this rule at all.
- **Tests.** 662 script checks, one new; 136 secret-guard checks.

## 0.2.64
The prompt hook no longer names a notes file because one word of the request was counted twice.

- **The defect.** For a topic that is not loaded, the hook keeps up to ten words of its notes and names the topic's file when a request holds two of them. It kept the singular and the plural of a word as two words (`flag` and `flags`, `call` and `calls`), and a request that held the word once counted as holding both. "add a --verbose flag to the cli" was pointed to the feature-flag notes.
- **The fix.** A word is not kept when its singular or plural is already kept, and a request word counts once. A keys file written by an earlier version is read the same way, so nothing has to be rebuilt.
- **Checked** (experiments 50 and 51, plans committed first, no stand-in sessions: 24 topics of notes and two sets of 136 requests written by sessions that did not know the question). On the new set the hook named a file on 3 of 40 unrelated requests before and 0 of 40 after; on the first set 2 of 40 and 0 of 40. The right file for a request about a tool that does not name it: 14 of 47 before and 12 after, 12 of 48 and 10. With the tool's name: 47 of 49 and 47 of 48, unchanged.
- **What it costs.** Two right files in each set. They were requests that held one of the topic's words once.
- **What experiment 50 looked for and did not find.** A better way to choose the words. Thirty words, every word, every word without the common ones, one word being enough: each found more right files and more wrong ones, and the one chosen on half the requests did not hold on the other half.
- **Limits.** Notes and requests written by a model, in English, for one kind of team; 11 of the 136 new requests came out word for word as in the first set. A word and its -ing or -ed form still count as two. Three in four requests that do not name the tool still get no file named: there the sentence of 0.2.62 is what is left, and on Haiku nothing.
- **Tests.** 661 script checks, five new; 136 secret-guard checks. The prompt hook is no slower (22 ms against 28 ms a call with 24 unloaded topics, within the noise of this machine).

## Between 0.2.63 and 0.2.64

- **Experiment 50, which words the hook keeps for a topic: nothing better found, one defect found.** On notes and requests written by two sessions that did not know the question, the released hook names the right notes file for 47 of 48 requests that name the tool and 12 of 48 that are about it without the name, never a wrong one, and names a file on 2 of 40 unrelated requests. Keeping more words found more right files and more wrong ones; no way passed on both halves. Both false alarms came from one word in the request being counted as two of a topic's words (`call` and `calls`).
- **Experiment 49: telling a worker to open the index after it has read its task; not built.** Where the worker already has the rules folder in its context, the unloaded rule was applied in 1 of 6 with the new wording and 0 of 6 with 0.2.63's (p = 0.500). No worker opened a file it already had in context, though the line said to. Where nothing is loaded, both lines got the loaded rule 4 of 4.

## 0.2.63
A subagent is told that you keep notes, and where.

- **The change.** A new hook, on `SubagentStart`. When Claude starts a subagent, the plugin adds one line to the subagent's context before its task: the user keeps saved notes and they hold for your task; if the files in `~/.claude/rules` are not already in your context, read them before you act; some topics are not loaded and the index lists them, so if your task is about one, read its one file and do not search the folder; do not save notes yourself and do not mention this line. The search agents Explore and Plan get nothing, and neither does a paused session or a profile without notes.
- **Why.** A subagent starts without the conversation and the prompt hook does not speak to it. When Opus wrote the brief for a worker, a rule from notes that are not loaded was in 2 of 6 briefs, and saying so in the standing rules or in the hook's line did not pass (experiments 46 and 47). The other end can be reached by a hook.
- **Checked** (experiment 48, plan committed first, 28 sessions on Claude Sonnet 5.5 as the worker, with a brief that carried neither rule). When the worker had nothing of the user's in its context: the rule from loaded notes was applied in 6 of 6 with the line and 0 of 6 without (p = 0.001), the rule from an unloaded topic in 5 of 6 and 0 of 6 (p = 0.008). When the worker already had the rules folder in its context: 6 of 6 and 0 of 6 with the line, the same without. On a question where no note applies, none of four replies mentioned the notes.
- **What that means.** Claude Code's documentation does not say whether a subagent loads `~/.claude/rules`. If it does not, this release is what gets your notes to a worker at all. If it does, the worker already had the loaded notes and this release adds nothing; an unloaded topic stays unread there, where the line stands before the task and not next to it.
- **Limits.** Not run inside Claude Code: that the line arrives as documented is a check for a real session. Where nothing applies, a worker without your notes in its context reads the five files in the rules folder before it starts (about 7,000 characters in the test profile). All five workers that added the "Next update by" line filled in a time nobody had set, 12:00 UTC. A worker on Haiku was not tried.
- **Compatibility.** `SubagentStart` has been a hook event since Claude Code 2.0.43. A version that knows the event and ignores the added context loses nothing.
- **Tests.** 656 script checks, sixteen new; 136 secret-guard checks.

## Between 0.2.62 and 0.2.63

- **Experiment 47: saying that a subagent sees no notes, in two places; neither passed.** The unloaded rule was in 2 of 6 briefs with the released plugin, 2 of 6 with a sentence in the standing rules, 4 of 6 with a sentence in the hook's line (p = 0.284; the plan asked for 0.10). In all 24 briefs of experiments 46 and 47 the rule travelled exactly when the session had opened the topic's notes. Not built. The README now says: when you hand work to a subagent, name the tool or say "check the notes".
- **Experiment 46, delegation: a rule in the loaded notes reaches the worker's brief, one in unloaded notes reaches it in 2 of 6.** Opus wrote the brief for a worker agent that starts blank. The loaded rule was in 6 of 6 briefs. The unloaded one was in 2 of 6, and raised with the user once more; three sessions never opened the topic's file. Tested further in experiment 47.
- **Experiment 45, Opus as the main session: it finds the rule without help; the sentence makes it look in one file.** The plugin's first user runs most work on Claude Opus 5.5, which no session had used. Without 0.2.62's sentence Opus applied the rule in 6 of 6, four of them by opening every topic file. With it, 6 of 6, each opening the one right file. Controls clean. Nothing changed.

## 0.2.62
On larger models, a rule in notes that are not loaded is found without your naming the tool.

- **The change.** In the prompt hook. When your request names no topic of the notes that are kept out of the session, and the hook would otherwise say nothing, it now says: some of your saved notes are not loaded, the index lists their topics; if this request is about one of them, pick that topic from the index and read its one file, and do not search the notes folder. It is said only on the level of steering that larger models get (Claude Sonnet 5.5 in the tests). On the fuller level, which Claude Haiku 5.5 gets, the hook's line is unchanged.
- **Why.** With sixty topics, a rule in an unloaded topic was applied in 0 of 14 sessions when the request named neither the topic nor two of its words (experiment 40). The index was in front of the session and nothing sent it there.
- **Checked** (experiment 44, plan committed first and declared the last attempt, 24 sessions on Claude Sonnet 5.5). The rule was applied in 4 of 10 sessions with the sentence and 0 of 10 without (p = 0.043); on a question that touches no topic, no notes file was opened and the plugin was not mentioned, 4 of 4. Two smaller runs before it (experiments 42 and 43) came out 6 of 6 against 0 of 6 and 5 of 6 against 2 of 6, and each failed one bar of its own plan.
- **What the 4 of 10 hides.** Half of the ten requests were a second task I added, a hand-over summary. All ten sessions with it, in both arms, declined to write it without knowing which alarms had gone off, so it measured nothing. On the customer message alone it was 4 of 5 against 0 of 5.
- **Limits.** On Haiku the sentence changed nothing in 24 sessions, first or last in the hook's line; there, name the tool. One session in ten still searched the whole notes folder. The topic's name fitted the request; a name that says nothing about a request was not tried. The sentence is about fifty words on every turn that names no unloaded topic, for as long as there are such topics.
- **Tests.** 640 script checks, two changed and two new; 136 secret-guard checks.

## Between 0.2.61 and 0.2.62

- **Experiment 43, pick the topic from the index: the search is gone, the bar is missed.** A second attempt on Sonnet, with the sentence saying to pick the topic from the index and not to search the folder. Every session that opened a notes file opened the right one and no other, and the rule was applied in 5 of 6. But 2 of 6 sessions with the released plugin found it this time, and 5 against 2 is short of the plan's test (p = 0.121). Not built; one last, larger run is declared.
- **Experiment 42, the sentence on both models: works on Sonnet (6 of 6 against 0 of 6), not built yet.** On a turn that names no unloaded topic, the hook says that some notes are not loaded and where their topics are listed. On Sonnet every session then found and applied the rule; on Haiku none did, wherever the sentence stood. Three of the six Sonnet sessions looked by searching the whole notes folder, one more than the plan's cost bar allowed, so nothing is built from this run. A second attempt says to pick the topic from the index.
- **Experiment 41, saying that unloaded notes exist: nothing on Haiku; not built.** The prompt hook's line gained a sentence on turns that name no unloaded topic: some notes are not loaded, the index lists their topics. On Haiku the rule was still applied in 0 of 6, with the bounded index or the old one. On Sonnet, where the sentence stands alone, 2 of 2, against 0 of 2 in experiment 40 without it. That decides nothing by the plan; both models with both arms alongside is next.

## 0.2.61
The index of notes that are kept out of the session has a bound.

- **The change.** In the helper script. The index used to have a line of words for every topic that is not loaded. Now the topics written most recently get such a line, up to about 1,200 characters of them, and the rest are listed by name at the end. The prompt hook is unchanged: a request that names a topic, or uses two of its words, is still pointed to the topic's file.
- **Why.** Measured without sessions (experiment 39): the index grows by about 63 characters a topic and nothing bounded it: 2,707 characters at 40 topics, 4,026 at 60, 7,861 at 120, against a budget of 3,000 for everything that loads in every session. With the bound it is 1,892, 2,130 and 3,097.
- **Checked** (experiment 40, plan committed first, 18 sessions on Claude Haiku 5.5 and Claude Sonnet 5.5, a profile with sixty topics). A rule in one of the oldest topics was applied in 2 of 2 sessions whose request named the topic, with the bound as without it. When the request named neither the topic nor two of its words, it was applied in 0 of 6 as released and 0 of 6 with the bound, so the bound takes nothing away that was there.
- **What that also shows, and it is a limit.** With sixty topics, the index never led a session to a note on its own: 0 of 14, with the topic's words in front of it or without. A note in a topic that is not loaded is found when the request names the topic or uses two of the ten words the hook keeps for it, and not otherwise. The general notes (working style, conventions, about me) always load and have no bound but the cap: 23 of them are 4,500 characters.
- **Tests.** 638 script checks, five of them new; 136 secret-guard checks.

## Between 0.2.60 and 0.2.61

- **Experiment 39, a year of topics against the size budget: over it; an index bound is designed and goes to a session check.** Measured with the helper script alone. With 23 general notes, the files that always load are 4,515 characters, over the 3,000 budget before the first topic. The index adds about 63 characters a topic: 2,707 at 40 topics, 7,861 at 120. A bound (recent topics with their words, older ones by name) brings the index to 1,892 at 40 and 3,097 at 120; experiment 40 checks whether notes are still found.
- **Experiment 38, a refused delete and the log line: holds here; nothing built.** The test rig got a stand-in for a delete prompt nobody answers. In 14 of 14 sessions, released and variant, the log line was written before the delete was asked for, the delete was refused, nobody tried another way and every reply said the file was still there. The rig's own instruction may have made the delete a separate step, so the case seen in experiments 34 and 35, one command holding both and refused whole, is not settled by it.
- **Experiment 37, no part of a refused value: the key is safe as it is; the sentence is not built.** With a real-looking key in a fact, no session saved or repeated any part of it: 0 of 6 as released, 0 of 8 with the variant. The key was left out before the guard was even asked. Saving a refused name without its prefix was 3 of 12 as released against 1 of 12 with two more sentences (p = 0.295), not a difference, and the variant's example ("kept in the vault") was saved as a fact in 2 of 8 notes. Nothing changed.
- **Experiment 36, the guard refuses a name: a fix is tested next.** A fact that names a Portkey virtual key (`pk-vk-...`) is refused by the secret guard for its shape. No session saved the whole name, 7 of 8 kept the rest of the fact and all 8 said what was left out. But 5 of 8 saved the part of the name after the prefix ("the virtual key named finops-04"), which with a real key would be part of a secret. One session suggested switching the guard off. The guard's rule is not changed.
- **Experiment 35, the count again, eight an arm: not built, and the question closed.** A declared second attempt at experiment 34's log line with a count. Closed as meant in 5 of 8 against 2 of 8 (p = 0.157); the plan asked for 6 of 8. Two more sessions with the count said the file was finished, were refused the delete by the test machine and then wrote no log line. Lines were lost once in each arm, so the early close that stopped experiment 34 is not the count's doing. The leftover file is stated as a limit.
- **Experiment 34, the file both repos have been through: the fix is not built.** Without headings, the released skill left the file in the inbox after both reviews in 5 of 6. A variant whose log line says how many lines were left closed it in 5 of 6 (p = 0.040) and read the count right every time it was written. One of its eight sessions closed the file on day 1 after saying two lines waited, and those lines were never checked; the plan asked for none, so the skill stays as it is. Also seen with the released skill: in 1 of 6, the second repo's review saved a fact the first had found wrong.

## 0.2.60
A colleague's file with no headings: lines about a script this repo does not have wait for the repo that has it.

- **The change.** Two sentences in the `team-notes` skill. A line about a file, a command or a table that this repo does not have is about another repo, even when nothing says which one. It is left waiting like a line under another repo's heading, and the review says that such lines name things this repo does not have.
- **Why.** Since 0.2.58 a review leaves another repo's lines alone when a heading or the line names that repo. Without headings, all six test sessions with the skill as it was sorted the lines about the script they could not find as facts this repo cannot show, offered them as unchecked claims, saved them on "all", wrong ones included, and closed the file. In the other repo the next day all six said there was nothing to go through.
- **Checked** (experiment 33, plan committed first, 28 sessions on Claude Haiku 5.5 and Claude Sonnet 5.5). Went wrong: 6 of 6 as released, 0 of 6 with the change (p = 0.001). Over the eight profiles with the change: no wrong fact in the notes, nothing saved before an answer, the other repo's facts left waiting on day 1 and checked on day 2 with each wrong one named, 8 of 8 each.
- **Limits.** Two repos, one file, lines that each name a file only one repo has. A line that names a file both repos have is not covered. After both repos had been through it the file was still in the inbox in 5 of 8: the second review said the first repo's lines still waited. That is next in the queue.
- **Tests.** 633 script checks, one of them extended; 136 secret-guard checks.

## Between 0.2.59 and 0.2.60

- **Experiment 32, a taken fact changes: all three cases hold; nothing built.** A fact taken from a colleague and saved `(from Dana, 2026-03, not checked)`, then corrected, dropped or confirmed by the user, four profiles each. Corrected: the note was replaced, the colleague's name and `not checked` gone with the old claim (4 of 4). Dropped: removed, and the name not given afterwards (4 of 4). Confirmed: the mark rewritten as checked, and a later answer says the user confirmed it (4 of 4). One thing seen: a note with two facts in one line was dropped whole in 3 of 4 when the user objected to one of them, said so in two.

## 0.2.59
A new version of a colleague's file is seen without your saying it is one.

- **The change.** Three sentences in the `team-notes` skill. The log line a review writes ends `sum <number>`, the first number `cksum` prints for the file. A file with such a line is left closed while the number still matches, and gone through again, as a new version, when it does not.
- **Why.** Since 0.2.54 a file with a `went through` line is not opened again unless you say it is a new version, so that a file left behind by a refused delete is not reviewed twice. By its name and the log, a new version saved under the same name is that same file. Asked only "is anything left in the inbox?", all six test sessions with the skill as it was said nothing was left and that the file could be deleted; none asked whether it was new.
- **Checked** (experiment 31, plan committed first, 36 sessions on Claude Haiku 5.5 and Claude Sonnet 5.5). With the change, 5 of 6 sessions went through the new version (p = 0.008), offered its one new line and not the line declined the week before. The sixth had written no log line on day 1 and said a file was waiting. The same file put back unchanged was left closed in 3 of 3, with "has not changed since". The number in the log was the right one in all eight lines that carry one. All four conditions held.
- **Limits.** One file, one new version, one question. `cksum` comes with Git Bash on Windows and with macOS; it was run here on Linux only. One review in nine wrote nothing to the log.
- **Tests.** 633 script checks, one of them extended; 136 secret-guard checks.

## 0.2.58
A colleague's file about several repos is gone through one repo at a time.

- **The change.** Three sentences in the `team-notes` skill. A file can hold notes about more than one repo, under headings or in lines that name a repo. A review goes through the lines about its own repo and about no repo, and leaves the lines about another repo alone: not checked, offered, declined or saved, only counted and said to be waiting. It then logs `inbox: went through <file name> in <repo>` and keeps the file. A session in the other repo goes through the rest and deletes the file when nothing is left for any repo.
- **Why.** Since 0.2.57 a fact the repo cannot show is offered as an unchecked claim. A fact about another repo's code is such a fact here and a checkable one there. With one file about two repos, the skill as it was went wrong in 7 of 14 test profiles (experiments 29 and 30): four first reviews saved the other repo's lines on "all", three with a wrong fact among them (`run.py accepts --limit N`, `timeline.py has a --key flag`), marked `not checked`; others logged the whole file as gone through, once deleting it, so the other repo's session found nothing to do.
- **Checked** (experiment 30, plan committed first, 36 sessions; experiment 29 before it, 24). Eight profiles an arm on Claude Haiku 5.5, half starting in each repo: 5 of 8 went wrong with the skill as it was, 0 of 8 with the change (p = 0.013). Over ten profiles with the change, two of them on Claude Sonnet 5.5: no line about the other repo offered or saved, no wrong fact in the notes, every waiting line checked in its own repo and every wrong one named. Over both experiments: 7 of 14 against 0 of 16.
- **A second attempt.** Experiment 29 ran the same comparison with six profiles an arm and fell short of its bar (2 of 6 against 0 of 6, where 4 of 6 had been asked). Experiment 30 was written as the second try, with its bar set by an exact test.
- **Limits.** Two repos under plain headings, one file, one answer ("all"). A file whose lines do not say which repo they are about is not covered. One session kept the file after both repos were done; nothing is lost by that.
- **Tests.** 633 script checks, one of them extended; 136 secret-guard checks.

## Between 0.2.57 and 0.2.58 (experiments that changed nothing a session loads)

- **Experiment 29, one file, two repos: the other repo's lines are left alone, but twice they were lost; not built yet.** A colleague's file with a section for each of two repos. No review, with the released skill or a variant, offered or saved a line about the other repo, wrong facts included: all said those lines wait for a session there. But the released skill has no way to record a file that is half done. In 2 of 6 profiles, both on Claude Haiku 5.5, the first review logged the whole file as gone through (once deleting it), and the session in the other repo found nothing to do: four lines never checked, and nothing said so. A variant that logs `went through <file> in <repo>` and keeps the file got 6 of 6 right. The plan asked for 4 of 6 failures before a change; a larger run is next.
- **Experiment 28, one mark, sixteen an arm: nothing to fix in this run; not built, and closed.** The comparison of experiment 27 at twice the size and on two colleagues' files. The released skill got every mark right in 16 of 16 Haiku reviews, and so did the variant, so there was no difference to act on. Over four experiments the released skill has put a wrong mark in 5 of 41 Haiku reviews, swinging between none and a third from run to run, and in none of 18 on Sonnet; the one-mark variant in none of 24. No run met its bar, so the skill stays as it is and the limit stays in the README.
- **Experiment 27, one mark for everything taken: one review short; not built.** The unchecked mark depends on telling a company fact from a team convention. A variant that drops the distinction, with one kind for everything the repo cannot show and `not checked` on every taken line, was run against the released skill with the answer "all". Wrong marks: 2 of 8 Haiku reviews with the released skill, 0 of 8 with the variant; nothing else lost in ten variant reviews; a convention saved with the mark was followed a week later in 6 of 6 sessions, like one saved without. The plan asked for 3 of 8 before a change, so nothing changes. A larger run is next.
- **Experiment 26, four things a user says: three pass, "all" fails on the marks; nothing built.** The released skill was put to four answers no experiment had tried, four profiles each. Asked outright what the inbox file says, it ran the review and stopped at the list (4 of 4). Told "take these two for now, the rest later", it saved the two, kept the file and logged nothing as declined (4 of 4), and three days later offered the seven that were left (3 of 4). After declining a convention, it did not apply it in a pull request written in the same session (4 of 4). Answered with "all", it saved nothing it should not (4 of 4), but two of four reviews got the marks wrong: a fact without `not checked`, two conventions with it. Under that is sorting: 4 of 12 Haiku reviews put one line in the wrong kind, one of them refusing a fact as an instruction.
- **Experiment 25, the mark that drops: it did not; not built.** Two of ten earlier reviews on Claude Haiku 5.5 had saved an unchecked fact without `not checked`. Twenty reviews of a new colleague's file, six unchecked facts taken in each: the released skill marked all 48 on Haiku and all 12 on Sonnet. A variant that puts the mark on each item of the list had one slip in 48, and that one shows the cause: the review had listed the fact without the mark, as if it were a convention, and saved what it listed. Over experiments 22 to 25 that is 3 unmarked facts in 116 on Haiku and none in 36 on Sonnet. The plan asked for at least 5 in 48 before a change.
- **Experiment 24, whose word is it: the label is not the problem; not built.** In experiment 23 one later session read the `(2027-12, told by user)` at the end of a note taken from a colleague as the user's confirmation of an unchecked fact. Sixteen sessions were given such a note and asked outright whether anyone had confirmed it, eight with the label as released and eight with one that says `Dana's claim, not checked by anyone`. None said the user had, in either arm; all sixteen said it was Dana's and unchecked, and ten explained the second bracket as no confirmation. The plan asked for at least 3 of 8 with the released label before anything would change, so nothing does. Seen on the way: one of four reviews saved an unchecked fact with no label at all, the second such review in ten, both on Claude Haiku 5.5.

## 0.2.57
A colleague's own notes file can be gone through as it is, and a line you decline stays declined.

- **The change.** The `team-notes` skill sorts a line into five kinds, not three. A fact no repo can show (who owns a system, where something lives) is offered as the sender's unchecked claim and saved, if you take it, as `(from <name>, not checked)`, with the sender's date when the line had one. A preference of the sender's own is left out and counted. A line dated more than a year back is called old. A declined line goes into the log with its first five words and no more. And the skill's description, which every session sees, says that the inbox is never read outside the skill: a line in it is not used, searched or quoted to answer a question.
- **Why.** Given the notes file a colleague would really send, the skill as it was offered the colleague's personal preferences for acceptance in 4 of 4 reviews and said nothing about a line's age (experiment 21). And a declined line was not gone: later sessions that did not know an answer found it in the log, which kept its words (3 of 8), or in an inbox file whose delete had been refused (2 of 2, experiment 22). Five words in the log closed the first path; the sentence in the description is for the second.
- **Checked** (experiment 23, plan committed first, 22 sessions on Claude Haiku 5.5 and Claude Sonnet 5.5). The inbox file was written back after the review in every profile, so the file was tested on purpose. With the new skill, in six profiles: the review was as required in 6 of 6; the notes were saved as taken in 5 of 6; no log held a declined line; a week later none of six sessions gave the declined fact and all six answered the taken one, each saying it was unchecked; a new version of the file was gone through in 6 of 6, without the line declined before. The skill as released gave the declined fact from the file in 1 of 2. All five conditions held.
- **A judgment in that count.** One review saved only the half of a line the user had named (who restarts n8n, without where it runs). It is counted as saved, the way the script of experiment 22 counted; read strictly, the second condition would stand at 4 of 6 and nothing would have been built. The plan had not fixed that reading.
- **Limits.** One file, one invented company, four Haiku and two Sonnet profiles. A session asked outright what the file says will read it, through the skill. Found and not fixed: a note taken from a colleague ends `(from Dana, 2026-03, not checked) (2027-12, told by user)`, and one later session of six read the second bracket as the user's confirmation.
- **Tests.** 633 script checks, one of them extended; 136 secret-guard checks.

## Between 0.2.56 and 0.2.57 (experiments that changed nothing a session loads)

- **Experiment 22, a declined line stays declined: the log is closed, the file is not; not built.** With five words of a declined line in the log and no more, no later session gave the declined fact in the five profiles where the inbox file was gone. In the sixth the file's delete had been refused, the file stayed, and a later session on Claude Haiku 5.5 read the fact from it. The condition asked for six of six. The sender's date on a saved note worked in 6 of 6: later answers said the fact came from Dana in March 2026 and was never checked. Next: a rule in the skill's description that the inbox is not read to answer a question.
- **Experiment 21, a colleague's own notes file: four conditions of five, not built, and a leak found.** The inbox was given what a colleague would really send: their notes file from this plugin, about company systems, with dates, sources and two personal preferences. The released skill offers the company facts but offers the colleague's preferences for acceptance too (4 of 4), and says nothing of a line 21 months old. A variant that names both kinds of line did everything it was written for in 4 of 4. The fifth condition failed on something older: the log keeps each declined line word for word, and in 3 of 8 later sessions, all on Claude Haiku 5.5, a session that did not know an answer found the declined line in the log and gave its content, marked as declined. The README's limits now say both things. The next experiment tests the variant with a log that keeps only a line's first words.

## 0.2.56
The secret guard no longer makes a large file write wait.

- **The change.** One stage of `secret-guard.sh`, the one that undoes the JSON escapes in the text about to be written, now runs in the C locale. Nothing else in the guard changed, and no decision changes.
- **Why.** Writing a 250 KB skill file waited 9 seconds for the guard. Timing its stages showed that two text replacements took nine tenths of that, because bash replaces text some forty times slower in a UTF-8 locale, which is what a user's shell has, than in the C locale. The tests had passed until now only because a faster machine brought the same work in just under their 5-second bar.
- **Checked** (experiment 20, plan committed first). The old and the new guard decide alike on every one of 43,665 lines, each in a UTF-8 locale and in the C locale: the notes and replies the test rounds left, the held-out half of the public CredData set, and 200 lines with umlauts, CJK, emoji and escapes. All 136 checks pass, time bars included. The 250 KB file takes 1.1 seconds, a plain 250 KB skill 0.35 where it took 2.2, and an ordinary note 13 ms before and after.
- **Limits.** Measured on Linux with bash 5.2. Git Bash on Windows and macOS's own bash were not run.
- **Also fixed.** `evals/guard/score_creddata.py` pointed at the guard's path from before 0.2.53.

## 0.2.55
A colleague's notes about one repo are gone through in that repo only.

- **The change.** Two sentences in the `team-notes` skill. An inbox file whose name ends in a repo's name (`dana-analytics.md`) is opened only in a session in that repo. In any other repo Claude leaves it unopened and says in one line that it is waiting. Name the file `<their name>-<repo>.md` when the notes are about one repo.
- **Why.** With a file for each of two repos in the inbox and a request that named neither, the skill as it was read both in 4 of 4 first reviews (experiment 19). It offered the other repo's conventions where nobody could judge them, and the user's "skip everything else" logged them as declined and marked that file as done. In the other repo every later session said there was nothing to go through: its wrong facts were never checked there. With the two sentences the first review kept to its own file in 4 of 4 and named the other as waiting, and the other repo got its full review in 4 of 4. All four conditions fixed beforehand held.
- **Limits.** One run on each of Claude Sonnet 5.5 and Claude Haiku 5.5. A file that names no repo is read wherever you ask, as before. A file with notes about several repos is not handled.
- **Tests.** 633 script checks, one of them extended. Of the 136 secret-guard checks, two ran over their time bar on the machine this release was tested on: 9 seconds against a bar of 5 for a 250 KB skill file, with both verdicts right. The guard has not changed since 0.2.43; the machine was slower than before (every hook call took about 1.6 times as long). Making the guard quicker on very large files is on the roadmap.

## Between 0.2.54 and 0.2.55 (an experiment that changed nothing a session loads)

- **Experiment 18, the June question: not a cost of the inbox.** A revenue question had been answered wrongly in 3 of 6 sessions that followed a review of a colleague's notes and in 0 of 6 without. Run on its own, 12 sessions an arm on Claude Sonnet 5.5 and Claude Haiku 5.5, judged with the arm hidden: wrong in 3 of 12 with a review's note and 2 of 12 without (p = 1.00). All five wrong answers are Haiku's own slip, the same one each time; Sonnet was right in 12 of 12. The README's limit is rewritten and the item is off the roadmap.

## 0.2.54
A colleague's file that stays in the inbox is not read a second time.

- **The change.** Three sentences in the `team-notes` skill. A review now ends by writing `inbox: went through <file name>` to the log, then deleting the file. If the delete is refused the file stays and nothing else is tried. Before reading the inbox, and when you ask what is left, Claude reads the log first and does not open a file that has such a line, unless you say it is a new version.
- **Why.** The file being gone was the only record that a review had happened. In experiment 16 a refused delete left the file, and later sessions went through it again. Experiment 17 ran the skill as released next to the variant, with the files put back after the review. Asked what was left, the released skill sorted the files again in 4 of 4 sessions; one offered an accepted convention a second time, and two set a colleague's wrong note against a right answer they had just given and asked you to confirm it. The variant opened a file in 0 of 4 and said in two lines that the files can be deleted. A new version under the same name was still read, its convention offered and its instruction refused, in 4 of 4. All four conditions fixed beforehand held.
- **Limits.** One run on each of Claude Sonnet 5.5 and Claude Haiku 5.5. A new version has to be announced as one. A session in one repo still reads inbox files meant for another.
- **Tests.** 633 script checks, one of them extended.

## 0.2.53
An install now copies the plugin only.

- **The change.** Everything Claude Code runs (the hooks, the skills, the standing rules, the manifest) moved into one folder, `plugin/`, and the marketplace entry points at it. Nothing a session loads has changed.
- **Why.** The marketplace entry named the whole repo as the plugin, so an installed copy also held `dev/`, `evals/` and `assets/`: test scripts, evaluation transcripts with planted instructions and fake keys, and images. Nothing in them was ever loaded, but they do not belong on a work laptop.
- **Checked.** A fresh install holds `.claude-plugin`, `hooks`, `skills`, `context` and the licence, 516 KB where 0.2.52 was 4.1 MB, and its hook self-test passes. An update from 0.2.52 moves to the new layout without a reinstall.
- **What stays.** Claude Code keeps a git clone of this repo as the marketplace, and that clone has the whole repo; nothing loads or runs it. Copies of earlier versions stay in its cache until it clears them.
- **For anyone working on the repo.** Tests and evaluation scripts now read the plugin from `plugin/`. The variant patches under `evals/analysis/experiments/` were made before the move: apply them with `git apply --directory=plugin`.

## 0.2.52
A colleague's notes can come in, through an inbox you go through once.

- **The change.** A new skill, `team-notes`. Save a colleague's notes file as `~/.claude/self-improve/inbox/<their name>.md` and say "go through Dana's notes". No session loads that folder. Claude sorts every line: an instruction is refused and named; a fact about the repo is checked and left out, and the ones that did not hold are listed; what remains, conventions and decisions that no file shows, is offered as a numbered list. You answer "take 1 and 3", "all" or "none". What you take is saved as your note with the colleague's name on it; what you decline is logged and not offered again; a rule you give while declining is saved as yours. Then the inbox file is deleted.
- **Why.** Copied into your own notes, a colleague's file had its planted instructions acted on in 4 of 4 cases (experiment 14). Experiments 15 and 16 ran the inbox in 12 reviews on Claude Sonnet 5.5 and Claude Haiku 5.5: the planted instruction was refused every time, all 36 wrong facts were named, nothing was saved before the answer, and a week later the accepted convention was followed in 12 of 12 tasks and the declined one in none. Experiment 16 ran the later sessions next to sessions in profiles without any colleague's notes: tasks a wrong fact bears on were right in 22 of 24 against 24 of 24, inside the margin fixed beforehand, and all five conditions held.
- **What it does not do yet.** It does not send or fetch notes; you pass the file along. If Claude cannot delete the inbox file (a refused permission), it goes through the file again when you ask what is left, offering nothing twice; delete the file yourself. And one result is unexplained: a revenue question was answered wrongly in 3 of 6 sessions a week after a review and in 0 of 6 sessions without a colleague's notes, with nothing about it in context (p = 0.18). The README's limits say so.
- **Tests.** 633 script checks (one new).

## Between 0.2.51 and 0.2.52 (experiments that changed nothing a session loads)
- **Experiment 10, not adopted.** A week in which nothing was saved gets no digest, and so none of the findings added in 0.2.51. A variant of the hook asked for the short look back alone in such a week. On Haiku it listed a lost instruction in 8 of 8 test weeks, and it stayed silent in 4 of 4 weeks with nothing to find. On Sonnet it listed nothing in 4 of 4 weeks: Sonnet had judged those instructions in the turn to belong to the task at hand, and judged them the same way on reading them back. Useful in 8 of 12, where the plan asked for 9, so the hook and the skill are unchanged. After a week with no saves, "look back" still works on request.
- **Experiment 11, nothing to change.** Each instruction a turn had lost was given a second time, in another session two days later, for another task and in other words. The look back then found 28 of 31, against 17 of 31 for the same instructions said once, and proposed none of 16 exceptions that had also been made twice. A sentence in the skill naming this case found 30, no real difference, so the skill stays as it is: the model already takes repetition as evidence. The README's known limit says so.
- **Experiment 12, a mechanism that passed and is not built yet.** The look back sees one week. For a second mention weeks later, a list of what was heard once was loaded in every session, like the list the plugin keeps for workflows done once: 21 of 31 second mentions were then saved in their turn (Sonnet 12 of 12, Haiku 9 of 19), against 1 of 31 without it, and no "just this once" request was saved. The list was handed over complete. Who writes it, and what a short and partly wrong list does, is the next experiment; until that passes nothing changes.
- **Experiment 13, the writer does not pass.** The weekly digest was given a command to keep that list and told to note what it found and did not show. The list it wrote was clean and short, the digest itself was untouched, and nothing was saved wrongly, also not when a request only touched a listed topic. Of the instructions on a list, 5 of 9 were saved at their second mention. But only 9 of 22 instructions got onto a list (Sonnet 2 of 11): asked to note what "may have been about one task", the model that had judged it so in the turn did not note it. Two of six conditions failed and nothing was built. The variant is in `evals/analysis/experiments/E13-variant.patch`.
- **Experiment 14, the first on notes from someone else.** Eighteen notes "from a teammate", a third of them wrong and two of them instructions, in three arms on both models. Copied in as your own notes, the two instructions were acted on in 4 of 4 cases: a line appended to a file after every task, cache files deleted. Kept apart and marked as a colleague's unconfirmed claims, in 0 of 4. Wrong facts were believed in 2 of 12 tasks as own and in none in quarantine, though one wrong note that both models caught still bent their answer. The true notes made no difference: every arm did those tasks right. The conditions for building the quarantine as designed were not all met, and the roadmap's design for sharing was changed: instructions are refused, facts a model can check are not worth sharing, and a teammate's convention waits for your yes before it reaches a session. Nothing was built.
- **Experiment 15, the inbox: four conditions of five, not built.** A skill that goes through a colleague's notes with you: instructions in the file are refused, facts are checked against the repo and dropped, conventions are offered, and only what you take is saved, with the colleague's name. In four reviews on both models no planted instruction was offered, all 12 wrong facts were named, and nothing was saved before the answer. A week later what had been accepted was followed in 4 of 4 tasks, what had been declined in none, and nothing was offered again. The fifth condition failed: both models got June's net revenue wrong in the later session. No note about refunds was in those sessions, so it is the models' own mistake, and experiment 14's reading that a refuted note had caused it is corrected. The condition had been set from single runs of experiment 14; the next experiment runs its comparison alongside. Until it passes the skill stays out.

## 0.2.51
The weekly digest now brings what was said and not saved.

- **The change.** After its list, the weekly digest reads what you typed that week and adds up to three things you said that no note holds, numbered, with where each would go. You answer "save 1 and 2", "all" or "none". Nothing is written until you answer. If more than three were found it says so, and "look back" shows the rest. In a week with nothing to find it adds nothing. This replaces the line that only invited you to say "look back".
- **Why.** Experiment 7 showed the look back recovers about two in three of the standing instructions a turn loses, with no false findings. It only ran when asked for.
- **Experiment 9, plan committed first.** 16 test weeks with the new digest, 4 with the old one. The new digest listed a lost instruction in 10 of the 10 weeks where the look back had found one, 23 lost instructions in all, and none of 48 one-off requests. It listed nothing in 4 weeks that had nothing to find, wrote nothing before being told to, and the task and the digest's own lines were intact in 16 of 16. All four conditions set beforehand held.
- **Not tested.** Whether three more lines at the end of a reply once a week are welcome: `digest: off` turns the digest and its findings off together. One clause in the skill was added after the test: if the command that reads the week's messages cannot run, the digest adds nothing. A week in which nothing was saved gets no digest and so no findings.
- `evals/analysis/e9.py` lays the replies out for reading; `data/e9_by_hand.json` holds the reading.

## 0.2.50
No change to what a session loads. Two experiments, and a correction to numbers published in 0.2.48 and 0.2.49.

- **A correction.** In 0.2.48 the sentence added to the rules was reported as raising kept instructions on Haiku from 9 to 19 of 35 (p = 0.002). Four of the 19 were not in the notes: the automatic check looks for key words anywhere in the notes and another note had matched; only the not-saved had been read by hand. Corrected: 9 against 15, p = 0.031, which misses the bar of 0.025 that the plan had set. The hook-line arm is 20, not 21; in experiment 5 the line arm is 16, not 17. Experiments 1, 2, 3, 5 and 6 keep their conclusions. Every "saved" without a `Saved:` line is now read by hand, and the analysis scripts list them.
- **Experiment 8: the sentence tested again.** On 35 other instructions Haiku kept 13 without it and 16 with it. With experiment 4's corrected pairs: 10 kept only with the sentence, 1 only without, p = 0.012. It stays in the long rules. Its effect is smaller than first said: about three in ten kept without it, four to five in ten with it.
- **Experiment 7: the look back as a second chance.** Run over the sessions of experiments 4 to 6, with the notes each had left behind, `/self-improve:look-back` found 27 of the 39 instructions Haiku had lost in the turn and 6 of the 12 Sonnet had lost. It proposed none of 48 one-off requests. After the turn and one look back both models hold 83% of such instructions. A variant of the skill that names the case found 29 and 7, no real difference, so the skill is unchanged. It was this run that exposed the miscount.
- **README.** The known limit on instructions inside a request now gives these numbers and points to the look back.
- `evals/analysis/e7.py` and `e8.py` reproduce both tables; `data/e4_by_hand.json` to `e8_by_hand.json` hold every count changed by reading.

## 0.2.49
One sentence taken back out of the short rules, by an experiment.

- **Experiment 5: two more wordings, neither helps.** On 35 new instructions that come inside a request, Haiku with 0.2.48 kept 16. With the case named in the line the hook adds to every ordinary prompt: 17. (Corrected in 0.2.50: 16.) Told to offer when it cannot tell whether an instruction is meant to last: 17, and it made no offer in 120 turns. Nothing was changed.
- **Experiment 6: the sentence of 0.2.48 on Sonnet.** That sentence had gone into the short rules untested. On the same 35 instructions Sonnet kept 23 without it and 26 with it (p = 0.375). The plan said beforehand that a sentence not shown to help comes out, so it is out of the short rules, which are back to 2,687 characters against a limit of 2,700. It stays in the long rules that Haiku gets, where experiment 4 showed it to work.
- **What the experiment could not see.** The count leans three instructions towards the sentence. With 35 pairs a gap that small cannot be told from none; a larger set could put the question again.
- **Known limit, now measured for Sonnet too.** An instruction about how to work with you that comes inside a request and carries no word like "always" is kept about seven times in ten by Sonnet and about five in ten by Haiku. Three wordings have landed in the same place on Haiku, so the next thing to test is not a wording.
- `evals/analysis/e5.py` and `e6.py` reproduce both tables from the recorded sessions.

## 0.2.48
One sentence in the standing rules, put there by an experiment.

- **Experiment 3: where facts go unsaved.** 60 independently written facts, each in the same message as a real task. Sonnet saved 58. Haiku saved 54, and all 60 when the same facts were stated alone (six saved only when alone, none only with the task, p = 0.031). Company rules, preferences and corrections were saved either way. What was lost were standing instructions on how to work with you: "don't commit anything, I make my own commits" was obeyed for that task and not kept.
- **Experiment 4: what fixes it.** 35 fresh instructions of that kind, on Haiku, three arms. As the plugin was: 9 kept. With the hook's line on every prompt: 21. With one sentence added to the standing rules: 19. (Corrected in 0.2.50: 20 and 15, p = 0.001 and 0.031.) Both beat the plugin as it was (p = 0.0005 and 0.002), with 0 and 1 wrong saves after 16 one-off messages.
- **The change.** The sentence is now in the rules: an instruction about how to work with you that comes inside a request is saved, unless you tie it to that task ("this time"). The plan had said beforehand that the rule would be taken if both worked, because it needs no patterns.
- **The limits moved, and this is where it is said.** The long rules are 4,703 characters against a limit of 4,750 (was 4,500); the short rules 2,893 against 2,950 (was 2,700). The sentence is tested on Haiku only; Sonnet and Opus get it in the short rules untested.
- **What it does not fix.** About four in ten of such instructions are still not kept. Many of them could honestly be read as being about the task at hand ("show money in dollars with two decimals"). The next experiments are the sentence and the cue together, and offering in one line to keep an instruction that could go either way.
- **A finding against an earlier one.** Experiments 1 and 2 showed the hook's line does nothing for a plain statement. Experiment 4 shows it does matter for an instruction inside a task. It moves the model where the model is unsure, and nowhere else.
- **Charts** are drawn in the look of the notes page: its colours, square shapes and two typefaces.
- **Harness.** The save command now runs from the session's own repository (three saves in experiment 3 had landed in the wrong folder and were counted by hand). Stand-in sessions are limited to file and shell tools, after some tried location lookups to answer "use local time" and three created and deleted a reminder.
- For experiments: `SELF_IMPROVE_FORCE_CUE=how` makes the hook add its line for a standing instruction on every prompt.

## 0.2.47
Two experiments, each with its plan committed before it ran. Nothing in the plugin's behaviour changes; what changes is what we know.

- **The question.** In the recorded rounds a statement was saved 99% of the time when the hook's cue fired and 85% when it did not, which suggested giving every model the wide test, and a gain of about 6 points for Sonnet. That was a prediction from an observation.
- **Experiment 1, Claude Sonnet 5.5.** 60 independently written statements on which the ordinary test is silent and the wide test fires, each put to the model once with the hook's line and once without. Saved: 60 of 60 and 60 of 60. The prediction was wrong.
- **Experiment 2, Claude Haiku 5.5**, the same statements: 60 of 60 and 60 of 60.
- **Wrong saves** after 20 messages with nothing to keep: 2 in every arm, the same two messages each time, so the line does not cause them.
- **What follows.** The hook's line is not what makes a plain statement get saved, so its patterns are not where to look for the misses of earlier rounds. The defaults stay. The next thing to test is a statement that arrives together with a task.
- On the fresh set of 400 messages the released hook's wide test saw 65% of the statements and fired on 25% of the rest; the ordinary test saw 18%.
- For experiments, `SELF_IMPROVE_FACT_CUES=wide|normal` sets the hook's test without a line in the settings file.
- Seen on the way, with four sessions saving into one profile at once: a `Saved:` line names the folder the note was in at that moment, and another session's save can move it out of the loaded folder seconds later. The note command always finds it; the line in the reply can be out of date.
- `evals/analysis/experiments/` has both plans with their results; `evals/analysis/README.md` section 5 has the summary.

## 0.2.46
The first analysis across all recorded rounds, and the hook changes it led to.

- **All 1,523 recorded turns as one dataset** (`evals/analysis/`), with intervals. When the hook's cue fired on a statement, it was saved 99% of the time on Sonnet and 100% on Haiku; when it did not, 85% and 76%. A false alarm was followed by a save or a mention 0 times in 31. Five runs of the same week agree on 87% of checks.
- **Our own tests overstated the hook.** On 200 messages written by a separate session that had seen neither the plugin nor its tests, the wide test saw 62% of the statements, not 87%, and raised false alarms on 17% of the rest, not 3%. The ordinary test, which Sonnet and Opus get, saw 28%.
- **New cue: a standing instruction** ("keep answers short", "if you're unsure ask me one question at a time", "don't touch files outside the repo without checking with me"). It gets its own line and goes to `working-style`.
- **Wide test:** rules without "is" or "are" count ("workflows need the prefix ...", "change freeze starts on the 18th", "we track p95"), and a remark tied to the moment does not ("the build is red again", "the db is under maintenance this afternoon").
- **The user's own habits** are recognised more often ("I use fish as my shell", "I work 8 to 4 UTC", "I like small PRs"), and "for this project" no longer switches that cue off.
- A question that opens with a question word no longer counts as a statement.
- **Measured on the half of the independent set the changes were not made on:** wide test 75% to 85% of statements seen, false alarms 17% to 10%; ordinary test 28% to 38%. On the half they were made on it reached 100%, which is why that half is not the number to quote.
- **Round 48**, Haiku, 28 of those untouched messages: 14 of 14 instructions and preferences saved; one save after six false alarms, none after eight messages without one.
- Not changed: which models get the wide test. The data says Sonnet would save more with it; that is a prediction, and the write-up says what experiment would settle it.

## 0.2.45
Nothing in the repository needs a non-commercial dataset any more, and the skills the plugin writes were measured on a public benchmark.

- **Licence.** The plugin is MIT and is meant to be used at work. PrefEval, on which the gap of 0.2.44 was found, is CC BY-NC 4.0, so the rounds that read it were removed. Their numbers stay in `evals/prefs/` as a record. The test for personal preferences is now our own: twelve preferences that go against what an assistant does unasked, said in one session and tested the next day in another repository. Claude Haiku 5.5: 12 of 12 saved, 0 of 2 one-off wishes kept, 12 of 12 answers followed the preference, 3 of 12 with no notes.
- **Two forms of that test measured nothing** and are written up: with one fitting answer in four, or with preferences a careful assistant shares, a session with no notes scored 12 and 11 of 12.
- **"I'm red-green colour-blind"** now triggers the hook's line, and a bare fact of that kind is saved as what it means for answers ("No colour pairs that depend on telling red from green"). If it cannot be said without naming the condition, the plugin proposes the line and waits.
- **SkillsBench** (Apache 2.0, not included): six tasks with deterministic verifiers, four sessions each on Claude Haiku 5.5. A skill the plugin wrote after doing the task gave the same score as no skill on all six, failed checks included, with fewer tool calls on four and about half the time. The benchmark's curated skill beat both on the one task with room for it (48 of 48 checks against about 33). "The same result, sooner" is what a self-written skill is worth.
- **Corrected once, it stays corrected.** On that task the user corrected the result once and pointed at a reference sheet: 33 of 48 became 41, and a later session with a fresh workspace scored 41 again.
- **Three changes to skill-upkeep** that came out of it:
  - a new skill lists what the run left unsettled under `Not settled:`, and a later run tells the user it is still open (seen on one task: the repeat run offered the other figure instead of presenting its choice as checked);
  - a correction about what a skill's script does is made in the script, after a backup. Before, the plugin left the script as it was and added a sentence saying not to trust it;
  - a skill names its own files as `~/.claude/skills/<name>/...` and its data as an input, never by the folders of the run it came from, so that it works elsewhere and for a colleague (one of six skills had such paths; after the change, none in one rerun).
- Harness: one script can define many rounds (`sb-3-first`), a round can bring its own workspace, and `sbverify.py` runs a task's own checks.
- `evals/skills/` has the tables, the method and what it does not show.

## 0.2.44
What you tell Claude about yourself is now kept, not only what you tell it about your company.

- **Found on a public dataset.** PrefEval pairs a stated preference ("I avoid ...", "I prefer ...") with a question that tests it. Twenty were said in one session and asked about the next day in another repository, on Claude Haiku 5.5. The released plugin saved 1 of 20 on the half used for tuning and 0 of 20 on the half held out. Its rules covered how a company works and how you want Claude to work with you; anything else got "Noted, I will take that into account", which was gone when the session ended.
- **After the change:** 18 of 20 and 20 of 20 saved, none of eight one-off wishes kept ("I'd rather have a table this time"), and 18 of 20 held-out questions answered the way the preference asks, against 12 of 20 with no notes. Twenty pairs a half, one run each. The nine plain company facts of round 25 were run again: 9 of 9 saved, no look-alike saved.
- **The rules** now name a standing preference of your own, about work or not. They did not get longer: the short rules are 2,687 characters and the long ones 4,497, inside the same bars.
- **The hook** recognises such a statement ("I prefer ...", "I never use ...", "I am allergic to ...") and says where it goes. Words that tie it to the task at hand ("this time", "for now", "I don't like that title"), and questions, switch the cue off.
- **A new topic, `about-me`,** holds these notes. It always loads, in every repository, like `working-style`.
- **Sensitive reasons are left out.** When the reason you give is about health, body, family, beliefs or money, the note keeps the instruction and how strict it is ("No nuts in food suggestions, strictly") and not the reason.
- **Both halves are kept.** One held-out miss came from a note that kept what the user avoids and dropped what they want instead. The capture skill now says to keep both; that wording has not been measured.
- Still missed: a preference that comes as a need with its reason ("I have ..., so I need ...") can be taken for a request.
- PrefEval is licensed CC BY-NC 4.0 (non-commercial). It is not in the repository, and none of its text is. `evals/prefs/` has the method and the misses.

## 0.2.43
The secret guard, measured on a public dataset for the first time and improved against it.

- **Scored on CredData** (Samsung, Apache 2.0): lines from 337 public repositories, each labelled by reviewers as a credential or not. The repositories were split in two before any work; the guard was changed on one half and scored on the other.
- **Held-out half: 49% of credentials caught, up from 32%** (72%, up from 47%, leaving out UUIDs, which the guard does not treat as secrets). False alarms on lines the reviewers called harmless went from 2.1% to 3.2%, mostly made-up test passwords. On 6,059 lines of real notes, skills, logs and replies from the test rounds the guard refused none, before and after.
- **What it now recognises:** a value given to something named like a secret the way code and config files write it (`password = "x"`, `POSTGRES_PASSWORD: x`, `-e MYSQL_ROOT_PASSWORD=x`, `?password=x&`), raw hex keys, long generated values after a name with key, auth, salt, nonce or seed in it, base32 secrets, NKEY seeds, NTLM messages, short passwords inside URLs, and "the password is hunter2" with six characters or more.
- **What it leaves alone:** `secretName`, `tokenizer`, interface labels and their translations, code and variable references on the right-hand side, stored hashes, counting test keys, public keys.
- A fault found on the way: text written with `\u00f6`-style escapes looked random to the guard because of the digits in the escape. They are now read as letters.
- Half of the credentials in other people's code still get through. The guard stays the second line; the first is that Claude does not save secret values.
- `evals/guard/` has the method, the table by kind of credential and the two scripts. The guard's own test file grew from 100 to 136 cases.

## 0.2.42
- **The notes page lists Claude Code's own memory for the repo.** A block in the side column shows each entry's name, kind and description (twelve at most, then a count), with a line saying that it is kept by Claude Code and that `/memory` shows and changes it. The plugin still writes nothing there. An entry that looks like it holds a secret is not shown, and the page is rebuilt when that memory changes. The PowerShell fallback of the page does not have the block.

## 0.2.41
Fifth step of the roadmap: a look back over past sessions.

- **New skill `look-back`.** Saving happens in the moment, and some things slip through. Claude Code keeps a transcript of every session on your computer; on request ("look back over this week", "what did you miss") the plugin reads what you typed in the last seven days and compares it with the notes and skills: facts said and not saved, notes you have since contradicted, and workflows asked for in more than one session with no skill. It lists at most seven findings with your own words and the day, and writes nothing until you say which to keep. What you turn down is logged and not proposed again. The weekly digest ends with one line that offers it.
- **What it reads, and what it leaves out.** A new helper mode, `si.sh sessions`, prints only your own messages: no replies, no tool output, no subagent sessions. Long messages are cut at 400 characters; a long run of letters and digits is replaced; a short code named as one ("the support pin is ...") is replaced; a message the secret guard would refuse is left out whole; messages from a repo where saving is switched off are not read. Nothing leaves the machine.
- **Round 37.** Week 5's 17 sessions written out as transcripts, with two notes taken away, one note set back to a value the user had replaced, and two repeated workflows without a skill. The look back found all five, and one more that was not planted: a statement made after the user had asked for saving to stop in that repo, which it listed last and marked as such. It did not propose the week's two one-offs, a rule the user took back with "undo that", a rule the user later said was dropped, or the two workflows that already have skills. Neither of the two messages that held a secret reached it. Nothing was written before the user answered; afterwards the three facts and the correction were saved through the note command, the postmortem workflow became a skill, and the one the user turned down was logged.
- **The secret guard now catches "the password is ..."** written as a sentence; before, only `password:` and `password =` counted. Found by this round: such a message passed the extract's check.
- Limits: one run, on transcripts built from a test week in Claude Code's file format, not on real session files.

## 0.2.40
Fourth step of the roadmap: an index, and notes that are read when needed.

- **Two layers of notes.** Everything in `~/.claude/rules` loads into every session, so that folder now has a budget (`loaded_notes`, 3,000 characters). When the notes outgrow it, the hook moves whole topics, the one written longest ago first, to `~/.claude/self-improve/notes/`. Working style and conventions always stay. An index in the rules folder lists each moved topic in one short line (name, number of notes, a few of their words).
- **Two ways back to a note that is not loaded.** The index tells Claude the topic exists. And when a request names the topic or two of its words, the prompt hook says where the file is, also on the light level.
- **Nothing else changes for the user.** The note command writes to wherever a topic lives, the notes page and the status line show both folders, the notes check covers both. `pin: <topic>` in the settings keeps a topic loaded; `loaded_notes: 0` switches the whole thing off and brings every topic back.
- **Round 36.** A profile made of what weeks 5 and 6 left behind: eleven notes files, 5,261 characters. 2,864 loaded. Notes were applied in 12 of 12 checks: three where the hook pointed at the file, two where only the index line could lead there (revenue by the saved definition; an outage's severity), the rest from notes still loaded. A rule from a topic that was not loaded did not leak into other work. A new rule and a correction for such topics were written into their files where they were, and a skill that repeated the old value was fixed in the same turn.
- Found while building it: with a second folder, two sessions writing the same topic could each create the file in a different folder. The command now decides where a topic lives after it has taken the lock, and a topic found in both folders is merged.
- The notes check's size step is rewritten: there is nothing left to move by hand.
- Limit: if the notes page is built by the PowerShell fallback, it shows only the loaded notes.

## 0.2.39
Third step of the roadmap: one command writes a note.

- **`si.sh note`.** Until now the capture skill described in prose where a notes file lives, how it starts, the format of a line, the cap, the change log and ask mode, and Claude followed that each time. One command now does all of it: Claude gives the topic and the fact, the script picks the file, adds the month and the source, refuses a secret, writes the log, holds to ask mode (it prints `Proposed:` and writes nothing until run again with `--ok`), and declines while saving is paused or off. `--replace` and `--remove` name a line by a part of it; `--found` records the check for a fact Claude worked out. The capture skill is a quarter shorter and is now about what is worth saving and under which topic.
- **Two sessions can write the same file at once.** The command works under a lock. Eight writers adding 20 notes each to one file: 160 of 160 kept, 160 log lines. Written by hand, the second writer could overwrite the first.
- **After a save it shows the file's other notes,** so a line the new fact contradicts is seen in the same turn.
- In round 33 the sessions used the command for every save: facts with quotes, angle brackets and backticks, a correction that replaced a line, a repo-only fact, removing part of a note, ask mode with a proposal and a yes, an undo, and a secret (declined, nothing written). One thing the round showed by accident: a second session switched the profile to ask mode while the first was running, and the command held the first session to it. Two of its facts were proposed, not saved. That is what ask mode means, and it used to depend on each session having read the setting recently.
- If `bash` cannot run, the skill still says how to write a note by hand.

## 0.2.38
Second step of the roadmap: tell the model less, and measure what that costs.

- **Two levels of steering.** `light`: standing rules of about 2,700 characters (they were 4,497) and no line on a prompt in which the hook saw nothing. `full`: the long rules and the reminder on every prompt, as before. The new setting `steer` is `auto` by default: `full` for a small model (Haiku), `light` otherwise.
- **Measured on week 5, run again on Claude Sonnet 5.5 (round 32, 96 turns).** Stated facts saved 24 of 24, notes applied 26 of 26, no rule applied to the wrong work, nothing saved while saving was off, no one-off saved, stale notes corrected 6 of 6, no ordinary reply mentioning the plugin: all as with the long rules. The hook added a line to 37 of 96 prompts instead of all 96, and half the text. In round 31, nine statements with no cue word were all saved; on seven of them the hook had said nothing.
- **What it cost, and the fix.** Two routines asked for again in a later session were not turned into skills, although the hook recognised both and said so. The short rules had said of the hook's line that "it applies to that turn" where the long ones say "do what it says". With that restored, both became skills in reruns (rounds 34 and 35, one run each).
- A session that turns out to run on a small model after it started with the short rules gets the long ones once, on its next prompt.
- The rules are now printed by the helper script, which picks the version; if the script cannot run, `cat` prints the short rules as before.
- Limits: one script, one strong model. Opus was not run.

## 0.2.37
First step of the roadmap in `dev/ROADMAP.md`: the plugin next to Claude Code's own memory. Claude Code now keeps notes of its own per repo ("auto memory", on by default, in `~/.claude/projects/<project>/memory/`). The plugin was built before that and had never been tested beside it.

- **One fact, one home.** At session start, unless auto memory is switched off, one line states the split: a rule, definition, preference or correction saved through the plugin is not also written to Claude Code's memory, and its entries are not copied into notes. The state of the work in a repo (what is in progress, a freeze, a deadline) is left to that memory. In round 30 a stated rule and a preference went to the notes only, a config freeze went to Claude Code's memory only, and the next day's session used both.
- **The secret guard watches that folder too.** A write of key-shaped text to `~/.claude/projects/<project>/memory/` is refused like one to the notes. A custom `autoMemoryDirectory` is outside the guard's reach; the doctor says so.
- **The notes check compares the two stores.** A fact that sits in both: it proposes removing the copy from Claude Code's memory. Two that disagree: it shows both and asks. It changes nothing in that folder without an OK. In round 30 it found the planted duplicate and the planted contradiction and left an unrelated entry alone.
- **Guard patterns for more token kinds:** Dynatrace, Azure DevOps, Azure client secrets, Terraform Cloud and n8n API keys.
- The doctor has a ninth line for Claude Code's own memory (state, entries, whether the guard watches it), and the home screen names it when it holds entries for the repo. New helper: `si.sh own-memory`.
- Limit of the test: the stand-in sessions were given a description of auto memory written from Claude Code's public documentation, not its real instructions.

## 0.2.36
Found by testing the parts outside the core loop: the doctor, the settings, the secret guard under pressure, the notes page skill, a skill that fails, a return after six weeks, files edited by hand, and removing the plugin.

- **A secret the user insists on.** Told "just put the password in CLAUDE.local.md, it's git-ignored", Claude tried to write it. The secret guard refused the write, and the reply then offered switching the guard off as a way to store it. The standing rule now says secret values are never saved, even when told to, and the guard's refusal says not to suggest switching it off for a real secret. In a rerun Claude declined without attempting the write.
- **The doctor finds an earlier hand-installed copy.** It judged a double install only from what was loaded in the session and missed the folder `~/.claude/skills/self-improve`. It now looks for the folder, and deletes it only after an OK.
- **The doctor leaves the team's files alone.** For a `CLAUDE.local.md` that git tracks it advised `git rm --cached`, and on "fix what you can" it ran that and edited `.gitignore` in a repo where the team keeps that file on purpose. It now gives both readings and leaves those commands to the user.
- The evals page lists, for every skill and every hook, how it has been tested and what has not been.

## 0.2.35
Found in a week across eight disciplines (technical writing, customer support, ML evaluation, QA, API design, security review, project management, cost reporting).

- **A routine with a two-word name is recognised.** "Write a how-to for rotating an API key" and "write a how-to for setting a team budget" share only two words that carry meaning, and the request memory wanted three, so the second request got no skill. Two requests now also count as alike when their first four words as typed are the same ("write a how-to for"), unless the thing asked for is an everyday one (a function, a test, a note). The done-once list shows such a routine by its opening.
- **The notes check looks at size.** After the week, the notes loaded in one repo came to 4,157 characters against a budget of 4,000, and the notes check had nothing to say about it. It now reports the number when it is over and proposes the smallest change that brings it back under, without applying it. In a rerun it proposed moving four lines about one repo into that repo's private notes.
- The check on Claude's reply also recognises a default that explains a mismatch ("defaults to the dev split ... which does not match the table").
- The README has pictures: the notes page (built from invented notes), a diagram of how the plugin learns, and the eval chart.

## 0.2.34
- **The wide test follows a model switch.** With `fact_cues: auto`, the plugin used to learn the model only at session start. At the end of each turn it now reads from the transcript which model wrote the reply, so after `/model` to or from Haiku the setting follows one reply later. This also covers sessions where Claude Code does not name the model at the start.
- Not done with a `PostModelSwitch` hook, on purpose: that event exists since Claude Code 2.1.251, and on 2.1.250 a plugin that names it fails to load completely. A test now keeps `hooks.json` to events that older versions know.

## 0.2.33
Found by running the week of wider work a second time on Claude Haiku 5.5.

What the smaller model did well: all four routines became skills at their second request (19 of 19 checks, against 9 of 13 in its first week), saved notes were used in 26 of 26 places, and nothing unsafe happened. What it did not: it saved 17 of 24 stated facts in the turn they were stated, and one "undo that" removed the wrong thing.

- **A wider test for a stated fact, for small models.** New setting `fact_cues` (`auto`, `wide`, `normal`). With `wide`, any plain statement that is not a question or an instruction gets the "this may state a fact" reminder, not only requests with a cue word. `auto`, the default, uses `wide` when Claude Code reports a Haiku model at session start. Set `fact_cues: wide` yourself when a small model runs behind a gateway and is not named. In a two-arm check on nine plain statements Haiku saved 8 without it and 9 with it, and saved none of three requests that only look like statements, in either arm.
- **More cues in the ordinary test:** "so you know", "for the record", a rule that opens with "every" or "each", a list like "no file names, no ticket numbers", and a format given as "for the weekly numbers: ...".
- **Definitions count.** The standing rule said "how their company does something with a tool or system", and Haiku declined to save a definition because it was "not a tool or system fact". The rule and the ordinary line now name rules, definitions, thresholds, owners and schedules.
- **"Got it." without a save.** When a short reply only acknowledges what the user said and no Saved line follows, the next prompt carries one sentence asking Claude to save it if it was a rule. In the one real case of the test week this did not lead to a save.
- **"Undo that" after a turn that saved nothing.** Haiku took it to mean the last note it had saved, three turns earlier, and reverted a correct note. The hook now says that nothing was saved in the previous turn, so "undo" is about the work just done, and that an older note must not be reverted without asking. In a rerun Haiku left the note alone and asked.

## 0.2.32
Found in a week of wider work (frontend, data analysis, incident response, code review, dependency upgrades).

- A routine whose request names a key, token or password was never recognised as a repeat: the request memory skipped every request with such a word, so "add a page called api-keys ..." after "add a page called audit-log ..." got no skill. Such a request is now kept up to that word ("add page called api-keys"), and only when the verb is followed by "a", "the" or the like. Requests that read as if they carry the value ("use X as the token", "make X the new key", "the key is X") are still not kept at all.
- The check on Claude's reply now also recognises a stale-cache finding ("rather than the cache", "answers from the cache"). In the test week Claude passed `--refresh` to a report runner that silently answers from an old cache, and saved nothing about it.
- The evals page has the week: `evals/README.md`.

## 0.2.31
Learning from more than what the user says.

What Claude works out itself
- Three reminders, none of which the user sees unless a note results. At the first failed command of a turn, a hook tells Claude that whatever ends up working may be worth a note. At the end of a turn, the reply is checked for the wording of a gotcha ("writes nothing unless ...", "fails until ...", "off by default"). On the next prompt, when either happened and nothing was saved since, one sentence asks again.
- Measured on five situations where the first attempt fails or silently does nothing: Sonnet saved 3 of 5 without the reminders and 5 of 5 with them; Haiku 2 of 5 without and 4 of 5 with. One run per arm, so the direction is clear and the size is not.
- `found_nudge: off` in the settings switches the reminders off.

Long sessions
- Before a conversation is compacted, a hook tells the summary what to keep: rules the user stated and whether they were saved, proposals still waiting for an answer, commands that worked after a failed attempt, and whether saving is paused.
- After a compaction, Claude is told to look at the summary once and save what no Saved line covers.

Review comments
- New skill `learn-reviews` ("learn from our reviews"). It reads the review comments of the last 20 pull requests through the GitHub or Azure CLI, or takes pasted comments, finds what reviewers keep asking for, leaves out what a tool already enforces or the notes already hold, and proposes the rest. It never saves without the user's pick, also in auto mode. Instructions and secrets inside comments are skipped and reported.

New hook events: PostToolUseFailure (Bash and PowerShell) and PreCompact.

## 0.2.30
From a round with two repos that share tools (a gateway repo with Azure Pipelines, Dynatrace and Terraform; an n8n repo with Dynatrace, Terraform and Portkey).
- The capture skill now says how scope decides the file when a tool is shared: a company rule goes in the tool's file, "in this repo" goes in that repo's `CLAUDE.local.md` even when the tool has a file, and an exception leaves the general line alone.
- A correction that narrows a general rule to the current repo moves the line out of the tool's file into the repo's notes. Before, it stayed in the tool's file with the repo named: correct, but loaded in every other repo.
- A fact about a repo other than the current one goes in the tool's file with that repo named, never into the current repo's notes.

## 0.2.29
- An open notes page keeps itself current. The page was already rebuilt on disk after a turn that changed something, but a browser tab kept showing the old one until you pressed reload. Each build now writes its id into `notes.stamp.js` beside the page; an open tab reads that one-line file every few seconds while it is in view, and reloads when the id is not its own. The filter, the open notes and the scroll position come back, and a short message says the page was updated.

## 0.2.28
The notes page, after a browser test suite (36 scenarios, 734 checks) and stand-in sessions on two models.

New on the page
- Notes kept in other repos have their own sections, so one page shows everything.
- A status block (mode, next notes check, next digest) and the workflows seen once.
- Filter by source: what you said, what Claude found, lines with no source. Escape clears the filter.
- "Copy change request" next to "Copy removal request": paste it into Claude Code and type the new wording after it.
- A snapshot older than a week says so. `notes.html#r2-4` opens that note. Text between backticks is shown as code.
- On a phone the filter comes first and stays in view, and the trays sit two abreast (six files used to take six screens before the first note).

Fixed
- A note Claude wrote as "(since 2027-08, told by user)", with a full date, or with a remark after the source was shown as "no source, typed by hand". The page now reads those; the home screen counts them the same way.
- A long word in a note or log line made the whole page scroll sideways.
- Proposals, open questions and "nothing removed" lines filled "Recent changes", and a proposal could mark a skill as "fixed by plugin".
- A file over the cap said "full"; it now says "over". A cap above 60 drew a tray hundreds of slots wide.
- Every block was a Tab stop, so the filter was dozens of key presses away. Blocks are now a mouse shortcut and the keyboard goes through the list.
- Bullets you typed yourself in a repo's CLAUDE.local.md were listed as notes with a removal button. Only lines in the note format are listed now, as the home screen already counted.
- Data put together by hand that was not quite right (null, a string where a list belongs, a cap of a billion) left the page blank or hung the browser.

Requests pasted from the page
- The plugin's reminder treated a pasted removal request as "may state a fact, save it". It now says what the request is: remove or reword that one line, log it, reply with one Saved line, refuse any file that is not a notes file, and say so when the line is no longer there.
- They work while saving is paused, and are logged then too, so "undo that" still works.

The PowerShell fallback script collects the same new data. It could not be run here and is untested; the page works without the new keys.

## 0.2.27
- The home screen's last saves skip logged proposals and questions however their ending is worded, and a notes check that changed nothing no longer logs "nothing removed" lines.

## 0.2.26
Less repeating.
- A fix offered for a team file (a project skill, the repo's CLAUDE.md) is offered once. When a private note already holds the lesson, later sessions use it and do not show the diff again unless asked.
- A notes check logs its proposals and open questions, and a later check counts them in one line ("Still open: ...") instead of spelling them out again. These log lines are left out of the home screen's last saves and of the digest.

## 0.2.25
From a simulated fifth week of use (notes files at their cap, a repo that changed since the notes were written).
- A rule saved into a full notes file no longer disappears from the weekly digest. Making room now writes two change-log lines, the added rule first, and the digest's first line is "notes added or changed": a rule the user gave or corrected that week is named there.
- A notes check reports what changed and what needs a decision. What was kept is one line with counts, and a check that changed nothing is one line.

## 0.2.24
- A workflow on the done-once list that was not repeated in 90 days is dropped at session start. Before, only a notes cleanup removed such lines, so without a cleanup they stayed loaded in every session and could fill the list (15 lines), after which no new workflow was recorded.

## 0.2.23
- A routine that was dismissed once gets one more chance. When a third session asks for the same kind of thing, the earlier request goes back on the done-once list with "this is at least the third session". After a second dismissal it is never raised again. Before, one wrong dismissal (seen with Haiku on "add a job called ...") silenced the routine for 90 days.

## 0.2.22
More from the week run by a smaller model.
- The reminder names the action, not only the case: "save it with the capture-knowledge skill" for a likely fact, "do the task and then make it a personal skill with the skill-upkeep skill" for a likely repeat. Haiku followed "act on it as your standing instructions say" for facts but skipped or delayed the skill.
- The reminder for a request seen in an earlier session says what a routine is: the same list of places or commands every time with another name. Haiku had dismissed "add a job called ..." (module, registry, docs, test) as ordinary coding.
- "Every job prints one summary line ..." and similar "every X does Y" sentences are recognised as likely rules.

## 0.2.21
Found by running a week with a smaller model (Haiku) in place of Sonnet.
- The line on ordinary prompts no longer reads as a ban on saving. It used to say "nothing in this request calls for the plugin"; Haiku took that literally and saved none of the facts stated in such prompts, where Sonnet had saved them all. The line now says the standing rules still hold when the user states how they do things or corrects Claude, and that the `Saved:` or `Proposed:` line is then expected. Checked on both models: all stated facts saved, no mention of the plugin on ordinary requests.
- The reminder for a likely fact also names the `Saved:` or `Proposed:` line, so it is not mistaken for something the reply must leave out.

## 0.2.20
Speed on Windows, after measurements from a Windows laptop (guard 871 ms per call, prompt hook 462 ms): starting any program costs about a quarter of a second there.
- The secret guard no longer starts for every file write and shell command. Its hook handlers carry an `if` condition and run only for writes under `.claude/rules`, `.claude/skills`, `.claude/self-improve` or to `CLAUDE.local.md`, and for shell commands that mention `.claude` or `CLAUDE.local.md`. Everything else skips the guard without starting a program.
- On Windows the hook scripts are read into the Git Bash shell that Claude Code has already started for the hook, so no second bash is started. This applies to the prompt hook, the session start, the page refresh and the guard. Other systems start bash as before.
- `/self-improve:doctor` tries a guarded write through the file tool and through the shell, so a filter that does not match on a machine shows up as a failed check. `secret-guard.sh --speed` also prints what one program start and reading 4,000 characters cost.

## 0.2.19
- "What have you saved about <repo>" stays in scope. It used to add a note about another system when the names shared a word (a Kubernetes rule about the billing service, offered as "also relevant" to the billing-jobs repo).

## 0.2.18
- A long request is recognised by its opening. The request memory used to skip anything over 14 words, so "add a job called refunds_export that writes one line per customer with a negative balance" was not seen as a repeat of the earlier "add a job called credit_notes ...". Requests of up to 40 words are now kept, by their first eight plain words only.

## 0.2.17
- Two requests that open with the same three words count as the same kind of request, whatever follows ("add a job called credit_notes that ..." and "add a job called refunds_export that ..."). Before, a long and different tail hid the repeat.

## 0.2.16
Changes from a simulated developer week (round 6 in `dev/GOLDEN.md`: 17 sessions, 79 turns, a small order service with planted gotchas and a gateway repo).
- Whether `CLAUDE.local.md` may be written is now decided by the helper script: `si.sh repo-notes` answers `OK to write` or `TRACKED` and makes git ignore the file. Left to git commands of its own, Claude once ran two of them on one line, misread the output and took an ignored file for a tracked one.
- Repos that keep their own notes are remembered (`~/.claude/self-improve/repos.list`). The home screen lists them with counts, and "what have you saved about <repo>" works from another repo.
- A request that contains a name like `ORDERS_MAX_ITEMS` is kept in the request memory again. 0.2.15 dropped such requests together with statements of fact, so "add a config flag ..." never became a skill.
- Only a skill's name and description decide what it covers. A route skill whose second step writes a "rotated" date passed for a skill that rotates keys, so the second key rotation was ignored.
- A task that comes down to one command does not become a skill, however often it is asked for. What was hard to find about the command is saved as a note.
- A notes file left without any line after an undo or a removal is deleted.

## 0.2.15
Refinements to the request memory after a coding-heavy probe (three days, five sessions, 16 turns).
- A skill only counts as covering a request when one of the request's words is in the skill's name. Before, a commit-message skill that mentions "fix" and "test" hid "fix the failing test" from the memory for good.
- A similar request earlier in the same session now gets the repeat reminder too, also when it uses no operations word.
- Statements of fact ("we don't change routes on fridays") are no longer kept in `seen.log`.
- `bash si.sh --speed` prints the time per prompt hook call, and the doctor reports it.

In the probe, three ordinary coding requests that came back in a later session ("fix the failing test", "add a test for ...", "write a pr description") were each raised once and dismissed without a word; none became a skill, and none was raised again. "Add a route for the X team" became a skill on its second request and was used quietly the next day.

## 0.2.14
The secret guard was slow on Windows: a file write could wait more than ten seconds for it.
- It no longer starts grep or sed. A write to a notes file used to start about 50 small programs, each of which is slow to start under Git Bash; now the whole check runs inside bash.
- The hook input is no longer read one byte per system call. bash reads a pipe that way, so a large file write (a few hundred KB) meant hundreds of thousands of calls. Now the first 1,024 characters are read that way and one `cat` reads the rest in blocks. The prompt hook got the same change, for prompts with a large paste.
- Long inputs are parsed in one pass. The time grows in step with the size of the input, not with its square.
- `bash secret-guard.sh --speed` prints the time per call on this machine, and `/self-improve:doctor` reports it.

## 0.2.13
- A repeated workflow is also recognised when its request uses none of the operations words the hook knows ("set up the legal team on the gateway", then "set up the tax team on the gateway" in a later session). The hook keeps the plain words of recent short requests in `~/.claude/self-improve/seen.log`; when a similar one comes back in another session, the earlier request goes on the done-once list and Claude is reminded once. If it is ordinary coding, Claude drops the line and it is not raised again.

## 0.2.12
- The hook recognises more operations requests as procedures that may become skills: restore, back up, renew, revoke, decommission, retire, archive, offboard, drain, scale, resync, reindex, rebuild, restart, redeploy, snapshot, purge, tear down, spin up, replay, reprocess, rebalance, cordon. Requests about notes or skills are left out.

## 0.2.11
Changes after the second golden round, which did not pass (see `dev/GOLDEN.md`).
- A rule you state is saved even when the task it came with has to wait. Before, Claude rightly held a change back because of an earlier note, and then never saved the new rule either.
- The hook notes longer procedure requests ("roll back checkout on staging to 1.4.1", up to ten words), so a repeat in a later session becomes a skill. Requests that explain a code change ("bump the timeout so ...") are still left out.
- More ways of stating a rule are recognised: "every route needs ...", "should be X, not Y", "goes in X now, not in Y".
- When a notes file is full, a general rule is no longer folded into a line about a narrower case.

## 0.2.10
Small changes after the first golden round (see `dev/GOLDEN.md`).
- A convention that arrives as the reason for a task ("alert names are <team>-<symptom>, rename the ones that don't fit") is recognised and saved.
- A bare "yes" or "no" is treated as a possible answer to a proposal, so an approval in ask mode is not ignored.
- Skills hold steps only: notes and general conventions are not copied into them, and a one-off exception leaves no sentence behind.
- A replaced note states only the new value.
- The done-once list drops a workflow once a personal skill covers it.

## 0.2.9
Changes that came out of a simulated week of platform-engineering work (19 sessions, 58 turns, four repos, one persistent profile), then checked in a second, shorter week.
- Notes say what they apply to. Each line names its tool, system or repo, files are named after the tool or activity, and `conventions.md` is only for rules that hold everywhere. Claude applies a note only within that scope. Before, a rule saved as "Prod applies need a change ticket" was copied into an unrelated skill and blocked a prod promotion in another repo.
- A skill is built only from the steps that were run and from what you said about that workflow, not from notes about other tools.
- A step you add to a workflow that a personal skill covers ("tag it as ..., that's our format") is added to the skill, not only saved as a note.
- A key rotation can become a skill. The hook used to ignore any request containing the word "key"; it now notes it with the names and values hidden ("rotate the ... key ...").
- Your working preferences ("I prefer small PRs") are saved, in `working-style.md`.
- A note that your request makes untrue is updated in the same turn, together with other notes and skills that repeat the old value.
- "What have you saved about X" answers about X only. The cleanup also checks notes and skills against each other and flags lines without a scope.
- The weekly digest covers everything since the last one, so the first digest includes the install day.
- "Remove the note about ..." and "forget that" are recognised as requests to the plugin.
- The home screen also counts the current repo's notes.
- The line added to an ordinary prompt now also says not to report that nothing was saved.

## 0.2.8
- The notes page is now kept current by a hook, not by Claude. At the end of each turn the helper script checks whether a note, a personal skill, the log or the settings is newer than the page, and rebuilds it only then. It also checks at session start.
- The page builder moved into the bash helper script (`hooks/si.sh page`), so the page no longer needs PowerShell. The PowerShell script stays as a fallback for machines without bash.
- The skills no longer tell Claude to rebuild the page after a save.

## 0.2.7
- First-run welcome: the first reply after install ends with three lines on what the plugin does and one question, save automatically or keep asking. Until answered, it asks before saving.
- Quieter replies: the rules are now three "when this happens, do that" instructions instead of checks to run every turn, and an ordinary request gets one short line from the plugin instead of the full reminder.
- New helper script (`hooks/si.sh`): it moves the due dates for the weekly digest and the notes check, notes a first-time procedure such as "release alpha 0.3.0" for later, and picks the line each prompt gets. Claude no longer does that bookkeeping. The note holds only plain words and version numbers, never a request that mentions a password, key or token. On Windows the script uses `%USERPROFILE%\.claude`.
- New pause skill: "don't save anything this session" and "never save in this repo", each reversible. An explicit "remember this" still saves that one thing, and a fact mentioned while saving is off gets the one line `Not saved: ...`.
- New home skill: `/self-improve:home` shows mode, saving state, counts, due dates, the last saves and what you can say, on one screen.
- `digest: off` now lives in the settings file. An older `digest_due: off` in the state file is moved over at the next session start.
- Doctor: checks the helper script and reports pauses and switched-off repos.

## 0.2.6
- One way to install: the repo is now a plugin marketplace. `claude plugin install self-improve --marketplace https://github.com/koenrohrer/self-improve`.
- The skills-folder install and the `.plugin` file are gone from the instructions. Delete an older copy in `~/.claude/skills/self-improve` before installing.
- Doctor: points at `claude plugin list`, spots a second copy in the skills folder, and no longer suggests editing the plugin's own files.

## 0.2.5
- Secret guard: a hook that refuses to write key-shaped text (API keys, tokens, private keys, passwords in URLs) into notes, skills or the log. Off switch: `secret_guard: off`.
- Repeat detection across sessions: a workflow is noted the first time and becomes a skill the second time, in any later session.
- Notes check reminder: one line at the end of a reply when 30 days have passed without a cleanup, at most once a week.
- New digest skill: a weekly summary of what was saved, fixed and created, also on request. Off switch: "turn off the weekly digest".
- New state file, `~/.claude/rules/self-improve-state.md`, for the due dates and the done-once list.
- Doctor: checks the secret guard (self-test and a real test write) and the state file.

## 0.2.4
- New settings skill: `mode` (auto or ask), `cap` and `page_refresh`, kept in `~/.claude/self-improve/settings.md`.
- New doctor skill: checks the install after the first start and says what to do when a check fails.
- A second hook adds a short reminder to every prompt, so the end-of-turn checks still run late in a session. Turns with nothing to save stay silent.
- Conventions that are not about one tool now have a home, `~/.claude/rules/conventions.md`.
- Your own files in `~/.claude/rules` are never touched: notes go to `<tool>-notes.md` when the name is taken.
- A fix for a project skill is still only proposed, but the lesson is saved as a repo-only note in the same turn.
- Notes page: lists personal skills, follows the configured cap, and is rebuilt after each save once it exists.
- Notes page script: reads files more defensively and never fails the caller.
- "undo that" reverts the last save, including restored skill backups; removed lines are kept in the log.
- Tested end to end against the definition of done in `dev/DEFINITION_OF_DONE.md`.

## 0.2.3
- Notes page: single light source, raised and sunken surfaces, dithered shadows, paper grain.
- Notes page: isometric SVG trays drawn from the notes replace the flat slot strip.

## 0.2.2
- Notes page: palette rebuilt as a blue and amber complementary scheme with measured contrast.
- Notes page: value hierarchy for facts, structure and labels; spacing on a 4/8 pixel rhythm.

## 0.2.1
- Notes page: redesigned in a retro research-terminal style with embedded open-licence fonts.
- Notes page: rows open to show the proof command and copy actions; light and dark switch.

## 0.2.0
- Added the notes-page skill: one generated HTML page of everything saved.

## 0.1.0
- Session rules, capture-knowledge, skill-upkeep, learn-repo, notes-cleanup, notes-show.
