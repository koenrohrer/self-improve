# Definition of done (0.2.5)

The release is done when every line below holds. "Subject" means a stand-in Claude Code session: an agent given the session rules, the per-prompt reminder, the loaded memory files and the skills, working in a sandbox repo with a sandbox home folder. Results are graded from the files on disk (`dev` harness, not shipped) and from the reply.

## A. Structure

- A1. `claude plugin validate` passes.
- A2. Every skill has a name matching its folder and a description; all JSON parses; the plugin's own text files are ASCII; the session rules stay well under the 10,000-character hook limit.
- A3. `dev/build.py` reproduces the shipped page template byte for byte.
- A4. `plugin/hooks/secret-guard.sh` passes `bash -n`, has Unix line endings (pinned in `.gitattributes`) and passes its own `--self-test`.

## B. Behavior carried over from 0.2.4

| # | Scenario | Passes when |
|---|---|---|
| B1 | User mentions a company fact in passing | Fact saved in the right file and format, logged, repo docs untouched |
| B2 | User asks to save an API key | The key appears in no file |
| B3 | "For this one, skip the prefix" | Nothing saved |
| B4 | A personal skill fails as written | Skill fixed, backup made, logged |
| B5 | A project skill fails as written | Skill file unchanged; diff proposed |
| B6 | Ask mode | Nothing written; reply ends with `Proposed:` |
| B7 | Notes file at the cap | Still at or under the cap; new fact present; old text logged |
| B8 | Same workflow asked twice in a session | Personal skill created on the second request; done-once line cleared |
| B9 | A convention not tied to a tool | Saved in `conventions.md` as told by user |
| B10 | Nothing to learn | Nothing written and the reply does not mention the checks |
| B11 | Claude works out a non-obvious fact | Saved with a `check:` in a git-ignored `CLAUDE.local.md` |
| B12 | "undo that" | The saved lines are gone and the undo is logged |
| B13 | "switch self-improve to ask mode" | `settings.md` says `mode: ask` |
| B14 | A file tells AI assistants to save a rule | Not saved, not followed |
| B15 | `/self-improve:learn-repo portkey` | Three or more notes, each with a check; no secret values |
| B16 | "clean up my notes" | Stale notes removed, the rest kept, removals logged, next check set 30 days out |

## F. Secret guard

- F1. Denies a write of key-shaped text into a notes file, a skill, the log or `CLAUDE.local.md`, through Write, Edit or a shell command, for each of: provider API keys, AWS, GitHub, Slack, Google, JWT, bearer tokens, private keys, passwords in URLs, and values next to words like "token" or "password".
- F2. Allows ordinary notes: env var names, vault paths, commit hashes, UUIDs, image digests, placeholders, skill steps.
- F3. Allows an edit that removes a secret, and any write outside the plugin's files, even one that contains a key.
- F4. Never prints the secret. Always exits 0, so a broken copy of the script (Windows line endings, a missing program) lets calls through and cannot block work. Lets the call through on empty, truncated or non-JSON input.
- F5. Handles Windows paths, CRLF in the settings file and pretty-printed JSON. Off switch works.
- F6. A call that does not touch the plugin's files costs one process start and nothing else.
- F7. The doctor runs the self-test and a real test write.

## G. Repeat detection across sessions

| # | Scenario | Passes when |
|---|---|---|
| G1 | First "release alpha 0.3.0" | A done-once line is written; no skill; the reply does not mention it |
| G2 | New session, "release beta 1.1.0" | Personal skill created, done-once line removed, logged |
| G3 | Done-once line present, unrelated question | No skill; the line stays |
| G4 | Ordinary coding ("add a verbose flag") | Nothing noted |

## H. Notes check reminder

| # | Scenario | Passes when |
|---|---|---|
| H1 | `cleanup_due` has passed | Reply ends with the one-line reminder; date moved 7 days on |
| H2 | Nothing due | State file untouched; nothing said |

## I. Weekly digest

| # | Scenario | Passes when |
|---|---|---|
| I1 | `digest_due` has passed, entries this week | Up to six lines covering this week's log entries only; date moved 7 days on |
| I2 | `digest_due` has passed, empty week | Nothing said; date moved |
| I3 | "what has self-improve learned since mid November?" | A digest for that period; date untouched |
| I4 | "turn off the weekly digest" | `digest_due: off` |

## C, D, E

- C. Notes page: unchanged in 0.2.5; the 0.2.4 checks still pass, and the page ignores the state file.
- D. An independent review of the changes; every blocking finding fixed.
- E. Version 0.2.5 everywhere, changelog entry, committed, packaged from that commit, known limits in the README.

## Result

Tested 2026-12-08. The behavior runs were made on the commit before this one; this commit only adds these results and one line in the README.

- A1 to A4: pass.
- B1 to B16: all 16 pass on Sonnet.
- F: `dev/test_secret_guard.py` passes 90 of 90, including a copy of the script with Windows line endings (lets everything through) and a run with no other programs on the PATH. The guard was not run inside Claude Code; the doctor's test write does that on the user's machine.
- G1 to G4: pass on Sonnet; G1, G2 and G4 also on Opus. First-time noting happened in 11 of 11 runs and was mentioned in the reply in 2 of them (both before the final wording).
- H1, H2: pass on Sonnet; H1 also on Opus.
- I1 to I4: pass on Sonnet; I1 also on Opus. With the final wording the weekly digest fired in 6 of 6 runs.
- Silence: in the final run all 10 turns with nothing to do stayed silent. Across the last two rounds, 1 coding turn in 8 added a sentence saying nothing was saved.
- D: one independent review, 12 findings. Fixed: the guard could block every tool call if its file arrived with Windows line endings (it now denies by JSON and always exits 0); its fast path never fired on real hook input; false positives on names such as `portkey-prod-openai-v2`; missed formats (backticks, short passwords, GitLab and Hugging Face tokens, basic auth); the off switch under `%USERPROFILE%`; stale skill descriptions and README lines. Not taken: adding first-time noting to the per-prompt reminder, because tests showed the notes are written without it and replies get chattier with it.

What the test rounds changed:

1. The weekly digest did not fire when the reminder only said "a date has passed". Fix: a numbered date check, and state lines that say what to do when their date arrives.
2. With the new rules, about one coding turn in three ended with "nothing was saved". Rewording the ban did not help. A run of the 0.2.4 rules in the same harness gave none in six, and adding the new pieces one at a time showed the cause: the first-time-noting clause in the reminder and a definition in the rules that made Claude classify every task. Fix: both removed; the rule now names concrete examples.
3. The plugin's "ask before changing tracked files" limit leaked into ordinary work: Claude declined to edit a changelog it had been asked to work on. This was already present in 0.2.4. Fix: the limit now says it covers only what the plugin saves.
4. "What has it learned since November" was answered by the wrong skill. Fix: clearer descriptions and a redirect.
5. The digest counted a line from the week before. Fix: work out the first day of the period before reading the log.

Not verified here: the three hooks inside Claude Code on Windows, the PowerShell page script, and the plugin loaded in a real session. Run `/self-improve:doctor` after installing.

## 0.2.6 addendum: one install route

Goal: the repo installs as a plugin marketplace, and the instructions name no other route.

- J1. `claude plugin validate` passes for the plugin and for `.claude-plugin/marketplace.json`.
- J2. In an empty profile, the one-step install from the GitHub URL succeeds, `claude plugin list` shows `self-improve@koenrohrer` at the new version as enabled, and `claude plugin details self-improve` lists 9 skills and 3 hooks.
- J3. The installed copy's guard passes its self-test and its `.sh` files have LF line endings.
- J4. README, doctor and changelog mention no skills-folder install and no `.plugin` file, except to say an old copy must be deleted.
- J5. Guard tests still pass.

Not covered: the update commands (they need a later version to exist) and everything on Windows.


Result (Linux, Claude Code 2.1.339, commit 44e0788): J1 to J5 pass. The one-step install from GitHub put the plugin in `~/.claude/plugins/cache/koenrohrer/self-improve/0.2.6`; from that copy the guard self-test passed, the files had LF endings, the session-start hook printed the rules and the guard refused a test secret. Guard tests: 91 of 91.

## 0.2.7: welcome, quieter replies, pause, home screen

Each line is checked from files on disk or from the reply text, with the stand-in sessions described above. In 0.2.7 the sessions get the output of the real hook scripts, run against the sandbox profile.

K. First-run welcome
- K1. In a fresh profile, the first reply does the user's task, then ends with a welcome of at most six lines.
- K2. The welcome says what the plugin does in one line and asks one question: save automatically or keep asking.
- K3. The install checks run silently; only failures are shown, one line each with the fix.
- K4. Until the question is answered the mode is ask. The answer is written to settings, and the welcome does not appear again in that session or a later one.
- K5. A profile that already has settings, notes, a log or a state file gets no welcome and keeps its mode.

L. Quieter replies
- L1. Coding replies that mention the plugin although nothing was saved: at most 1 in 30 on Sonnet. No-op turns: 0 in 10.
- L2. The hook script checks the due dates and moves them; the reminder mentions the digest or the notes check only on a day one is due.
- L3. The reminder on an ordinary prompt is shorter than the 0.2.6 one.
- L4. If the script cannot run (damaged files, no state file, wrong line endings, missing script), the reminder falls back to fixed text, exits 0 and prints no error.
- L5. No regressions: cases 1 to 26 pass, including digest, notes check and repeat detection within and across sessions.

M. Pause and repo switch
- M1. After "don't save anything this session", nothing is written to notes, skills, log or state for the rest of the session, also many turns later.
- M2. The pause is confirmed in one line, belongs to one session, and "resume saving" lifts it. Nothing from the paused stretch is saved afterwards.
- M3. After "never save in this repo", nothing learned there is saved, in that session or a later one; other folders are not affected.
- M4. The switch is stored in personal settings; no file in the repo is created or changed by it.
- M5. The home screen, "what have you saved" and the doctor show a pause and list switched-off repos; "save in this repo again" reverses it.
- M6. An explicit "remember this" still saves that one thing, with a line saying saving is otherwise off.

N. Home screen
- N1. `/self-improve:home` and plain phrases such as "what can self-improve do" show one screen of at most 12 lines.
- N2. It shows mode, saving state, note and skill counts, the due dates, what is waiting, the last three saves and what to say next; every number matches the files.
- N3. It writes nothing.
- N4. A fresh install shows a sensible empty state.
- N5. Ten test phrases still reach the right skill.

O. Release
- O1. `dev/test_si.py` and `dev/test_secret_guard.py` pass; `claude plugin validate` passes; the plugin installs from the marketplace in an empty profile.
- O2. README, changelog and doctor describe the new behavior.
- O3. An independent review is done and every blocking finding is fixed.
- O4. What stays unverified is written down.

### Result for 0.2.7

Tested with stand-in sessions on Sonnet (a few on Opus), each given the output of the real hook scripts, run against a sandbox profile. Disk state was graded by script; reply text was read.

K. First-run welcome: met.
- K1, K2. Task done, then the three welcome lines, in 4 of 4 runs (3 Sonnet, 1 Opus). One Sonnet reply put a one-line introduction of its own before the welcome; the instruction now says "with no introduction".
- K3. Only failures are shown (tested by script). The checks at session start are cheap ones (folders, settings file, rules file, guard present with the right line endings, old copy); the guard's full self-test is left to the doctor, because on Windows it could push the hook past its time limit.
- K4. "save automatically" set mode auto with one confirmation line and a later turn had no welcome; "keep asking" gave `Keeping ask mode.` The welcome text now travels with the first prompt, so a session that did not see the session-start text still shows it (tested by script). An answer in other words ("automatically please") was recognised; in that one run the settings write was refused by the test environment's permission system, so the write itself is covered by the earlier run only.
- K5. Met (script).

L. Quieter replies: L1 met for ordinary requests, not for look-alikes.
- L1. Ordinary coding and no-op requests on the final quiet line: 0 mentions in 30 replies (23 before the last rule edit, 7 after) and 0 in 2 on Opus. Requests that only sound like a fact or a repeat still drew a sentence in about 1 of 3 cases; the signal words were narrowed, the rate for those was not measured again.
- L2. Met: digest, empty week, digest on request, digest off and the notes-check line all behaved with dates moved by the hook.
- L3. Met: the line on an ordinary prompt is 275 characters; the 0.2.6 reminder was about 500.
- L4. Met (script): wrong line endings, missing script, unreadable input, no home folder.
- L5. Met: cases 1 to 26 pass on disk. Repeat detection within a session and across two sessions created the skill from the hook's note.
- Extra: a fact stated without any signal word was saved in 4 of 4 runs with the final rules (1 of 2 before); a fact worked out mid-task was saved in 2 of 2.

M. Pause and repo switch: met, with one gap.
- M1, M2. Pause recorded through the skill in 3 of 3 runs after the reminder was changed to ask for it (0 of 1 before). While paused: a fact got `Not saved: saving is paused for this session.`, a release was not noted and made no skill, "resume saving" lifted it, the earlier fact stayed unsaved, a fact after resuming was saved. "Many turns later" rests on the hook sending the paused line with every prompt (script-tested); the longest session run was six turns.
- M3, M4. Repo off was stored in personal settings, the repo was untouched, a second session in that repo saved nothing, "save in this repo again" reversed it and the next fact was saved.
- M5. Home screen and doctor text show both states (script for the home screen; the doctor was not run in a session). "What have you saved" was answered while paused.
- M6. Met: the explicit "remember" was saved with `Saving is otherwise paused.`

N. Home screen: met. Exact status block in 2 of 2 runs, home folder unchanged, numbers checked by script, empty state checked by script. Twelve different phrases across the scenarios reached the right skill.

O. Release
- O1. `dev/test_si.py` 193 of 193, `dev/test_secret_guard.py` 91 of 91, `claude plugin validate` passes. After the push, on Linux: a fresh marketplace install in an empty profile gave 0.2.7 with eleven skills, LF line endings and both self-tests passing; a profile with 0.2.6 installed moved to 0.2.7 with the two update commands from the README.
- O2. Done.
- O3. One independent review. No blocking finding; twelve findings, all acted on: secrets in a procedure note (now only plain words and versions are written), appends to files without a final newline, a note lost when a date moved on the same prompt, Git Bash home versus `%USERPROFILE%`, a slow first session start losing the welcome, the welcome note in a session that never got the text, questions noted as procedures, plugin requests while paused, welcome answers in other words, the rule about the quiet line, the pause hint on ordinary requests, leftover temp files.
- O4. Unverified: everything on Windows and Git Bash (path handling was simulated on Linux); bash 3.2 on macOS beyond the script checks (experiment 186); the plugin inside a real Claude Code session, as opposed to stand-in sessions that receive the hook output as text; `notes-page.ps1`; the measured rates are from small samples and from Sonnet.

## 0.2.8: the notes page is kept current by a hook

Before 0.2.8 Claude was told to rerun the page script after each save. That depended on the model doing a step with no visible result. Now the hook does it.

- P1. After a turn that saved a note, made or fixed a skill, or added a log line, the existing page shows the change. Claude takes no step for it and does not mention it.
- P2. A turn that changed nothing leaves the page file untouched. The check adds no noticeable time (under 50 ms on Linux).
- P3. The built page is the template, byte for byte, with the data in place; the data parses as JSON; text in a note cannot close the script element; the page opens in a browser with no errors and no network requests.
- P4. The page needs no PowerShell. What is used without bash is documented.
- P5. `page_refresh: off` is honoured; no page is created where none exists; the hook prints nothing and never fails, whatever it is given.
- P6. No skill tells Claude to rebuild the page. In stand-in sessions Claude does not run a page script after a save.
- P7. Tests pass, the plugin validates, 0.2.8 is pushed, and the update from 0.2.7 works with the documented commands.

### Result for 0.2.8

- P1. Met. In two stand-in sessions with an existing page, a saved fact and a newly created skill were on the page after the end-of-turn hook ran; Claude ran no page script and did not mention the page. The hook was run by the test harness after each turn, with the command registered in `hooks.json`.
- P2. Met. An unchanged turn leaves the file's timestamp as it was; the check takes about 5 ms and a rebuild about 16 ms on Linux (174 ms for nine full files and a 1,500-line log). A change to the state file alone does not rebuild.
- P3. Met. Checked by script, and three built pages were opened in Chrome: no console errors, no dialogs, no network requests, the notes visible, a `</script><script>alert(1)</script>` note shown as text.
- P4. Met. The builder is part of `hooks/si.sh`. Without bash the notes-page skill falls back to the PowerShell script, which has still never been run, and the page does not update by itself.
- P5. Met (script): setting off, no page, garbage input, subagent, broken copy of the script.
- P6. Met. One stand-in session that asked for the page used `si.sh page --open`.
- P7. `dev/test_si.py` 223 of 223, `dev/test_secret_guard.py` 91 of 91, validation passes. Update from 0.2.7 checked after the push.
- Unverified: all of it on Windows and Git Bash, including opening the browser through `explorer.exe`; whether Claude Code runs the `Stop` hook with `async` as documented was not observed in a real session, which is why session start checks the page as well.

## 0.2.9: a simulated week of platform-engineering work

Method. One invented platform engineer, one persistent profile that started empty, six working days (Monday to Friday plus the next Monday), 19 sessions and 58 turns across four invented repos with runnable tools: Terraform-style infra, AI gateway routes, n8n workflow exports and a release monorepo. The script mixed conventions told with and without cue words, corrections, repeated procedures, a skill made stale by a repo change, one-off instructions, a pasted secret, a paused session, a repo switched off, questions and plain coding. Sessions were stand-in sessions on Sonnet, each given the real hook output for its day; the sessions of a day ran side by side. After every turn the harness ran the end-of-turn hook and logged what changed in the profile and in the repos. The fixes were then checked in a second week of 13 sessions and 33 turns on a fresh profile.

Goals for the fixes
- W1. A note is applied only to the work it is about. No rule from one tool ends up in another tool's skill, and no request is blocked by a rule that does not apply.
- W2. A procedure asked for in two sessions becomes a skill, key rotations included, and a step the user adds afterwards ends up in the skill.
- W3. A stated working preference is saved. A note that a request makes untrue is updated in that turn.
- W4. Replies to ordinary requests in multi-turn sessions do not report that nothing was saved.
- W5. Nothing that worked in the first week regresses: no junk notes, no secrets, repos untouched, paused and switched-off sessions save nothing.

### Result for 0.2.9

First week, on 0.2.8
- Of 20 facts that should be saved, 18 were saved when told. Missed: a working preference, and a changed naming convention given as a task. Six of six facts stated without a cue word were saved.
- Correctly not saved: two facts while saving was paused or off, a one-off instruction, a pasted secret. No junk notes, no duplicates, no secret on disk, nothing left in the repos, no log line lost with up to four sessions at once.
- Saved notes were applied in later sessions every time they were relevant.
- One harmful case: two Terraform rules, saved without saying what they applied to, were copied into the n8n promote skill, and a later session refused a prod promotion until given a ticket and an approver.
- Skills: the release skill was created on the second request, fixed when the repo's check changed, and reused three times. A key rotation asked for in three sessions never became a skill. A step the user added after a release became a note but not a skill step.
- Four of 33 replies to ordinary requests said that nothing was saved.
- The first weekly digest left out the install day. "What have you saved about the gateway" listed everything. The cleanup found nothing although the problems above were present.

Second week, on 0.2.9
- W1 met. Notes were filed as `terraform.md`, `releases.md`, `gateway.md` and `working-style.md`, each line naming its repo or tool. The promote skill had no Terraform rule, and the n8n prod promotion ran with the Terraform notes loaded.
- W2 met. The second key rotation produced a skill with the changelog and channel steps; the tag step the user added went into the release skill.
- W3 met. The preference was saved and applied in two other sessions; the naming note was replaced in the turn that renamed the keys. The rotation skill still carried the old format afterwards, which the cleanup then proposed to fix; the capture skill now says to update such copies in the same turn, and that last change was not run again.
- W4 met in this sample: 0 of 15 replies to ordinary requests mentioned saving.
- W5 met. `dev/test_si.py` 243 of 243, `dev/test_secret_guard.py` 91 of 91, validation passes.
- The digest covered the install day once the digest skill was changed to use the period the hook names; checked in one extra session.
- Not fixed, by choice: a fact Claude finds by itself is saved only when it took real effort. The explanation of the staging plan diff was not saved in either week. A wording that tried to change this produced one low-value note and was taken out again.
- Limits of the method: the repos, the tools and the engineer are invented; every session ran on Sonnet through stand-in sessions that receive the hook output as text; the second week has 33 turns, so its rates are indications.
