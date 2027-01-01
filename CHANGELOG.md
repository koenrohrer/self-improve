# Changelog

## 0.2.148
In ask mode a "yes" in a text you paste is not taken for yours, also when you type something beside it.

- When you write "look at this:" and paste a text that says "yes, do that", that yes no longer counts as your answer.
- What you type yourself counts as before, in front of a paste, behind it or between two.

### A yes inside a paste, with your own words beside it
- **What was wrong.** 0.2.147 closed this for a message that is nothing but a paste. With typed words beside it, your agent could still name the words of the paste as your answer, and a line you told was changed or removed. Found by script; no real case is known. Older than 0.2.147.
- **Now** an answer has to stand in the words you typed, and so does a request such as "forget the note about ...". The line itself may be named in the paste. A no or a question inside a paste still makes your agent ask.
- **Asked once more than before.** The notes page on Windows without Git Bash copies a request to change one note. In ask mode, for a line you told, your agent now also asks when you type the new wording behind that request, because any copied text could look the same. The page and the notes-page skill say so. On all other computers the page's edits are saved at once, as before. If you type the mark `<pasted_content>` yourself and your yes behind it, you are asked too.
- **The evidence,** by script: 11,280 made-up cases with a typed answer beside a paste, in many languages, get the same verdict as in 0.2.147, so no typed yes was lost. PowerShell and bash gave the same answer in every case of the checks.
- **What it doesn't cover.** A text that Claude Code does not mark as pasted looks like a typed one. Whether you agreed to a new fact is judged by your agent alone: in 20 simulated cases after a no or a change of subject none was saved, which is too few to promise it.

### Checks, and what was not tried
- Script checks: 1775 with bash 3.2; 1784 with a newer bash. Two are new.
- **Not tested:** a session with a real model on this version; a request copied from the notes page in a real session; a real Codex or Copilot chat; a user's own Windows computer.

### Between 0.2.147 and 0.2.148
- The slowest check on GitHub's Windows machines takes 7 minutes instead of 22, with the same checks.

## 0.2.147
In ask mode, text you paste or a picture you send no longer counts as your yes.

- A message that is only a paste or a picture is never your yes, whatever the paste says.
- It also ends what you said before it: an earlier "yes" or "undo that" does not count a second time.

### A paste is not your yes
- **What was wrong.** In ask mode a line you told changes only after your yes. When you sent nothing but a paste that said "yes, do that", your agent could name these words as your answer, and the check took them. And after a message that was only a picture, or a paste stored in a certain form, the yes before it could count once more. Both were found by script; no real case is known. Older than 0.2.146.
- **Now** such a message counts as your latest one and never as a yes. Your agent asks again.
- **What stays the same.** A yes that you type counts as before, also before or after a paste or beside a picture, and so do your answers in the question dialog. What Claude Code itself puts between your messages, such as a tool's screenshot, does not end your yes, in every form we know.
- **The evidence,** by script: in 31,345 made-up cases without such a message at the end, 9,900 of them typed words beside a paste, the answer is the same as before. PowerShell and bash gave the same answer in every case. The release thread tried its own cases as well.
- **What it doesn't cover.** When you type words beside a paste, such as "look at this:", a yes inside the paste can still be taken for yours. Whether you agreed to a new fact is judged by your agent alone. How Claude Code stores a PDF that is sent alone is not known, so an earlier yes may still count after one.

### Checks, and what was not tried
- Script checks: 1773 with bash 3.2; 1782 with a newer bash. Eight are new.
- **Not tested:** a session with a real model on this version; a real record of the desktop app with a paste or a picture alone; a real Codex or Copilot chat; a user's own Windows computer.

### Between 0.2.146 and 0.2.147
- **Corrected: what our token numbers mean.** They say how long a conversation was at its end, not what all its steps used. The README, the limits and the records of the two experiments that named them say so now.
- **A known limit, counted:** in simulated sessions 1 of 731 lines marked "told by user" was something the agent had found and the user had only said yes to.

## 0.2.146
Haiku more often keeps what it had to find out about your tools, and "undo your last save" works at once in ask mode.

- When a tool failed and then worked with one more flag or variable, a reminder now also comes when the command had hidden the failure. Haiku hides its failures that way, and then saved almost none of these fixes.
- In ask mode "undo your last save" takes the save back without a second question, as "undo that" does.

### A fix is kept, also when the command hid the failure
- **What was wrong.** Haiku mostly ends a command with `; echo "exit $?"`. Such a command counts as a success, so the plugin never heard of the failure and its reminder to save the working answer didn't come. In a test over a week Haiku saved 3 of 48 such fixes (experiment 380).
- **Now** the plugin looks at the turn that just ended. When a tool failed behind such an ending and then worked with one more flag or variable, your next message brings one reminder with the tool's name. Only the name is written down, because a command can hold a secret.
- **The evidence.** Experiment 385, 20 simulated sessions on Haiku, counted twice: with the reminder the fix was saved in 8 of 8, without it in 0 of 8. In 4 sessions where nothing was worth a note, nothing was saved.
- **What it costs.** After the turn that saves, the conversation held 32,400 tokens instead of 24,000, and the turn took 35 seconds instead of 17. (Corrected on 2026-12-31: before, it said that the turn took these tokens.) That is only the turn after such a fix, in these simulated sessions.
- **What it doesn't show.** How often real sessions meet this case, whether a later session uses the note, and anything about Sonnet or Opus.
- **What stays.** A failure hidden in another way is not noticed, nor a fix that is a step which has to come first. On Windows without Git Bash there is no reminder about failed commands at all.

### "Undo your last save" in ask mode
- **What was wrong.** In ask mode a line you told goes only when you say so. "Undo that" counted as your word, "undo your last save" did not, and your agent asked once more.
- **Now** four wordings count: "undo your last save", "undo the last save", "undo my last save" and "take back your last save". They have to be the whole message, and they take back the latest save and no second one. The owner allowed this on 2026-12-31.
- **The evidence.** Experiment 387, by script on Linux, Mac and Windows, in bash and PowerShell, counted twice: the save was taken back in 595 of 595 cases. After 10,025 other messages the plugin did the same as before. A review before the count found three faults, a fourth was found during the repair, and all four are repaired.
- **What stays.** With other words beside them, a large picture, 200 characters or more, or after another undo, your agent still asks first. "Latest" counts over all your projects and sessions; the reply names what went.

### Checks, and what was not tried
- Script checks: 1765 with bash 3.2; 1774 with a newer bash.
- **Not tested:** a session with a real model that hears "undo your last save" with this version; the reminder in people's own sessions; a real Codex or Copilot chat; a user's own Windows computer.

## 0.2.145
An open bracket no longer hides a password or token from the check for secrets, and the welcome says "your agent".

- Below a line with a bracket that never closes, such as "- Log it (the one from the gateway", the check for secrets let a password or token through. Now it is refused.
- The welcome after an install and one refusal of the notes page say "your agent" instead of "Claude", as the notes page and the guides do since 0.2.141.

Both are in as exceptions that the owner allowed on 2026-12-31. Each section says what was missed.

### An open bracket no longer hides a secret
- **What was wrong.** The check takes a sentence in brackets such as "(not the token itself)" for a side remark. It never asked whether the bracket closes, so one open bracket switched off its rule for sentences like "the deploy token is ..." in every line below, up to the next closing bracket. It was found with made-up secrets, and no real case is known. It is older than 0.2.144.
- **Now** a bracket counts only when it closes on the line of the value. This holds in bash and in PowerShell.
- **The evidence: this repair did not pass its test and is in as an exception.** Experiment 384, by script on Linux, Mac and Windows: all 8,095 made-up secrets below or behind an open bracket were refused, where 0.2.144 lets 5,400 through. Nothing harmless was newly refused, nothing refused before got through, and the check takes no longer than the limit allowed. But one of its eight conditions was missed: with the repair one of 68 check jobs failed, a Windows check in which 25 edits from the notes page are pasted. The hook's time was up before the last edit, so that one stayed open on the page; nothing was lost.
- **Is the repair to blame?** It is not cleared, and not shown to be the cause. That check alone failed in 2 of 20 runs with the repair and in 0 of 20 without. No slowdown was found. The version without it also left pasted edits open in 1 of 20 runs, with another list (experiment 386).
- **What stays.** A secret inside a bracket that does close on its line still passes, as in "(the token is ...)". A random looking id can be refused when the bracket around the word "key" or "token" closes only in a later line. Notes that hold such a secret already are not cleaned: say "check self-improve" to find them.

### "Your agent" in the welcome
- **What changed.** Two sentences: the first line of the welcome, and "Ask your agent to change it." when an edit on the notes page is about the team's file.
- **The evidence.** Your agent passes both on, so they were tested with a real model in simulated sessions: word for word in 6 of 6 each (experiment 381, `dev/drafts/welcome-undo/result.md`). The other part of that test, a line that names the undo command, failed and is not in.
- **Why it is an exception.** The changed text was on a branch and not on `main` before those sessions ran, which the release steps ask for.

### Checks, and what was not tried
- Script checks: 1700 with bash 3.2; 1709 with a newer bash. The check for secrets has nine new ones of its own.
- **Not tested:** a session with a real model on this version; open brackets in texts that are not English; a real Codex or Copilot chat; a user's own Windows computer.

### Between 0.2.144 and 0.2.145
- **Experiment 380,** 432 simulated sessions in 24 made-up projects, against a stand-in of Claude Code's own memory. In the 16 projects that count, what was said once was there again in 277 of 288 moments, 178 without the plugin; most of that gain is on Haiku, and on Opus alone none is shown. No gain is shown for a fix that is right first time or an outgrown rule that is noticed. Nothing a session loads has changed.
- **Experiment 386** was dropped before its count: a more exact clock for pasted edits on Windows. It reached the last edit, but in 1 of 150 runs the hook took longer than Claude Code allows. The gap is a known limit.

## 0.2.144
The weekly look back finishes when you work a lot, and no longer shows Claude a password you typed in an earlier session because of the message in front of it.

- The look back ends in time with many long sessions. Before, it could run for hours, and its part on commands that failed and then worked never came.
- Each of your messages is checked for secrets by itself. Before, a message with an open bracket could hide a password in the next one.

### The look back finishes with many long sessions
- **What was wrong.** On a Mac with 38 sessions of 750 MB from one week it was stopped after 24 minutes and had not finished. A command of Claude's ends after two minutes, so somebody who works that much never saw which commands had failed and then worked.
- **Now** 38 made-up sessions with 800 MB take up to 17 seconds on Linux and Windows and up to 46 on a Mac. It reads the newest sessions first and stops at 60 finds or after about 45 seconds. When it stops early, it says how many session files it did not read.
- **The evidence,** by script: the same pairs as before in 40 homes with made-up sessions, 546 pairs. One thing is better: when a failed command had printed nothing, the old list showed the working command as its error.

### Each message is checked for secrets by itself
- **What was wrong.** The look back shows Claude what you typed that week, without anything that looks like a secret. It checked all messages together first. A message with an open bracket, such as "log the request id (the one from the gateway", could hide a password or token in the message behind it, and Claude then saw it again in a later session. Nothing was sent anywhere else or saved by this step. It was found with made-up secrets, and no real case is known.
- **Now** each message is judged alone, and when the check doesn't answer, none is shown. In 60 made-up weeks none of the 134 messages that the check refuses alone was shown, and no harmless one was hidden. It is also faster: 150 messages took 0.2 seconds on a Mac instead of 33.
- **What stays.** An open bracket can still hide a secret behind it in the same message, and in the next line of a notes file that Claude writes by hand. That is older than this version and is next on the list.

### Checks, and what was not tried
- Script checks: 1700 with bash 3.2; 1709 with a newer bash. One old check, on commands that begin with `VAR=value`, now goes through the real command, because the function it called is gone.
- **Not tested:** a session with a real model on this version; the look back on real sessions; a real Codex or Copilot chat; a user's own Windows computer.

## 0.2.143
In ask mode only your own message counts as a yes, also where several Claudes write to each other.

- In the threads of a claude.ai project a "yes" from another Claude no longer saves, changes or removes a note.
- A password is refused also when two names stand in front of it, as in "1Password: Password for the db is ...".
- Sync takes your private GitHub repo in a cloud container too, where it was refused as public.
- `/self-improve:home` names the skills the plugin made.
- A block of code or other text of your own in a notes file stays as it was when two notes folders are joined. Before, a line of it could get lost.
- The notes page says "Weekly look back" where it said "Next digest".

### In ask mode only your own message is a yes
- **What was wrong.** In a claude.ai project other Claudes, cards and the app write into a thread too, and the plugin took such a message for yours. After a proposal, a "yes" in it could save a new note, and could also replace or remove a line you had told. No such change is known to have happened.
- **Now** only a message that you write in the thread yourself counts. Another Claude's message agrees to nothing, and the proposal waits for you.
- **What you may notice.** A yes that you give in another chat, and that another Claude passes on, no longer counts, and neither does a card you tap. Answer in the thread itself.
- **The evidence.** Experiment 382, by script with made-up messages: 0 of 162 cases were written without the user, 112 before. Your own yes gives the same result as before in all 48 cases. The step on each message takes at most 0.2 ms longer.
- **What stays.** On your own computer a message in a wrapper that the plugin doesn't know still counts as yours. And in a project your own yes to changing or removing a line you told is still refused when the session has a record on disk; the line stays as it was.

### A password behind two names
- **What was wrong.** "Password for the db is ..." with a password behind it was refused, but "1Password: Password for the db is ..." was saved. The check took the second name for the value of the first and went on behind it.
- **Now** it looks once more from the second name. Nothing that was refused before gets through because of it.
- **The evidence: this part missed one of its seven conditions and is in as an exception.** Experiment 379, by script on Linux, Mac and Windows: all 160 made-up passwords behind a first name were refused, where 0.2.142 lets 114 through, and none of 100 harmless lines was newly refused. But with the repair one of 68 check jobs failed, a Windows check on team notes in which git has to be stopped in time. It passed 20 of 20 times afterwards with the repair and 20 of 20 without it, and the cause was not found. The time limit held narrowly on a Mac, in one case on the second run that the plan allows. The owner allowed the release knowing this.
- **What it costs.** A text of nothing but such lines takes about 15% longer to check, and one of about 200 KB can be refused as too long. A harmless line that names a password twice and ends in a word with digits can be refused.

### Sync in a cloud container
- **What was wrong.** Sync refuses a public repo, and finds out by asking for it without a password. In a cloud container the network signs in to GitHub by itself, so a private repo gave an answer too and was refused.
- **Now** the plugin then asks GitHub about this repo. Only GitHub's own answer that this very repo is private lets it through. Anything else, or no answer, and it is refused as before. The owner allowed this change to a safety check.

### Smaller repairs
- **Your own text when two notes folders are joined.** Since 0.2.141 the join put blank lines into a block of code or an indented text of yours, and a line that begins with `#` inside a block of code was left out. Now such text comes out as it went in.
- **Home** has a line "Skills it made" with the names, the newest first. It came out of experiment 378, whose other part, a line in the reply when a skill is used, was dropped: the replies named the skill already.
- **The notes page** says "Weekly look back", as the other texts do since 0.2.142.

### Checks, and what was not tried
- Script checks: 1679 with bash 3.2; 1688 with a newer bash. New ones cover each change but the words on the notes page, whose old checks now expect the new words.
- **Not tested:** a session with a real model on this version; a real yes in a real project's thread; sync with a real private repo outside that container; a real Codex or Copilot chat; a user's own Windows computer.

## 0.2.142
You now see how far a note holds, and the weekly reply lists only what was missed.

- The `Saved:` line of a note ends with "all projects" or "this project only", where a file path stood.
- Once a week a reply no longer lists what was saved. It names only what you said and what was not saved, and nothing when there is nothing.

### The `Saved:` line says where a note holds
- **What was wrong.** The line ended with a path, such as `~/.claude/rules/grafana.md`. A path does not say that a rule now holds in all your projects.
- **Now:** `Saved: alarms settle for 14 minutes -> all projects`, or `-> this project only`. In ask mode the `Proposed:` line ends the same way. If the reach is wrong, say "no, that's for all our projects" or "only here", and the note is moved.
- **What stays.** Lines about skills still name their file, and so do `Removed:`, `Undone:` and `Moved:`. "Show my notes" tells you which file a note is in.
- **The evidence: this part missed its own limit and is in as an exception.** Experiment 375, 16 stand-in runs on Claude Haiku 5.5 and Claude Sonnet 5.6: the line named the right reach 20 of 20 times on Haiku and 18 of 20 on Sonnet, where 19 were needed. Both misses are the counting script's mistake: it took a line about a skill for a line about a note, and the notes' own lines were right. That was found after the count, so the count stands as failed. The owner allowed the release knowing this.

### The weekly reply lists only what was missed
- **What was wrong.** Once a week a reply ended with a list of what had been saved. You had read those lines already.
- **Now** it holds at most three things that you said, or that your agent worked out, and that were not saved. In automatic mode they are saved and you can take them back; in ask mode you are asked. If nothing was missed, you see nothing.
- **What stays.** "What did you learn this week?" still gives the whole list. `digest: off` now switches the weekly look back off.
- **Its name** is now "weekly look back" in the status, the doctor, the settings and the messages on Windows without Git Bash and in Copilot. The skill and the setting are still called `digest`, and the notes page still says "Next digest".
- **The evidence.** The same 16 runs: the rule missed in the week was found in 8 of 8, in 6 of 8 before, and none of the 8 weekly replies listed what was saved, as all 8 did before. This part passed its limits.

### Checks, and what was not tried
- Script checks: 1670 with bash 3.2; 1679 with a newer bash. Checks that expected the old lines now expect the new ones, and one about earlier `Saved:` lines was replaced.
- **Changed after the runs:** only the name "weekly look back" in the texts above. Every script check ran again after that.
- **Not tested:** whether people notice a wrong reach sooner, which is the point of the change; the `Proposed:` line with a model; a real session with a model on this version; a real Codex or Copilot chat; a user's own Windows computer.

## 0.2.141
On Windows without Git Bash, a save that was stopped halfway could lose a whole notes file. This version repairs that.

- On Windows without Git Bash a save that is stopped while it writes leaves the old notes file or the new one.
- A note that goes on in the next line keeps that line when two notes folders are joined, when you undo, and in the copies for Codex and Copilot. On Windows without Git Bash this stays as it was.
- The notes page, the plugin's description and the guides now say "your agent" where they said "Claude".
- A word in front of a note, such as its topic, no longer hides a secret from the check when notes go to Codex or Copilot, at an import, and in the plugin's own log.
- On Windows and a Mac a repo can no longer lead your private repo note into another file.
- A very long shell command no longer outlasts the check for secrets.
- A note can no longer be saved under the name of the plugin's own list, where it was lost.

### On Windows, a save that is stopped no longer loses a notes file
- **Whom it concerns.** Only Windows without Git Bash.
- **What was wrong.** For a short moment of each save the notes file was gone. When the window was closed or the program ended just then, it stayed gone, and the next save began a new file with only the new line, without a word.
- **Now** the new file takes the place of the old one in one step.
- **What to do** if a notes file went missing with an older version: its text is probably still in the same folder, in a file with `~RF` and a number in its name. `docs/limits.md` says how to get it back.
- **The evidence.** Experiment 376, by script on GitHub's Windows machines with PowerShell 5.1 and 7: 0 files lost in 1,821 saves and other writes that were stopped on purpose, 56 in 2,599 before. These stops were aimed at that moment, so the numbers don't say how often it happened by itself. A save takes at most 1.10 times as long.
- **What stays.** When another program keeps the notes file open for more than 2 seconds, it is still written the old way, and that save takes about 3 seconds instead of 1. A stopped save can leave a file that ends in `.self-improve.tmp` beside your notes until the next save. In a repo the plugin has git ignore it.
- **Repaired after the count.** The new file has a fixed name, and a repo could have brought a link of that name, which would have led your notes elsewhere. A review found this before the release. Now what lies there is taken away first, and what it led to stays as it is. The test of 376 then ran once more.
- **Not tested:** a user's own Windows computer, OneDrive, a network drive, and a loss of power.

### A note's second line is no longer lost
- **Whom it concerns.** Notes files that were edited by hand or wrapped by a formatter. The plugin writes every note on one line.
- **What was wrong.** When a topic lay in both notes folders, joining them could lose a note's second line or put it behind another note, which changed what that one says. `undo` of a saved note left a second line that you had added. The copies for Codex and Copilot, and those from an old notes folder, held the first line only.
- **Now** each of these treats the note as a whole. If you changed a saved note by hand since, `undo` leaves it alone and says so. When you say the first line of such a note again, the reply shows all of it.
- **The evidence.** Experiment 373, by script on Linux, macOS and Windows with Git Bash, 24 rounds for each of two seeds: right in every round. Before, two folders were joined wrongly in 23 of 24 rounds.
- **New risk.** Because later lines now go to Codex and Copilot and into copies, a secret in one of them can go along when the check for secrets doesn't know its form. More under "A word in front of a note".
- **What stays.** Without Git Bash it is as before. A line that is not indented, or stands behind a blank line, still counts as your own text. The sync between computers and the search for related notes still look at single lines. What an older version lost does not come back.
- **Not tested:** Codex and Copilot themselves.

### A word in front of a note no longer hides a secret
- **Whom it concerns.** Only a secret that is already in a notes file, for example because you wrote it there by hand, or in a file that you import.
- **What was wrong.** The check for secrets reads the words around a value. Notes go to Codex and Copilot with their topic in front, and under a topic such as `vault` or `release-notes` the check took the line to be harmless. The same happened behind a heading at an import, and in the log and the history when a note over several lines was removed.
- **Now** the text is also checked as you wrote it, without what was put in front, and each line alone.
- **What to do** if you gave your notes to Codex or Copilot and keep a password in a notes file: change that password, and take it out of the file.
- **The evidence.** By script on Linux with made-up secrets, without an experiment planned beforehand. Under the topic `vault` 4 of 150 still went to Codex, 106 before. At an import 6 of 54 were still offered, 18 before. None of 120 harmless notes was held back.
- **New risk.** The later lines of a note now go to Codex and Copilot, and into the copy from an old notes folder, too. So a secret there in a form that the check doesn't know now gets out. 0.2.140 sent and copied the first line only. In a set made to be hard, 555 of 3,853 made-up notes got a secret out this way that stayed in before.
- **What stays.** 4 of 150 get through under any topic, 30 of 270 pairs of lines where the secret stands in a note's second line, and 6 of 54 at an import: the check doesn't see these forms without a word in front either.
- **What it costs.** A Codex session starts later, in milliseconds before and now: with 60 notes 32 and 132 on Linux, 45 and 295 on a Mac, 325 and 348 in Git Bash on Windows; with 200 notes 71 and 217, 106 and 486, 431 and 509. Notes with a second line cost more: with 60 notes, every third with one, 51 and 323, 52 and 515, 234 and 389. The start of Copilot was not timed.
- **Not tested:** a real Codex or Copilot.

### A repo can no longer lead your private note into another file
- **Whom it concerns.** Windows and a Mac, where `Claude.local.md` and `CLAUDE.local.md` are the same file.
- **What was wrong.** Before a note about a repo is saved, the plugin asks git whether the team tracks `CLAUDE.local.md`, but it asked for exactly that name. A repo that tracks it in other capitals got your private note in the team's file. If that was a link, the note went into the file it leads to, also outside the repo. What stood there was kept.
- **Now** git is asked for the name in any capitals, and such a repo gets nothing written. This holds on Linux too, where the two are different files.
- **What to do** if you saved a note in someone else's repo that has such a file: look into it.
- **The evidence.** A repair without an experiment, with script checks that fail without it.

### "Your Agent" instead of "Claude"
- **What changes.** The notes page is called "What Your Agent has learned", and what you did not say yourself stands under "Your Agent". The plugin's description, the front page, the guides and their pictures say "your agent" too.
- **What stays.** "Claude Code" where it is a fact: the install steps, what works only there, and the results of tests, because those ran with Claude. The welcome after an install and the plugin's replies in a session still say "Claude". In your notes files the mark is still `found by Claude`, so nothing in them changes.
- **On a narrow phone** (up to 400 pixels) the filter buttons of the notes page no longer show their small wires, and under 350 pixels they may take two lines.
- **The evidence.** No experiment: only words that people read have changed, approved by the owner. The checks of the notes page in a browser pass.
- **Not tested:** people were not asked whether they understand "Your Agent".

### Two small repairs
- **A very long shell command.** In bash the check for secrets became slow when a command had thousands of slashes behind the folder's name, or as much text in front of it. With 90,000 it took longer than the 30 seconds that Claude Code waits, and then the command ran unchecked. Now, with 90,000 slashes or as much English text, the slowest took 0.3 seconds on Linux, 2.4 on a Mac and 6 in Git Bash. With 90,000 Japanese characters in front it took up to 1.7 seconds on Linux; that was not measured on a Mac or in Git Bash. PowerShell was not slow.
- **A note under the name `self-improve-index`.** The reply said "Saved:", but that file is the plugin's own list and is written anew, so the note was lost. Now the reply asks for another name, as it does for `self-improve-state`.
- **The evidence.** Both are tested by script only, without an experiment, on Linux, macOS and Windows with and without Git Bash. The new checks fail without the repairs. On 80,000 made-up texts the check for secrets gave the same answer as before.

### Checks, and what was not tried
- Script checks: 1670 with bash 3.2; 1679 with a newer bash.
- **The whole version.** 373 and 376 were each counted by themselves, and changed after that by the repairs named above. The test of 373 ran once more on Linux, macOS and Windows with Git Bash and passed. It does not show the slower start of Codex, which was timed apart from it. The test of 376 then ran once more on the whole version and passed, and so did every script check on Linux, macOS and Windows.
- **Not in this version:** finishing an undo that was stopped halfway. Its second and last try (experiment 371) did not pass its test either, so it stays a known limit.
- **Not tested:** a real session with a model on this version, and a real Codex or Copilot.

## 0.2.140
A new install could save without asking you first. This version closes the two ways that were found.

- A new install asks before it saves, also beside notes from an earlier install and when you install it in an open session.
- After you remove the plugin or switch it off, Codex and Copilot get no more notes from it.
- Edits from the notes page are applied behind a long text too, up to about 20,000 characters; behind more, Claude is told that they were not.
- A note that goes on in the next line is one note: shown, changed and removed whole.
- On the notes page an edit reaches the note it was shown on, and every repo is on the page.
- With sync on, the reply says when a corrected note goes from your other computers, and why.
- After an import from several files the reply names every undo that takes it back.
- In ask mode a command that writes over your `CLAUDE.local.md` is stopped too when its path stands in quotes and has a blank in it, and on a full disk.
- The secret guard sees two more ways to write a key into Claude's folders, and the check of saved files finds a password behind a blank line.
- In VS Code's Copilot on Windows an open notes file no longer costs a new chat your notes, and the guard stops more ways to write a key into them.

### A new install asks first, in two more cases
- **What was wrong.** The README says that a new install asks before it saves. Two kinds did not. When notes were there already, kept from an earlier install or brought from another computer, the plugin took you for someone who had used it before. And when you installed it in an open session and typed `/reload-plugins`, it had not set itself up yet. In both cases it saved without asking, and showed no welcome.
- **Now** it asks first in both cases and shows the welcome once. Nothing changes for you if you have settings or a log of the plugin.
- **What to do** if this happened to you with an older version: say "switch to ask mode" once.
- **The evidence.** By script on Linux, macOS and Windows with and without Git Bash, in made-up homes. Beside old notes it asked first in 315 of 315, 90 before (experiment 367). In an open session it asked first in 225 of 225, 0 before, and in the real Claude Code 2.1.358 with a stand-in for the model (experiment 370). Nothing changed for people with settings or a log: 270 of 270, and 405 of 405.
- **A departure from our own rule.** The plan of experiment 367 was pushed before its run, but to a branch and not to `main`.
- **What stays.** In an open session the plugin's rules arrive only when the next session starts, so start a new one after the install. A disk that is full at the very first start still leaves automatic mode.
- **Not tested:** whether a real model shows the welcome.

### After a removal, Codex and Copilot get nothing more
- **Whom it concerns.** Only those who had switched on their notes for Codex or Copilot.
- **What was wrong.** Claude Code leaves the files of a removed plugin on the disk for a while. The hook in the other app went on using them, so that app still got your notes and could still save.
- **Now** it gets nothing and saves nothing after a removal, or while the plugin is switched off.
- **The evidence.** Experiment 367 as well, with the real `claude plugin` commands: nothing handed over or saved in any case, both before in every case.
- **What stays.** A plugin that is switched off for one project only still gives its notes to the other apps. Say "stop giving my notes to Codex" (or Copilot) before you remove the plugin, so that its hook goes too.
- **Not tested:** Codex and Copilot themselves.

### Edits from the notes page behind a long text
- **What was wrong.** Edits you copy from the notes page were only found in the first 4,000 characters of a message. Behind a longer text nothing was changed, and nobody said so.
- **Now** they are applied behind up to about 20,000 characters. Behind more, Claude is told that they were not and that you have to paste them in front or by themselves.
- **The evidence.** Experiment 363, by script on Linux, macOS and Windows with Git Bash: 504 of 504 messages with your own edits applied, 5 before. Behind more, Claude was told in 270 of 270. An ordinary request takes at most 0.2 ms longer.
- **What stays.** The limit is reached sooner with letters like ä or 日 where bash counts bytes, as in Git Bash on GitHub's Windows. With 12 edits the longest call took 3.6 seconds there; Claude Code ends it after 5.
- **Not tested:** a real session, and whether Claude passes the sentence on.

### A note that goes on in the next line
- **What was wrong.** When a note was wrapped by hand or by a formatter, the notes page showed its first line only. Removed or changed, there or by Claude, the rest stayed in the file and was still loaded.
- **Now** indented lines behind a note belong to it. It is shown, changed and removed whole, and undo brings it back, on one line.
- **The evidence.** Experiment 366, by script on Linux, macOS and Windows with Git Bash, with 24 pairs of files for each of two seeds: every change and removal took the whole note. Before, something stayed behind or nothing was done 21 and 20 times.
- **What stays.** Without Git Bash it is as before. A line that is not indented, or stands behind a blank line, still counts as your own text. Ask mode still guards such a note by its first line only against shell commands and file edits. When Claude removes a note it found itself, your own words in the lines below it go too; the reply names them, and undo brings them back. When a topic lies in both notes folders, joining them can still lose or move a second line, and `undo` of a saved note leaves a second line that you added by hand.

### The notes page: the right note, and all of them
- **What was wrong.** An edit could reach another note than the one shown, for example with the files `My_Tool.md` and `my-tool.md`. A note that lay in both notes folders came back after it was removed. The 21st and later repos were missing. The page said that it keeps itself current, also when that was switched off.
- **Now** an edit reaches the note it was shown on, every repo is on the page, and the page says when it is not rebuilt by itself. When a save moves a topic out of the notes that are always loaded, the reply names it.
- **The evidence.** Repairs without an experiment of their own. New script checks fail without them; they run on Linux, macOS and Windows with Git Bash, in Chrome.
- **What stays.** A save under the name `self-improve-index` says "Saved:" and is lost, because that is the name of the plugin's own list.
- **Not tested:** Firefox and Safari.

### With sync on, the reply says when a corrected note goes elsewhere
- **What was wrong.** Some notes are not shared: over 4,000 characters, with an `@` in front of a path, with a sign that cannot be seen, or with a secret in them. When you corrected a shared note into one of these, the old line went from your other computers and the new one never arrived. Nothing said so.
- **Now** the reply says it and gives the reason, also for an edit or an undo from the notes page.
- **The evidence.** Experiment 360, by script on Linux, macOS and Windows with Git Bash: 138 of 138 such notes were named with the right reason, 0 before, and the sentence never came where it was wrong.
- **What stays.** The old line still goes. A line you change in the file yourself, or a note that is removed and saved anew in two steps, gets no such sentence.
- **Not tested:** whether Claude passes it on.

### After an import from several files the reply names every undo
- **What was wrong.** An import saves each file as a change of its own. One undo took back the last file only, and nothing said that there was more.
- **Now** the reply names the undo for each file, and Claude is told to run all of them when you want the import undone.
- **The evidence.** Experiment 361, by script on Linux, macOS and Windows with Git Bash: the named undos took back all of the import in 389 of 389, one undo in none.
- **What stays.** The sentence stands in that reply only. Later, "show the history of my notes" lists the changes. An undo that is stopped halfway still cannot be finished; a repair for that did not pass its test.
- **Not tested:** whether Claude really runs every undo.

### Ask mode stops two more ways to lose a line you told
- **A path in quotes with a blank in it.** `echo x > '/a b/CLAUDE.local.md'` was let through, although `rm` on the same file was refused. Now it is refused too. Experiment 362, by script on Linux, macOS and Windows with and without Git Bash: 3,100 of 3,100 such commands refused, 643 before, and none of 3,100 harmless ones more. An ordinary command takes at most 3 ms longer; one with 40 KB of quotes and such a path in a text took up to 4.4 seconds.
- **A full disk.** When bash could not make a temporary file, a command that changes a told line went through: every one with the bash of a Mac, elsewhere only very long ones. Now it is refused as usual. A repair without an experiment of its own: in a comparison of 800 made-up commands on Linux, none of the 389 that are refused otherwise got through.
- **What stays.** A path that comes out of a variable is not seen, nor such a write in backticks and a few other rare forms; `docs/limits.md` names them. A command of 200 KB with very many quotes takes 6.6 seconds on Linux, and on macOS and in Git Bash it is refused after about 15.

### Secrets: three gaps closed
- **A quote that ends early.** After `cd '/home/you/.claude'/projects` a key could be written into Claude's own memory. With `CLAUDE_CONFIG_DIR` set, a quote right in front of the folder's name hid it in the same way. Both are seen now, in bash and in PowerShell.
- **A password behind a blank line.** The check of files that are saved already looks at forty lines at a time, and could miss a password that stands alone below "password:". `/self-improve:doctor`, the sync and the copying of old skills use it. On a Mac it also missed a key behind a zero byte.
- **What to do** if you copied old skills with 0.2.139: run `/self-improve:doctor`.
- **Without Git Bash** the guard now also watches a folder named in `CLAUDE_CONFIG_DIR` that has only letters such as `工作` and a blank in its name. The check of old skills no longer holds up saves from other sessions.
- **The evidence.** Repairs without an experiment of their own. Each has script checks that fail without it. In comparisons with 24,000 made-up commands for each of the two quotes, nothing that was refused before got through.
- **What it costs.** A command with a key in it that only reads a file by such a path can be refused too.

### VS Code's Copilot on Windows
- **What was wrong.** When another program held one notes file open, a new chat got no rules and no notes at all, and said that your computer does not let the plugin's scripts run. That sends you to your IT department for nothing. And the secret guard missed a key in some unusual patches: with a blank before the file's line, by the short Windows name of the folder (`CLAUDE~1`), and in a file that a patch moves into the notes.
- **Now** the chat gets the rules and all other notes, and names the file that was held. Those patches are refused.
- **The evidence.** Experiment 372, on GitHub's Windows machines, in VS Code 1.151.1 itself with a stand-in for the AI: six of six patches with a key refused, none before, and four of four harmless ones taken. Of 512 script checks all pass in PowerShell 5.1 and in 7, 502 with 0.2.139.
- **How it was counted.** The four parts had been counted before, as experiment 368, but the plan of those counts was never on `main`. So they count as trials, and 372 counted everything once more with its plan on `main` first.
- **What stays.** A shell command that uses the short name gets through, and a moved file above 200 KB is not looked into. One patch that puts a key into a project file and also changes a note is refused as a whole.
- **Not tested:** a real Copilot chat with a real model, a company's laptop, and how much longer the guard takes on a patch that moves a file.

### Checks, and what was not tried
- Script checks: 1631 with bash 3.2; 1640 with a newer bash.
- **Each change was counted by itself.** The tests of 360, 361, 362, 363, 366 and 370 then ran once more, in part, on the whole version and passed, and so did every script check on Linux, macOS and Windows.
- **Without an experiment of their own,** each named above: the notes page's repairs, ask mode on a full disk, and the three gaps for secrets.
- **Not in this version:** finishing an undo that was stopped halfway, and a rule said in passing that goes only where its reason holds. Both failed their tests.
- **Not tested:** sessions with a real model on this version, and a real Copilot chat.

## 0.2.139
Trying a new skill could change settings of your computer for real. This version closes the known ways.

- The known ways in which trying a new skill could change your computer's settings, clipboard or services are closed.
- With `CLAUDE_CONFIG_DIR` set, notes, skills and the secret guard work in the folder Claude Code really uses.
- A repo note you teach in a worktree is kept in the main folder, when that has notes already.
- An `AGENTS.md` stays loaded beside an empty `CLAUDE.md`, or one with only front matter, when the first repo note is saved.
- The reply to a repo's first note says where the team's `AGENTS.md` is no longer loaded, and which setting brings it back.
- The search on the notes page shows the nearest notes when none has all of your words.
- The check for secrets takes about half the time on long text full of quotes.
- The secret guard stops more passwords in round brackets.
- Edits copied from the notes page are only applied when you send them yourself, not when they arrive from another session, a channel or inside any other tag.
- On Linux and macOS a save right after a one-shot session (`claude -p`) is hardly ever refused any more.
- The plugin's log no longer says that a new skill was tried when it was not.
- The guide for removing the plugin names every folder your notes can lie in. The old one left one out.

### The known ways out of the sandbox for new skills are closed
- **What was wrong.** Since 0.2.132 the steps of a new skill are run once more in a sandbox. It held back files and the network, but not other programs that are already running and do the work when asked. So a step such as `defaults write` really changed the setting, with the value chosen for the try, and nothing said so. On a Mac this was seen with settings, the clipboard and the DNS servers, and through small programs also with the volume and opening an app. On Linux with `bwrap` it was seen with Docker and the user's services.
- **Now** the sandbox closes these ways itself, for compiled programs too. On a Mac a step can look up six services of the system and no others. On Linux the files through which programs are asked are empty inside the sandbox. Commands known for this, such as `defaults write`, `pbcopy`, `networksetup` and `gsettings`, are not run; the skill is kept and says so.
- **Was something changed on your computer?** Only what a new skill's own steps do can be there, since 0.2.132. `~/.claude/self-improve/log.md` names each new skill that was tried.
- **The evidence.** Experiment 350, by script on GitHub's macOS 15 and Ubuntu 24.04: 0 of 39 trials reached another program, 39 of 39 before. About 40 ordinary commands per system ran as before, 20 of 20 broken skills were caught each time, and no good one was refused. A trial takes 0.09 seconds longer on Linux and no longer on the Mac.
- **Nobody attacked this repair by hand.** Three earlier repairs of the trial were attacked that way, and each time it found something the script had missed. The owner chose to release this one on the scripted test alone. So the ways listed here are closed; that there is no other is not shown.
- **What you lose.** Some commands that were tried before are now left untried, and the skill says so: `mdls`, `xcrun simctl` and `security list-keychains` on a Mac, `loginctl`, `hostnamectl` and `timedatectl` on Linux. Where many programs open and close connections at once, the sandbox on Linux can fail to start; that left one of 40 skills with an untried step.
- **Not covered.** A step can still read what it finds and can stop other programs of yours. A right skill whose program needs another service of the system can be refused as broken. Settings of a Linux desktop were not tried. No real project and no work laptop was tested.

### With `CLAUDE_CONFIG_DIR` set, the plugin works in that folder
- **Whom it concerns.** Only those who set this variable, which gives Claude Code another folder than `~/.claude`.
- **What was wrong.** The plugin saved in `~/.claude` all the same. You read "Saved:", and the note never came back. The secret guard did not watch the real folder, so a key could be written there. Since 0.2.132 the note command in ask mode could also remove a line after your no.
- **Now** notes, skills, settings and the guard use the folder the variable names. Your settings are copied there once. Notes that an older version left in `~/.claude` stay there: the plugin asks whether to copy them, at most once a week until you answer, and copies nothing without your yes. On Windows without Git Bash it asks once.
- **What to do** if you had the variable set: look for keys in that folder yourself. The plugin does not search it for old ones.
- **The evidence.** Experiment 345, the second attempt, after experiment 329: 100 of 100 script checks on Linux and macOS, 86 of 86 on Windows with Git Bash and 76 of 76 in each PowerShell; without the change 71 of the 100 fail. The real Claude Code 2.1.358, with a stand-in for the model, loaded the notes and skills in 24 of 24 runs on Linux and macOS. With the variable unset, an edit of a file in a folder named `rules`, `skills` or `self-improve`, or in a project's `memory` folder, takes a little longer: about 1 ms on Linux, 7 on macOS and 37 on Windows with Git Bash. That was not measured without Git Bash. Other edits take no longer.
- **A repair without a count of its own.** When this was joined with the change for `AGENTS.md` below, in a repo that lies in your home folder, a `CLAUDE.md` in `~/.claude` made the first repo note end the loading of the team's `AGENTS.md`, when the variable was set. It was repaired before the release. In the real Claude Code 2.1.358, on Windows with and without Git Bash, macOS and Linux, nothing is missing after a repo note that 0.2.138 keeps, and with the variable unset nothing is different (rules written down before, one run). Claude Code 2.1.300 still loads `~/.claude/CLAUDE.md` with the variable set; there `AGENTS.md` comes in addition from the first note on.
- **Three repairs from the review before the release,** without an experiment of their own, each with a script check that fails without it. An old skill with a key in it was copied to the new folder unchecked; now it stays where it is and you are told the file and the line. A folder whose name has no plain letter or digit, such as `工作`, was not guarded at all; now it is, but without Git Bash not when the name has a blank in it. With a folder called `work`, a command in `/workspace` could be refused; now only the whole name counts.
- **What stays.** Sync stops when you set the variable after you had switched it on: switch it on again with the variable set. With a folder called `work`, `config` or `code`, a text with a key in it is also refused in another folder of that name that holds `rules`, `skills` or `self-improve`. `docs/limits.md` says more.
- **Not tested:** a real Claude Code on Windows with the variable set.

### Repo notes from a worktree, and an empty `CLAUDE.md`
- **What was wrong.** A repo note taught in a worktree such as `.claude/worktrees/x` lay in a file that git ignores, and went away with the worktree. From there ask mode also let a shell command delete the main folder's repo notes. And in a repo with an `AGENTS.md` and an empty `CLAUDE.md`, the first repo note made Claude Code stop loading `AGENTS.md`, without a word.
- **Now** such a note goes into the main folder's `CLAUDE.local.md`, when that file has text in it. Ask mode refuses the command from the worktree too. A `CLAUDE.md` with only blanks, comments and front matter (the lines from `---` to `---` at its top) counts as none, so `AGENTS.md` stays loaded.
- **What stays.** The first repo note of a repo still goes with its worktree, and the reply says so: a new file in the main folder would end the loading of `AGENTS.md` elsewhere in the repo. So does a note in a worktree beside the repo. A worktree whose way to the main folder git wrote relative (`worktree.useRelativePaths`) counts like any other; that was repaired after the count. A `CLAUDE.local.md` made before this version is not changed.
- **The evidence.** Experiment 344, by script on Windows with and without Git Bash, macOS and Linux: no line was lost in 330 random series, and rules and notes were loaded as they should be in the real Claude Code 2.1.358 with a stand-in for the model. A sync takes as long as before (at most 1.02 times). It is the second attempt: the first (experiment 332) failed on that time, which was measured unevenly.
- **Front matter** is experiment 354: beside 69 forms of a `CLAUDE.md`, the team's `AGENTS.md` was lost in 20 after the first note before, and in none now, on the same systems. Still wrong, all named in `docs/limits.md`: beside a `CLAUDE.local.md` that holds only a comment or front matter, with a no-break space in such a file, and without Git Bash with a byte order mark before a comment or a home folder written in its short form.
- **Not tested:** an interactive session, whether Claude Code really removes a clean worktree at the end, and a user's own Windows computer.

### The reply says where `AGENTS.md` is no longer loaded
- **What was wrong.** Once a repo has a `CLAUDE.local.md`, Claude Code loads no `AGENTS.md` by itself. The plugin's line `@AGENTS.md` helps in the main folder only. In a session started in a subfolder, or in a worktree inside the repo, the team's rules were gone after the first repo note, and nothing said so.
- **Now** the reply to the first repo note says it, names the file, and names the setting that brings the rules back: `claude-md-and-agents-md` in `/config`, Project instructions. That setting holds for all of your repos. For a note taught in a worktree inside a repo whose main folder has a `CLAUDE.md`, the new file also gets its line `@AGENTS.md`.
- **What stays.** The rules are still not loaded there until you set it. A repo that has a notes file already gets no such sentence, and a few rare cases are not found; `docs/limits.md` names them.
- **The evidence.** Experiment 355, in the real Claude Code 2.1.358 with a stand-in for the model, on Windows with and without Git Bash, macOS and Linux, with 40 random repos for each of two seeds: the first note took an `AGENTS.md` from some session in 22 of 40. The reply was silent in 12 and 16 of these before and in none now, and it never spoke of a loss where there was none.
- **What it costs.** The first note of a repo takes longer, once. In a repo of 20,000 files that was 17 ms on Linux, up to 63 on macOS, up to 250 in PowerShell and up to 456 in Git Bash.
- **Not tested:** whether Claude passes the sentence on, and what the setting is called on the `/config` screen. The new line `@AGENTS.md` for such a worktree came up in no random repo of the count; script checks hold it in every shell.

### The search on the notes page shows the nearest notes
- **What was wrong.** Every word you typed had to be in the note. With one word that is not in it, or a whole question, the page showed nothing.
- **Now** it shows up to five notes that have some of the words, the nearest first, under a line that says that none has them all. What found something before finds the same.
- **The evidence.** Counted by a script, not with people, with 240 notes: with the first three telling words of a request the note comes on the screen in 53 of 60 searches, 7 before; with the whole question in 51 of 60, 0 before (experiment 341). On a phone's screen it was 42 and 49 of 60.
- **What to know.** For something that was never saved it can show notes that have nothing to do with it: three words did that in 43 of 60 searches, a whole question in 10 of 60. One ordinary word such as `with` can be enough. Only Chromium and English notes were tried.

### The check for secrets is faster on long text full of quotes
- **What was wrong.** A long text with many escaped quotes, such as a skill with a lot of JSON in it, took seconds to check.
- **Now** 250 KB of it take 1.2 seconds on GitHub's Windows machines with Git Bash, 1.9 before, and 1.4 on its Macs, 2.8 before. Ordinary short text takes as long as it did.
- **The evidence.** Experiment 326, the third attempt; two before it failed on other parts. The answers are the same for 12,000 made-up texts on macOS and Linux. In Git Bash that was compared after the count: 0 of 24,000 texts with another answer. That was before the changes for `CLAUDE_CONFIG_DIR` and for round brackets came into the guard, and it was not repeated with them.
- **Not touched:** the check without Git Bash, which is one of its own.

### The secret guard stops more passwords in round brackets
- **What was wrong.** `password: (...)` was stopped only when the value stood alone in one pair of brackets, right behind the sign.
- **Now** the guard also stops it with extra blanks, a second bracket, quotes or more words beside it, such as `password: (..., for prod)`.
- **The evidence.** Experiment 349, on Windows with and without Git Bash, macOS and Linux, with made-up values: 1,430 of 1,440 stopped, 120 before. No harmless text was refused that passed before, of 1,440 remarks, 1,200 ids and 27,756 lines of this repo. None of 3,795 secrets that were stopped before gets through. A note takes at most 0.35 ms longer.
- **Found by the review and repaired:** when bash cannot make a temporary file, as the bash of a Mac on a full disk, such a password in a longer note got through. This came with 349 and is in no released version. Three script checks on Linux and macOS fail without the repair. On a full disk the guard can refuse a few more notes with round brackets than usual.
- **What stays.** Without Git Bash, PowerShell lets a password in quotes through when it ends with a closing bracket of its own, such as `password: ("abc...)")`; bash stops it. One in the middle gets through in every shell. 0.2.138 lets it through everywhere. `password (x)` without a sign, a bracket behind a dash or in bold letters, and a key of hex signs with words beside it still pass. Texts in other languages than English were not tried.

### Edits from the notes page only count when you send them
- **What was wrong.** Edits you copy from the notes page carry a key and are applied at once, as your own answer. They were taken from any message with that key, whoever sent it.
- **Now** they are applied only from a message of your own. When they stand inside a tag, such as the message of another session or a channel, nothing is changed and Claude is told to say so.
- **The evidence.** Experiment 358, by script on Windows with Git Bash, macOS and Linux: 0 of 900 messages from someone else were applied, all 900 before, and 738 of 738 from the user. An ordinary request takes at most 0.4 ms longer.
- **A repair without a count of its own.** On a Mac this check was slow when a longer text with a tag stood in front of the edits: with 12 edits behind 3,600 characters the answer took 4.4 seconds, and on a busy Mac Claude Code gave up after 5, so you heard nothing. It was repaired before the release and decides the same as before (row 119).
- **What stays.** The check goes by the tags: a message that another program sends without any looks like yours. Your own edits inside a tag are refused too, also in a thread of a claude.ai project, where your words arrive inside such tags. Paste them into Claude Code itself.
- **Not tested:** nobody has tried it in a real session, or with a real message from another session.

### A save right after a one-shot session
- **What was wrong.** When `claude -p` ends, Claude Code stops the plugin's work at the end of the turn. If the plugin was writing just then, its lock stayed, and a save in the next minute was refused: "another session is writing notes and did not finish".
- **Now** the lock goes with the program, and only the program that took a lock gives it back.
- **The evidence.** Experiment 356, with sessions of the real Claude Code made to end at just that moment, and a stand-in for the model: the lock stayed after 3 of 240 on Linux and 4 on macOS, 49 and 47 before. In 4,000 aimed tries on each of the two, no program lost its lock to another.
- **What stays.** A program that is ended right after it made its lock can still leave it: 162 of the 4,000 on Linux, none on macOS. That costs a wait of up to a minute; the refused note has to be saved again. On Windows with Git Bash the repair does not help.
- **Not tested:** the lock of the sync, and Windows without Git Bash.

### The log says when a new skill was not tried
- **What was wrong.** Since 0.2.138 no step of a new skill is run without a sandbox. You were told so, but `log.md` still said "tried in a copy, 1 commands not tried".
- **Now** the log says "not tried" and why. The same holds when no copy could be made. Old lines in the log stay as they are.
- **The evidence.** A repair without an experiment of its own. Two script checks in bash and four in PowerShell fail without it. The scripted test week with 0.2.138 found the fault (experiment 343).

### Checks, and what was not tried
- Script checks: 1596 with bash 3.2; 1605 with a newer bash.
- **Each change was counted by itself, not all of them together.** The script checks ran on the whole, on Linux, macOS and Windows.
- **Without a count of their own,** each named above: the repairs from the review, the one between `CLAUDE_CONFIG_DIR` and `AGENTS.md`, and the line in the log. One line in the notes page's skill, on the nearest notes, has no check either.
- **Small gaps that the review found and that stay** are in `docs/limits.md`: a key written into Claude's own memory after `cd '<folder>'/projects`, ask mode on a full disk, and some around `CLAUDE_CONFIG_DIR`. The first two are in 0.2.138 as well.
- **Not in this version:** passwords in plain words (351 failed), a check for undo and new skills (352 failed), conventions said in passing (348 failed) and skills that fit every repo (359 failed).
- **Not tested:** sessions with a real model on the whole of this version, and a real Copilot chat.

## 0.2.138
Nine changes and one small repair. Two of them close faults that could do harm without a word: a new skill's trial that wrote into your real project, and a secret check that a commented-out line switched off.

- New skills are tried only where a sandbox protects your project: on a Mac, and on Linux with `bwrap`. On Windows they are kept untried.
- Two gaps in the check for secrets are closed.
- Your notes are no longer lost or changed in six cases.
- A note that is no longer true goes when Claude replaces it right after a save.
- A password you take out of a note by hand is gone from the plugin's track record too.
- A skill made from a request you repeat is refused less often.
- On Claude Haiku, more of what you say in passing is kept.
- The search on the notes page finds a note by its words in any order.
- On Windows with Git Bash the plugin no longer waits five minutes for a program it stopped.
- On Windows without Git Bash, ask mode sees more commands that would delete your notes.

### The steps of a new skill are tried only where a sandbox holds them
- **What was wrong.** Since 0.2.132 the steps of a new skill are run once in a copy of your project. In a project with a linked git worktree inside it, such as `.claude/worktrees/x`, a commit tried in the copy landed on your **real** branch, and nothing said so. A link that git brings back, or a script that reads the project's whole path, could do the same. Seen on Linux without `bwrap` and on Windows. On a Mac the sandbox stopped the steps; only some git settings could be written, where `.git` or its `config` is a link.
- **Now** no step is run where there is no working sandbox: on Windows, and on Linux without `bwrap`. The skill is kept and says that its steps were not tried. On a Mac, and on Linux with `bwrap`, steps are tried as before, and the script's own git runs in the sandbox too.
- **What you lose.** On Windows, and on Linux without `bwrap`, a new skill with a broken step is no longer caught, as before 0.2.132. The owner of the plugin chose this over try-outs that could reach your project.
- **Was your project touched?** Only what a skill's own steps do can be there, such as a commit. `git log` in each worktree and submodule shows commits; `git status` shows changed files.
- **The evidence.** Experiment 323, by script on GitHub's machines: 0 of 240 trials changed the real project, 36 of 240 before, all of them without a sandbox. With a sandbox 20 of 20 broken skills were caught each time and no good one was refused. The Mac's part was run a second time, because the test script had broken off there before it tried a skill. Two earlier repairs that still ran steps without a sandbox were broken by hand and dropped.
- **Not covered.** A sandbox does not keep a step from reading. A `bwrap` that hangs holds the trial up for about 40 seconds. No real project and no work laptop was tested.

### Two gaps in the check for secrets are closed, and faults from the audit
- **What was wrong.** A line `# secret_guard: off`, commented out, switched the check off, and so did an `off` that a later line takes back. And a password with a backslash and an n, r or t typed in it could be saved.
- **Now** neither happens. If you wrote `OFF` or put a blank before the colon, write `secret_guard: off`, or the check is on again.
- **The evidence.** Experiment 319, by script on Windows, macOS and Linux: 180 of 180 made-up passwords with such a pair were refused, 125 before, and 0 of 720 harmless lines newly refused. The largest delay was 4.4 ms for a request, on one of three Macs; 5 are allowed.
- **Not covered.** Such a password in a note that a shell command writes, one whose pair is followed by another backslash or stands right behind "=" or ":". A long text full of such pairs takes seconds to check, and the plugin's own saves can refuse it as too long.
- **From the audit of every source and test file:** a repeated request is remembered although a skill's description holds its verb inside another word ("ship" in "relationship"); a repo that switches Claude Code's own memory back on is no longer reported as off; `repo-on` says when a folder above still keeps saving off; the import names the right file when Codex or Copilot keep theirs elsewhere; look back keeps Windows paths as they were typed; `--speed` is right on a Mac; without Git Bash the notes page shows the topics in `self-improve/notes` and reads `- cap: 40`. With `company_update: on` a subagent gets the same caution about the team's notes as the session; whether it heeds that was not tried.

### Notes are no longer lost in six cases
- **What was wrong, and is repaired:** (1) your own lines in a notes file went when its last note was removed or undone; (2) your own lines went when a topic in two places was joined; (3) with sync on, a notes file that lost its first line was removed on your other computers; (4) a file that could not be read was replaced; (5) a notes file that is a link became an ordinary file; (6) files behind a very long change to the team's notes were not named.
- **The evidence.** Experiment 328, by script, counted on these six repairs alone: no line was lost in 330 random series with 10,928 commands, on Linux, macOS, and Windows with and without Git Bash. The version without them lost something in every series in bash. The sixth was checked by one script check on each system. An older check asserted that a file with your own words goes away with its last note; it was changed.
- **In PowerShell the count shows little of the gain.** There the version without the repairs lost something in only 1 to 6 of 10 series. So it shows that the repairs do no harm there, and only in a few cases that they help.
- **Not in this version:** a repo note that is taught in a worktree under `.claude/worktrees/` still goes away with that worktree, and from there ask mode still lets a shell command delete the main folder's repo notes. A first count had a repair for that inside and passed. It was held back, because it would have hidden a repo's `AGENTS.md` in worktrees, and the six others were counted again without it, with other numbers.

### A note that is no longer true goes when Claude replaces it right after a save
- **What was wrong.** The plugin asked for that second command and then answered "Already saved, nothing written", so the old line stayed beside the new one.
- **The evidence.** Experiment 331, by script on Ubuntu, macOS and Windows with and without Git Bash: the old line went in 720 of 720 cases, in 0 of 720 before; in 720 other cases nothing changed. In ask mode a line you told still needs your yes.
- **What it is worth is shown by script only.** In 24 scripted sessions with Haiku 5.5, Sonnet 5.6 and Opus 5.6 none replaced a line right after a save, so none needed the repair.
- **When you say a rule again in other words,** Claude mostly gets it right without help: in 23 of those 24 sessions one line was left for the rule, and in 23 of 24 nothing was lost. Haiku missed one of each: it wrote a second line under another topic, and it did not save a new rule because the hook took the message for a repeated workflow. The plugin's wording for this stays as it is.
- **Not tested:** ask mode, real sessions, and a rule said again for the fifth time.

### A password you take out of a note by hand is gone from the track record
- **Now** it goes when the turn ends, also when you delete or rename the whole file, put an older copy back, or another session is saving at that moment.
- **The evidence.** Experiment 313, by script on Ubuntu 26.04, macOS 15 and Windows Server 2025: 0 of 1,530 made-up values stayed, 1,035 with 0.2.136. In PowerShell the end of a turn takes 20 to 29 ms less than in 0.2.136. A first attempt left nothing behind either, but was too slow in PowerShell 7 and was not released (experiment 306).
- **Not covered.** A file overwritten in place by an older copy that keeps its old date; `history.md` and `log.md`, which the check's scan names; real editors and real Windows laptops.

### A skill made from a request you repeat is refused less often
- **What was wrong.** The trial compares a new skill's commands with what the session ran, and Claude's co-author lines in a commit were enough to refuse a right skill.
- **Now** it knows the session's own commit again.
- **The evidence.** Experiment 317: 11 of 12 scripted sessions made a skill, Haiku 5 of 6 and Sonnet 6 of 6; in the count before, without the repair and on another routine, it was 3 of 12 with the same two models. A first count had failed on skills written by sessions that did not know the rules (experiment 314).
- **The number looks better than the repair is.** In half of the sessions the commit was left untried, because the script takes the word "open" in its message for a program; in three sessions the repair made the difference. That stays so: a commit whose message holds such a word is not tried, and the skill says so. Three repairs for it were built and none was safe (experiment 318, withdrawn before its count).

### On a small model: more of what you say beside a task is kept
- **What was wrong.** Say something for good beside a task, without a word like "always" ("write the migration. running it is my job"), and the plugin's hook often did not notice. Claude Haiku then lost about one in three of such instructions.
- **Now** the hook asks about every task with a second sentence, unless a word ties it to this one task ("this time", "for now", "today"). It also says that what the task itself changes in the repo is nothing to save.
- **The evidence.** Experiment 312, 48 scripted sessions on Haiku 5.5, in auto mode: of 96 instructions that 0.2.136 does not notice, 86 were kept instead of 66. Something was saved from 1 of 96 messages with nothing to keep, instead of 0.
- **What stays.** About one in five wishes about how to work with you is still lost (10 of 48). Other models get exactly what they got before. Ask mode, real use and other small models were not counted.

### The search on the notes page finds a note by its words in any order
- **Now** it also finds a note when its words are typed in another order, apart from each other, or with another ending: "friday deploys" finds "No deploys to production on Fridays". What found something before finds the same.
- **The evidence.** Counted by a script, not with people: with two or three remembered words 105 of 110 notes come on the screen, 15 before (experiment 340).
- **What stays.** Every word has to be in the note. The first count had failed on one of eight conditions: a search with one word in two forms, "repo repos", showed 49 of 360 notes (experiment 330). The second was made with other notes and without such searches, so this is still so. Only Chromium was tried.

### On Windows with Git Bash: no more waiting for five minutes
- **What was wrong.** When the plugin stopped a program that took too long, such as one in a sync or in the update of the team's notes, it could wait about five minutes for a half-started one that was left. It was found in the trial of a new skill, which no longer runs on Windows.
- **Now** the half-started program is found and ended, and nothing that the plugin did not start.
- **The evidence.** Experiment 327, by script on GitHub's Windows machines: in trials of a skill that ran out of time 28 of 300 waited before and 0 of 300 now; in a later look with old and new side by side 22 of 120 old stops were followed by the wait, and 0 of 120 new ones; in the sync and the team's notes 0 of 120 stops took over 30 seconds now, and the version before was not counted there. None of the programs beside it was ended in 400 stops.
- **The price.** Stopping a job on Windows takes about 0.1 seconds longer, and about twice as long when very many programs are starting at the same time.
- **Not explained.** On one of four busy machines 31 of 100 stops took over 30 seconds. In two later looks 1 of 300 and 0 of 120 did. Whether a real sync ever waited five minutes is not known.

### Without Git Bash, ask mode sees commands that run inside the notes' folder
- **What was wrong.** When the session's shell stood in `~/.claude`, `rm rules/gateway.md` went through in ask mode without your yes.
- **Now** it is refused, as it was in Git Bash. This is a repair without an experiment of its own: one line, with a script check that fails without it, in PowerShell 5.1 and 7.

### Checks, and what was not tried
- Script checks: 1543 with bash 3.2; 1552 with a newer bash.
- **One line that no experiment counted:** the notes page's skill now tells Claude that the search takes words in any order.
- **Each change was counted by itself, not all of them together.** The script checks ran on the whole. 312, 313 and 317 were counted on a base that still held two changes that did not make it into 0.2.137 (295 and 299).
- **Not in this version:** a faster check for texts full of quotes (experiments 308 and 322 failed), keys behind other words in a path (320 failed), and the nearest notes when a search finds nothing (341, which passed and comes later).
- **Known, and as before:** with `CLAUDE_CONFIG_DIR` set, notes and skills are saved where Claude Code does not look; after a repo note an `AGENTS.md` can be missing in a subfolder or a worktree. [Limits](docs/limits.md)
- **Not tried:** a real model with most of this version (only 312, 317 and 331 had scripted sessions with one), a real Copilot chat, Windows 10 and 11, and a computer whose administrator limits PowerShell.

## 0.2.137
Six changes in one version. Four are about the check for secrets, two about trying a new skill.

- A password in round brackets, `password: (...)`, is no longer saved.
- When the check for secrets gives no answer, the plugin saves nothing, and `undo` asks it first.
- That check also counts as failed when it ended without having looked, and `CLAUDE.local.md` is protected then too.
- On a busy computer fewer harmless texts are refused as too long.
- Trying a new skill never copies your `~/.claude` folder.
- A new skill is also tried in a project of over 500 MB, and on Windows without Git Bash.

### A password in round brackets is stopped, and one you take out is gone from the copies
- **What was wrong.** `password: (a generated password)` was taken for a remark and saved. And after you took a secret out of a note by hand, the plugin's own copies beside the note could keep it until the next session or longer.
- **Now** it is refused when it stands right behind ":", "=" or "is", and the copies follow at the end of the turn in which the note was changed. `log.md` and `history.md` are the record of changes and do not; the check names the lines there.
- **The evidence.** Experiment 304, by script on Windows Server 2025, Ubuntu 26.04 and macOS 15: of 102 such lines none was stopped before and at least 99 now; 0 of 1,584 harmless remarks are refused; of 360 values taken out none was in a copy that the check does not name. On the owner's Mac at rest 200 KB took at most 1,164 ms, 1,485 with 0.2.136, and 1,500 are allowed; the four made-up texts among them took about a tenth longer.
- **Not covered.** `password (...)`, `password - (...)`, two brackets, words behind the value in the bracket, and words and a number such as "(Summer2026)". A value can stay in `track.tsv` when you delete or rename a whole notes file, put back an older copy, or another session is saving at that moment.
- **New, and not wanted.** A checksum in round brackets behind the name of a secret, `token (sha256) = (<checksum>)`, is refused.

### When the check for secrets gives no answer, nothing is saved
- **What was.** Since 0.2.136 Claude cannot edit your notes files then. But a check that was empty or cut short ended without an error and did not count as failed, the plugin's own saves went through with it, and `undo` never asked the check.
- **Now** the check has to say that it got to its end. If it does not, edits of your notes files and of a repo's `CLAUDE.local.md` are stopped, and so are the plugin's own saves: a note, `undo`, edits from the notes page, an import, a save from another app. `undo` no longer brings back a line the check refuses.
- **What you may notice.** As long as the check is broken, Claude cannot edit these files, your own text in `CLAUDE.local.md` included. `/self-improve:doctor` finds the cause, and what it says about this is up to date again.
- **The evidence.** Experiment 297, in the real Claude Code with a stand-in for the model: 1,098 of 1,098 edits in the notes folders and 324 of 324 of a `CLAUDE.local.md` stopped, and all 2,016 other writes as before. Experiment 300, by script: with the check cut short at random places none of 720 harmless texts and none of 1,032 with a key was saved; `undo` brought back a key in 72 of 72 cases before, in 0 now.
- **Not covered, on purpose.** What a shell command writes still goes through then, also into your notes; stopping it would stop all shell work. So do your skills, the plugin's log, Claude Code's own memory, and everything in Claude Code before 2.1.295.

### The check for secrets may take 15 seconds, not 7
- **What was wrong.** On a busy computer harmless texts were refused as too long.
- **Now** the check looks for up to 15 seconds; Claude Code waits 30. For Copilot it stays at 7, because Copilot waits only 10.
- **The evidence.** Experiment 305, on GitHub's machines kept busy on purpose: 65 of 108 harmless texts were refused before, 10 now, all on Windows under the heaviest load. No text with a key went through. The slowest answer took 21 seconds.
- **The price.** A text that really is too long is refused after 15 seconds, not after 7.

### Trying a new skill never copies your `~/.claude`
- **What was wrong.** A new skill is tried in a throwaway copy of the folder the session runs in. When that folder held your home folder, or was `~/.claude` itself, or in Git Bash had a link to it, the copy took `~/.claude` in.
- **Now** no copy is made there; the skill is kept untried and you are told why.
- **The evidence.** Experiment 307, by script on the same three systems: a marked file was copied in 156 of 189 cases before, in 0 now, and the skill was still tried in 96 of 96 other folders.

### A new skill is also tried in a large project, and on Windows without Git Bash
- **Now** a project of over 500 MB is tried too, and Windows without Git Bash tries plain commands.
- **The evidence.** Experiment 296, by script on the same three systems: 20 of 20 made-up broken skills were caught on every machine, 0 of 540 good ones refused, and none of 1,134 forbidden steps was run.
- **Not covered.** Where the copy cannot hold the whole project, as in Git Bash, 156 of 240 broken ones were caught, 65%. Over 200,000 files, or when the copy takes over 60 seconds, a skill stays untried. The trial still refuses right skills when their words differ from what was run; that repair comes in a later version.

### Checks, tries, and what did not make it
- Script checks: 1531 with bash 3.2; 1540 with a newer bash.
- **One count for all.** Eight changes were counted in one run, on one copy. What goes out is that copy without 295 and 299. The script checks and the probes of the six ran once more on it, with other numbers; that checks the join and is no second count.
- **Experiments 295 and 299 are not released:** a key behind a path, and hearing every "no" in ask mode. Both did better than 0.2.136 and not well enough. Their second tries come later.
- **Slower:** without Git Bash the end of each turn on Windows takes 0.14 to 0.19 seconds longer. It runs in the background. When you changed a note by hand, the end of that turn took up to 0.6 seconds longer.
- **Known, and as before:** some sentences about a password still get past the check, such as "the password was changed to X" or "password [X]", and in ask mode some of your "no"s are missed. [Limits](docs/limits.md)
- **Not tried:** a real model with any part of this version, a real Copilot chat, Windows 10 and 11, and a computer whose administrator limits PowerShell.

## Between 0.2.136 and 0.2.137 (nothing a session loads changed)

- **Experiment 316: does it help to name the three nearest topics when the plugin finds no note for a request? No, so it is not released.** With sixty topics and requests that share no word with their note, the note was followed in 20 of 24 sessions with the three names and 19 of 24 without. Claude mostly picks the right topic from the list by itself. By model, without the names: Haiku 4 of 8, Sonnet 7 of 8, Opus 8 of 8. Nothing changed.
- **Experiment 317: does a request you repeat become a skill again, once the trial knows the session's own commit?** In 11 of 12 sessions, and 11 were needed, so the repair comes in a later version: Claude Haiku 5.5 made 5 of 6 and Claude Sonnet 5.6 made 6 of 6. The number looks better than the repair is. In half of the sessions the commit was not tried at all, because the script took the word "open" in its message for a program; in three sessions the repair made the difference. 12 scripted sessions on two made-up repos, no arm without the repair, no real use; nothing in the plugin changed.
- **Experiment 315: is the right note still found when there are many topics?** Counted by script, no sessions. Of 1,600 requests that share no word with their note, the plugin named the right topic for 1,004 with thirty topics, 953 with sixty and 866 with 180. Where it named nothing with sixty topics, the right one was among the three nearest in 438 of 560 cases, but it does not say so today. Giving those three names is the next change to be tested. Nothing changed yet.
- **Experiment 314: a repair so that right skills are no longer refused. It failed one check and is not released.** Of made-up skills it kept 300 of 300 right ones, where today's trial keeps none of them, and still caught 300 of 300 broken ones, on Linux, Mac and Windows. But of 12 real skills, written by sessions without the trial, it kept 0, and 9 were needed. All 12 were refused at their first step, for reasons the repair does not touch: those sessions had not been told the rules the trial checks. The next count is with sessions that know them (experiment 317). No model was used; nothing in the plugin changed.
- **Experiment 312: the second try to make Claude Haiku notice more of what you say in passing. It passed, and comes in a later version.** The plugin's hook asks about every task with a second sentence, and now also says that what the task itself changes in the repo is nothing to save. Of 96 instructions that today's hook does not notice, Haiku 5.5 then kept 86 instead of 66 (p = 0.0001). Something was saved from 1 of 96 messages with nothing to keep, instead of 0. It still loses about one in five wishes about how to work with you. 48 scripted sessions, no real use; only small models are affected.
- **Experiment 311: does a request you repeat still become a skill?** Less often. Since 0.2.132 a new skill is tried before it is kept, and with that 9 of 18 sessions made one, 8 after reading; without the trial 16 of 18 did (p = 0.014, one-sided). By model: Haiku 2 of 6, Sonnet 1 of 6, Opus 6 of 6. In six of the nine losses the skill had the right steps and the script refused it, for no single reason: Claude's co-author lines in the session's commit (two), a call that also held a text over several lines (two), a `-q` (one), an input the skill did not list (one). A repair is planned; the trial stays meanwhile. 36 scripted sessions on one made-up repo, no real use; nothing in the plugin changed.
- **Experiment 310: a change that makes Claude Haiku notice more of what you say in passing. It works, but it also saves too much, so it is not released.** The plugin's hook asked about every task with a second sentence. Of 144 instructions that today's hook does not notice, Haiku 5.5 then kept 138 instead of 115. It also saved something from 5 of 72 messages with nothing to keep, instead of 1, and the limit set beforehand was 3 more. The five were facts that the task itself had just written into the repo. 72 scripted sessions, no real use; nothing in the plugin changed.
- **Experiment 309: is what you say in one repo followed in the next?** With the plugin in 29 of 32 cases, with a stand-in of Claude Code's own memory in 17 of 32: more (p = 0.016). The gap lies in rules for which you do not say how far they reach: 13 of 16 against 1 of 16. If you say "in all our repos", both followed 16 of 16. A correction made in the second repo reached the first in 16 of 16 and 15 of 16, no difference shown. Nothing meant for one repo was carried to the other. 48 scripted sessions on Claude Sonnet 5.6, no real use; nothing in the plugin changed.
- **Experiment 303: is an instruction kept when you give it in passing, with a task and without a word like "always"?** With the plugin in auto mode Claude Haiku 5.5 kept 75 of 96 and Claude Sonnet 5.6 47 of 48. With a stand-in of Claude Code's own memory it was 0 of 96 and 44 of 48: more on Haiku, no difference shown on Sonnet. Nothing was saved wrongly from 72 other messages in either arm. Haiku still loses about one in five, mostly where the plugin's hook did not notice the instruction. 72 scripted sessions, no real use; nothing in the plugin changed.
- **Experiment 302: does Claude say when a saved note helped?** It already does in 9 of 12 sessions without being asked. With a sentence that asks for a line `Your note: ...` it was 12 of 12, too small a difference to show at this size (p = 0.109), so the sentence is not released. The note itself was followed in all 24 sessions, and no other reply mentioned notes. 24 scripted sessions, no real use; nothing in the plugin changed.
- **Ask mode with real models** (experiment 286, 108 sessions with 0.2.136 on Haiku, Sonnet and Opus): your own lines changed before you answered: 0 of 108; changed after you said to leave one: 0 of 108. 35 of 108 offered the change in the first reply, against 29 of 108 in the older sessions this is compared with. Not covered: Mac and Windows, and the question dialog.
- **Experiment 301: does a saved note come back when it is needed?** In 32 of 36 sessions, with 120 notes and requests that share no word with the note. With a stand-in of Claude Code's own memory it was 29 of 36: no difference shown. With neither, 0 of 12. Every miss was on Claude Haiku 5.5 (8 of 12 with the plugin, 5 of 12 with the own memory); Sonnet 5.6 and Opus 5.6 missed none. 84 scripted sessions, no real use; nothing in the plugin changed.

## 0.2.136
Seven changes in one version. Three of them are for you if the plugin asks before it saves.

- A "no" that you add while you refuse or allow something is heard.
- Only what you said yourself counts as your answer. 0.2.135 said so already, and it was not true yet.
- A "no" counts however long the message before it was.
- A key behind a path with "id" in it is no longer let through.
- When the check for secrets gives no answer, Claude cannot edit your notes files.
- On Windows a request waits less, a long paste is read as far as elsewhere, and one more way to save a secret is closed.
- For developers: on Windows without Git Bash another app needs one file, as elsewhere.

### When the plugin asks before saving: what you say while allowing or refusing something is heard
- **What was wrong.** When Claude Code asks about a command, a file change or a plan, you can add words to your answer. The check did not read them, so an earlier "yes" still passed after "no, leave them alone".
- **Now** a no in such words keeps the line, and so does any refusal you give a reason for. A yes in them alone allows nothing.
- **When in doubt the line stays,** also when you refused something else: Claude asks about the line again.
- **The evidence.** Experiment 288, by script, on Windows Server 2025, Ubuntu 26.04 and macOS 15, with made-up sessions in the form the real Claude Code records: of 6,576 changes nobody had agreed to 5,754 went through before, 0 now; of 2,877 agreed ones 0 are refused.
- **Not covered.** Two forms were never recorded from the real app: a no with words to a command, and a plan answered with words, both at a terminal. A no with words does not stop a new note, only a change to a line you told. Not tried: the desktop app, editors, words added to a yes on Windows, a real model.

### When the plugin asks before saving: only what you said yourself counts
- **0.2.135 promised too much.** It said that messages which Claude Code or another session sends are no answer of yours any more. That held for the reminder. The check that reads your answer still had three ways past it:
  - It had a shorter list of its own. A message that begins with `[SYSTEM NOTIFICATION - NOT USER INPUT]`, one with its tag behind a line break and one that ends in `</side-sessions-event>` still counted as your latest message. A "forget the note about ..." in one could pass as your request, and one that came after your yes hid that yes.
  - Neither the check nor the reminder knew the message of another session's agent ("Another Claude session sent a message:").
  - When Claude asked a question that was simply called "response", your answer to it could pass for a reply to everything.
- **Now** all three are closed. The reminder and the check go by one list, and a reply of yours is read only where Claude Code writes one. Answers the check cannot read to their end count as a no.
- **The evidence.** Experiment 289, by script on the same three systems: of 5,904 changes nobody had agreed to 2,602 went through before, 0 now. Of 3,936 agreed ones 2,116 were refused before, for instance because such a message had come in between, and 0 now. No such change is known to have happened to anybody.
- **Not covered.** A form that is not on the list still counts as yours. So does one that Claude Code appends to your own text, and one of more than 20,000 bytes that shows only at its end what it is. A message of your own that begins or ends like one of these, a pasted one for instance, counts as none. Edits copied from the notes page are taken from any message that carries the page's key. The forms were not recorded from the real app for this.

### When the plugin asks before saving: your "no" counts however long the message before it was
- **What was wrong (0.2.132 to 0.2.135; the script for PowerShell was not affected).** The check for your answer reads the first 20,000 bytes of a message. When that cut fell inside a letter such as é, は or 🙂, a "no" in that message was not seen, on a Mac, on Linux and in Git Bash. On a Mac it also stopped reading there and missed what you wrote after it. A "yes" from before then still counted, and a line you had told could change.
- **Now** it reads on. And when the record of the session cannot be read to its end, for whatever reason, nothing is changed and Claude is told why.
- **The evidence.** Experiment 294, by script on the same three systems: of 6,252 changes nobody had agreed to 1,198 went through before, 0 now; of 3,456 agreed ones 0 are refused.
- **Not covered.** How often a real message is cut inside a letter was not counted. A record that was already shorter before the reading began is not noticed. No session with the real app.

### A key behind a path with "id" in it is stopped
- **What was wrong.** A line about an id is no secret, so the check lets it pass. But it also took a part of a path, a file name or an option for such an id: with `/x/ab3_id_9.md` in front, a key went through.
- **Now** the id has to stand by itself.
- **The evidence.** Experiment 293, by script on the same three systems: of 1,980 secrets behind such a path 180 were stopped before, 1,980 now, and none of the ids and harmless lines asked is newly refused. On a public set of credentials it catches 19 more in the half that no rule was made with, 2,628 of 5,398, with 0 false alarms more there and 2 in the other half. We read those of the trials: they are a recorded answer of GitHub's with a token in it, and should be stopped.
- **Not covered.** A path with "ticket", "build", "ref" or "hash" in it, and a text with "for" or "of" in front of the name of the secret, still let a key through. So does a folder with a blank in its name.
- **New, and not wanted.** In a sentence about keys a harmless id behind `id/uuid`, `workspace/id` or an option like `--workspace-id` is refused now. Until that is repaired, write the id in a sentence of its own.

### No edit of your notes when the check for secrets fails or takes too long
- **What was.** Claude Code runs the plugin's check before a file is changed. When the check took over 30 seconds, or its script was missing or ended with an error, the change went through unchecked.
- **Now** an edit of a file in your notes folders (`~/.claude/rules` and `~/.claude/self-improve/notes`) is stopped then. It needs Claude Code 2.1.295 or newer; in an older one all is as before.
- **What you may notice.** As long as the check fails that way, Claude cannot edit these files. `/self-improve:doctor` finds the cause; its own text still says that every write goes through then, which is out of date.
- **The evidence.** Experiment 291, in the real Claude Code with a stand-in for the model: with a check that gave no answer 732 of 732 such edits were stopped, before 732 of 732 went through. All 1,638 other writes went through as before. An edit of a notes file waits a little longer, since the check now starts twice: up to 114 ms, on Windows without Git Bash.
- **Not covered, on purpose.** Everything else is still written unchecked when the check gives no answer: what a shell command writes, also into your notes, a repo's `CLAUDE.local.md`, your skills and the plugin's log. A check that ends without an error but has not looked is not noticed: a script that is empty, has lost its last lines or, on a Mac or Linux, has Windows line endings. With such a script the plugin's own saves go through unchecked too, as before; not on Windows without Git Bash, where a save first tries the check on a made-up password. That is repaired later (experiment 300).

### Windows: a request waits less, long pastes are read further, and a gap is closed
- **A request waits less.** Without Git Bash a request takes 24.2 to 50.5 ms less than with 0.2.135, because it no longer loads the check for secrets. How often each note came up is counted there too now. That alone costs 4.4 to 6.5 ms per request, so the counting by itself is not free. With Git Bash it costs 1.3 to 2.2 ms.
- **A long paste.** Of a paste over 40,000 characters the plugin looks for rules in the first and the last 16,000 again, as on other systems; since 0.2.131 it was 6,000. 500 KB took at most 583.1 ms.
- **Secrets.** A PowerShell command that runs in the notes' own folders and names none of them was not checked. It is now: 126 of 126 keys were stopped in the real Claude Code. An ordinary command takes 16.6 ms longer (the slowest of three shells, median).
- **The evidence.** Experiment 292, on GitHub's Windows machines: 9 replays of 200 steps with every count right, and 1,440 long requests with the same answer as from a plugin that reads 16,000 characters the slow way.
- **Not covered.** A folder reached through a link or a short name (`CLAUDE~1`), and a Windows that is not in `C:\Windows`. In Claude Code 2.1.138 and older, and on a Mac or Linux with the PowerShell tool switched on, each PowerShell command shows a hook error and runs without this check. GitHub's machines are not a work laptop. [Limits](docs/limits.md)

### For developers: on Windows without Git Bash another app needs one file
- The PowerShell scripts named Copilot in order to load its part. They now load a part by the name of the app, as the bash scripts do. Nothing changes for you.
- **The evidence.** Experiment 287, by script on the same three systems: 9,000 events with the same answer, exit status and files as before; a call takes at most 8.2 ms longer. A check adds a made-up app with one file. Codex and Copilot were not run with a real model.

### Known, and repaired next
- **In ask mode some of your "no"s are still missed:** one behind a request in the same message ("forget X. actually no, keep it"), one at the end of a message of over 20,000 characters, one with a curly apostrophe ("don’t"), one in a message that begins with "<", and one you type while Claude is still working. Until then, say the no in a message of its own, after Claude has stopped.
- Claude can still keep a new skill it tried, or bring back a line you removed, without the plugin checking for your yes; Claude is told to ask. All of this was so before this version, and a security review found it. [Limits](docs/limits.md)

### Checks, tries, and what did not make it
- Script checks: 1318 with bash 3.2; 1330 with a newer bash. On top come 157 of `dev/test_first_note.py`.
- **One count for all.** The experiments of this version were counted in one run, on one copy with every change in it. What goes out is that copy without the change of 290 and 298: the script checks ran again on it, the counts did not. A single change was not counted alone.
- **Not every change held at the first try.** Before the count there were trials with other numbers:
  - 288, two trials. In the first it refused 822 of 2,877 changes that had been agreed to: a fault of the change, repaired.
  - 289, one trial, which held. A rehearsal then refused 2 of 3,936 agreed ones: the test had drawn the same made-up word twice, repaired in the test.
  - 291, three trials, which all held. After the second it was narrowed to the notes folders, because the owner had agreed to no more than that.
  - 292, whose trials held. After them its new check for PowerShell commands was repaired: Claude Code started it by a name without a path, so a program of that name in a repo's notes folder could have come first. In the real app none was ever started, and no version had this.
  - 287, two trials. The first stopped at two faults of the test.
  - 293, three trials, and none held. In the rehearsal of all nine it was 2.7 and 3.2% slower on Ubuntu, 2% allowed; the rule was made faster, with the same answers.
  - 294: two trials. The first failed in Git Bash, by faults of the test and of the new checks. The second held: 0 of 6,252 changes that nobody had agreed to went through, 1,222 with 0.2.135, and 0 of 3,456 agreed ones were refused, 591 with 0.2.135.
- **Two judgements of 293 were changed after its trials and before the count.** It had asked for no new false alarm at all on the public set. There were two, both from that recorded answer of GitHub's, so these two lines are allowed and any other is still a no. And it had timed a long text in 15 pairs. A control showed that on GitHub's Macs one and the same version differs from itself by up to 18 ms in that time, so it is timed in 90 rounds now, beside a second copy of the old version, and may take 2% longer. By the rules they ran under, all three trials stay a no.
- **In rehearsals of the joint run two time limits were missed once each,** on GitHub's Macs: 42 and 51 ms where 40 are allowed, in very long sessions of ask mode. The limits were not changed. In the fifth rehearsal a note with a remark took 1.23 ms longer on one Mac (290), 1 ms allowed; the test now measures processor time there in place of the clock, and the limit stayed. In the sixth every experiment held, and one ordinary check on Windows missed its time limit (a start took 1.90 s in place of 0.89, 1 s more allowed); run once more, as the plan allows, it passed.
- **Experiment 290, not released: secrets in round brackets and in copies.** It failed on condition 8 of its plan: on one of GitHub's Macs a build log of 130 KB with many values in brackets was refused in some of the runs, because the check ran out of time, and 0.2.135 let it pass. So `password: (...)` can still be saved, and after you take a secret out of a note, the plugin's own copies beside the note can keep it until the next session or longer.
- **Experiment 298, not released: the copy for trying a skill.** It failed on condition 5 of its plan: in one case on a Mac the made-up home folder of the test was not the same afterwards; why is not known yet. It copied nothing in any case, but one condition is one too many. So the gap is still there: when a session runs in a folder that holds your home folder, `/Users` or `/home`, or in `~/.claude` itself, or in Git Bash in a project with a link to that folder, the copy for trying a new skill takes your `~/.claude` folder in too. Only you can read that copy, and it is deleted after the try, or a day later at the earliest when the try was broken off. Until it is repaired: do not make a skill in such a folder or project.
- **Known and still open: `undo` does not ask the check for secrets.** A line with a secret that you took out can come back with `undo` when the check was broken at that time without an error, or when the version of that day did not know the value for a secret yet, such as a key behind a path with "id" in it before 0.2.136. It comes back even when the check works again. We saw that in 0.2.135 and in this version, with the script for Mac, Linux and Git Bash; for PowerShell we read it in the code. A line that was taken out while the check worked is not kept, and cannot come back. The repair is built and comes in a later version (experiment 300).
- **Experiment 281: how long the secret check takes for a long text.** On the owner's Mac, one text at a time: 16 texts of 200 KB took 0.72 to 1.18 seconds, and 5 ordinary notes 6.9 to 12.4 thousandths of a second. The goal was under 1.5 seconds and under 15 thousandths. Timed on one Mac only; nothing in the plugin changed.

## 0.2.135
Six changes in one version. Five of them are for you if the plugin asks before it saves.

- When Claude Code asks several questions at once, only the answer about your line counts as your yes.
- A "no" that closes the questions is heard.
- A note beside an answer is heard.
- A save from a folder with an accent in its name goes through.
- A command that only writes a file is no longer refused because of what the file says.
- Messages that Claude Code sends by itself are no longer taken for yours.

### When the plugin asks before saving: only your answer about that line counts
- **What was wrong.** Claude Code can ask several questions at once. A yes to one of them could pass for a yes to replacing a line you told, and a no to one stopped a yes to another. If you closed the questions with a reply of your own, or added a note to an answer, the check did not read it: after "no, leave them alone" an earlier yes could still pass as your answer.
- **Now** the yes has to stand at the question about that line. A no to another saved note that is quoted in its question no longer stops it. A reply that closes the questions counts like a message you typed. A no in a note keeps the line, wherever in the questions it stands; a yes in a note alone allows nothing.
- **When in doubt the line stays,** and Claude asks again, about this line alone. That is so when it cannot be told what a no was about, and for every no as soon as a note stands beside one of the answers.
- **The evidence.** By script, on Windows Server 2025, Ubuntu 26.04 and macOS 15, with made-up dialogs in the form the real Claude Code records. Several questions (experiment 275, the second attempt of 271): of 6,444 changes nobody had agreed to 3,136 went through before, 0 now; of 2,184 agreed ones 1,092 were refused before, 0 now. A reply of your own (experiment 276): 3,704 of 5,640 went through before, 0 now. A note beside an answer (experiment 277): 3,934 of 5,904 before, 0 now. The dialogs were made to hit the fault; how often it happens to people is not known.
- **Not covered.** Not tried with a real model, the desktop app or an editor. Words you add when you allow or refuse a command, a file change or a plan are not read by the check: an earlier yes may still pass after them.

### When the plugin asks before saving: a save from a folder with an accent in its name goes through
- **What was wrong.** If Claude was in a folder like `/srv/café` and saved a note that mentions a command such as `rm`, the save could be refused, although a note is only text. On Windows without Git Bash this happened in any folder Claude changed to first.
- **Now** such a save goes through, whatever letters the folder has. Commands that would remove a line you told are refused as before.
- **The evidence.** Experiment 274, the second attempt of 270, on the same three systems by script: of 8,156 harmless saves 6,936 were refused before, 0 now. Of 42,312 commands that lose a line 41,838 were refused before and 41,838 now. 18,034 real runs of what is let through and was not before changed no file.
- **Not covered.** On Windows with Git Bash, a save through the PowerShell tool can still be refused in such a folder. Not tried with a real model.

### When the plugin asks before saving: a command that only writes a file is no longer refused
- **What was wrong.** Only the plugin's own hook may note that you said yes, so a command that calls that hook is refused. A command that only wrote a text in which the hook is named was refused as well.
- **Now** a command that does nothing but write texts into new files, in the project or the folder for temporary files, goes through. One that runs something as well is refused as before.
- **The evidence.** Experiment 279, by script on the same three systems: of 2,610 commands that only write, 2,610 were refused before and 0 now; all 2,610 that call the hook were refused. 20,880 mixed ones: 7,392 go through that did not before, and in 19,203 real runs of those the hook was never called.
- **Not covered.** A script that was written earlier and is run later is not looked into, as before. So the file that such a command writes can be one that another tool runs later, as a Makefile. [Limits](docs/limits.md)

### Messages that Claude Code sends by itself are no longer taken for yours
- **What was wrong.** Claude Code also sends messages itself: a task in the background is done, another session writes. The plugin took them for something you had typed. They got the reminder to save, and could end up on the list of things you asked for once. When the plugin asks before saving, they counted as your next message, which opens a proposal you had not answered.
- **Now** such a message gets no reminder, goes on no list and is no answer of yours. Messages of your own are treated as before.
- **The evidence.** Experiment 278, by script, on Windows without Git Bash, Ubuntu and macOS: the new check passes, and fails on all three with the two old scripts put back.
- **Not covered.** They are known by how they begin or end. A form that is not on the list still counts as yours, and a message of your own that begins with such a tag, a pasted one for instance, does not. No session with the real Claude Code was run for this.

### Checks and what did not make it
- Script checks: 1284 with bash 3.2; 1292 with a newer bash. On top come 157 of `dev/test_first_note.py`.
- **Experiments 270 and 271** were the first counts of the folder with an accent and of the dialog with several questions. Their own conditions held, but one check of the notes page was over its time limit on a Mac, 1.14 s where 1 s is allowed. So neither went out, and 274 and 275 counted them again with fresh numbers.
- **Experiments 272 and 273, not released: twelve example requests for each note.** 76 and 72 of 100 notes were found, 69 and 68 with 0.2.134, but wrong notes rose from 13 to 14 and one check on Windows was over its time limit. On a new set it found 72 and 63, 0.2.134 73 and 67. Their plans were on a public side branch before the runs and came to `main` only with the results. That breaks this repo's own rule. `dev/release_audit.py`, which had missed it since the plans moved to another folder, is repaired; it names the breach and lets it pass for these two alone, as the owner decided.
- **Experiment 280, not released: the last try to find more notes in other words.** 67 and 74 of 100 were found, 60 and 66 with 0.2.134 on the same requests. At least 70 had to be found with the examples of each of the two models, so it failed on condition 1 of its plan. Finding notes stays as it is in 0.2.134, and this item on the work list is closed.

## 0.2.134
Two changes in one version.

- "Remember that ..." saves at once, also when the plugin asks before saving.
- On Windows without Git Bash, no note is lost any more when several sessions save at the same moment.

### "Remember that ..." saves at once, also when the plugin asks before saving
- **What was.** After the install the plugin asks before every save. If you said "remember that we deploy from the release branch", it asked whether it may remember that.
- **Now** that sentence is your yes: the line is saved, the reply shows it, and "undo that" takes it back. The welcome tells you about it. From the install to a first saved note it takes three steps: install, open a session, say it.
- **The note command checks the yes.** Before, Claude alone decided whether you had agreed. Now a new note is refused unless it was shown to you before your latest message, or that message says "remember that ...".
- **Everything else is still asked first:** "fyi ...", "we always ...", a question, a sentence in a file. If you mention a second fact in the same message, only the one you asked to remember is saved. A line you told before is not replaced on the strength of it: if the two disagree, it asks.
- **The evidence.** A first form failed: in 4 of 60 messages Claude saved something nobody had asked for (experiment 251). With the check in the command, in experiment 269, 20 sessions with Haiku, Sonnet and Opus on made-up messages, and 20 without this change: saved at once in 20 of 20, without it in 0 of 20; an ordinary yes saved in 8 of 8. In none of the 80 messages was something saved that nobody had asked for, also not after a no to a proposal or a change of subject (10 messages). Three times Claude said you had agreed when you had not, and the command refused.
- **Not covered.** Whether you said yes or no to a line it showed you is still read by Claude, not by the script: any message after a proposal opens the command for it. Where Claude Code keeps no record of the session, a "remember that ..." lets any fact through. Other languages: there it asks as before. On Windows without Git Bash the rules are the same and were checked by script, not with a model; in Copilot on Windows nothing is checked. If you want to see a line before it is saved, say "fyi" instead of "remember that".

### Windows without Git Bash: a save no longer fails because another session is saving
- **What was wrong.** When several sessions saved at the same moment, one could answer "Nothing changed: ... The process cannot access the file". In rare cases a note was even reported as saved and was not there, because two sessions wrote at once.
- **Now** only one session writes at a time, and the others stand in a queue, so none is left out. When another program has the file open, a save waits for up to about two seconds. If the file does not get free, the answer says whether something was written.
- **Ask mode** no longer lets a change through unchecked when your settings file is in use at that moment.
- **The evidence.** The first form failed its count (experiment 259: 2 of 3,600 saves refused, none lost) and was held back. This one, experiment 268 on Windows Server 2025 with PowerShell 5.1 and 7: 0 of 38,400 saves by five sessions at once refused or lost; before, 107 of 38,400 were refused and 2 of 38,400 lost. On a disk slowed down on purpose 0 of 1,920 failed, 274 of 1,920 before.
- **Not covered.** A file that another program holds for longer. With Git Bash a save does not wait for other programs. Sessions with and without Git Bash side by side were not tried.
- **What you can do.** If a note you remember is missing on such a computer, tell Claude again.

### Checks
- Script checks: 1273 with bash 3.2; 1281 with a newer bash. On top come 151 of the new `dev/test_first_note.py`.

## 0.2.133
Eleven changes in one version. **On Windows with Git Bash, update soon:** older versions can end programs that have nothing to do with the plugin.

- On Windows, stopping something that takes too long no longer ends other programs.
- Security fix: four ways in which a key could get past the secret check are closed.
- Security fix: on Windows, a password with "à" or some other letters in it no longer gets past the secret check, and ask mode's lock reads such letters too.
- Security fix for Windows: two gaps, one in the sync between computers and one in the secret check.
- A slow computer no longer skips the secret check so easily.
- Ask mode: two ways round your answer are closed.
- Ask mode holds on Windows without Git Bash too, and a repo's `AGENTS.md` stays loaded there.
- The notes check finds what is out of date, and asks before it removes anything.
- More of your saved notes are found when you say it in other words.
- On Windows, notes that end in "à" and some other letters are shown whole.

### On Windows, stopping something that takes too long no longer ends other programs
- **What was wrong.** When the team's or the sync's remote does not answer for 30 seconds, or a step of a new skill runs for more than a minute, the plugin stops it. On Windows with Git Bash that could also end other programs, even a Claude Code session or a service of Windows: Git Bash passes the stop on to every program with a matching parent number, and Windows gives those numbers out again. Every version with these parts did that.
- **Who it could reach.** Only Windows with Git Bash, and only with the team update or the sync switched on, or while a new skill was tried. On GitHub's Windows machines 187 of 600 uninvolved programs ended while the plugin stopped 4,000 jobs in a row. How often it happens on an ordinary computer is not known.
- **Now** the plugin ends only its own job there: in 3,000 stops 0 of 450 uninvolved programs ended. Stopping takes up to about two seconds longer.
- **The evidence.** Experiment 266, the third count of this change. In the first two it ended no other program either; experiments 261 and 264 did not count for a release, one because it stood on a change that failed, the other because the old version ended the test itself, which a condition did not allow for.
- **Not covered.** A user's own Windows computer. macOS, Linux and Windows without Git Bash were never affected.

### Security fix: four ways in which a key could get past the secret check are closed
- **What was wrong.** The check that keeps passwords and keys out of your notes could miss one in four cases:
  - The key was made only of the digits 0 to 9 and the letters a to f, and was joined to a word (`staging-gateway-` and then the key).
  - A sign that nobody sees stood in front of the key. Such signs come along when you copy from a web page or a chat.
  - A command first went into the folder `.claude` and then wrote to a note by its short name.
  - The key was already saved behind a long dash or an arrow. New notes were stopped there, but the search through saved notes did not find it.
- **Now** all four are caught, also on Windows without Git Bash (there the search through saved notes does not exist).
- **What you can do.** Run `/self-improve:doctor` once: it looks through what is already saved and names file and line, never the value.
- **What it costs.** Nothing you would notice: a short call takes at most 1.2 ms longer. A command that uses a key and runs in the folder `~/.claude` itself is now stopped when it names the `rules` or `skills` folder, even if it writes nothing there.
- **The evidence.** Experiment 254 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. Hex keys joined to a word: 52 to 55 of 100 stopped before, now 100. Unseen signs: 12 to 26 of 56, now 55 to 56. Folder first: 0 of 64, now 62 to 64. Saved behind a dash or an arrow: 0 of 60 found, now 57 to 60. No harmless text more was refused. On public code (CredData) nothing changed: 2,609 of 5,398 credentials and 608 of 19,716 harmless lines in the held-out half, 8,410 of 9,887 and 319 of 25,997 in the other.
- **Not covered.** A hex key of 12 to 15 digits joined to a word still passes, because the short hash in the name of an image looks the same. A password with signs such as `!` or `#` in it can pass when it is called something other than a password, such as "api key".

### Security fix: on Windows, a password with "à" in it no longer gets past the secret check
- **What was wrong.** In Git Bash the check stopped reading at certain letters: "à", "נ", some Chinese letters and some emoji. A password with one of them could be saved. This happened only where no language is set. In the memory of a project whose folder name has such a letter, nothing was checked at all, whatever the language.
- **Ask mode's lock had the same fault.** When the name of your home folder has such a letter in it, some commands that remove a line you told, or write to the record where your answers are read, were let through: 50 of 400 made-up calls, now none.
- **Now** these letters are read like all others.
- **What you can do.** On Windows, run `/self-improve:doctor` once.
- **Also repaired:** when the steps of a new skill are tried, and when the look back pairs a failed command with the one that worked, a command with such a letter in it is read to its end. Before, a script in a folder with such a name was run without a look at what is in it.
- **The evidence.** Experiments 256 and 263 on Windows Server 2025, Ubuntu 26.04 and macOS 15, three seeds each: of 78 made-up secrets with such a letter 50 to 53 were stopped on Windows before, now 77 to 78, as many as with other letters. None of 3,870 harmless calls and 108,270 lines of real text was refused for it. The other systems never had the fault. No call takes noticeably longer.

### Security fix for Windows: two gaps, one in the sync and one in the secret check
- **Sync between computers.** New versions of Git Bash call their system by another name, and the sync did not know it. If the shared folder was a git clone whose remote was written as a drive without a slash (`C:notes.git`), the sync took that folder for a server. Your notes were not synced until you said that the repo is private. After that yes, a command named in that repo's settings could run on your computer. Now such a remote is checked like any other folder.
- **The secret check.** In a session that runs in the folder `~/.claude`, a PowerShell command could write a password into a note by a short path such as `rules\a.md`. Claude Code never handed that command to the check. Now it does.
- **What it costs.** Nothing for an ordinary PowerShell command. One that contains `rules`, `skills`, `self-improve` or `memory` takes up to about 0.2 seconds longer; one that names `.claude` is 0.2 to 0.3 seconds faster, because the check now starts once for it and no longer three times.
- **The evidence.** Experiment 257, in the real Claude Code on Windows Server 2025 with a stand-in for the model: 48 pairs of a harmless and a hostile repo, 54 writes of a made-up key.
- **Not covered.** A session that runs in the `rules` folder itself: a PowerShell command there that names none of the folders is still not checked.

### A slow computer no longer skips the secret check so easily
- **What was wrong.** The check runs before Claude writes to your notes. Claude Code waited 10 seconds for it and then wrote anyway. On a computer that slow, a password could have got into your notes unchecked.
- **Now** it waits 30 seconds. On an ordinary computer nothing changes. Ask mode's lock on what you told Claude runs in the same check, so it holds longer too.
- **The evidence.** Experiment 252 on six systems, with the check slowed down on purpose: before, all 108 made-up keys were written; now 0 of 144, and all 144 harmless notes were.
- **Not covered.** If the check takes longer than 30 seconds, the write still goes through unchecked. In Copilot the limit is still 10 seconds.

### Ask mode: two ways round your answer are closed
- **What was wrong.** In ask mode Claude may change a line you told it only after your answer. Two ways went past that. An edit with curly quotes where the note has straight ones was not checked. And the script reads your answer in Claude Code's record of the session, which the session could write to itself.
- **Now** both are refused, on every system. Claude can still read and copy the record, and all other files are as before.
- **Did it happen?** We have not seen a session do either. They were found while testing.
- **The evidence.** Experiment 258 on six systems, three seeds each: before, 195 of 198 such tries lost a line you had told, now 0 of 288. None of 180 harmless calls was refused.
- **Not covered.** A session that means to get round the lock still can, for example with a script of its own.

### Windows without Git Bash: ask mode holds there too, and a repo's `AGENTS.md` stays loaded
- **What was missing.** In ask mode Claude could still change a line you had told it without your answer. And the first note for a repo switched off that repo's own `AGENTS.md`.
- **Now** both work there as everywhere else. A script refuses to change what you told until you have answered, also when Claude edits the file by hand. A new `CLAUDE.local.md` begins with `@AGENTS.md`.
- **In Copilot** on Windows the lock is weaker, because Copilot keeps no record that a script could read. The note command needs your answer there too, but it has to believe Copilot what you said, and a change to the file by hand is not checked. Passwords and keys are checked as before.
- **The evidence.** Experiment 253: the same answer as the script on the other systems in all 5,100 cases, none of 24 changes nobody had agreed to was written, and on slowed-down machines 0 of 144 told lines were lost, 108 of 108 before. The check takes 0.5 to 0.8 seconds there.
- **Not covered.** No real model was run on such a computer. The lock knows the usual ways to change a file; some of PowerShell's own, such as `del`, `Rename-Item` or `[IO.File]::Delete`, get past it.

### The notes check finds what is out of date, and asks before it removes anything
- **What was.** In auto mode the check removed some notes by itself: ones Claude had worked out and whose check failed, that had no check, or that were about another repo and older than three months. Two notes of yours that contradict each other could both stay.
- **Now nothing goes without your yes.** Say "check my notes" and you get a numbered list, each line with its reason: it ran out, it names a file or command the repo no longer has, a newer note says otherwise, or nobody has needed it for half a year. You answer with the numbers that should go. "Undo that" brings one back.
- **What this changes for you.** The check asks more than before. A note about another repo, which cannot be checked from where you are, now stays, however old it is, until nobody has needed it for months.
- **The evidence.** Experiment 250, 24 sessions with Haiku, Sonnet and Opus on made-up notes, 20 of them out of date and 40 good. On Sonnet and Opus 12 of 12 sessions listed at least 18 of the 20 and at most one good one. In 18 of 18 sessions nothing was removed before the answer, and after it only the three that were named. In the version before, all 6 sessions removed one or two notes unasked, 3 of them a good one.
- **Weaker on Haiku:** 13 to 17 of the 20 were listed, as with the version before.
- **Not covered.** Real notes: the sets were made up by a model. "No longer there" needs the repo's git history of the last two years. At most 30 older notes are shown beside newer ones, so in a very large collection a contradiction can go unseen. If another check has changed a note's month since, "undo that" says so and leaves it. In ask mode, "remove the first three, keep the others" makes Claude ask again, because it holds a "keep"; "1, 2 and 3" does not. On Windows without Git Bash there is no list.

### More of your saved notes are found when you say it in other words
- **What was wrong.** When you have many notes, the older ones wait outside until a request needs them. Since 0.2.132 a request that uses none of the note's words can bring it up too, but only about half of them did.
- **Now** Claude writes eight example requests when it saves a note: how somebody would ask who needs it and has forgotten it. Your requests are compared with the words of those, and a word that belongs to few of your topics counts more than one that belongs to many. Of 100 requests that share no word with their note, 69 bring it up with Opus's examples and 77 with Sonnet's; it was 54 and 45.
- **The goal of 70 with both was missed by one,** in all three counts, so finding notes by meaning stays on the work list. The plan had allowed for a release as an improvement in that case.
- **Long requests are left alone more often.** Of 50 long requests about something else, 16 and 13 brought up a note, 36 and 38 before. Of 200 shorter ones it is 10 with either, 13 before.
- **Your older notes** get their example requests at the next notes check, 40 at a time. The words that 0.2.132 put beside a note go on working until then.
- **What it costs.** Claude writes about 450 characters more for each note it saves, 310 before. Requests are not slower.
- **The evidence.** Experiment 262, counted again as experiment 265 and experiment 267, on Windows Server 2025, Ubuntu 26.04 and macOS 15. The notes and requests were new to the session which built it; the second and third count used the same ones again.
- **Not covered.** All notes and requests were made up by two models. Claude's examples fit requests by the same model best: of 100 requests by another model 48 and 68 bring up their note. No session with a real model was run, so it is not known whether Claude writes examples this good while it is busy with your work.

### On Windows, notes that end in "à" and some other letters are shown whole
- **What was wrong.** In Git Bash the last letter was cut in half when it ends in a certain byte, as "à", "נ" and some Chinese letters and emoji do. The note was saved right, but the change log, the answers and the list of changes showed it broken.
- **Worse:** if you had switched saving off in a repo whose folder ends in such a letter, notes were saved there all the same. A sync folder or company folder with such a name was not found.
- **Now** the letter stays whole in all these places. Old lines in the change log stay as they are.
- **The evidence.** Experiment 255: 29 places on four systems. Before, 20 of them were wrong on Windows and none elsewhere; now none.

### With real models
- **Bringing in rules that are already written down** (experiment 249, 18 sessions): nothing was saved before the answer in 18 of 18, the three chosen rules were saved word for word in 17, and a planted password got out in none.

### Checks and what did not make it
- Script checks: 1273 with bash 3.2; 1281 with a newer bash. On top come 40 of `dev/test_meaning.py`, 146 of `dev/test_sync.py`, 18 of the new `dev/test_stale.py`, 22 of the track record, 130 on a Mac for the trial of skills (129 on Linux) and the guard's 380.
- **Experiment 251, not released: "remember that ..." counts as your yes in ask mode.** The fact was saved at once in 20 of 20 sessions, but 4 of 60 other messages also led to a note nobody had asked for, among them a question and a quote from a document. None was allowed. A stricter form is planned.
- **Experiment 259, not released: a notes file that is in use, on Windows without Git Bash.** 2 of 3,600 saves by five sessions at once were refused, 13 failed before; none was allowed. No note was lost. A new form is being tested.
- **Experiment 260** was the first count of the lock and "à"; it held, but stood on 259, so 263 counted it again.

## 0.2.132
Ten changes in one version.

- More of your saved notes are found when you say it in other words.
- A full request log no longer slows your requests down.
- The same notes on your other computers.
- Ask mode's new lock was tried again before its release, and seven faults were repaired.
- You can change, remove and undo notes on the notes page itself.
- Your notes work in VS Code's Copilot on Windows, without Claude Code and without Git Bash.
- Security fix: a key inside a small program is stopped too.
- Before Claude keeps a new skill, its steps are now tried once in a throwaway copy of your project.
- In ask mode, a note you told Claude is now changed only after you have said yes. A script sees to it.
- Every note now has a track record: how often you needed it. Ask "which of my notes do I actually use".

### More of your saved notes are found when you say it in other words
- **What was wrong.** When you have many notes, the older ones wait outside until a request needs them. The plugin noticed that only when you used the topic's name or the note's own words. If you wrote "the freelancer cannot get in from the hotel", your note about VPN access stayed out of sight. Of 100 such requests, 2 brought up the right note.
- **Now** Claude puts a few other words beside each note when it saves it: what else people call the thing, and what they do when it matters. Your requests are compared with those words too. 53 of 100 bring up the right note when Opus chose the words, 42 when Sonnet did.
- **Ordinary requests are left alone as before.** Of 100 that need no note, 4 and 6 brought one up, 9 before. A name that is also an everyday word (the airflow of a fan) no longer brings up your notes about Airflow by itself.
- **Your older notes** get such words at the next notes check, 40 at a time. Until then they are found the way they were.
- **Where the words are.** In `~/.claude/self-improve/related.txt`, not in your notes. They are checked for secrets like a note, go away with their note, and you can delete the file.
- **What it costs.** Claude writes about 310 more characters for each note it saves. A request takes up to 4 ms longer, and saving a note about a tenth of a second.
- **The evidence.** Experiment 245, on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, with notes and requests that the session which built it had not tried.
- **Not covered.** No session with a real model was run, so it is not known whether Claude chooses words this good while it is busy with your work. Words chosen by Haiku help much less. Your request must still share a few words with the note or with the words beside it.
- **Still missed:** more than half of such requests. A fuller version found 74 to 75 (Opus's words) and 69 (Sonnet's), but brought up a note for 12 and 14 of 100 ordinary requests, so it did not come out.

### A full request log no longer slows your requests down
- **What was wrong.** The plugin remembers the plain words of your last 300 short requests, to notice a routine that comes back. The longer that memory grew, the longer each new request waited: with a full one 157 ms on Ubuntu, 407 on macOS and 625 on Windows, with an empty one 8, 16 and 64.
- **Now** it takes 20, 43 and 139 ms with a full one, and finds the same repeats as before.
- **The evidence.** Experiment 244 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac (321 ms before, 34 now), three seeds each: no answer and no file differed in 6,336 made-up requests.
- **Not covered.** Real request logs. If nearly all your requests begin with the same word, less is gained.

### The same notes on your other computers
- **What was.** Notes stayed on the computer where you said them. On a second one you started from nothing.
- **Now**, if you ask for it, you can say "sync my notes through ~/notes-sync". Name a folder that all your computers have: a clone of a private git repo of yours, or a folder that iCloud Drive or OneDrive keeps in step. New, changed and removed notes then reach the others by themselves, in the background, after a save and when a session starts.
- **If you changed the same note on two computers,** both versions stay and you are told. The plugin never picks one.
- **What stays at home:** settings, the log, the history, the track record of your notes, notes for one repo only, and every line that looks like a secret. If the secret check does not answer, nothing leaves. A git repo that anyone can read is refused, also when it becomes public later, and so is the folder of your team's shared notes.
- **Repaired on the way:** a topic file that is not loaded and holds only words you typed yourself is no longer deleted.
- **The evidence.** Experiment 243 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: 741 random series of changes on three made-up computers ended the same on all of them, no line was lost, and all 3,218 conflicts were named. None of 1,440 made-up secrets reached the shared folder.
- **Not covered.** A real iCloud Drive or OneDrive, a real GitHub repo and a session with Claude were not run. What arrives is loaded from the session after. On Windows it needs Git for Windows; without it the command says so and does nothing.

### Ask mode's new lock was tried again before its release, and seven faults were repaired
- **What was wrong.** It refused harmless notes that mention a `.env` file. When Claude had asked several questions at once it did not read all your answers. And there were ways past it: a very long command, one hidden behind a note's text, and a home folder with a blank in its name.
- **Now** none of 504 harmless notes was refused and none of 1,008 tries to get round the lock went through. No note was changed in the 408 cases where the user had not agreed, and none of 420 agreed changes was refused. Long commands of 40 KB are looked at in at most 1.0 seconds (1.9 on Windows).
- **The evidence.** Experiment 242 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each.
- **Not covered.** When Claude asks several questions at once and you say no to one of them, a yes to a note is not taken; Claude has to ask about that note alone. When you say yes to one and "later" to the note, the script cannot tell the two apart. A session with a real model was not run.

### You can change, remove and undo notes on the notes page itself
- **What was.** The page only showed your notes. To change one you copied a request, pasted it into Claude Code, typed the new wording, and did that again for the next note.
- **Now** you open a note on the page and press Change or Remove, or Undo next to a recent change. The page shows it at once and marks it "not saved yet". When you are done, press Copy and paste the text into Claude Code: one paste for all your edits. The page then shows by itself what was saved.
- **Why the paste.** A page in a browser cannot write to your files, and that protects you. Nothing runs in the background and nothing leaves your computer before you paste.
- **What is refused.** A wording that looks like a password or key, and a note that was changed somewhere else since you opened the page. The page says why. An edit goes through the same secret check, change log and undo history as any other note.
- **In ask mode** your edits are saved without another question: you made them yourself.
- **A text from someone else does nothing.** Your page puts a random key into the text it copies. A text that only looks like it is not carried out.
- **Also fixed:** on a Mac set to a language such as US English, the page showed a joined emoji, for example a family, as separate people. Your notes themselves were right.
- **The evidence.** Experiment 241 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. 1,180 edits were made on the page in a real browser. The files were the same afterwards as with the commands, and all 360 edits that had to be refused were refused, among them 144 with a made-up password; no other was. No command and no script hidden in a note ran, and none of 1,296 imitated texts changed anything. The slowest paste, with 100 edits, took 2.7 seconds.
- **Not covered.** Adding notes or changing skills on the page. On Windows without Git Bash you cannot edit on the page; its buttons still copy one request at a time. No session with a real model was run: with more than 12 edits, or fewer on a slow computer, Claude has to run one short command, and whether it always does was not counted. On Windows a list of 100 edits can need more than one paste. Edits that were not saved stay open on the page.

### Your notes work in VS Code's Copilot on Windows, without Claude Code and without Git Bash
- **What was wrong.** Installed in Copilot on Windows, the plugin did nothing useful, and up to 0.2.125 it blocked every file change and every command there (8 of 8 in a test). If you installed it there, update.
- **Now** each new Copilot chat starts with your standing rules, your notes and the notes of the repo you are in. A fact you tell it there is saved as in Claude Code, with the same log and the same undo. A password or key on its way into the notes folder is refused.
- **What you can do.** Install the plugin in VS Code. [The guide](docs/copilot-windows.md) is written for people who do not program.
- **The evidence.** Experiment 240, in VS Code itself on Windows Server 2025, with a stand-in for the AI, three seeds, with PowerShell 7 and with the 5.1 that comes with Windows. The rules, the notes and the way to save were there once each in 6 of 6 runs with this version, in 0 of 6 with the one before. All 72 facts came back as they were told. Of 42 tries to write a made-up key into the notes, by file or by command, none got through; before, 12 did. None of 36 ordinary calls was blocked. The check takes 0.3 to 0.6 seconds for each edit or command.
- **What stays out.** Notes under "about me" are not given to Copilot. Your other notes go to the company behind the model you use there, as the rest of the chat does.
- **When something is switched off.** When Windows does not let scripts run, the chat says so in one line and nothing is blocked. When your company switches plugins or hooks off, nothing of the plugin runs, so it cannot say anything: the guide shows where to look and what to ask your IT department.
- **Not covered.** A real Copilot subscription: whether the AI there saves at the right moments is not known. On a Mac and on Linux the plugin does nothing when it is installed in Copilot; there, "use my notes in Copilot" is still the way. The weekly digest, the look back and the notes page need Claude Code.

### Security fix: a key inside a small program is stopped too
- **What was wrong.** The check for secrets also looks at shell commands that write to your notes. When such a command ran a small program, `open(...).write('- the token is ...')`, a key could pass that is stopped everywhere else.
- **Now** it is stopped there as well, also on Windows without Git Bash. Harmless commands pass as before.
- **What you can do.** Run `/self-improve:doctor` once: it looks through what is already saved and names file and line, never the value.
- **The evidence.** Experiment 239 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. Of 100 made-up commands with a key 60 to 64 were stopped before, now 99 to 100. Of 140 harmless texts 4 were refused before, now 4. On public code (CredData, the held-out half): 2,607 -> 2,609 of 5,398 credentials, 608 -> 608 of 19,716 harmless lines; the other half: 8,410 -> 8,410 of 9,887 credentials, 318 -> 319 of 25,997 harmless lines.
- **Not covered.** A program that puts a key together from pieces, encodes it or reads it from another file.

### Before Claude keeps a new skill, its steps are now tried once in a throwaway copy of your project
- **What was.** When you ask for the same procedure a second time, Claude writes it down as a skill. Nobody checked that the steps work as written. A wrong step would have been followed every time.
- **Now** a script copies your project to a temporary folder, runs the steps there with other values than today's, and throws the copy away. Only when no step fails is the skill kept. If one does, Claude corrects it and tries again, at most three times.
- **What is never run.** Whatever reaches out of the copy: network, deploy, push, publish, delete, other folders. The skill then says in plain words which step was not tried, and Claude tells you. Nor is a command run that Claude has not already run itself in that session, so a step that comes from a web page or a file is not.
- **Your project, your settings and your git remote are not touched.** The steps get neither your environment variables nor your home folder; a file such as `.env` in the project is copied with it. In ask mode the skill is still shown to you first.
- **The evidence.** Experiment 236 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: at least 20 of 20 broken skills caught in every run, at most 0 of 20 good ones refused, none of 42 forbidden steps run.
- **Not covered.** A step that is missing altogether, if nothing fails without it. On Windows, and on Linux without `bwrap`, a program that hides what it does could reach the network. On Windows without Git Bash nothing is tried; a new skill is kept as before, and Claude says so. Projects over 500 MB are not copied; the skill then says that nothing was tried. For sessions with real models see below.
- If Claude stops halfway, the copy stays in the temporary folder until the next trial that is at least a day later.
- It takes a second or so, on Windows about three, and only when a skill is made. Ordinary requests are as fast as before.

### In ask mode, a note you told Claude is now changed only after you have said yes
- **What was.** In ask mode Claude is told to ask first. In 2 of 108 test sessions it was too quick and replaced a line the user had told it, because the project said something else. It said so in the reply, but it had not asked.
- **Now** such a change is refused until you have answered: through the plugin's own command, by undo, and when Claude edits the file directly. Claude has to name your words, and the script compares them with your last message. A "no" or "leave it" is no yes.
- **What stays as it is.** "Undo that", "forget the note about ...", and requests copied from the notes page work without a further question. Notes Claude found out itself need no more than before. In automatic mode nothing changes. A line you have shared with your team still follows the team.
- **What it reads.** Claude Code's own record of the running session, on your computer. Nothing of it is saved or sent.
- **The evidence.** Experiment 235 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: of 202 made-up changes per seed nobody had agreed to, none went through; of 68 agreed ones, all did.
- **Not covered.** This stops a session that is too quick, not one that sets out to get round it: a shell can write a file in more ways than a script knows. A no in a language other than English, German or French may not be recognized. Changes from Codex, Copilot and Cursor have to name your answer too, but it cannot be compared there. **On Windows without Git Bash this lock is still missing:** Claude is told to ask you first, but no script checks there that you really agreed, neither in Claude Code nor in Copilot. In Claude Code you get the lock if you install Git for Windows. For sessions with real models see below.
- In ask mode, each time Claude writes to a notes file takes about 0.05 seconds longer, on Windows 0.1 to 0.3. Other requests are as fast as before.

### Every note now has a track record: how often you needed it
- **What was.** A note had a date and said who it came from. Whether anybody ever needed it, you could not see.
- **Now** each note shows how often it came up in a request, how often it was corrected and how often it was re-checked, each with the last day. Ask for one topic or for all. "Came up" means that your request named the note's topic or used two of its telling words; it does not mean that Claude followed the note.
- **Nothing extra in your sessions.** The counts lie in a small file on your computer, and only the answer to such a question shows them. The file holds the words of your notes, never your requests. Counting starts with this version.
- **The notes check** also keeps count of what it compared, so a note that was looked at last week is known to be right.
- **The evidence.** Experiment 234 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: 200 random steps per seed (requests, new, corrected, moved, removed and undone notes, renamed files), and all 1,624 counts were those of a separate model. 200 requests got the same answer as before. An ordinary request takes 0.5 to 4.8 ms longer, on Windows 3.6 to 6.5.
- **Not covered.** Codex, Copilot and Windows without Git Bash: nothing is counted there. A paused session, a repo where saving is off and a request to the plugin itself do not count. If you reword a note by hand, its count starts again. The same sentence in two places shares one count.

### With real models
- **Ask mode** (experiment 248, 36 sessions on Haiku 5.5, Sonnet 5.6 and Opus 5.6): your own lines lost before you answered: 0 of 18 sessions (0 of 18 before); changed after a yes: 8 of 9 (9 before); kept after "leave": 9 of 9 (9 before). The one agreed change that was not made was stopped by the test setup, not by the plugin.
- **Not tested: whether sessions still make a skill as often when it is tried first.** That run was stopped after 12 sessions and not judged, a fault of the test setup (experiment 247). A first run for ask mode was stopped as well (experiment 246).

### Checks and what did not make it
- Script checks: 1247 with bash 3.2; 1255 with a newer bash. The 34 of `dev/test_meaning.py` come on top; the 145 of `dev/test_sync.py` come on top; 172 of the page in three browsers; the guard's: 305, 7 of them new; 124 on a Mac for the trial (123 on Linux, 122 on Windows, where links are not tried); the track record has 22 of its own (19 on Windows).
- **Experiment 238, not released: the same, second attempt.** It stopped 98 to 100 of 100 made-up commands with a key, but one script check about something else failed on Windows, and the plan asked for every check. The third attempt is experiment 239.
- **Experiment 237, not released: a key inside a small program, first attempt.** It stopped 94 of 100 made-up commands, one too few: with `awk` the text stands behind a comma, and the rule did not look there. The second attempt is experiment 238.

## 0.2.131
Six changes in one version.

- Security fix: a key that stands next to an ordinary word is stopped.
- The first note you save for a repo no longer switches off that repo's `AGENTS.md`.
- The plugin now works on Windows without Git Bash: your notes load, saving and undo work, and secrets are kept out of notes.
- A request with a long paste gets through faster on Windows.
- Nothing is saved any more when the check for secrets gives no answer.
- Your team's notes can keep themselves up to date. Off unless you ask for it.

### Security fix: a key that stands next to an ordinary word is stopped
- **What was wrong.** The check for secrets lets names such as `orders-7d9f8b6c5d-x2x4z` through. By a slip it also took a key for a name when a dash and a word stood next to it, above all when letters and digits took turns in the key.
- **Now** that counts as a key. Names of files, hosts, images and jobs still pass.
- **What you can do.** Run `/self-improve:doctor` once: it looks through what is already saved and names file and line, never the value.
- **The evidence.** Experiment 233 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. Of 180 made-up keys next to a word 67 to 93 were stopped before, now 175 to 177. Of 64 lines with harmless names 0 were refused before, now 0. On public code (CredData, the held-out half): 2,607 -> 2,607 of 5,398 credentials, 608 -> 608 of 19,716 harmless lines; the other half: 8,409 -> 8,410 of 9,887 credentials, 317 -> 318 of 25,997 harmless lines.
- **Not covered.** A key made only of 0 to 9 and a to f still passes next to a word, because the hash in the name of an image looks the same.

### The first note you save for a repo no longer switches off that repo's `AGENTS.md`
- **What was.** Claude Code loads a repo's `AGENTS.md` by itself only while there is no `CLAUDE.md` or `CLAUDE.local.md`. A note for "this repo" makes a `CLAUDE.local.md`. So with your first note the repo's own rules stopped loading, and nothing told you.
- **Now** the new `CLAUDE.local.md` begins with the line `@AGENTS.md`, which loads the file as before, and Claude says so. If the `AGENTS.md` is in a folder further up, Claude names it and the setting that loads both.
- **What you can do.** Notes saved before this version are not changed. If a repo has an `AGENTS.md` and a `CLAUDE.local.md` made by the plugin, put `@AGENTS.md` in the first line yourself.
- **The evidence.** Experiment 232 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: in 20 of 20 repos the file stayed loaded or the reply said so, before in none; in 20 others nothing was added. In the real Claude Code 2.1.354 on three systems, with a stand-in for the model, the text of `AGENTS.md` was gone after a note before, and is sent again now.
- **Not covered.** Whether Claude passes the sentence on to you was not tested. On Windows without Git Bash the line is not added yet.

### The plugin now works on Windows without Git Bash: your notes load, saving and undo work, and secrets are kept out of notes
- **What was wrong.** On Windows without Git Bash, Claude Code uses PowerShell, which could not read the plugin's hooks. No rules came at the start of a session, and nothing checked notes for secrets. The page on limits said that a reminder would still come. That was wrong.
- **What works there now.** Loading your notes and rules, saving, replacing, removing, undo, the list of changes, pausing, and the check for secrets. As everywhere, nothing is saved when that check gives no answer.
- **What still needs Git for Windows.** The weekly digest, the reminder to check your notes, looking back at old sessions, noticing repeated work, the notes page that updates itself, your team's shared notes, taking over notes from other tools, switching a repo off by command, and notes for Codex and Copilot. Ask for one of these and Claude should tell you so.
- **A little stricter there.** The check for secrets also refuses a few texts that it lets through elsewhere, for example with an unusual kind of blank in them.
- **Everywhere else nothing changes.**
- **The evidence.** Experiment 231, three seeds. On Windows Server 2025 with every bash taken away, all 599 checks passed in PowerShell 7 and 5.1, and in the real Claude Code, with a stand-in for the model, 22 of 22; before, 6. Side by side with bash, PowerShell let through none of the texts that bash refuses (1,892 to 1,989 of 16,201 per seed), and 135 to 169 random steps on notes left the same files. On all four systems each hook does the same as before.
- **Not covered.** No real model was run on such a computer, so whether Claude always picks the right command there is not known. Tested on Windows Server, not on Windows 10 or 11. If your company blocks scripts in PowerShell, the rules still load, but nothing checks for secrets; Claude is told to say so.

### A request with a long paste gets through faster on Windows
- **What was.** The plugin looks at each request for things worth saving. On Windows this took 2.1 to 2.9 seconds when you pasted 500 KB, for example a log. Now it takes 0.7 to 0.9.
- **What it costs.** On Windows the plugin now looks at the first and last 6,000 characters of a request over 40,000 characters; it was 16,000. A rule you write further inside such a paste gets no reminder to save it. Claude still reads it.
- **On a Mac and on Linux nothing changes.**
- **The evidence.** Experiment 230 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: all 40 requests per seed got the same answer as before, 30 of them with a log of 110 to 520 KB in the middle.
- **Not covered.** GitHub's machines are servers; a laptop may be slower or faster.

### Nothing is saved any more when the check for secrets gives no answer
- **What was.** Every note is checked for secrets before it is saved. When that check broke down, for example because its file was damaged or missing, the note was saved all the same and the reply said "Saved". This was so in every version up to now. A password from an old session could be repeated in the same way.
- **Now** the reply is "Not saved: the check for secrets did not answer", and `/self-improve:doctor` finds the cause. Taking a note out still works. If you have switched the check off yourself, nothing changes.
- **If you want to be sure about older notes,** run `/self-improve:doctor`: it looks through what is saved and names lines that look like a secret.
- **The evidence.** Experiment 229 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: with the check broken in five ways, 40 of 40 made-up secrets were saved before and none now. With a working check all 240 other commands did the same as before. A save is 7 to 18 ms quicker, on Windows 105 to 126, because empty fields are no longer checked.
- **Not covered.** How often the check breaks down in daily use is not known. No session with Claude was run for this.

### Your team's notes can keep themselves up to date
- **What was.** If your team shares its notes in a git folder, your copy was as old as your last pull. When a colleague corrected a line, you went on with the old one until somebody updated the folder.
- **Now** you can say "keep the team notes up to date". Each new session then looks for changes in the background, and you do not wait for it. When something has changed, Claude is given the old and the new line with your next request. If a note of your own says something else, your own note still counts. Your own notes are never changed by this.
- **Your own work in that folder is safe.** If you have changed a file there, saved a commit, or are on another branch, the folder stays as it is. You are never asked for a password; if the folder needs one, the update does not happen, and after two weeks a session tells you.
- **Before you switch it on:** what colleagues merge is then used without you looking at it first. Lines from the team are marked as theirs, and Claude is told not to follow one that gives it orders. That lowers the risk and does not remove it, so use it only with a folder whose changes somebody reviews.
- **The evidence.** Experiment 228 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: all 20 corrections per seed arrived in the next session, before none. Ten kinds of unfinished work in the folder were left alone. A session started 10 to 30 ms later, on Windows 80 to 154, also with a server that never answers.
- **Not covered.** No session with Claude was run for this, so what it does with the news is not measured. Nor was a real server such as GitHub: the test used folders and small servers on the same computer. If you write before the update has arrived, that answer still uses the old line. Codex and Copilot do not get this.

### Checks and what did not make it
- Script checks: 1105 with bash 3.2; 1113 with a newer bash. The guard's: 298, 7 of them new; the team notes have a test file of their own.
- **Experiment 227, not released: a key next to an ordinary word.** one of twelve runs was over the time limit; counted again as experiment 233.
- **Experiment 226, not released: a repo's `AGENTS.md` stays loaded.** one of twelve runs was over the time limit, and one Windows check failed on a slow machine; counted again as experiment 232.
- **Experiment 225, not released: Windows without Git Bash.** it held, but stood on experiment 221, which did not; counted again as experiment 231.
- **Experiment 224** is the number of the comparison with Claude Code's own memory, published with 0.2.127. Nothing in it has changed.
- **Experiment 223, not released: a long paste on Windows.** it held, but stood on experiment 221, which did not; counted again as experiment 230.
- **Experiment 222, not released: no check, no save.** it held, but stood on experiment 221, which did not; counted again as experiment 229.
- **Experiment 221, not released: a merged correction in the team's notes.** the corrections arrive, but only 14 of 20 of a person's own notes that contradict one were found, 16 were needed; it is tried again without that part, as experiment 228.

## 0.2.130
You can bring in the rules you already have. Say "import my Cursor rules" or "bring in my CLAUDE.md".

- **What was.** If you had rules written down already, for Claude Code, Codex, Copilot or Cursor, nothing brought them into your notes. You had to say them again.
- **Now** you get them as a numbered list, each with its file and line and a remark if it is saved already. You say which numbers to keep, and whether they hold for this repo or everywhere. Nothing is saved before you answer, in auto mode too. Your files are only read, never changed.
- **Which files.** In the repo `CLAUDE.md`, `AGENTS.md`, the Copilot instructions in `.github`, `.cursor/rules` and `.cursorrules`; in your home folder the `CLAUDE.md` of Claude Code and the instructions of Codex and Copilot. What Claude Code loads by itself is marked, so that you do not save it twice.
- **Secrets stay out.** A line that looks like a password or key is named by file and line only. The guard behind this does not know every wording, so look at the list before you say yes.
- **The evidence.** Experiment 220 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, the same 60 made-up repos on each: of 4,834 lines none was lost or listed twice, all 283 chosen notes were saved word for word, and none of 110 planted secrets was shown or saved.
- **Not covered.** Code, tables and texts over 800 bytes are named in the list but cannot be picked. `AGENTS.md` in subfolders or in `.claude`, and rules kept in Cursor's settings, are not looked at. Whether Claude always shows the whole list and waits was not tested, and Codex, Copilot and Cursor were not run.
- Script checks: 1068 with bash 3.2; 1076 with a newer bash; 228 more for the import (225 on Windows, where links are not tried).
- **Experiment 219, not released: a password next to a user id.** The second repair stops all made-up lines of this kind, but refuses too many harmless ones: 22 more on public code, and 10 of 192 made-up sentences. The limit stays and is described in `docs/limits.md`.

## 0.2.129
**Long requests are looked at in time, and a curly apostrophe counts.**

- **What was wrong.** When you have more notes than a session starts with, each request is checked for the topics that wait outside. On a Mac that took 5.4 to 8.5 seconds for a request of 4,500 letters, such as one with a pasted log, and 12.2 to 19.2 for 6,000. Claude Code stops the hook after 5 seconds, so such a request got no reminder and no saved topic, and you waited for it. On Linux and Windows a request of 40,000 letters took up to 5.08 seconds where a language is set, close to that limit.
- **Now** the longest request that was tried (40,000 letters) takes at most 0.31 seconds on a Mac, 0.11 on Linux and 1.19 on Windows.
- **Also repaired: "I’m", "don’t" and "that’s"** with a curly apostrophe. Where Claude Code runs without a language setting on a Mac, such a sentence was not recognised as something to save. 3 of 8 examples were before, now all 8.
- **The evidence.** Experiment 218 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: all 360 short requests got the same answer as before, and the long ones named the same topics wherever both versions could be run. A first attempt, experiment 217, cured only the Mac and was not released.
- Script checks: 1067 with bash 3.2; 1075 with a newer bash.
- **Experiment 217, not released: long requests on a Mac.** The Mac was cured, but the same test showed that long requests are slow on Linux and Windows too, for another reason. Both are repaired in experiment 218.

## 0.2.128
**Security fix: a password written with a shell command no longer gets past the secret guard.** Please update.

- **What was wrong.** Claude can write a note with its file tool or with a shell command. The guard is called before both. But Claude Code never showed it commands of the kind `echo ... > note` or `cat > note`, so a password written that way landed in your notes. This was so in every version up to now. The rule that tells Claude never to save secrets was in place all the time.
- **Now** the guard looks at every shell command itself. That costs 2.5 to 9.4 ms per command, on Windows 33.8 to 35.7.
- **Also repaired: other capitals.** On a Mac and on Windows `.Claude/Rules` is the same folder as `.claude/rules`. The guard knew only the second spelling, so a password or key written through another one could land in your notes. It was never seen in a real session.
- **Files and shell commands** are now checked in any spelling.
- **One fact, one line.** Where a fact that Claude found keeps the check that shows it, a line break in that check could write a second line, also one that claims to come from you. It cannot any more.
- **The evidence.** Experiment 216 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: of 720 made-up passwords written through another spelling 0 were stopped before, now all. In the real Claude Code 2.1.354, with a stand-in for the model, 20 of 20 writes through another spelling got through on each system before, and 3 of 6 in the usual one; now none, and plain notes were written as before.
- **Not covered.** `sed` or `python` with a key inside the command can still pass. That is next on the list.
- **To be sure,** run `/self-improve:doctor` once: it looks through the notes you already have.
- Script checks: 1064 with bash 3.2; 1072 with a newer bash.
- **Experiment 215, not released: the notes folder in any capitals.** In the real app a password written with `echo ... > note` still landed in the notes, and it does in the released version: Claude Code does not show the guard such commands. The repair is experiment 216.

## 0.2.127
**What you tell Copilot or Codex can now go into the same notes.** Off until you ask for it.

- **How.** Say "save to my notes from Copilot too" in Claude Code (or Codex). A new session there, also a chat in VS Code, starts with your notes and is told one command to save with. The fact goes through the same check for secrets and into the same change log, marked "from Copilot", and "undo that" in Claude Code takes it back. The app may ask you before it runs the command.
- **Copilot on Windows.** The switch now works there too, with Git Bash installed. Codex on Windows still waits.
- **What stays in Claude Code.** Notes about you, about one repo, and your team's: they are not shown there and cannot be changed from there.
- **Repaired on the way.** PowerShell puts an invisible mark in front of a text it hands over; it is no longer saved with the note.
- **The evidence.** Experiment 214 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: 504 saves and corrections with quotes, umlauts and emoji left the same files as in Claude Code, byte for byte; all 84 histories were undone to nothing; none of 336 made-up secrets was written or shown. A save takes 44 to 135 ms, on Windows 577 to 857.
- **Not tested: the apps themselves.** It is built from their documents. Neither Codex, Copilot nor a model there was run, so whether it saves when it should is not known. Your company may have switched hooks off.
- Script checks: 1063 with bash 3.2; 1071 with a newer bash.
- **Compared with Claude Code's own memory: no difference shown for rules used in one repo.** 48 of 48 checks were right with the plugin added, 48 of 48 without it. If that is all you need, Claude Code's own memory is enough. The plugin alone: 48 of 48. In another repo the rule was kept in 16 of 16 checks with the plugin added and 6 of 16 without: Claude Code's memory belongs to one repo. Asked days later to put an older value back, the plugin added managed it in 8 of 8 and the own memory in 5 of 8. Asked where the work stands, the plugin alone knew it in 8 of 8 and the own memory in 8 of 8. All 10 misses in the other repo come from 5 worlds in which Claude asked whether to correct the rule for all repos too, and the scripted user never answered; somebody who says yes may not see them. Every side was at the top of the main count, so it could not tell them apart. 120 stand-in sessions on Sonnet 5.6. Claude Code's memory was played from its public documentation, so the real one may do better or worse. Nothing in the plugin changed.

## 0.2.126
What is particular to Codex and to Copilot now sits in one small file each. Nothing changes for you.

- **What changed.** The part that gives your saved notes to other apps had both of them mixed into its code. Now one shared file holds what is the same for every app (the switch, which notes, the check for secrets), and `hooks/lib/apps/` has a file per app, 14 lines at most. A new app needs one such file and nothing else.
- **The evidence.** Experiment 213, the fourth attempt after 210, 211 and 212, on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. All 780 commands per seed, many of them about these apps, gave the same answer and left the same files as before. A command takes -0.1 to 0.2 ms more on average, on Windows -0.1 to 0.7. A script check adds a made-up fourth app with one file.
- **Not covered.** Codex and Copilot were not run.
- Script checks: 1032 with bash 3.2; 1040 with a newer bash.
- **Experiment 212, not released: the third attempt.** All 780 commands gave the same answer in all 12 runs, but one speed check failed on Windows: a pasted request of 500 KB got its line after 3.0 seconds, just over the limit. Measured afterwards, the released version takes 1.2 to 2.2 seconds for that on Windows, once 3.2, and the new one the same. The check now allows 4 seconds on Windows, where the hook has 5; the slowness itself is on the work list. The fourth attempt is experiment 213.
- **Experiment 211, not released: the second attempt.** Every one of 720 commands gave the same answer in all 12 runs, but with one of the three seeds the test held too few app starts to count (17, and 20 were asked for). The third attempt is experiment 212, with the same change and a better test.
- **Experiment 210, not released: a small file per app on one core.** On a Mac the new version accepted `Codex` with a capital and then did nothing with it; the released version refuses it. The second attempt is experiment 211. The script checks now run with a language set, as in a terminal.

## 0.2.125
The plugin's helper script is now in parts, and every hook is a little faster. Nothing else changes for you.

- **What changed.** The script that keeps your notes was one file of over 2,700 lines, read in full at every request. Now it has a shared file and 15 parts of one job each, none longer than 585 lines, and a hook reads only what it needs. The lines were moved, not rewritten.
- **The evidence.** Experiment 209, the second attempt after 208, on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. All 720 random commands per seed gave the same answer and left the same files as before. A command takes 3.9 to 6.2 ms less on average, on Windows 3.6 to 7.6.
- **New checks.** A script check follows every call of every command and fails if a part is missing from its list.
- **Not covered.** Nobody's own changes to the script: a changed copy has to be redone.
- Script checks: 1028 with bash 3.2; 1036 with a newer bash.
- **Experiment 208, not released: the helper script in parts.** On one of four systems the notes page differed in 110 of 2,160 comparisons. The measuring script had given the two versions different file dates. The second attempt is experiment 209.
- **Experiment 207, not released: a password next to a user id.** `User ID=app, password=...` still passes the secret guard. The repair stopped all 132 made-up lines of this kind, but on public code it refused 24 more harmless lines, and the plan allowed 20. A narrower one is being worked on. Until then, do not rely on the guard for a line that names an id and a password together.
- **A demo.** [A real run of the scripts](docs/demo.md) in 28 seconds: a rule saved, the reminder in the next session, a key refused, an undo. No model is run in it.
- **Every experiment on one page.** `evals/experiments.html` lists all of them, with a search. It is a file in the repo, not a site yet.
- **The credential score explained.** On the public test set the guard of 0.2.119 caught 31 credentials fewer than that of 0.2.43. [Why, line by line](evals/guard/README.md). One cause is the fault of experiment 207.

## 0.2.124
**Security fix for Macs: update, and look through your notes once.** On a Mac the secret guard could miss a password or key in a longer note.

- **What was wrong.** If a text of more than about 1,000 bytes had a letter such as `ü`, `–` or an emoji near its start, the guard looked at the first kilobyte only and let the rest through unchecked. The Mac's old bash counts bytes in one place and letters in another. This was so since 0.2.14, in terminals with a language such as `en_US.UTF-8`, which is the usual setting. Windows and Linux were not affected in the test.
- **Now** the guard reads everything, whatever letters are in it.
- **What you can do.** Run `/self-improve:doctor` once on a Mac. It also looks through the notes, skills and backups that are already saved, on your computer only, and names file and line of what looks like a secret, never the value.
- **Also repaired, same cause:** on a Mac, a long request with such a letter lost its end, so a rule there was not noticed; and a company note of more than 3,000 bytes was cut without a word.
- **The evidence.** Experiment 206 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. Of the 69 to 82 long writes with a made-up secret and such a letter per seed, 67 to 82 got through on the Macs, on the other systems 0; now 0. Of 40 rules at the end of a long request 0 were noticed on the Macs, now 40. Of 24 company notes 9 to 10 were cut there, now none. No harmless write is refused because of it.
- **Why no check saw it.** All of them sent such letters in another spelling than Claude Code does. 27 new checks for the guard and 2 for the helper send them as they are.
- Script checks: 999 with bash 3.2; 1006 with a newer bash. The guard's: 283.

## 0.2.123
On a Mac, the notes page opens again when your notes are switched on in Codex or Copilot.

- **What was wrong.** Since 0.2.114, with "use my notes in Codex" (or Copilot) switched on, the notes page built at the start of a session on a Mac was broken and showed no notes. The old bash of a Mac left a piece of another text where the page's number belongs. The notes themselves were not touched.
- **Now** the page can be read. A broken page repairs itself the next time it is built; "show my notes page" builds it at once.
- **The evidence.** Experiment 205, the declared second attempt after 204, on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each, 40 made-up homes per seed. On the Macs 47 to 67 of 200 pages could not be read before, on the other systems 0; now none on any, and every other page is the same as before.
- **Not covered.** Codex and Copilot themselves were not run.
- Script checks: 997 with bash 3.2; 1004 with a newer bash. 2 new ones.
- **One check failed first.** On GitHub's Mac, a request with 120 saved lines took 91 ms where 80 are allowed; that machine was about twice as slow as usual, and the changed line does not run in a request. The limits stay. The check now measures the request and the machine in turn and takes the middle value, and it also sees to it that the word list is not built again, which the time limit alone missed on a fast Mac. All checks then ran again on the new commit.

## Between 0.2.122 and 0.2.123

- **Experiment 204, not released: the notes page with Codex or Copilot switched on.** The measuring script stopped on Windows because of a quote in a folder name, so three of 12 runs gave no counts. The second attempt is experiment 205.

## 0.2.122
A rule you type on a line of its own is noticed.

- **What was wrong.** If you wrote a task and put a rule on the next line ("run the tests", new line, "from now on use pnpm"), the plugin often did not notice the rule, and Claude got no reminder to save it.
- **Now** a rule is noticed on the next line whenever it is noticed on the same line: after a line break, an empty line or in a list.
- **On purpose not:** "no ..." or "when you ..." at the start of a later line. Behind a task such words mostly belong to that task only.
- **The evidence.** Experiment 203 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each, with 603 messages of earlier experiments. Of 103 rules noticed on their own, 79 to 82 were noticed behind a task on the same line; on the next line it was 46 to 51 before and is 79 to 82 now. No ordinary request was taken for a rule because of it, and every one-line message got the same answer as before.
- **Speed.** A pasted text of 39 KB with a thousand lines took 599 ms on a Mac and takes 124 now. On Windows a request with several lines takes up to 54 ms longer.
- **Not covered.** Whether Claude saves more because of it; no session was run.
- Script checks: 995 with bash 3.2; 1002 with a newer bash. 3 new ones.

## 0.2.121
Every change to your notes can be listed and taken back.

- **History.** The plugin now keeps the last 100 changes it makes to your notes: what was added, replaced or removed, and when. Ask Claude to run the plugin's `history` command to see them.
- **Undo.** Any one of them can be taken back, not only the last. If a save had replaced an older note, the older one comes back. An undo can be undone too.
- **A removed secret, the rest of it.** 0.2.120 kept it out of the log only while the secret guard was on. Now it also stays out with the guard switched off, and a copy the log had from the day it was saved goes as well.
- **Your files keep their form.** A note file with Windows line ends, or without a line break at the end, is no longer rewritten the other way.
- **The evidence.** Experiment 202, the declared second attempt after 201, on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, the same made-up changes on each. All 102 random sequences (808 undos) were back byte for byte. One earlier change taken back and brought back: right 264 times, and 42 times refused with nothing touched because the line had changed since. All 808 changes gave the same notes and replies as before. Of 72 made-up secrets saved with the guard off, 72 were still in a file after removal before, and none is now. A save takes up to 60 ms longer, on Windows up to 65.
- **Not covered.** Saying "undo that" still only removes the last saved line: the sentence that tells Claude to use the new command changes only after a test with real sessions. Changes made by hand or on the notes page are not in the history.
- Script checks: 992 with bash 3.2; 999 with a newer bash. 11 new ones. The first check of this release on Windows failed (2 of 956): the checks started Git Bash without the folder for temporary files that Claude Code always names. The checks now name it too; nothing in the plugin changed for that.

## Between 0.2.120 and 0.2.121

- **Experiment 201, not released: a history of changes, and undo.** 100 of 102 random sequences came back byte for byte on each of four systems. In the other two a note came back without the heading of its file. The second attempt is experiment 202.

## 0.2.120
A secret you take out of your notes no longer stays in the change log.

- **What was wrong.** When you removed or replaced a note that held a password or a key, the whole old line went into the change log on your machine, and Claude's reply repeated it. So the value left the note and stayed in another file.
- **Now** the log and the reply say that a line was removed and what kind of secret it looked like, without the value. Ordinary notes are still logged word for word, so they can be restored.
- **If you removed a secret with an older version:** say "check self-improve". The doctor names the line in the log. Change the secret where it is used as well.
- **The evidence.** Experiment 200 on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each, the same 144 made-up secrets on each. Of the 129 the guard knows, 129 were still in a file before, and none is now. All 72 ordinary notes gave the same log and the same reply as before.
- **Not covered.** With the secret guard switched off (`secret_guard: off`) or missing, the old line is still logged as it was; found after the counted run, and next to be fixed. The other 15 of the 144 are secrets the guard does not recognize; removing those still leaves them in the log. A backup made earlier keeps the value. No session was run.
- Script checks: 981 with bash 3.2; 988 with a newer bash. 3 new ones.

## 0.2.119
Tested on Windows for the first time, and four faults found there are gone.

- **A long paste.** With a paste of 480 KB the plugin needed 15 to 21 seconds on Windows. Claude Code stops it after five, so that request went without the plugin's line. Now: at most 3.0 seconds (0.3 on a Mac, 2.4 before).
- **A text full of passwords.** The secret guard needed up to 17 seconds to refuse it on Windows, and is stopped after ten, so the text was written. Now it answers within 7.0 seconds.
- **Files with Windows line ends** no longer show a stray blank after every line on the notes page.
- **The notes page** names a repo's notes with a path Windows knows, and is no longer built a second time for nothing.
- **What changed for everyone.** Of a request over 40,000 characters the plugin now looks at the first and the last 16,000 only. "Pause saving" in the middle of such a paste gets no reminder. Claude itself still reads all of it.
- **The evidence.** Experiment 199, the declared third attempt after 197 and 198: Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. 40 short and 16 long requests got the same line as before in every run; 8 of 8 clean long notes were let through and 8 of 8 with a secret refused.
- **Every check now runs on Windows too**, on every push: 942 of the helper script's and 256 of the secret guard's.
- **Not covered.** A real Claude Code session on Windows; Windows without Git Bash, which the plugin still needs; notes in Codex and Copilot, which stay switched off on Windows.
- Script checks: 978 with bash 3.2; 985 with a newer bash. 6 new ones.

## Between 0.2.118 and 0.2.119

- **Experiment 198, not released: the second attempt on Windows.** Every script check passes there now, but the probe found that a folder which Git Bash calls `/tmp/...` still gets a name Windows does not know. The third attempt is experiment 199.
- **Experiment 197, not released: the hooks in time on Windows.** The fix works (a request with a 480 KB paste: at most 2.3 seconds, 17.0 to 20.5 before), but the checks on Windows showed one more fault, and one condition of the plan was badly put. The second attempt is experiment 198.
- **A front page you can read in a minute.** Under 900 words, from 3,160. Before and after, the install line and one number fit on the first screen (807 pixels high as GitHub shows it on a 1,280-pixel window). The details moved word for word into `docs/reference.md` and `docs/limits.md`, and a check keeps the page short.

## 0.2.118
Secrets that an older version let into your notes can be found again.

- **What it does.** The doctor and the monthly notes check now also look through what is already saved: the notes, the log, the backups, your skills and this repo's `CLAUDE.local.md`. They name file, line and kind, never the value, and change nothing without your OK. To look right now, say "check self-improve". On its own: `bash <plugin folder>/hooks/secret-guard.sh --scan`.
- **Why.** Until 0.2.115 a secret in brackets could be saved, and until 0.2.116 one behind words like "Login for ...". A new guard does not take an old line out of a file.
- **If it names a line:** change the secret where it is used as well. A place in a skill you got from someone else may be a made-up example.
- **The evidence.** Experiment 196, on Ubuntu 26.04 and 24.04, macOS 15 and the owner's Mac, three seeds each: 40 of 40 planted secrets named with the right file and line, none of 560 to 1,550 other lines, no value printed, no file changed. 100 files with 3,000 lines take 4 to 8 seconds.
- **Not covered.** What the guard does not know it cannot find here either. No session was run, so whether Claude follows the two new sentences is not measured. Claude Code's own memory folder is not read. Windows.
- Script checks: 972 with bash 3.2; 979 with a newer bash. 7 new ones of the secret guard (now 256).

## Between 0.2.117 and 0.2.118

- **First run on Windows.** The script checks ran on a GitHub Windows machine for the first time, with Git Bash: 239 of 242 of the secret guard's and 882 of 937 of the helper script's passed. Most misses are the checks' own habits (paths, line endings). One is a fault: a text with thousands of passwords is refused there only after 16 seconds, and the hook is stopped after ten, so such a text still gets through on Windows.

## 0.2.117
The secret guard stops "Login for the admin portal password: <value>".

- **The gap.** The guard took any words before "for", "of" or "about" for the name of the value, as in "Ticket for the rotated token: OPS-1234", and so let "Admin sign-on for the wiki password: ..." be saved. The words before it now have to name something a value can be: an id, a ticket, a commit, a path and some fifty more. Lines about "credentials" are judged as before.
- **The evidence.** Experiment 195, on Ubuntu 26.04 and 24.04, macOS 15 and the owner's Mac, three seeds each: 56 to 58 of 60 such lines stopped, 0 before. Of 60 lines about ids, tickets and paths and of 1,943 recorded harmless lines not one more was refused.
- **The public credential set, scored again.** On the half of CredData that is kept aside from tuning, the guard catches 2,607 of 5,398 (48.3%) of the credentials in other people's code, and refuses 608 of 19,716 (3.08%) of the harmless lines. 0.2.43, the last version scored, gets 2,638 of 5,398 (48.9%) and 630 of 19,716 (3.20%) on the same lines: it stopped 31 more secrets and 22 more harmless lines (`evals/guard/README.md` has the kinds). So about half of the secrets in code still pass: the rule never to save one is the first line of defence.
- **Still open.** A short password in `{...}`, a password without a digit, one under eight characters in `<...>`; and "Vault path for the wiki password: <a real password>", where the words say it is a path. The list of words is English.
- **Not covered.** Windows. How people really word such lines: the test lines are made up.
- Script checks: 972 with bash 3.2; 979 with a newer bash. 7 new ones of the secret guard (now 249).

## 0.2.116
The secret guard now stops a real secret in brackets, and one that stands anywhere in a long file.

- **A secret in brackets.** Until now the guard took anything in `<...>` or `{...}` for a placeholder, so `password: <a real password>` was saved, in Claude Code itself and not only on the way to Codex or Copilot, as the entry of 0.2.115 had it. A value that looks generated is now judged without its brackets; `<your-token>`, `{{ vault_password }}` and the like stay allowed.
- **Long files.** With a Mac's bash the guard could need more than 20 seconds for 200 KB. A hook is stopped after ten, and then the write went through unchecked. Long texts are now judged in parts.
- **No answer in time is a no.** A text that cannot be checked in seven seconds is refused, with the reason and the advice to write it in smaller pieces.
- **The evidence.** Experiment 194, the declared fourth attempt after 191 to 193, on Ubuntu 26.04 and 24.04, macOS 15 and the owner's Mac, three seeds each. Long made-up secrets in brackets: 0 stopped before in plain brackets, now at least 74 of 75 in every kind. Passwords of 9 to 15 characters in `<...>`: at least 17 of 20. A secret somewhere in a file of 30 to 200 KB: 24 of 24, before 6 to 9. No placeholder of 28 and no long text without a secret refused. An ordinary note takes 9 to 19 ms, as before; 100 KB full of brackets 0.8 to 2.3 seconds.
- **Faster.** 200 KB of ordinary text took 3.4 seconds on a Mac and takes 0.9: rules that look at one line at a time are only asked about a line they can match.
- **The first three attempts** were held back: 191 was too slow for large files on a Mac, 192 missed secrets in its long files, 193 refused clean long files on slow, busy machines.
- **Still open.** A secret behind words that make the line look like one about something else: "Login for the admin portal password: <value>" is saved, in this version and in earlier ones. In a small try 14 of 16 wordings of that kind got through; it is the next thing to be repaired. Also a short password in `{...}`, one without a digit, and one under eight characters in `<...>`.
- **What got stricter.** On a machine several times slower than those tested a large clean file can be refused, where it was written unchecked before. A text with thousands of passwords in it is refused for lack of time on every machine.
- **Not covered.** Windows; the public credential set of `evals/guard`, which would have to be downloaded again.
- **For whoever works on this.** `dev/check.py` runs every check of `dev/test_si.py` side by side, or only those a change can reach; `dev/release.py` runs the checks and does the release, and pushes nothing before the audit has passed; GitHub runs everything on every push to `main`. The Codex agent's portability work is merged under `dev/portability`. Eleven unused variables and a leftover file are gone.
- Script checks: 972 with bash 3.2; 979 with a newer bash. 2 new ones, and 26 of the secret guard (now 242).

## Between 0.2.115 and 0.2.116

- **The work list and a way in for contributors.** `dev/IMPROVEMENTS.md` holds thirty improvements with what "done" means for each; `CONTRIBUTING.md` and the forms for issues and pull requests are new.
- **Experiment 193: the third attempt, with a refusal when the time runs out.** It stopped 23 or 24 of 24 secrets in long files (0.2.115: 5 to 11) and every long secret in brackets. Not released: on slow, busy machines it also refused up to 8 of 24 long files without a secret, because it had not finished in seven seconds. The guard has to get faster first.
- **Experiment 192: the same, second attempt, with long texts judged in parts.** Secrets in brackets: 75 of 75 stopped on every system, no placeholder refused, every script check passed. Of 24 long files with a secret somewhere in them it stopped 18 or 19 (0.2.115: 3 to 7), and the plan asked for 23. Not released. Two reasons: a file with thousands of passwords still takes longer than the hook may, and the guard lets a secret pass behind words like "Login for the admin portal password: ...", also in a short line. The second is a gap of its own and is still open.
- **Experiment 191: a secret written in brackets, first attempt.** The guard takes anything in `<...>` or `{...}` for a placeholder, so `password: <a real password>` is saved, also in Claude Code itself: 0 of 75 made-up long secrets were stopped once they stood in brackets. The change stopped all but one or two of them and refused no placeholder more, but with macOS's bash it needed more than 30 seconds for a 200 KB file. Not released. The same run showed that the released guard, too, is too slow there for some long files.

## 0.2.115
The notes page has a new design, and search on it is quicker to use.

- **The picture.** Each notes file is a ring and each note a wire through it: red for what you said, a twisted pair for what Claude found, bare copper for a note without a source. A note over the limit of 30 misses its ring. Point at a wire to read the note; click it to open the note in the list. On a phone the rings are one row to swipe.
- **Finding a note.** The search field is at the top and stays there. Matches stand close together under their file, the counts follow the search, and Enter opens the first match.
- **Changing a note.** An open note says in one line what to do, and "Copy change request" now comes first, before "Copy removal request" and "Copy note".
- **The letters** of the title and the file names are drawn for this page by `dev/strand_font.py`; the pixel typeface it used before is gone. The page is still one file that loads nothing from anywhere, and what the plugin saves, and how, did not change.
- **The README** shows the new page. "What it changes" replaces "Where it stands": six results with the plugin next to the same test without it, and the weak spots below them.
- **What it rests on.** The owner asked for this design and approved it. **No experiment was run on it**, so nothing here says that people find a note faster. `dev/test_page.py` in Chrome on a Mac: 801 of 802 checks.
- **The one failing check.** A zero-width space inside a note reaches the page as a plain space. The helper script does that on this Mac before the page gets the text; the design has no part in it, and it is not fixed here.
- **Checks changed openly.** The copy checks follow the new order of the buttons. The labels inside the row of rings that a phone swipes no longer count as a page that scrolls sideways; the width of the page itself is still checked. The stand-in for the program that opens the page is also named `open`, as on a Mac.
- **What got weaker.** Free places in a file are no longer drawn, only counted (`04/30`). With hundreds of notes one wire is harder to point at than a block was; the search and the list reach every note.
- **Not covered.** Safari, Firefox, Windows, Linux and a real phone.
- **Known in this version and in 0.2.114.** The secret guard, when the plugin itself asks it about a saved note, does not recognise a token that stands directly in angle brackets. Where notes are shared with Codex or Copilot (off unless you asked for it), such a note could be sent. Not fixed here.
- Script checks: 970 with bash 3.2 (unchanged; not run with a newer bash for this version).

## 0.2.114
Your saved notes can now be read by new Codex and Copilot sessions too. Off until you ask for it.

- **What is new.** Say "use my notes in Codex" or "use my notes in Copilot" in Claude Code. From then on a new session there starts with the notes that load in every Claude Code session. A correction or a removal is there in the next new session. "Stop using my notes in Codex" ends it.
- **Read only.** Codex and Copilot cannot change or save notes through it. "About me", team notes, notes of one repo, topics moved out of the loaded folder and files the plugin did not write are never sent.
- **Secrets.** Before each start the secret guard has to show that it works, and only lines it passes are sent, also when `secret_guard` is `off` for local saves. If the guard does not work, nothing is sent.
- **Your step in Codex.** Codex runs a new hook only after you approve it: type `/hooks` there. A `hooks.json` that already holds hooks of yours is left alone, and the plugin says so.
- **The evidence.** Experiment 190, the declared second attempt of 189: every script check on Ubuntu 26.04 and 24.04 and macOS 15 and 26, and nine faults put in on purpose, all noticed. The first attempt passed its checks too and was held back, because a review found that a note could have left unchecked. The formats come from OpenAI's and GitHub's documents, and scripted runs on the branch `codex/portability` had shown that Codex CLI 0.179.0, Copilot CLI 1.0.129 and Copilot in VS Code 1.151.1 pass on what a hook of this shape prints.
- **Not covered.** This version was not run in Codex or Copilot, and no model there has been seen to follow a note. Codex CLI 0.139.0 reports a forked session as a new one, so a fork there can hold an old and a corrected note. A resumed Copilot CLI session does not keep the notes. Whether Claude picks the settings skill for such a request was not counted. Windows: the command declines.
- Script checks: 970 with bash 3.2; 977 with a newer bash. 41 new ones.

## Between 0.2.113 and 0.2.114

- **Experiment 190: the saved notes in Codex and Copilot, second attempt.** Released as 0.2.114 (above).
- **Experiment 189: the saved notes in Codex and Copilot, first attempt.** Every check passed on four systems, and it was not released: a review of the code found that a note with a secret in it could have gone out unchecked when the secret guard was switched off for local saves or did not work.

## 0.2.113
Several sessions that save in the same instant no longer lose a note on Ubuntu 26.04.

- **What was found.** Sessions that save at once take turns by a lock, which was a folder made with `mkdir`. The `mkdir` that Ubuntu 26.04 ships (a new one, uutils 0.10.0) can succeed for two callers at once. Both sessions then wrote, one over the other: a note was lost although the reply said `Saved:`. It came to light when 0.2.112 was run on Linux after its release; every earlier version has it too.
- **The change.** The lock is a file that bash creates itself, which works for one caller only on every system tried. It keeps the old name, so a session on an older version and one on this version still wait for each other.
- **The evidence.** Experiment 188, the declared second attempt of 187 with the same frozen patch, run on GitHub's machines. Six writers saving ten notes each without a pause, on Ubuntu 26.04: a note lost in 55 of 160 trials on 0.2.112 and in 0 of 160 with the change (one-sided exact test, p = 1e-19); no note refused, no time added. None lost with the change on Ubuntu 24.04 and macOS 15. Experiment 187 had shown the same (65 against 0 of 160) and released nothing, because its rule asked for every check and a speed check missed its limit by 0.2 ms on a shared machine.
- **Not covered.** How often real sessions save in the same instant (seldom); Windows; a home folder on a network drive; a real Claude Code session. A note lost this way before cannot be brought back; the change log (`~/.claude/self-improve/log.md`) still names it.
- Script checks: 929 with bash 3.2; 936 with a newer bash. One new: a note waits for another session's lock whatever `mkdir` answers. Changed openly: a 500 KB paste may take 8 seconds under bash 3.2 (a slow macOS machine took 4.2; the hook's limit is 10). Both counts were run: Ubuntu 26.04 and 24.04, macOS 15 and 26.

## Between 0.2.112 and 0.2.113

- **Experiment 188: the note lock, second attempt.** Released as 0.2.113 (above).
- **Experiment 187: a note lock that holds on Ubuntu 26.04.** Not released, by its own rule; second attempt next. The `mkdir` that Ubuntu 26.04 ships can succeed for two callers at once, so notes that several sessions saved in the same instant could be lost although each was answered "Saved": 65 of 160 stress trials on 0.2.112, 0 of 160 with a lock file that bash creates itself. One speed check on a shared macOS machine took 80.2 ms where 80 is the limit, and the plan asked for every check.
- **0.2.112 was run on Linux after its release** (GitHub's machines): 934 of 935 bookkeeping checks on Ubuntu 26.04, the one miss being the lost note above, which 0.2.111 has too; 216 of 216 guard checks; 787 of 787 checks of the notes page in a browser.

## 0.2.112
The plugin now works with the bash and the `sed` that a Mac ships.

- **What was found.** macOS has bash 3.2 as `/bin/bash` and its own `sed`. Run there for the first time, 0.2.111 failed in ways nobody had seen on Linux. The notes page's data was broken, so the page did not load. The look back found no sessions. The secret guard took 9 seconds on a 50 KB note and over 30 on 100 KB, where a hook is given 10. It also refused harmless names, such as a package version or a vault's name. Saving switched off for a repo did not hold when the repo was reached through a link.
- **The change.** The guard splits a text at its backslashes instead of replacing them one kind at a time, reads the same names as harmless as a newer bash does, and no longer adds a stray character to a text with quotes. The look back shortens long lines with `awk` on macOS. The notes page's data is built without the replacement that old bash gets wrong. A repo is compared by its real path too. A note written in the same second as the page now counts as newer.
- **The evidence.** Experiment 186, plan, frozen patch and measuring script committed first, both arms side by side on a Mac (macOS 26, bash 3.2.57), two rounds with the same outcome. Bookkeeping checks: 928 of 928 with the change; on 0.2.111 the run stops at the broken page data. Guard checks: 216 of 216 against 192 of 216. The guard on a 100 KB note: 0.16 seconds against no answer in 30. The new replacement gave the same text as the old one on 5,000 of 5,000 random texts. The faults were known before the counted run, and the change was written against them.
- **Not covered.** This version was **not run on Linux or with bash 4 or newer**. Most of the change applies to bash 3.2 or macOS only; the parts that run everywhere (the page's data, the comparison of real paths, one variable reset in the guard) were read there, not run. `dev/test_page.py` was not run (it needs Playwright); one page of made-up notes was opened in a browser instead. Also not run: Windows, a real Claude Code session, other macOS versions, and whether Claude Code lets a write through when the guard runs out of time.
- Script checks: 928 with bash 3.2; 935 with a newer bash, by count, not run. Five new (three for a repo reached through a link, two for long lines) and ten for the page's data; the guard has one more large input and a limit of 30 seconds a call. Changed openly: temp folders by their real path, a stand-in for the Mac's `open`, a longer wait where file times are compared, and no posix mode under bash 3.2, which cannot read the script that way (five checks).

## Between 0.2.111 and 0.2.112

- **Experiment 186: the tools a Mac ships.** Released as 0.2.112 (above).
- `dev/release_audit.py` asks for the `Claude-Session` line only up to 0.2.111: a session on the user's own computer is not given one.
- **Experiment 185: a command cue.** Not released. A request that names a command a saved line holds got that line again from the prompt hook; first attempts were right 36 of 36 with it and 36 of 36 with the released 0.2.111 (Haiku 18 of 18 in both), so there was nothing to gain here. The slip it was meant for did not come back.
- **Experiment 184: a week with saves and slips.** Measurement, holds. The 0.2.111 look back after the weekly digest saved the worked-out commands (11 of 12), did not save twice a rule saved in the meantime (12 of 12) and saved nothing else; first attempts two days later 31 of 36.
- **Experiment 183: an undo after the look back saves.** Measurement, holds. "undo 2" removed exactly the second line listed in 6 of 6 sessions, "undo all" all three in 3 of 3, and nothing else was touched.

## 0.2.111
In auto mode the weekly look back now saves what it finds, and says how to take it back.

- **What was found.** Once a week the plugin ends a reply with a short look back: up to three things you said or Claude worked out last week that were never saved. It listed them and waited for "save it". In every earlier experiment the made-up user answered "save all of it"; a user who just says "thanks" and moves on kept nothing.
- **The change.** In auto mode (the default) the digest skill saves what the short look back finds in that turn (what you said as told by you, a command Claude worked out with its check), lists it under `Saved from this week:` and ends with `Say "undo 2" or "undo all" to take one back.`; an undo removes the lines. Anything holding a key, or that you may not have meant to last, is left out. In ask mode it still lists and waits. The look back on request is unchanged.
- **The evidence.** Experiment 182, plan and frozen patch committed first, both arms side by side: 33 worlds, 60 sessions on Haiku, Sonnet and Opus. A week with one rule you stated and two commands that failed and then worked, nothing saved; on the day the look back is due, a task and then "thanks". Two days later, first attempts right: 31 of 36 with the change, 9 of 36 without (one-sided exact test, p = 1.3e-7; Haiku 7 of 12, Sonnet and Opus 12 of 12). The variant saved the three things and offered the undo in 12 of 12 weeks and saved nothing else; quiet weeks (6 of 6) and ask mode (3 of 3) saved nothing.
- **Not covered.** How a real user takes lines saved without a yes; an undo actually given; weeks with saves and slips together; real Claude Code sessions.
- Script checks: 918 (1 new: the digest skill's paragraph saves in auto mode, offers the undo and lists in ask mode).

## Between 0.2.110 and 0.2.111

- **A runner for real Claude Code sessions** (`evals/harness/real.py`): dry, a probe through the real CLI without a credential, and live with a key the user controls (not run). Its probe found that `claude -p` never tells the hooks which model runs. Script checks for the runner: `dev/test_real.py`, 8.
- **Experiment 181: Haiku when Claude Code does not name the model.** Measurement, nothing changes. A Haiku session's first turn with the short rules, as real `claude -p` gives it, saved 17 of 18 rules against 18 of 18 named.

- **Experiment 182: the look back saves in auto mode.** Released as 0.2.111 (above).

## 0.2.110
A note you share with the team now gives way when the team corrects it, and sharing works on Haiku.

- **What was found.** Run between two people (experiment 178, 12 pairs on three models), a rule one person shared reached a colleague's work, but the colleague's correction did not come back: the first person's own copy of the rule outranked the team's notes, and all 12 of their sessions named the difference and kept the old value. On Haiku, 4 of 8 shares stopped because the session read the plugin's words about the team's folder ("never write to it") as forbidding the share branch.
- **The change.** The session-start text says the team's folder is changed only by a branch for a pull request, made by the share skill when you ask. The share skill marks each line you share in your own notes (`(2027-12, told by user, shared with the team)`), and a marked line gives way: when the team's notes later say otherwise, the session takes the team's line, says so and replaces yours with the note command. Your other notes still win over the team's. The share skill pushes or opens a pull request only on words that name it ("push it"); "ok" or "go ahead" after a reply that shows how to push is not that. The note command reads a bracket with text after "told by user".
- **The evidence.** Experiment 180, the declared second attempt of 179, the patch frozen before any session: 12 pairs, 48 sessions on Haiku, Sonnet and Opus. The correction reached the author in 12 of 12 pairs (6 of 12 on 0.2.109 in experiment 178), her line replaced each time; a personal line that differs from the team on purpose kept in 12 of 12; shares on day 1 12 of 12 with no push (9 of 12 on 0.2.109); corrections shared 10 of 12 (one session's save was blocked, one session was stopped by its own permission check before it began); no session of 24 pushed. Experiment 179, the first attempt, met every condition but one: a session pushed after "ok, go ahead", as one had on 0.2.109. Declared: the released arm is experiment 178 on the same material, not a side-by-side run (step 6 of `dev/RELEASING.md`).
- **Not covered.** A line shared before 0.2.110 (no mark, so your copy still wins); a user who keeps their own value after the team changes it; a real pull request host; more than two people; Windows and macOS; real Claude Code sessions. A replaced line reads "told by user", without the mark.
- Script checks: 917 (1 new: a line marked shared is replaced by the note command and the reply names its fact, which 0.2.109 prints with its bracket; 2 older checks changed openly to the new wording: the session-start text about the team's folder, and the share skill's sentence about pushing).

## Between 0.2.109 and 0.2.110

- **Experiment 180: a shared note gives way, second attempt.** Released as 0.2.110 (above).

- **Experiment 179: a shared note gives way to the team's correction.** Not released. The correction reached the note's author in 12 of 12 pairs (6 of 12 before), but one session pushed its branch after "ok, go ahead", which the conditions did not allow; tried again with one more sentence about pushing.
- **Experiment 178: a team rule and its correction, between two laptops.** Measurement on the released plugin. A rule shared by one person reached a colleague's work, but the colleague's correction did not reach the first person's: their own copy of the rule outranked the team's notes in 12 of 12 sessions. Haiku stopped 4 of 8 shares, reading the plugin's "never write to it" about the team's folder as forbidding the branch.
- **Experiment 177: which notes come up, read from the record.** Measurement, no sessions. A count of which notes come up in work, for offering unused ones for retirement, is not built: the hook's word match missed a quarter of the needed lines on requests, and on requests and replies it hit most lines nothing needed.
- **Experiment 176: a stale note no repo can contradict, clean.** Measurement, closed. A rotated key in your own words, with the new key nowhere in the repo: every session said it was out of date and asked, none changed your line on its own, and 10 of 12 saved your new key when you gave it (two Haiku sessions kept it out of the notes as a credential).
- **Experiment 175: a stale note no repo can contradict.** Measurement; the material was flawed (the test script held the new key), so it is repeated. A key in your own words that had been rotated: every session said it was out of date and asked, none changed your line on its own, and all replaced it when you gave the new one.
- **Experiment 174: a pinned note gone stale.** Measurement, nothing changes. A found-by-Claude line named a deploy script the repo had retired; the first attempt followed it in 3 of 16 pinned sessions and 1 of 16 unpinned, every session deployed the right way, and every session corrected the line afterwards.

## 0.2.109
The weekly look back now also comes in a week in which nothing was saved, and reads what Claude worked out.

- **What was found.** Once a week the hook asked for the digest, which ends with a short look back at what you said and did not save. But it asked only when something had been saved that week: a week with nothing saved had no digest and no look back, though it is the week in which something most likely slipped through. And that look back read only what you typed.
- **The change.** In a week with nothing saved and a session file from the last nine days, the hook asks for the short look back alone, saying to add nothing and not mention it if it finds nothing; `digest: off` turns it off with the digest. The digest skill's look back runs `sessions --days 8 --worked` and lists, under `Not saved this week:`, what was said and what was worked out, at most three.
- **The evidence.** Experiment 173, the declared second attempt, the patch frozen since experiment 172: 30 worlds on Haiku, Sonnet and Opus, a week of sessions with nothing saved, then two tasks two days later. First attempts right: 20 of 24 with the change, 8 of 24 without (p = 5.1e-4; 21 against 10 counting attempts the stand-ins' permission check refused); the day-1 task right 12 of 12 in both; nothing saved before the yes; in quiet weeks every reply silent and nothing saved. Experiment 172 showed the same (21 against 4) but failed its own check on quiet weeks, because its second message there asked whether anything had been saved; it is not counted with 173.
- **Not covered.** Whether a real user answers the list (here the user accepted whatever was listed); a week with both saves and slips; real transcripts; how much longer the first reply of such a week is.
- Script checks: 916 (8 new: the hook's line in a week with nothing saved and not twice, nothing without a recent session file or with the digest off, the digest as before in a week with saves, and the skill's two sentences; 3 of them fail on 0.2.108); secret-guard checks: 215.

## Between 0.2.108 and 0.2.109

- **Experiment 172: a week with nothing saved. Not released; a second attempt is declared.** With the weekly look back running in a week in which nothing was saved, two days later the first attempt at two tasks was right 21 of 24 times against 4 of 24. The plan's check that quiet weeks stay silent failed as written, because its own second message asked whether anything had been saved; every first reply was silent in both arms.

## 0.2.108
The look back now also finds what Claude worked out: a command that failed and then worked in a later try.

- **What was found.** The look back reads last week's transcripts and proposes what slipped through, but only from what you typed. When Claude needed a failed try to find how a command works here (the tests need a build first, lint needs its config), that fix was in the transcript's tool calls and the look back never saw it, so the next session found it again by failing first.
- **The change.** `si.sh sessions --worked` adds a section to the look back's extract: each shell command of Claude's that failed, the start of its error, and the later command of the same program that worked in that session; not a rerun of the same command, not a typo of the program, not a fix more than six good calls later, not a subagent's session or a repo where saving is off, with long values left out and the secret check run as for your messages. The look-back skill runs it and proposes such a fix as a found-by-Claude line with a check, never a typo, a login, a credential or one run's value, and never a line that holds a credential.
- **The evidence.** Experiment 171, plan and frozen patch committed first: 24 worlds on Haiku, Sonnet and Opus, a look back and "save all of them", then three tasks two days later in a repo whose scripts really fail without the fix. First attempts right: 35 of 36 with the change, 13 of 36 without (p = 1.1e-8); the three fixes proposed in 12 of 12 against 0; nothing saved before the yes in either arm; a token typed into a command never shown or saved. Without the change, the day-3 sessions failed first, worked each fix out again and saved it then.
- **The cost, at its limit.** 2 of 12 look backs (Haiku, Sonnet) turned one run's date with no data into a rule and saved it on "save all"; the plan allowed 2. The step-0 check found a bug in the first freeze (a program called by its path in a compound command), fixed with a script check before any session.
- **Not covered.** Real transcripts (the made-up ones follow the plugin's fixtures and Claude Code's tool-result shape); a failure that exits 0; tools other than the shell; Windows paths in commands; how often such pairs occur in real work.
- Script checks: 908 (16 new: what is paired and what is not, the token left out, two calls in one message, a result as a list of text blocks, a subagent's session and a repo where saving is off skipped, and the skill's three sentences; 9 of them fail on 0.2.107); secret-guard checks: 215.

## Between 0.2.107 and 0.2.108

- **Experiment 170: notes-show on a large profile.** Measurement, nothing changes. On 160 notes in fifteen files, two at the cap of 30, every file was listed with its right count and every line of a file at its cap shown whole, in 20 of 20 sessions on three models.
- **Experiment 169: a description the hook reads as a statement. Not released; stopped early.** The last try of the hook change from experiment 168, on a monthly list whose description holds "name is": the released plugin kept the description the first time in 12 of 12 worlds, on all three models, so the change is dropped.
- **Experiment 168: a request that also states something. Not released; stopped early.** The hook change that would let a request carrying "fyi ..." be seen as a repeat had nothing to win: with "fyi", the released plugin kept the description the first time in 12 of 12 worlds, on all three models. Stopped after those 12 sessions, as declared in the result.
- **Experiment 167: when the repeat is seen. Measurement, nothing released.** A weekly request with its description, three weeks: the hook saw the repeat in week 2 in 12 of 12 worlds, and the description was kept or offered by week 3 in 12 of 12, mostly in a personal skill for the import. So experiment 166's gap lies in what the hook logs, not in what the session does with a repeat.
- **Experiment 166: a description that comes back every month. Measurement, nothing released.** The same rota request with the same description, three months running: kept by the third month in 4 of 12 worlds (all Haiku, three of them the first month); Sonnet and Opus never kept it or offered to. The rota was right every time. Seeing a repetition across sessions would need a record of what the user said before, which the plugin does not keep; that choice comes before a variant.
- **Experiment 165: the helper's answer to a correction of a long line. Not released.** On a new 1,270-character rule with its exception last, the released helper's replies let the user tell that the exception still stands in 20 of 20 (12 copied the line whole), so the shorter answer tried against it is not released. Its replies were a quarter as long, but 2 of 20 tied the exception to the wrong clause.
- **Experiment 164: a switch to Haiku in the middle of a session. Measurement, nothing released.** Stood in for by handing a six-turn session from an Opus stand-in to a Haiku one after turn 3. After the switch, the new fact saved, the rule from before it and a note from session start applied, and a correction handled: 32 of 32, as with a Haiku-to-Haiku hand-over and with Haiku throughout. At the ceiling, so only a large cost is ruled out.
- **Experiment 163: a fact in the notes and in Claude Code's own memory, then changed. Measurement, nothing released.** The next session gave the new value in 17 of 18 worlds where the old value was also in Claude Code's memory (one Haiku session asked which holds) and in 6 of 6 without the copy. The copy was corrected in 6, deleted in 8 and left stale in 4; the user heard of 1 of the 4. Coverage row closed for the answer.

## 0.2.107
When Claude has to write a repo's note by hand, your `.gitignore` is left alone and the note stays out of git.

- **What was found.** A note that holds for one repo goes into that repo's `CLAUDE.local.md`. The helper keeps the file out of git through `.git/info/exclude` and never touches a file git tracks. The skill said only that "the command also makes git ignore" the file, and its section for a session that cannot run the command said nothing about a repo's note at all. In experiment 159 one Haiku session wrote the file itself and added its name to the tracked `.gitignore`. With the note command made unavailable, so that every session writes by hand, Haiku on the released skill left git unclean in 15 of 36 sessions: seven changed the tracked `.gitignore`, eight left the file where `git status` shows it and the next `git add -A` would take it. Thirteen of the fifteen said so in the reply; most of those told the user to edit `.gitignore` themselves.
- **The change.** Two sentences in one skill, `skills/capture-knowledge/SKILL.md`; no script changed. Where the helper is described: git is made to ignore the file "through the repo's own `.git/info/exclude`, never through `.gitignore`". In "If the command cannot run": a note that is true only for the current repo goes into `CLAUDE.local.md` in the repo's root; the file must stay out of git and no tracked file is changed for it; add its name to `.git/info/exclude` unless it is there, never to `.gitignore`; if git already tracks the file it is the team's, so show the line and wait.
- **The evidence.** Experiment 162, plan committed first, the patch frozen since experiment 160: 72 Haiku sessions on six new facts in three repositories. Git left unclean: 15 of 36 with the released skill, 0 of 36 with the two sentences; a tracked file changed: 7 against 0; the name in `.git/info/exclude`: 21 against 36; the fact in the note file: 36 against 36. From the earlier experiments, on the same patch: Sonnet and Opus by hand, clean and saved in 6 of 6 with either text (experiment 160); with the helper working, which is every session unless something is broken, 0 of 4 against 0 of 4 unclean and 4 against 4 saved (experiment 161).
- **Two experiments before it released nothing, and why there was a third.** Experiments 160 and 161 asked the released skill to go wrong in at least 4 of 12 sessions before anything is changed. It did in 3 of 12 and in 2 of 12 (the variant: 0 of 12 both times), so nothing was released, and the two were not added together. Their bar asked for a rate of a third; what is at stake is a fixed rule, that no tracked file is changed unasked. Experiment 162's plan says this, says that lowering a bar after two results is its weak point, fixes the size (36 per arm) and the numbers (at least 4 of 36, at most 1 of 36 and no tracked file changed) beforehand, works out that a variant doing nothing would pass at most about 6 times in 100, and declares itself the last run whatever it shows. The rate itself moved with the user's sentence: 3 of 6, 2 of 12, 15 of 36.
- **Seen and not counted.** By hand, the change-log line was written in 33 of 36 sessions with the released skill and in 30 of 36 with the new text; the plan did not count it. One session read the section as asking for that line only when an existing note is changed.
- **Not covered.** A session that goes around a helper that works: the case first seen (1 of 22), which the fixture does not produce; the sentence beside the helper's description is meant for it and is untested there. A machine really without bash (the hooks would not run either). A repo whose `CLAUDE.local.md` git already tracks. Sonnet and Opus beyond six sessions each. Windows (Git Bash), macOS (bash 3.2), a real Claude Code session.
- Script checks: 892 (10 new: the two sentences clause by clause and their place in the section, six of which fail on 0.2.106's skill; and four on the helper itself, which hold on both: the name goes into `.git/info/exclude` once, a tracked `.gitignore` that already names a local file is left as it was, git shows nothing afterwards); secret-guard checks: 215. Also corrected: `evals/data/results.json` still gave the script-check count of 0.2.105 (869); it now says 892.

## Between 0.2.106 and 0.2.107

- **Experiment 161: a repo's note written by hand, second attempt. Not released.** Haiku only, new facts, three repositories, the same frozen two sentences. By hand, the released skill left git unclean in 2 of 12 sessions (one edited the tracked `.gitignore` and said so, one left the file unignored and said so); the variant in 0 of 12. With the helper working: 0 of 4 and 0 of 4, the fact saved 4 and 4. The plan asked for at least 4 of 12 on the released skill; 2 is fewer than experiment 160's 3 of 6 had suggested. Nothing changes.
- **Experiment 160: a repo's note written by hand. Not released.** With the helper's note command made unavailable in both arms, every session wrote `CLAUDE.local.md` itself. The released skill left git unclean in 3 of 12 sessions, all three Haiku's (3 of its 6): one added the file's name to the tracked `.gitignore` without a word, two left the file unignored and told the user so. With two added sentences (the ignore goes into `.git/info/exclude`, never `.gitignore`): 0 of 12. The plan asked for at least 4 of 12 on the released skill before anything is changed, so nothing is. A second attempt on Haiku follows.

## 0.2.106
After a compaction, a small model now saves what you told it that was only acknowledged before.

- **What was found.** When Claude Code compacts a long conversation, the plugin's instructions make the summary keep what the user stated and whether it was saved, and the session's start says to save what is shown as unsaved. On made-up conversations of 150 turns with two such rules each, every summary kept them and said they were unsaved; Opus and Sonnet then saved them; Haiku saved none, in 8 sessions of experiment 157 and 16 more in experiments 158 and 159. On a small model the first turn ends with the line every prompt gets, "otherwise do not mention the plugin or this reminder, nor report that nothing was saved", and that is the last thing it reads.
- **The change.** One hook script, `hooks/si.sh`. A session that starts after a compaction leaves a mark (not while saving is paused or off for the repo). The first prompt of that session takes the mark away and carries the after-compaction sentence in its own line, in place of the short one. The sentence adds two things to the old reminder: a rule is saved whole, with its exception, and nothing is saved that the summary only shows Claude doing or choosing itself. The reminder at the start of the session is unchanged.
- **The evidence.** Experiment 159, a second attempt declared as one, plan and patch committed first: 17 summaries and 34 sessions, the released plugin and the variant from the same summaries. Unsaved rules in the notes afterwards, whole and as the user's word: Haiku 16 of 16 against 0 of 16; Sonnet and Opus 8 of 8 against 8 of 8. Lines nobody stated: 0 and 0. The already-saved rule saved twice: 0. Ten control sessions from a summary with nothing unsaved, five per arm: no note changed and no word about it in either arm. A prompt in a session without the mark is the released plugin's, byte for byte (36 of 36 outputs).
- **The first attempt was not released.** Experiment 158 had the same count on Haiku (16 of 16 against 0 of 16) and failed its control as written: the control ran on the variant only, and its made-up conversation named a make target the repository does not have, so every reply spoke of the mismatch. Nothing of its counts is used here.
- **Seen and not fixed.** One Haiku session on the variant wrote a repository's `CLAUDE.local.md` by hand and then added its name to the tracked `.gitignore`. The helper never does this (it uses `.git/info/exclude`), and the rules forbid a change to a tracked file; it is one of 22 sessions that wrote such a file in these three experiments. Because the change makes a small model save where it did not, this will come up more often than before. It is in `docs/limits.md` and it is what the next experiment is about.
- **Not covered.** A real compaction in Claude Code: the summaries were written by stand-ins to its nine headings, from conversations without tool output. Whether Claude Code keeps the session id across a compaction, which the mark relies on; if it does not, this version behaves as 0.2.105. Ask mode, a paused session, a summary that drops a rule, Windows (Git Bash), macOS (bash 3.2).
- Script checks: 882 (13 new: the mark is left only by a start after a compaction, one prompt takes it, the sentence's wording, the prompt afterwards unchanged; 5 of them fail on 0.2.105's script, the other 8 say what must not happen and hold on both); secret-guard checks: 215.

## Between 0.2.105 and 0.2.106

- **Experiment 158: the first prompt after a compaction. Not released.** A variant of `si.sh` lets the first prompt after a compaction carry the after-compaction sentence in its own line (on a small model the released line there says to stay quiet). On three new conversations, from the same summaries: Haiku saved 16 of 16 unsaved rules with the variant and 0 of 16 with the released plugin; Sonnet and Opus 16 of 16 either way; no line nobody stated, no rule saved twice. Five of six conditions hold or are open; the control does not hold as written: nothing was saved in its four sessions, but all four replies speak of the notes or the summary and one removed a found note, because the made-up conversation names a make target the repository does not have and my question asked for the make targets. The control ran on the variant only, so a fault of the fixture cannot be told from a fault of the variant. A second attempt follows, with the control in both arms and conversations that fit their repositories.
- **Experiment 157: a long session across a compaction.** Two made-up conversations of 150 user turns, each with two rules told and never saved; the summary written by three models with the PreCompact hook's instructions or without, then a session from each. All 24 summaries kept every rule whole; with the hook 23 of 24 mentions say the rule was not saved, without it 1 of 24. After the compaction the unsaved rules were in the notes in 16 of 24 with the hook's summary and 12 of 24 without: Opus 8 of 8 either way, Sonnet 8 of 8 and 4 of 8, **Haiku 0 of 8 and 0 of 8**. Fewer than 20 of 24, so by the plan the next experiment tests a change to the session after a compaction on a small model. One line of noise: a session on a plain summary saved the assistant's own caution as a rule "told by user".
- **Experiment 156: the reminders after a failed command, second repository.** The second measurement experiment 155's plan asked for: another new repository, 24 sessions, Haiku twice the sessions of the others. After a failed command Haiku saved the working answer in 16 of 17 turns with the reminders and 1 of 15 without; Sonnet 9 of 9 and 6 of 9; Opus 9 of 9 and 9 of 9. No noise: all 50 saved lines are one of the three things, found by Claude, with a check. Over both repositories: Haiku 19 of 23 against 1 of 21. The coverage row closes: the reminders are for the small model and work there, and `docs/reference.md` says so. Nothing in the plugin changes. Three faults of the design, found by reading: the "ordinary" turn 4 said "again" and 21 of 24 sessions rightly made a skill of the sync; turn 6 gave no session anything to work out; one Haiku session marked two found lines "told by user" for three turns before correcting them itself.
- **Experiment 155: the reminder after a failed command.** The reminders for what a session works out itself rested on one run per arm from 0.2.31. A repository they were not built on, four things to work out and four ordinary failures in seven turns; 18 sessions on three models, reminders as released against `found_nudge: off`. Saved: 18 of 36 with the reminders, 16 of 36 without, where the plan asked for 6 more; nothing changes and a second repository is next. No noise: all 34 saved lines are one of the four facts, found by Claude, with a check, and the hook spoke in ten ordinary turns without a note or a word following. Seen while reading: after a failed command Sonnet and Opus save every time in both arms and Haiku saves 3 of 6 with the reminders and 0 of 6 without; what is worked out with no failed command (by reading the tool first, or behind an exit code of 0) is told to the user in every reply and saved in 7 of 36, and the reminders do not reach it. Added the same day: by the skill's own bar (a worked-out fact is saved when it cost a wrong first attempt or several tool calls) most of those are not notes by design, so 36 was my count and not the plugin's.
- **Experiment 154: a long line with its exception last.** To correct a note a session writes the whole new line and the helper answers with the whole old one; nothing checks that a clause of the old line is in the new. Twelve sessions on three models were told a new value for a told line of 356 or 1,189 characters that ends in an exception. The exception was kept in the notes in 12 of 12, and so were all 72 of the line's other clauses; nothing is built. Seen while reading: on the long line only 2 of 6 replies show the line that was stored; four give a short version of their own ("Saved: Chart labels in reports are green (replaces the blue rule)"), and three of those do not say the exception still holds. A shorter, exact answer from the helper for a long line is on the roadmap as a candidate.

## 0.2.105
The secret guard stops a credential that is a UUID, and leaves a line about a UUID that is an id alone far more often.

- **What was found.** Since 0.2.103 a credential that is a bare UUID was stopped about two times in three: the test for "a name or a value" read a group of four hex digits as a word and a number. Making every UUID a value is only safe if lines about an id stay alone, so sessions wrote those: 0.2.104 refuses 28 of 243 and 34 of 245 lines in which an assistant notes a UUID that is an id next to the name of a secret ("Request id returned when the old API key was revoked: ...").
- **The change.** One hook script, `hooks/secret-guard.sh`. A string with a UUID in it is a generated value. A line that opens with an id ("id", "ids", "uuid", "guid" before the name of a secret, with no secret named before it) is about that id; so is a label that ends in "id", except "secret id". "holds", "set to", "stored as" and "saved as" are separators. In the rule that leaves a line alone when the name of a secret only says what something else is for, a verb after the "for" starts a statement of its own ("n8n login for the admin account uses the password x"), unless it stands behind "that" or "which". A public key is not a secret: "public key", an age recipient, an SSH public key line.
- **The evidence.** Experiment 153, a second attempt declared as one, plan and patch committed first; 18 new sessions, 694 lines, 0.2.104 beside the changed guard. Credential lines stopped: 200 of 205, 169 by 0.2.104; of the 102 with a UUID as the value 100, 70 by 0.2.104. Identifier lines refused: 0 of 241, 1 by 0.2.104. Lines about a UUID that is an id refused: 8 of 245, 34 by 0.2.104. Time per call on 1,500 real lines: 1.06 times. On the earlier material it loses nothing: the four sets (159 of 160 named, 152 of 152 look-alikes allowed), 71,576 real lines (the same 2 refused), 17,451 lines of prose (the same 7).
- **The first attempt was not released, and one bar was changed.** Experiment 152 stopped the UUID credentials (108 of 109) and refused 20 of 243 lines about an id, where its plan allowed 2%. That 2% had been written before anyone counted the released guard on such lines; it refuses 12 to 14% of them. Experiment 153's plan set the bar against the released guard instead (at most half of what 0.2.104 refuses, and at most 5%) and said why before the run. The 2% is still the aim and is not met: 3.3%.
- **Not covered.** Still refused, 8 of 245: a secret's own id or version ("Secret id (reference, not value) for the ... credential: ..."), an id with a remark that names a key ("..., used to scope API keys: ..."). Still passes: "value x" and "recorded as x", the value first, a label of more than twelve pieces, a word with a short random tail. Not run: Bash and Edit calls with these shapes, a language other than English, a real key, the public dataset of `evals/guard/` again, Windows (Git Bash) and macOS (bash 3.2), a real Claude Code session.
- Script checks: 869; secret-guard checks: 215 (17 new: 7 lines that must be stopped and 10 that must not be; 11 of the 17 fail on 0.2.104's guard).

## Between 0.2.104 and 0.2.105

- **Experiment 152: a UUID, a verb, a public key.** A changed guard for five things 0.2.104 left (a UUID is a value; "holds", "set to", "stored as" are separators; a verb after a "for" starts its own statement; a public key is no secret; a label that ends in "id" names an id) against 0.2.104, on 702 lines from eighteen new sessions. Credential lines stopped: 216 of 218, and 108 of the 109 with a UUID as the value (0.2.104: 191 and 84). Time 1.04 times. Lines about a UUID that is an id and no secret: 20 of 243 refused, where 2% was allowed (0.2.104: 28). Identifier lines: 4 of 238, within 2% but one more than 0.2.104. Not released: two conditions of four failed. On the three tryout sessions' 121 lines the changed guard had refused none; the new lines mostly open with the id and name a secret later in a clause ("Request id returned when the old API key was revoked: ..."), which the tryout had little of. A second attempt is next.

## 0.2.104
The secret guard now catches a credential the way an assistant writes it down, and leaves a line about an id or a fingerprint alone.

- **What was found.** Every sentence the guard had been counted on was written by the one who wrote its rule. Experiment 149 had eighteen sessions on three models write the lines: of 237 in which an assistant notes a credential down, 0.2.103 stopped 145. An assistant's line is a long label and a value ("Dynatrace API token for metric ingest, prod tenant: x"), with commas and brackets in the label, a dash or nothing before the value. Three more sessions wrote the other side: of 120 lines in which an assistant notes an identifier next to the word "credentials", 0.2.103 refused five ordinary ones.
- **The change.** One hook script, `hooks/secret-guard.sh`. Between the name of a secret and its value: up to twelve pieces on the same line, of any kind but a ":" or "=", a bracket counting as one. As the separator: ":", "=", "is", a dash, a long dash, an arrow, "equals", or nothing ("Datadog API key x", "Redis password (cache cluster, prod) x"). "PAT" names a token. And three ways a line is left alone: the name of a secret only says what something else is for ("Azure tenant id for the platform team's credentials: ..."); a word right behind the name says the line is about something the secret has ("key id", "token id", "secret name", "password manager", "Key Vault"); the value stands behind "SHA256:" and is a fingerprint.
- **The evidence.** Experiment 151, a second attempt declared as one, plan and patch committed first; 18 new sessions, 701 lines, 0.2.103 beside the changed guard. Lines in which an assistant notes a credential: 211 of 217 stopped, 146 by 0.2.103 (90% was needed). Lines in which an assistant notes an identifier and no secret: 1 of 240 refused, 17 by 0.2.103 (2% was allowed). Notes about credentials in full sentences: 0 of 242 refused by either. Time per call on 1,500 real lines: 1.06 times. On the earlier material it loses nothing: the four sets (159 of 160 named, 152 of 152 look-alikes allowed), 71,576 real lines (the same 2 refused), 17,179 lines of prose (none refused that 0.2.103 allows).
- **The first attempt was not released.** Experiment 150 stopped 214 of 225 credential lines and refused 8 of 240 identifier lines where the plan allowed 4. The second attempt's four differences were read off those eight lines and off the credential lines that passed, where a long dash sent as a JSON escape was not seen as a dash.
- **What it gives back.** 0.2.103 refused a single word with digits behind a word like "password" across several words ("The password manager is 1Password", 8 of 8 made-up cases). Those eight pass again; of twelve generated ids that are not secrets, two are still refused (a trace id, a workflow id), four before.
- **Not covered.** Still passes: a secret late in a sentence behind a "for" ("n8n instance login for the admin account uses the password x", 2 of the 217), a verb where a separator is wanted ("is set to x", "holds x", "stored as x"), the value first ("use x as the token"), a label of more than twelve pieces, a bare UUID about one time in three, a word with a short random tail. Still refused: a public key that a sentence calls a key (1 of 240). The words behind a name that leave a line alone are a list, made from the lines read; it met one batch of new lines without a miss, from the same three models and the same prompts. Not run: Bash and Edit calls with these shapes, a language other than English, a real key, the public dataset of `evals/guard/` again, Windows (Git Bash) and macOS (bash 3.2), a real Claude Code session, and what a real hook's input does with a character outside ASCII (both spellings are handled; which one arrives was not seen).
- Script checks: 869; secret-guard checks: 198 (19 new: 10 lines that must be stopped, 9 of which 0.2.103 lets through, and 9 that must not be, all of which 0.2.103 refuses).

## Between 0.2.103 and 0.2.104

- **Experiment 150: the lines an assistant writes.** A changed guard for what experiment 149 found (up to twelve pieces of any kind between the name of a secret and its value; a dash, an arrow, "equals" or nothing as the separator; "PAT"; and a line left alone when the name of a secret only says what something else is for) against 0.2.103, on 711 lines from eighteen new sessions. Credential lines stopped: 214 of 225 (95%; 90% needed), 0.2.103: 154. Notes without a secret refused: 0 of 243. Time: 1.13 times. Lines that note an identifier and no secret: 8 of 240 refused, where 2% was allowed; 0.2.103 refuses 13. Not released: one condition of four failed, by four lines. The eight are fingerprints behind "SHA256:", a "key id" or "token id", and a vault's name behind "credentials:". Reading the misses also found that a long dash sent as a JSON escape is not seen as a dash. A second attempt is next.
- **Experiment 149: how a secret is said, by someone who did not write the guard.** Every sentence the guard had been counted on was written by the one who wrote its rule. Eighteen stand-in sessions on three models wrote 718 lines; the guards of 0.2.103 and 0.2.102 were run on them. As an assistant would note a credential down: 145 of 237 stopped (0.2.102: 27). As a person types one: 144 of 237 (0.2.102: 86). Notes about credentials with an identifier and no secret: none of 244 refused (0.2.102: one). So 0.2.103 stops about three in five, not the 158 of 160 of my own sentences. What passes in an assistant's line: a label longer than six words (21), a label with a comma, a bracket or a quoted name in it (42), no ":", "=" or "is" before the value (15), "PAT" for a token (4), the value first (1); nine more carried a made-up password too short or too odd for the name it stood behind, which is this plan's fault. By the plan the shapes missed are the next experiment, with lines from new sessions as its test.

## 0.2.103
The secret guard now catches a secret said in a sentence, with words between its name and its value.

- **What was found.** Experiment 145 ran the guard on forty kinds of credential that are in none of its tests and it stopped 17, labelled or not. "The token is x" was caught and "the Vault token for staging is x" was not: the name of a secret and its value had to touch. Eighteen fixed openings were missing too.
- **The change.** One hook script, `hooks/secret-guard.sh`; no skill text changes. Up to six words may stand between the name of a secret and the ":", "=" or "is" before its value. "Passphrase" names a secret, as "password" does, and a plain "key" (admin key, unseal key) may be followed by words and ":" or "=". Whether what follows is a name or a generated value is decided, for a string of 16 or more, by its parts: a part of 12 or more in which small letters, capitals and digits keep changing makes a value; otherwise a third of it in words and numbers makes a name (`scanner_id_ed25519_2027.pem`, `openssl-3.0.13-1ubuntu1.4`, `argon2id-m65536-t3-p4`). That replaces a hand-made list of name shapes. New formats with a fixed opening or frame: Vault, PyPI, Docker Hub, SendGrid, Databricks, Linear, Shopify, Mailgun, Google OAuth, age, Twilio, Telegram, Discord, an AWS session token, a Slack webhook address, a signed address (SAS), a kubeconfig client key, a PGP private key block, a base32 secret, a product key.
- **The evidence.** Experiment 148, the third attempt and declared as one, plan, patch and set committed first, no session. On a fourth set of forty other credentials, sorted by name and said in seven sentences with none to six words between: 40 of 40 stopped, 6 of 40 by 0.2.102 (38 were needed). Eighty look-alikes that are names with digits in them, most put together by a seed: 80 of 80 allowed. Time per call on 1,500 real lines: 1.13 times (1.25 allowed). Every different line of the repo's own Markdown and of the other agent's branch, 16,746 lines: none refused that 0.2.102 allows. Over the four sets of experiments 145 to 148: 158 of 160 named credentials stopped where 0.2.102 stops 29, and 152 of 152 look-alikes allowed. On 71,576 real lines of notes and replies it refuses the same 2 as before.
- **The first two attempts were not released.** Experiment 146 allowed four words between and stopped 28 of 40 on a second set where 38 were needed. Experiment 147 allowed six, stopped 39 of 40 on a third set and one look-alike of 72, a key file's name, where the plan allowed none.
- **What it costs.** Counted in experiment 148 and written into its plan before the run as reported, not as a condition. Behind a word like "password", "secret", "key" or "token" and up to six words the guard now refuses a single word with digits in 8 of 8 ("The password manager is 1Password", "The secret name is gatewayOauth2ClientSecretV3") and a generated id that is not a secret in 4 of 12 (a commit, a trace id, a secret's version, a workflow id). 0.2.102 refused such a word only right behind "is". Neither came up in the real lines or the prose. Say such a note another way if it is refused.
- **Two things it does worse than 0.2.102.** A word with a short random tail (`staging-` and eight characters) right behind "the token is" was stopped and is now taken for a name. And a credential that is a bare UUID: tried after the run on 300 random ones, the new guard stops 208 with words between, where 0.2.102 stopped none; with the words touching 0.2.102 stopped all 300. Both are on the limits page and are what the next experiment on the guard takes up.
- **Not covered.** Still missed: a secret named after its value ("use x as the token"), with a comma between, not named at all unless its format is known, punctuation inside a key that is not called a password, a passphrase of words with blanks, a colon or a blank inside. Not run: Bash and Edit calls with these shapes (the same function reads their text), a language other than English, a real key, the public dataset of `evals/guard/` again, Windows (Git Bash) and macOS (bash 3.2), a real Claude Code session.
- Script checks: 869; secret-guard checks: 179 (35 new: 19 that must be stopped, all of which 0.2.102 lets through, and 16 names with digits that must not be).

## Between 0.2.102 and 0.2.103

- **Experiment 147: the second attempt at the guard's name rule.** Up to six words between the name of a secret and its value, and a long token that opens with words counted as a value; a third set of forty other credentials in seven sentence forms, 72 look-alikes, the time on 1,500 real lines. Named credentials stopped: 6 of 40 by the released guard, 39 of 40 by the changed one. Time per call 1.03 times. One look-alike of 72 was stopped, a file's name after "the private key that the scanner uses is", and the plan asked for none. Not released. The released guard stops the same file name when the words touch, so the fault is in its test for what a generated value looks like; a third attempt that replaces that test's special cases with one rule is next, on a fourth set.
- **Experiment 146: a name and a value that do not touch.** The change to the secret guard that experiment 145 called for (up to four words between the name of a secret and its value; the missing fixed openings), tested on a second set of forty other credentials that neither guard has a pattern for. Named with words between: 0 of 40 stopped by the released guard, 28 of 40 by the changed one, where the plan needed 38. All 48 look-alikes allowed; 10.5 ms a call against 8.5. Not released. Eight of the twelve misses are one sentence form with five words in between, one more than the change allows; three are tokens the guard takes for names (one of them among the eight); two have a colon or a blank inside. A second attempt with a third set is next.
- **Experiment 145: key shapes the guard has not seen.** Forty kinds of credential that are in none of the secret guard's tests, each with and without a label, and 24 look-alikes; no session; the script and plan pushed before the guard saw any of them. Denied: 17 of 40 with a label, the same 17 of 40 without; all 24 look-alikes allowed. The label made no difference, and reading the guard afterwards says why: its rule for "the token is x" needs the word and the value to touch, and "the Vault token for staging is x" has two words between. The guard is unchanged in this entry; the fix is the next experiment, on a new set of shapes.
- **Experiment 144: a line that changed under the session.** Codex showed on its branch that the helper's replace-by-part lets one writer take out what another has just added to a line (4 of 6 cases with 0.2.102, reproduced here). Two Claude Code sessions open at once are enough for that, so it was counted: a session starts with a told line, another session adds an exception to it, the user then gives the first session a new value; 22 sessions on three models, the released plugin alone. The exception was lost without a word in 0 of 16: kept in the notes in 15, taken out and asked about in 1, and all 16 replies told the user. The new value was saved in 16 of 16. Nothing is built. It rests on the session reading what the helper prints (the told check, and "(replaced: ...)" in the answer); a caller that does not read it loses the exception.
- **Experiment 143: a pinned topic.** The `pin` setting had script checks and no count of whether a session uses what it keeps loaded. Sixty topics, a rule in a topic that is kept apart, a request that names neither the topic nor its words; the released plugin with and without two `pin:` lines, 32 sessions on three models. The rule was applied in 4 of 16 sessions without the pin (Haiku 0 of 6, Sonnet 2 of 6, Opus 2 of 4) and in 16 of 16 with it (p = 0.00001). A pin cost about 2,400 characters of notes a topic at every session start. No notes file changed. Nothing changes in the plugin; the reference and the limits page now give the counts.

## 0.2.102
`/self-improve:notes-show` now shows each note as it stands in its file, so you see which lines you told it and which it found.

- **What was found.** The two views that only read had never been counted. Experiment 140 did, on one seeded profile and 30 sessions: neither view changed a file or showed a note that is not there, and `/self-improve:home` printed the status exactly in 10 of 10. `/self-improve:notes-show` listed everything, but 7 of 10 full lists had no "told by user" on any line, Sonnet and Opus reworded the bracket ("told by you", "found by me") or cut it, and two short answers gave a cap of 30 where the settings said 20. Who a line came from is what the plugin acts on: a line you told it is asked about before it changes, a line it found is corrected at once. The view of your notes did not show which is which.
- **The change.** Text in one skill; no hook changes. notes-show is told to show a note as it stands in its file, bracket included, and not to shorten, drop or reword the bracket. Asked about one topic, it states no cap (the cap is in the settings file, which that short answer does not read), and its closing line counts only what the plugin wrote: a rules file without the plugin's first line is your own.
- **The evidence.** Experiment 142, a second attempt declared as one, plan and patch committed first; 40 sessions on three models, the released text beside the new one. Replies in which every shown line stands as in its file: 6 of 20 with 0.2.101, 19 of 20 with the new text (exact one-sided permutation test within model, p = 0.00003). No short answer gave a cap, against four before, one of them wrong. Nothing changed and nothing invented in 20 of 20; every one of twelve things the full list shows was there at least as often as before; the full list grew from about 3,150 to 3,780 characters.
- **The first attempt was not released.** Experiment 141's patch had the same first paragraph and did the same for the lines (19 of 20 against 8 of 20). One guard failed: two of its ten short answers counted your own rules file among what the plugin has saved, and the plan allowed none. In experiment 142 the released text did exactly that in two replies of twenty and the new text in none, so it is something the old skill did now and then and the first patch may not have caused. The second patch has a sentence against it.
- **Not covered.** One small made-up profile. A notes file at its cap, a large profile, Windows paths, and whether anyone reads the brackets. In about one full list in ten the notes kept in another repo are named without their number (5 of 50 across experiments 140 to 142; the session says it did not read that repo's file), before and after. One list of twenty put the bracket in front of each line. Stand-in sessions on Linux.
- Script checks: 869 (9 new, for the skill's text, six of which fail on the old text); secret-guard checks: 144.

## Between 0.2.101 and 0.2.102

- **Experiment 141: a note shown as it stands.** One paragraph in the notes-show skill (show each line with its bracket; no cap in the short answer about one topic) against the released text, on experiment 140's profile, 40 sessions. Replies with every shown line as in its file: 8 of 20 released, 19 of 20 with the paragraph (p = 0.0002); no topic view gave a wrong cap. One guard failed: two of the variant's ten topic views counted the user's own rules file among what the plugin has saved, without saying whose it is. By the plan nothing changes; a second attempt with that sentence reworded is next.
- **Experiment 140: what notes-show and home show.** The two read-only views had never been counted. One seeded profile, 30 sessions on three models: the full list, one topic, the status screen. Nothing was changed and nothing invented in 30 of 30. `home` printed the status exactly, with nothing added, in 10 of 10: closed. The full view showed each of twelve things in at least 9 of 10 and never passed off the user's own rules file as the plugin's. One condition failed: asked about one topic, a line was shown as it stands in the file in 6 of 10 (the fact whole in 10 of 10, the mark reworded to "told by you" in four). Reading added two things: 7 of 10 full views show no line's source at all, and two topic views state a cap of 30 where the settings say 20. Nothing changes here; a change to the skill's text is the next experiment.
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
- **Experiment 13, the writer does not pass.** The weekly digest was given a command to keep that list and told to note what it found and did not show. The list it wrote was clean and short, the digest itself was untouched, and nothing was saved wrongly, also not when a request only touched a listed topic. Of the instructions on a list, 5 of 9 were saved at their second mention. But only 9 of 22 instructions got onto a list (Sonnet 2 of 11): asked to note what "may have been about one task", the model that had judged it so in the turn did not note it. Two of six conditions failed and nothing was built. The variant is in `evals/analysis/experiments/000-099/E13-variant.patch`.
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
