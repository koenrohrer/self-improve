{{intro}}

[288]
- A "no" that you add while you refuse or allow something is heard.
[end]
[289]
- Only what you said yourself counts as your answer. 0.2.135 said so already, and it was not true yet.
[end]
[294]
- A "no" counts however long the message before it was.
[end]
[290]
- A password in round brackets is no longer saved, and a secret you take out of a note leaves the plugin's copies too.
[end]
[293]
- A key behind a path with "id" in it is no longer let through.
[end]
[291]
- When the check for secrets gives no answer, Claude cannot edit your notes files.
[end]
[292]
- On Windows a request waits less, a long paste is read as far as elsewhere, and one more way to save a secret is closed.
[end]
[298]
- Trying a new skill never copies your `~/.claude` folder any more.
[end]
[287]
- For developers: on Windows without Git Bash another app needs one file, as elsewhere.
[end]

[288]
### When the plugin asks before saving: what you say while allowing or refusing something is heard
- **What was wrong.** When Claude Code asks about a command, a file change or a plan, you can add words to your answer. The check did not read them, so an earlier "yes" still passed after "no, leave them alone".
- **Now** a no in such words keeps the line, and so does any refusal you give a reason for. A yes in them alone allows nothing.
- **When in doubt the line stays,** also when you refused something else: Claude asks about the line again.
- **The evidence.** Experiment 288, by script, on Windows Server 2025, Ubuntu 26.04 and macOS 15, with made-up sessions in the form the real Claude Code records: of {{288 not agreed}} changes nobody had agreed to {{288 not agreed r}} went through before, {{288 not agreed v}} now; of {{288 agreed}} agreed ones {{288 agreed v}} are refused.
- **Not covered.** Two forms were never recorded from the real app: a no with words to a command, and a plan answered with words, both at a terminal. A no with words does not stop a new note, only a change to a line you told. Not tried: the desktop app, editors, words added to a yes on Windows, a real model.
[end]

[289]
### When the plugin asks before saving: only what you said yourself counts
- **0.2.135 promised too much.** It said that messages which Claude Code or another session sends are no answer of yours any more. That held for the reminder. The check that reads your answer still had three ways past it:
  - It had a shorter list of its own. A message that begins with `[SYSTEM NOTIFICATION - NOT USER INPUT]`, one with its tag behind a line break and one that ends in `</side-sessions-event>` still counted as your latest message. A "forget the note about ..." in one could pass as your request, and one that came after your yes hid that yes.
  - Neither the check nor the reminder knew the message of another session's agent ("Another Claude session sent a message:").
  - When Claude asked a question that was simply called "response", your answer to it could pass for a reply to everything.
- **Now** all three are closed. The reminder and the check go by one list, and a reply of yours is read only where Claude Code writes one. Answers the check cannot read to their end count as a no.
- **The evidence.** Experiment 289, by script on the same three systems: of {{289 not agreed}} changes nobody had agreed to {{289 not agreed r}} went through before, {{289 not agreed v}} now. Of {{289 agreed}} agreed ones {{289 agreed r}} were refused before, for instance because such a message had come in between, and {{289 agreed v}} now. No such change is known to have happened to anybody.
- **Not covered.** A form that is not on the list still counts as yours. So does one that Claude Code appends to your own text, and one of more than 20,000 bytes that shows only at its end what it is. A message of your own that begins or ends like one of these, a pasted one for instance, counts as none. Edits copied from the notes page are taken from any message that carries the page's key. The forms were not recorded from the real app for this.
[end]

[294]
### When the plugin asks before saving: your "no" counts however long the message before it was
- **What was wrong (0.2.132 to 0.2.135; the script for PowerShell was not affected).** The check for your answer reads the first 20,000 bytes of a message. When that cut fell inside a letter such as é, は or 🙂, a "no" in that message was not seen, on a Mac, on Linux and in Git Bash. On a Mac it also stopped reading there and missed what you wrote after it. A "yes" from before then still counted, and a line you had told could change.
- **Now** it reads on. And when the record of the session cannot be read to its end, for whatever reason, nothing is changed and Claude is told why.
- **The evidence.** Experiment 294, by script on the same three systems: of {{294 not agreed}} changes nobody had agreed to {{294 not agreed r}} went through before, {{294 not agreed v}} now; of {{294 agreed}} agreed ones {{294 agreed v}} are refused.
- **Not covered.** How often a real message is cut inside a letter was not counted. A record that was already shorter before the reading began is not noticed. No session with the real app.
[end]

[290]
### A password in round brackets is stopped, and a secret you take out is gone from the copies
- **What was wrong.** `password: (a generated password)` was saved: the check for secrets knew quotes and `<...>`, not round brackets. And after you took a secret out of a note, the plugin's own copies beside the note could keep it until the next session or longer.
- **Now** such a value is refused when it stands right behind ":", "=" or "is". The copies follow at the end of the turn, whether the plugin took the secret out or you did it by hand.
- **The evidence.** Experiment 290, by script on the same three systems: of 102 lines with a value in round brackets at least {{290 stopped}} are stopped, at most {{290 stopped r}} before. None of {{290 harmless}} harmless texts and lines is newly refused. {{290 copies}} values taken out of a note were gone from every copy, but for those the scan names.
- **What it costs.** A log of 130 KB with many values in brackets takes up to {{290 longer}} times as long to check as with 0.2.135, {{290 slowest}} seconds at most on GitHub's machines.
- **Not covered.** Near forms still pass: two blanks in front of the bracket, a second bracket, quotes inside, or words behind the value. Words and a number, "(Summer2026)", and a value without a digit are still taken for a remark. After a change by hand `log.md` and `history.md` keep the old line, as they are the record of changes; `/self-improve:doctor` runs the scan that names it. With `page_refresh: off` you have to build the notes page again. On Windows without Git Bash the plugin's count of how often notes came up (`track.tsv`) can keep a line you changed by hand past the end of the turn, at most until the first turn of your next session is over; we read that in the code and did not run it. On the other systems it can do so for the notes `working-style`, `conventions` and `about-me`; that we saw.
[end]

[293]
### A key behind a path with "id" in it is stopped
- **What was wrong.** A line about an id is no secret, so the check lets it pass. But it also took a part of a path, a file name or an option for such an id: with `/x/ab3_id_9.md` in front, a key went through.
- **Now** the id has to stand by itself.
- **The evidence.** Experiment 293, by script on the same three systems: of {{293 behind}} secrets behind such a path {{293 behind r}} were stopped before, {{293 behind v}} now, and none of the ids and harmless lines asked is newly refused. On a public set of credentials it catches {{293 held more}} more in the half that no rule was made with, {{293 held v}} of {{293 held of}}, with {{293 held false}} false alarms more there and {{293 tune false}} in the other half. We read those of the trials: they are a recorded answer of GitHub's with a token in it, and should be stopped.
- **Not covered.** A path with "ticket", "build", "ref" or "hash" in it, and a text with "for" or "of" in front of the name of the secret, still let a key through. So does a folder with a blank in its name.
- **New, and not wanted.** In a sentence about keys a harmless id behind `id/uuid`, `workspace/id` or an option like `--workspace-id` is refused now. Until that is repaired, write the id in a sentence of its own.
[end]

[291]
### No edit of your notes when the check for secrets fails or takes too long
- **What was.** Claude Code runs the plugin's check before a file is changed. When the check took over 30 seconds, or its script was missing or ended with an error, the change went through unchecked.
- **Now** an edit of a file in your notes folders (`~/.claude/rules` and `~/.claude/self-improve/notes`) is stopped then. It needs Claude Code 2.1.295 or newer; in an older one all is as before.
- **What you may notice.** As long as the check fails that way, Claude cannot edit these files. `/self-improve:doctor` finds the cause; its own text still says that every write goes through then, which is out of date.
- **The evidence.** Experiment 291, in the real Claude Code with a stand-in for the model: with a check that gave no answer {{291 stopped}} of {{291 edits}} such edits were stopped, before {{291 through r}} of {{291 edits}} went through. All {{291 others}} other writes went through as before. An edit of a notes file waits a little longer, since the check now starts twice: up to {{291 slower}} ms, on Windows without Git Bash.
- **Not covered, on purpose.** Everything else is still written unchecked when the check gives no answer: what a shell command writes, also into your notes, a repo's `CLAUDE.local.md`, your skills and the plugin's log. A check that ends without an error but has not looked is not noticed: a script that is empty, has lost its last lines or, on a Mac or Linux, has Windows line endings. With such a script the plugin's own saves go through unchecked too, as before; not on Windows without Git Bash, where a save first tries the check on a made-up password. That is repaired later (experiment 300).
[end]

[292]
### Windows: a request waits less, long pastes are read further, and a gap is closed
- **A request waits less.** Without Git Bash a request takes {{292 faster least}} to {{292 faster most}} ms less than with 0.2.135, because it no longer loads the check for secrets. How often each note came up is counted there too now. That alone costs {{292 alone least}} to {{292 alone most}} ms per request, so the counting by itself is not free. With Git Bash it costs {{292 bash least}} to {{292 bash most}} ms.
- **A long paste.** Of a paste over 40,000 characters the plugin looks for rules in the first and the last 16,000 again, as on other systems; since 0.2.131 it was 6,000. 500 KB took at most {{292 paste}} ms.
- **Secrets.** A PowerShell command that runs in the notes' own folders and names none of them was not checked. It is now: {{292 keys}} of {{292 keys of}} keys were stopped in the real Claude Code. An ordinary command takes {{292 command}} ms longer (the slowest of three shells, median).
- **The evidence.** Experiment 292, on GitHub's Windows machines: {{292 replays}} replays of 200 steps with every count right, and {{292 requests}} long requests with the same answer as from a plugin that reads 16,000 characters the slow way.
- **Not covered.** A folder reached through a link or a short name (`CLAUDE~1`), and a Windows that is not in `C:\Windows`. In Claude Code 2.1.138 and older, and on a Mac or Linux with the PowerShell tool switched on, each PowerShell command shows a hook error and runs without this check. GitHub's machines are not a work laptop. [Limits](docs/limits.md)
[end]

[298]
### Trying a new skill never copies your `~/.claude` folder
- **What was wrong (0.2.132 to 0.2.135).** Before a new skill is kept, the plugin tries its steps in a copy of the project. When the session ran in a folder that holds your home folder, `/Users` or `/home`, or in `~/.claude` itself, that copy held your `~/.claude` folder too, with everything in it. In Git Bash on Windows so did the copy of a project that has a link to that folder in it. Only folders of at most 500 MB were copied.
- **How far it went.** The copy lay in the folder for temporary files, readable by you only, and was deleted after the try. One that was left half done stayed until a later try cleared it, a day later at the earliest.
- **Now** nothing is copied in such a session. The skill is kept without a try, and you and the skill are told so: "Not tried: none of its steps: this folder is your home folder, holds it, or belongs to ~/.claude, and those are never copied". In Git Bash a project with a link that leads out of it is copied without any of its links.
- **What you can do.** If you made a skill in such a folder or project, look for folders named `si-try.` and six more signs in your folder for temporary files, and delete them.
- **The evidence.** Experiment 298, by script on four systems with made-up home folders: 0.2.135 copied a planted file out of the home folder in {{298 copied r}} of {{298 never}} cases, this version in none. In all {{298 may}} cases with an ordinary folder the skill was still tried, and nothing of the home folder was in the copy.
- **Not covered.** A copy of your settings that lies somewhere else, a clone of a dotfiles repo for instance, is a project like any other and is copied. So is a folder like `~/Documents`. A try that is broken off still leaves its copy until a later one, a day later at the earliest.
[end]

[287]
### For developers: on Windows without Git Bash another app needs one file
- The PowerShell scripts named Copilot in order to load its part. They now load a part by the name of the app, as the bash scripts do. Nothing changes for you.
- **The evidence.** Experiment 287, by script on the same three systems: {{287 events}} events with the same answer, exit status and files as before; a call takes at most {{287 slower}} ms longer. A check adds a made-up app with one file. Codex and Copilot were not run with a real model.
[end]

### Known, and repaired next
- **In ask mode some of your "no"s are still missed:** one behind a request in the same message ("forget X. actually no, keep it"), one at the end of a message of over 20,000 characters, one with a curly apostrophe ("don’t"), one in a message that begins with "<", and one you type while Claude is still working. Until then, say the no in a message of its own, after Claude has stopped.
- Claude can still keep a new skill it tried, or bring back a line you removed, without the plugin checking for your yes; Claude is told to ask. All of this was so before this version, and a security review found it. [Limits](docs/limits.md)

### Checks, tries, and what did not make it
- Script checks: {{si32}} with bash 3.2; {{si}} with a newer bash. On top come {{first}} of `dev/test_first_note.py`.
- **One count for all.** The experiments of this version were counted in one run, on one copy with every change in it. {{same}} A single change was not counted alone.
- **Not every change held at the first try.** Before the count there were trials with other numbers:
[288]
  - 288, two trials. In the first it refused 822 of 2,877 changes that had been agreed to: a fault of the change, repaired.
[end]
[289]
  - 289, one trial, which held. A rehearsal then refused 2 of 3,936 agreed ones: the test had drawn the same made-up word twice, repaired in the test.
[end]
[290]
  - 290, three trials. The first stopped at a fault of the test; in the second one text took too long to check, and the change was made faster. After them we found that it made the check 5 to 6 times slower on long logs with values in brackets, and refused some of 130 KB as too long. That was repaired before the count and was in no version.
[end]
[291]
  - 291, three trials, which all held. After the second it was narrowed to the notes folders, because the owner had agreed to no more than that.
[end]
[292]
  - 292, whose trials held. After them its new check for PowerShell commands was repaired: Claude Code started it by a name without a path, so a program of that name in a repo's notes folder could have come first. In the real app none was ever started, and no version had this.
[end]
[287]
  - 287, two trials. The first stopped at two faults of the test.
[end]
[293]
  - 293, three trials, and none held. In the rehearsal of all nine it was 2.7 and 3.2% slower on Ubuntu, 2% allowed; the rule was made faster, with the same answers.
[end]
[294]
  - 294: {{294 trials}}
[end]
[298]
  - 298: {{298 trials}}
[end]
[293]
- **Two judgements of 293 were changed after its trials and before the count.** It had asked for no new false alarm at all on the public set. There were two, both from that recorded answer of GitHub's, so these two lines are allowed and any other is still a no. And it had timed a long text in 15 pairs. A control showed that on GitHub's Macs one and the same version differs from itself by up to 18 ms in that time, so it is timed in 90 rounds now, beside a second copy of the old version, and may take 2% longer. By the rules they ran under, all three trials stay a no.
[end]
- **In rehearsals of the joint run two time limits were missed once each,** on GitHub's Macs: 42 and 51 ms where 40 are allowed, in very long sessions of ask mode. The limits were not changed. {{rehearsal}}
[not 287]
- **Experiment 287, not released: one file per app on Windows.** It failed on {{287 failed}} of its plan.
[end]
[not 288]
- **Experiment 288, not released: words you add while you refuse or allow something.** It failed on {{288 failed}} of its plan. An earlier yes may still pass after them.
[end]
[not 289]
- **Experiment 289, not released: only your own messages count.** It failed on {{289 failed}} of its plan. So what 0.2.135 said is still not true: a message from Claude Code or another session can pass for your answer when it begins with `[SYSTEM NOTIFICATION - NOT USER INPUT]`, has its tag behind a line break, ends in `</side-sessions-event>` or comes from another session's agent, and so can your answer to a question called "response".
[end]
[not 290]
- **Experiment 290, not released: secrets in round brackets and in copies.** It failed on {{290 failed}} of its plan: on one of GitHub's Macs a build log of 130 KB with many values in brackets was refused in some of the runs, because the check ran out of time, and 0.2.135 let it pass. So `password: (...)` can still be saved, and after you take a secret out of a note, the plugin's own copies beside the note can keep it until the next session or longer.
[end]
[not 291]
- **Experiment 291, not released: no edit of notes without the check.** It failed on {{291 failed}} of its plan.
[end]
[not 292]
- **Experiment 292, not released: three changes for Windows.** It failed on {{292 failed}} of its plan.
[end]
[not 293]
- **Experiment 293, not released: a key behind a path with "id" in it.** It failed on {{293 failed}} of its plan. Such a key can still be saved.
[end]
[not 294]
- **Experiment 294, not released: a no behind a long message.** It failed on {{294 failed}} of its plan. In ask mode, 0.2.132 to 0.2.136 can miss a no in a message of more than 20,000 bytes, and on a Mac also one after it, when the check cuts that message inside a letter; the script for PowerShell does not.
[end]
[not 298]
- **Experiment 298, not released: the copy for trying a skill.** It failed on {{298 failed}} of its plan: in one case on a Mac the made-up home folder of the test was not the same afterwards; why is not known yet. It copied nothing in any case, but one condition is one too many. So the gap is still there: when a session runs in a folder that holds your home folder, `/Users` or `/home`, or in `~/.claude` itself, or in Git Bash in a project with a link to that folder, the copy for trying a new skill takes your `~/.claude` folder in too. Only you can read that copy, and it is deleted after the try, or a day later at the earliest when the try was broken off. Until it is repaired: do not make a skill in such a folder or project.
[end]
[out 294]
- **Not in this version:** the repair for a no that is missed when the message it stands in is over 20,000 bytes long and the check cuts it inside a letter, on a Mac also when it comes after such a message (experiment 294).
[end]
[out 298]
- **Not in this version:** a repair for the copy in which a new skill is tried (experiment 298). In a session that runs in a folder that holds your home folder, `/Users` or `/home`, or in `~/.claude` itself, that copy takes your `~/.claude` folder in too. Do not make a skill there.
[end]
- **Known and still open: `undo` does not ask the check for secrets.** A line with a secret that you took out can come back with `undo` when the check was broken at that time without an error, or when the version of that day did not know the value for a secret yet, such as a key behind a path with "id" in it before 0.2.136. It comes back even when the check works again. We saw that in 0.2.135 and in this version, with the script for Mac, Linux and Git Bash; for PowerShell we read it in the code. A line that was taken out while the check worked is not kept, and cannot come back. The repair is built and comes in a later version (experiment 300).
{{since}}
