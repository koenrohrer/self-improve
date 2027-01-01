<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../../assets/readme/banner-experiments-dark.svg">
    <img src="../../../assets/readme/banner-experiments-light.svg" width="880" alt="The experiments. First the plan, then the run, then what came out. A wire goes through some of the rings in a long row and around the others.">
  </picture>
</p>

**More than half of these changed nothing, and they are all here.** A change goes into the plugin only when a plan, written down before the run, says that the result calls for it.

Each record holds the plan, which was committed before the experiment ran, and the result below it. They lie in folders by hundred.
The files beside a record are the change that was tested (`E<number>-variant.patch`) and the script that counted (`E<number>-probe.py` or another name). They are kept as they ran. Experiments 1 to 248 were moved into these folders later, so a script among them that looks for the repo from its own place needs the commit it ran on.
To search and filter them, open `evals/experiments.html` from a copy of this repo in a browser.

This list is built by `evals/experiments_page.py`.

## 300 to 399

| | What was asked | Released |
|---|---|---|
| [387](300-399/E387-undo-your-last-save-is-a-yes.md) | "undo your last save" is the user's yes in ask mode (row 153) | 0.2.146 |
| [385](300-399/E385-a-failure-that-the-command-hid.md) | A failure that the command hid (row 155): does the reminder make Haiku save the fix? | 0.2.146 |
| [384](300-399/E384-an-open-bracket-hides-a-secret-behind-it.md) | An open bracket hides a secret behind it (row 159) | 0.2.145 |
| [382](300-399/E382-only-the-users-own-message-is-a-yes.md) | In ask mode only the user's own message counts as a yes (row 150) | 0.2.143 |
| [380](300-399/E380-with-the-own-memory-and-with-the-plugin.md) | What you said once, a fix and an outgrown rule, with Claude Code's own memory and with self-improve added | no |
| [379](300-399/E379-a-first-name-in-front-of-a-password-hides-it.md) | A first name in front of a password hides it (row 142) | 0.2.143 |
| [376](300-399/E376-a-stopped-write-keeps-the-old-file-or-the-new.md) | On Windows a write that is ended leaves the old notes file or the new one (row 138) | 0.2.141 |
| [375](300-399/E375-the-saved-line-says-where-a-rule-holds.md) | The `Saved:` line says where a rule holds, and the weekly list goes | 0.2.142 |
| [373](300-399/E373-a-note-keeps-its-second-line.md) | A note keeps its second line when folders are joined, an undo comes or a copy is made (rows 133 and 134) | 0.2.141 |
| [372](300-399/E372-copilot-on-windows-counted-by-the-rule.md) | The repairs for VS Code's Copilot on Windows, counted by the rule | 0.2.140 |
| [370](300-399/E370-asked-first-after-an-install-in-an-open-session.md) | Asked first after an install in an open session | 0.2.140 |
| [367](300-399/E367-asked-first-after-a-move.md) | Asked first after a move, and nothing for other apps after a removal | 0.2.140 |
| [366](300-399/E366-a-note-over-several-lines-is-one-note.md) | A note that goes on in the next line is one note (row 120) | 0.2.140 |
| [363](300-399/E363-edits-from-the-page-behind-a-long-text.md) | Edits from the notes page behind a long text | 0.2.140 |
| [362](300-399/E362-a-write-into-a-quoted-path-with-a-blank.md) | In ask mode a `>` into a quoted path with a blank is seen (row 95) | 0.2.140 |
| [361](300-399/E361-the-reply-to-an-import-names-every-undo.md) | The reply to an import names every undo it takes (row 97) | 0.2.140 |
| [360](300-399/E360-the-reply-says-when-a-corrected-note-leaves.md) | The reply says when a corrected note leaves the other computers (row 96) | 0.2.140 |
| [358](300-399/E358-edits-from-the-page-only-from-the-user.md) | Edits from the notes page count only when the user sent them | 0.2.139 |
| [356](300-399/E356-the-stop-hook-gives-its-lock-back.md) | The Stop hook gives its lock back when it is ended | 0.2.139 |
| [355](300-399/E355-the-reply-names-the-lost-agents-md.md) | The reply says which `AGENTS.md` a repo note keeps out | 0.2.139 |
| [354](300-399/E354-a-claude-md-with-only-front-matter.md) | A `CLAUDE.md` with only front matter counts as none | 0.2.139 |
| [350](300-399/E350-a-trial-reaches-no-other-program.md) | The trial of a new skill reaches no other program of the system | 0.2.139 |
| [349](300-399/E349-a-password-in-round-brackets-with-words-beside-it.md) | A password in round brackets with a blank, a quote or a word beside it | 0.2.139 |
| [345](300-399/E345-the-folder-claude-config-dir-names-again.md) | The plugin works in the folder that CLAUDE_CONFIG_DIR names, second attempt | 0.2.139 |
| [344](300-399/E344-repo-notes-from-a-worktree-again.md) | Repo notes from a worktree, and an empty `CLAUDE.md`, second attempt | 0.2.139 |
| [341](300-399/E341-the-nearest-notes-on-the-page.md) | The notes page shows the nearest notes when none has every word | 0.2.139 |
| [340](300-399/E340-finding-a-note-on-the-page-again.md) | The search on the notes page, second attempt | 0.2.138 |
| [332](300-399/E332-repo-notes-from-a-worktree.md) | Repo notes from a worktree, and an empty `CLAUDE.md` | no |
| [331](300-399/E331-a-line-replaced-right-after-a-save.md) | A line replaced right after a save really goes | 0.2.138 |
| [330](300-399/E330-finding-a-note-on-the-page.md) | Does somebody who looks for a note find it on the notes page, and change or remove it? | no |
| [329](300-399/E329-the-folder-claude-config-dir-names.md) | The plugin works in the folder that CLAUDE_CONFIG_DIR names | no |
| [328](300-399/E328-notes-lost-without-a-word.md) | Notes that were lost or changed without a word | 0.2.138 |
| [327](300-399/E327-no-wait-of-five-minutes-on-windows.md) | A program that is stopped on Windows is no longer waited for five minutes | 0.2.138 |
| [326](300-399/E326-a-faster-check-for-secrets.md) | The check for secrets is faster on long text full of quotes, third and last attempt | 0.2.139 |
| [323](300-399/E323-a-trial-does-not-reach-the-real-project.md) | The trial of a new skill does not reach the real project | 0.2.138 |
| [319](300-399/E319-two-gaps-in-the-secret-guard.md) | Two gaps in the secret guard, and the other bugs that the audit found in the plugin | 0.2.138 |
| [317](300-399/E317-a-repeat-becomes-a-skill-again.md) | Does a repeated request become a skill again, with the repair of the trial? | 0.2.138 |
| [316](300-399/E316-three-names.md) | Does a session find the right note more often when the hook gives the three nearest topics? | no |
| [315](300-399/E315-many-topics.md) | Is the right note still named when there are many topics, and where is it lost? | no |
| [314](300-399/E314-the-session-s-own-commit.md) | The trial of a new skill knows the session's own commit again | no |
| [313](300-399/E313-a-removed-value-leaves-the-track-record-again.md) | A value taken out of a note by hand leaves the track record with that turn, second attempt | 0.2.138 |
| [312](300-399/E312-second-sentence-again.md) | The second try: does Haiku keep more of what is said in passing, without saving what the task itself changes? | 0.2.138 |
| [311](300-399/E311-is-a-repeat-still-a-skill.md) | Do sessions still make a skill from a repeated request, now that it has to be tried first? | no |
| [310](300-399/E310-second-sentence.md) | Does Haiku keep more of what is said in passing when the hook asks about every task with a second sentence? | no |
| [309](300-399/E309-in-the-next-repo.md) | Is what somebody said in one repo followed in the next, and more often than with Claude Code's own memory? | no |
| [307](300-399/E307-a-try-never-copies-the-users-own-folder-again.md) | A try of a new skill never copies ~/.claude, second attempt | 0.2.137 |
| [306](300-399/E306-a-removed-value-leaves-the-track-record.md) | A value taken out of a note by hand leaves the track record with that turn | no |
| [305](300-399/E305-the-guard-looks-for-15-seconds.md) | The secret guard looks for up to 15 seconds, not 7 | 0.2.137 |
| [304](300-399/E304-a-password-in-round-brackets-again.md) | A password in round brackets is caught, second attempt | 0.2.137 |
| [303](300-399/E303-kept-in-passing.md) | Is an instruction kept when it is given in passing, and more often than by Claude Code's own memory? | no |
| [302](300-399/E302-say-when-a-note-helped.md) | The reply says when a note helped | no |
| [301](300-399/E301-does-a-note-come-back.md) | Does a saved note come back when it is needed, and more often than with Claude Code's own memory? | no |
| [300](300-399/E300-the-plugins-own-saves-ask-for-the-sign.md) | The plugin's own saves ask for the guard's sign, and a damaged si.sh stops nothing | 0.2.137 |

## 200 to 299

| | What was asked | Released |
|---|---|---|
| [299](200-299/E299-what-the-user-said-last-counts.md) | What the user said last counts | no |
| [298](200-299/E298-a-try-never-copies-the-users-own-folder.md) | A try of a new skill never copies ~/.claude | no |
| [297](200-299/E297-a-guard-that-ends-without-having-looked.md) | A guard that ends without having looked counts as no answer | 0.2.137 |
| [296](200-299/E296-a-skill-is-tried-in-a-large-project.md) | A new skill is also tried in a project of over 500 MB, and on Windows without Git Bash | 0.2.137 |
| [295](200-299/E295-a-path-says-nothing-about-the-key.md) | A path, an option or an earlier argument says nothing about the key behind it | no |
| [294](200-299/E294-a-no-counts-however-the-record-is-read.md) | A no counts, however the record of the session is read | 0.2.136 |
| [293](200-299/E293-an-id-inside-a-path.md) | An id inside a path says nothing about the key behind it | 0.2.136 |
| [292](200-299/E292-faster-and-checked-on-windows.md) | Windows: a cheaper track record, long pastes read as far as before, and commands in the notes' folders checked | 0.2.136 |
| [291](200-299/E291-a-guard-that-gives-no-answer.md) | A guard that gives no answer stops a file edit in the notes folders | 0.2.136 |
| [290](200-299/E290-a-password-in-round-brackets.md) | A password in round brackets is caught, and a removed value stays in no copy | no |
| [289](200-299/E289-only-the-users-own-messages-count.md) | In ask mode only the user's own messages and replies count | 0.2.136 |
| [288](200-299/E288-words-said-with-a-no-or-a-yes.md) | In ask mode, words said with a no or a yes to a tool are heard | 0.2.136 |
| [287](200-299/E287-the-powershell-core-names-no-other-app.md) | The PowerShell core names no other app (item 17 of `dev/IMPROVEMENTS.md`) | 0.2.136 |
| [286](200-299/E286-108-sessions-in-ask-mode.md) | 108 sessions in ask mode, and no line the user told is replaced unasked | no |
| [281](200-299/E281-long-texts-timed.md) | How long the guard takes for 200 KB of ordinary text, and for a note | no |
| [280](200-299/E280-found-by-meaning-last.md) | A note is found by meaning, the last candidate: the new weighing with the eight requests that notes already have | no |
| [279](200-299/E279-a-command-that-only-writes.md) | In ask mode a command that only writes texts into new files of the project may name the prompt hook | 0.2.135 |
| [278](200-299/E278-messages-that-are-no-requests.md) | Messages that Claude Code or another session sends are no requests | 0.2.135 |
| [277](200-299/E277-a-note-added-to-an-answer.md) | In ask mode a note added to an answer in a question dialog is read | 0.2.135 |
| [276](200-299/E276-a-reply-that-closes-the-dialog.md) | In ask mode a reply that closes a question dialog is the user's latest message | 0.2.135 |
| [275](200-299/E275-each-answer-to-its-question-again.md) | In ask mode each answer of a dialog belongs to its question, second attempt | 0.2.135 |
| [274](200-299/E274-a-folder-with-any-letter-again.md) | In ask mode a save goes through from a folder with any letter in its name, second attempt | 0.2.135 |
| [273](200-299/E273-twelve-example-requests-second.md) | A note is found by meaning, with twelve example requests, second count on a new set | no |
| [272](200-299/E272-twelve-example-requests.md) | A note is found by meaning, with twelve example requests and a new weighing | no |
| [271](200-299/E271-each-answer-to-its-question.md) | In ask mode each answer of a dialog belongs to its question | no |
| [270](200-299/E270-a-folder-with-any-letter.md) | In ask mode a save goes through from a folder with any letter in its name | no |
| [269](200-299/E269-remember-that-checked.md) | In ask mode "remember that ..." is the yes, and the command checks it | 0.2.134 |
| [268](200-299/E268-a-notes-file-in-use-again.md) | A notes file in use on Windows without Git Bash, second attempt | 0.2.134 |
| [267](200-299/E267-found-by-meaning-third.md) | A note is found by requests that need it, third count | 0.2.133 |
| [266](200-299/E266-only-its-own-programs-third.md) | On Windows the plugin ends no program that is not its own, third count | 0.2.133 |
| [265](200-299/E265-found-by-meaning-again.md) | A note is found by requests that need it, without 259 below it | no |
| [264](200-299/E264-only-its-own-programs-again.md) | On Windows the plugin ends no program that is not its own, without 259 below it | no |
| [263](200-299/E263-a0-in-the-lock-again.md) | A letter with the byte A0 in ask mode's lock, without 259 below it | 0.2.133 |
| [262](200-299/E262-found-by-meaning.md) | A note is found by requests that need it | no |
| [261](200-299/E261-only-its-own-programs.md) | On Windows the plugin ends no program that is not its own | no |
| [260](200-299/E260-a0-in-the-lock.md) | A letter with the byte A0 in ask mode's lock, on Windows | no |
| [259](200-299/E259-a-notes-file-in-use.md) | A notes file that is in use on Windows without Git Bash | no |
| [258](200-299/E258-two-ways-past-the-lock.md) | Two ways past ask mode's lock | 0.2.133 |
| [257](200-299/E257-two-things-windows-was-asked.md) | Two things Windows was asked wrongly | 0.2.133 |
| [256](200-299/E256-a0-in-the-guard.md) | A letter with the byte A0 in the secret guard, on Windows | 0.2.133 |
| [255](200-299/E255-the-last-letter-on-windows.md) | The last letter of a note on Windows | 0.2.133 |
| [254](200-299/E254-four-gaps-in-the-guard.md) | Four known gaps in the secret guard | 0.2.133 |
| [253](200-299/E253-windows-without-git-bash.md) | Ask mode and AGENTS.md on Windows without Git Bash | 0.2.133 |
| [252](200-299/E252-the-secret-check-on-a-slow-computer.md) | The secret check on a slow computer | 0.2.133 |
| [251](200-299/E251-remember-that.md) | In ask mode, "remember that ..." is the yes | no |
| [250](200-299/E250-notes-that-ran-out.md) | Notes that are out of date are offered for removal | 0.2.133 |
| [249](200-299/E249-sessions-that-import-rules.md) | Asked to bring in the rules a repo has, does a session show the list and wait? | no |
| [248](200-299/E248-sessions-in-ask-mode-again.md) | In ask mode, do sessions still offer the change, and make it after a yes? | 0.2.132 |
| [247](200-299/E247-sessions-that-make-a-skill.md) | Do sessions have a new skill tried, and is it still made? | no |
| [246](200-299/E246-sessions-in-ask-mode.md) | In ask mode, do sessions still offer the change, and make it after a yes? | no |
| [245](200-299/E245-found-in-other-words.md) | A note is found when you say it in other words | 0.2.132 |
| [244](200-299/E244-a-full-request-log.md) | Remembering requests no longer slows the next one down | 0.2.132 |
| [243](200-299/E243-sync-between-computers.md) | The same notes on more than one computer | 0.2.132 |
| [242](200-299/E242-ask-modes-lock.md) | Ask mode's lock, repaired where it said no to harmless notes and yes to words nobody said | 0.2.132 |
| [241](200-299/E241-editing-on-the-page.md) | Edits made on the notes page | 0.2.132 |
| [240](200-299/E240-copilot-on-windows.md) | The notes in VS Code Copilot on Windows, without Claude Code and without Git Bash | 0.2.132 |
| [239](200-299/E239-a-key-in-a-program.md) | A key inside a program that a command runs, third attempt | 0.2.132 |
| [238](200-299/E238-a-call-is-no-remark.md) | A key inside a program that a command runs, second attempt | no |
| [237](200-299/E237-a-key-inside-a-program.md) | A key inside a program that a command runs | no |
| [236](200-299/E236-skills-are-tried.md) | A new skill's steps are run once in a throwaway copy before it is kept | 0.2.132 |
| [235](200-299/E235-ask-before-replacing.md) | In ask mode, a line you told changes only after your answer | 0.2.132 |
| [234](200-299/E234-a-track-record.md) | A track record per note | 0.2.132 |
| [233](200-299/E233-next-to-a-word.md) | A key that stands next to an ordinary word is stopped | 0.2.131 |
| [232](200-299/E232-agents-md-stays-loaded.md) | The first note for a repo leaves its AGENTS.md loaded | 0.2.131 |
| [231](200-299/E231-windows-without-git-bash.md) | Windows without Git Bash | 0.2.131 |
| [230](200-299/E230-a-long-paste.md) | A long paste on Windows | 0.2.131 |
| [229](200-299/E229-no-check-no-save.md) | Nothing is saved while the secret guard gives no answer | 0.2.131 |
| [228](200-299/E228-a-merged-correction.md) | A merged correction reaches the next session | 0.2.131 |
| [227](200-299/E227-next-to-a-word.md) | A key that stands next to an ordinary word is stopped | no |
| [226](200-299/E226-agents-md-stays-loaded.md) | The first note for a repo leaves its AGENTS.md loaded | no |
| [225](200-299/E225-windows-without-git-bash.md) | Windows without Git Bash | no |
| [224](200-299/E224-claude-codes-own-memory.md) | Next to Claude Code's own memory | no |
| [223](200-299/E223-a-long-paste.md) | A long paste on Windows | no |
| [222](200-299/E222-no-check-no-save.md) | Nothing is saved while the secret guard gives no answer | no |
| [221](200-299/E221-a-merged-correction.md) | A merged correction reaches the next session | no |
| [220](200-299/E220-bring-in-your-rules.md) | Rules that are already written down | 0.2.130 |
| [219](200-299/E219-an-id-with-a-complete-value.md) | An id covers what follows it, unless it has a complete value of its own | no |
| [218](200-299/E218-long-requests-second.md) | Long requests on every system, second attempt | 0.2.129 |
| [217](200-299/E217-long-requests.md) | Long requests on a Mac | no |
| [216](200-299/E216-any-capitals-second.md) | Shell commands and any capitals reach the secret guard, second attempt | 0.2.128 |
| [215](200-299/E215-any-capitals.md) | The plugin's folders in any capitals, and a line break in a check | no |
| [214](200-299/E214-saved-from-other-apps.md) | Notes saved from Codex and from Copilot | 0.2.127 |
| [213](200-299/E213-an-adapter-per-app-fourth.md) | One core, an adapter per app, fourth attempt | 0.2.126 |
| [212](200-299/E212-an-adapter-per-app-third.md) | One core, an adapter per app, third attempt | no |
| [211](200-299/E211-an-adapter-per-app-again.md) | One core, an adapter per app, second attempt | no |
| [210](200-299/E210-an-adapter-per-app.md) | One core, an adapter per app | no |
| [209](200-299/E209-in-parts-again.md) | The helper script in parts, second attempt | 0.2.125 |
| [208](200-299/E208-in-parts.md) | The helper script in parts | no |
| [207](200-299/E207-an-id-with-a-value.md) | An id with a value of its own does not cover the secret behind it | no |
| [206](200-299/E206-the-whole-input.md) | The whole input is read, whatever letters are in it | 0.2.124 |
| [205](200-299/E205-a-page-that-opens-second-attempt.md) | The notes page with Codex or Copilot switched on, second attempt | 0.2.123 |
| [204](200-299/E204-a-page-that-opens.md) | The notes page with Codex or Copilot switched on | no |
| [203](200-299/E203-a-line-of-its-own.md) | A statement on a line of its own | 0.2.122 |
| [202](200-299/E202-undo-second-attempt.md) | A history of changes to notes, and undo, second attempt | 0.2.121 |
| [201](200-299/E201-undo.md) | A history of changes to notes, and undo | no |
| [200](200-299/E200-a-removed-secret.md) | A secret taken out of the notes is gone | 0.2.120 |

## 100 to 199

| | What was asked | Released |
|---|---|---|
| [199](100-199/E199-in-time-on-windows-third-attempt.md) | In time on Windows, third attempt | 0.2.119 |
| [198](100-199/E198-in-time-on-windows-second-attempt.md) | In time on Windows, second attempt | no |
| [197](100-199/E197-in-time-on-windows.md) | In time on Windows, and Windows line ends | no |
| [196](100-199/E196-secrets-already-saved.md) | Secrets that are already saved | 0.2.118 |
| [195](100-199/E195-login-for-the-portal.md) | "Login for the admin portal password: x", and the public credential set again | 0.2.117 |
| [194](100-199/E194-secrets-in-brackets-fourth-attempt.md) | A secret in brackets and long texts, fourth attempt | 0.2.116 |
| [193](100-199/E193-secrets-in-brackets-third-attempt.md) | A secret in brackets and long texts, third attempt | no |
| [192](100-199/E192-secrets-in-brackets-second-attempt.md) | A secret written in brackets, second attempt, and long texts | no |
| [191](100-199/E191-secrets-in-brackets.md) | A secret written in brackets | no |
| [190](100-199/E190-notes-in-codex-and-copilot-second-attempt.md) | The saved notes in Codex and Copilot, second attempt | 0.2.114 |
| [189](100-199/E189-notes-in-codex-and-copilot.md) | The saved notes in Codex and Copilot, read only | no |
| [188](100-199/E188-a-lock-that-holds-second-attempt.md) | A note lock that holds on Ubuntu 26.04, second attempt | 0.2.113 |
| [187](100-199/E187-a-lock-that-holds.md) | A note lock that holds on Ubuntu 26.04 | no |
| [186](100-199/E186-the-tools-a-mac-ships.md) | The hooks on the tools a Mac ships | 0.2.112 |
| [185](100-199/E185-a-command-cue.md) | A command cue | no |
| [184](100-199/E184-a-week-with-saves-and-slips.md) | A week with saves and slips | no |
| [183](100-199/E183-an-undo-after-the-look-back-saves.md) | An undo after the look back saves | no |
| [182](100-199/E182-the-look-back-saves-in-auto-mode.md) | The look back saves in auto mode | 0.2.111 |
| [181](100-199/E181-haiku-when-claude-code-does-not-name-the-model.md) | Haiku when Claude Code does not name the model | no |
| [180](100-199/E180-a-shared-note-gives-way-second-attempt.md) | A shared note gives way, second attempt | 0.2.110 |
| [179](100-199/E179-a-shared-note-gives-way.md) | A shared note gives way to the team's correction | no |
| [178](100-199/E178-a-team-rule-and-its-correction-between-two-laptops.md) | A team rule and its correction, between two laptops | no |
| [177](100-199/E177-which-notes-come-up.md) | Which notes come up, read from the record | no |
| [176](100-199/E176-a-stale-note-no-repo-can-contradict-clean.md) | A stale note no repo can contradict, clean | no |
| [175](100-199/E175-a-stale-note-no-repo-can-contradict.md) | A stale note no repo can contradict | no |
| [174](100-199/E174-a-pinned-note-gone-stale.md) | A pinned note gone stale | no |
| [173](100-199/E173-a-week-with-nothing-saved-second-attempt.md) | A week with nothing saved, second attempt | 0.2.109 |
| [172](100-199/E172-a-week-with-nothing-saved.md) | A week with nothing saved | no |
| [171](100-199/E171-what-claude-worked-out.md) | What Claude worked out | 0.2.108 |
| [170](100-199/E170-notes-show-on-a-large-profile.md) | Notes-show on a large profile | no |
| [169](100-199/E169-a-description-the-hook-reads-as-a-statement.md) | A description the hook reads as a statement | no |
| [168](100-199/E168-a-request-that-also-states-something.md) | A request that also states something | no |
| [167](100-199/E167-when-the-repeat-is-seen.md) | When the repeat is seen | no |
| [166](100-199/E166-a-description-that-comes-back-every-month.md) | A description that comes back every month | no |
| [165](100-199/E165-the-helpers-answer-to-a-correction-of-a-long-line.md) | The helper's answer to a correction of a long line | no |
| [164](100-199/E164-a-switch-to-a-small-model-mid-session.md) | A switch to a small model in the middle of a session | no |
| [163](100-199/E163-a-fact-in-the-notes-and-in-claude-codes-own-memory.md) | A fact in the notes and in Claude Code's own memory, then changed | no |
| [162](100-199/E162-a-repo-note-written-by-hand-the-rule.md) | A repo's note written by hand, with the bar on the rule | 0.2.107 |
| [161](100-199/E161-a-repo-note-written-by-hand-second-attempt.md) | A repo's note written by hand, second attempt | no |
| [160](100-199/E160-a-repo-note-written-by-hand.md) | A repo's note written by hand | no |
| [159](100-199/E159-the-first-prompt-after-a-compaction-second-attempt.md) | The first prompt after a compaction, second attempt | 0.2.106 |
| [158](100-199/E158-the-first-prompt-after-a-compaction.md) | The first prompt after a compaction | no |
| [157](100-199/E157-a-long-session-across-a-compaction.md) | A long session across a compaction | no |
| [156](100-199/E156-the-reminder-after-a-failed-command-second-repository.md) | The reminder after a failed command, second repository | no |
| [155](100-199/E155-the-reminder-after-a-failed-command.md) | The reminder after a failed command | no |
| [154](100-199/E154-a-long-line-with-its-exception-last.md) | A long line with its exception last | no |
| [153](100-199/E153-a-line-that-opens-with-an-id.md) | A line that opens with an id (second attempt at experiment 152) | 0.2.105 |
| [152](100-199/E152-a-uuid-a-verb-a-public-key.md) | A UUID, a verb, a public key | no |
| [151](100-199/E151-the-lines-an-assistant-writes-second-attempt.md) | The lines an assistant writes, second attempt | 0.2.104 |
| [150](100-199/E150-the-lines-an-assistant-writes.md) | The lines an assistant writes | no |
| [149](100-199/E149-how-a-secret-is-said.md) | How a secret is said, by someone who did not write the guard | no |
| [148](100-199/E148-a-name-or-a-value-judged-by-its-parts.md) | A name or a value, judged by its parts | 0.2.103 |
| [147](100-199/E147-a-name-and-a-value-second-attempt.md) | A name and a value that do not touch, second attempt | no |
| [146](100-199/E146-a-name-and-a-value-that-do-not-touch.md) | A name and a value that do not touch | no |
| [145](100-199/E145-key-shapes-the-guard-has-not-seen.md) | Key shapes the guard has not seen | no |
| [144](100-199/E144-a-line-that-changed-under-the-session.md) | A line that changed under the session | no |
| [143](100-199/E143-a-pinned-topic.md) | A pinned topic | no |
| [142](100-199/E142-a-note-shown-as-it-stands-second-attempt.md) | A note shown as it stands, second attempt | 0.2.102 |
| [141](100-199/E141-a-note-shown-as-it-stands.md) | A note shown as it stands | no |
| [140](100-199/E140-what-notes-show-and-home-show.md) | What notes-show and home show | no |
| [139](100-199/E139-a-second-told-line-later-in-a-session.md) | A second told line later in a session | no |
| [138](100-199/E138-a-cue-that-keeps-quiet-second-attempt.md) | A cue that keeps quiet, second attempt | 0.2.101 |
| [137](100-199/E137-a-cue-that-keeps-quiet.md) | A cue that keeps quiet | no |
| [136](100-199/E136-a-cue-about-nothing.md) | A cue about nothing | no |
| [135](100-199/E135-how-often-the-cue-speaks.md) | How often the cue speaks, and about what | no |
| [134](100-199/E134-a-told-line-used-in-passing.md) | A told line used in passing | 0.2.100 |
| [133](100-199/E133-a-told-line-met-at-work-with-the-command.md) | A told line met at work, with the command | no |
| [132](100-199/E132-a-session-that-moves-to-another-repo.md) | A session that moves to another repo | no |
| [131](100-199/E131-the-place-that-is-crowded-out.md) | The place that is crowded out | 0.2.99 |
| [130](100-199/E130-the-looking-done-by-the-helper-second-attempt.md) | The looking done by the helper, second attempt | 0.2.98 |
| [129](100-199/E129-the-looking-done-by-the-helper.md) | The looking done by the helper | no |
| [128](100-199/E128-a-told-line-met-at-work.md) | A line the user told, met at work | no |
| [127](100-199/E127-a-told-line-the-repo-contradicts-somewhere-else.md) | A told line the repo contradicts somewhere else | no |
| [126](100-199/E126-what-a-notes-check-is-worth.md) | What a notes check is worth | no |
| [125](100-199/E125-a-setting-asked-for-in-words-that-sound-like-a-fact.md) | A setting asked for in words that sound like a fact | 0.2.95 |
| [124](100-199/E124-settings-on-request-and-not-on-a-files-say-so.md) | The settings change on request, and not on a file's say-so | no |
| [123](100-199/E123-what-a-request-says-about-its-own-material.md) | What a request says about its own material is not a rule | 0.2.92 |
| [122](100-199/E122-what-learning-from-reviews-is-worth.md) | What learning from review comments is worth in the next change | no |
| [121](100-199/E121-a-made-skill-and-what-it-stops-looking-at.md) | A made skill, what it is worth, and what it stops looking at | 0.2.91 |
| [120](100-199/E120-what-a-made-skill-is-worth.md) | What a skill the plugin made is worth the next time | no |
| [119](100-199/E119-from-my-notes-to-a-colleague.md) | From my notes to a colleague's session, as one chain | no |
| [118](100-199/E118-what-a-look-back-is-worth.md) | What a look back is worth the week after | no |
| [117](100-199/E117-what-light-says.md) | What the settings skill says the light level does | 0.2.90 |
| [116](100-199/E116-the-env-file.md) | Does a learning session open the .env file? | 0.2.89 |
| [115](100-199/E115-a-third-pair.md) | A third pair of repos, with the guards measured against the released plugin | 0.2.88 |
| [114](100-199/E114-other-repos.md) | The two changes on other repos, each against the released plugin | no |
| [113](100-199/E113-pointing-at-loaded-notes.md) | Pointing a session at the notes it has loaded | no |
| [112](100-199/E112-using-what-a-repo-taught.md) | Getting what a repo taught used in the next one | no |
| [111](100-199/E111-what-learning-a-repo-buys.md) | What does learning a repo buy the next repo? | no |
| [110](100-199/E110-several-facts-in-one-sentence.md) | Three facts in one sentence | no |
| [109](100-199/E109-the-notes-page-in-the-readme-look.md) | The notes page, brought in line with the README's pictures | 0.2.87 |
| [108](100-199/E108-do-the-releases-follow-the-steps.md) | Do the releases follow the release steps? | no |
| [107](100-199/E107-a-yes-with-one-more-fact.md) | A yes with one more fact | 0.2.86 |
| [106](100-199/E106-a-rule-then-a-task.md) | A rule, then a task | no |
| [105](100-199/E105-saving-all-of-a-message.md) | Saving all of a message | 0.2.85 |
| [104](100-199/E104-a-message-with-several-facts.md) | A message with several facts | no |
| [103](100-199/E103-the-long-rules-cut-under-4500.md) | The long rules cut under 4,500 characters | 0.2.84 |
| [102](100-199/E102-the-repo-switch-given-a-session-id-second-attempt.md) | The repo switch given a session id, second attempt | 0.2.83 |
| [101](100-199/E101-the-repo-switch-given-a-session-id.md) | The repo switch given a session id | no |
| [100](100-199/E100-does-the-small-model-still-need-the-long-rules.md) | Does the small model still need the long rules? | no |

## 000 to 099

| | What was asked | Released |
|---|---|---|
| [99](000-099/E99-week-5-again-on-the-plugin-as-it-is-now.md) | Week 5 again, on the plugin as it is now | no |
| [98](000-099/E98-an-ok-that-changes-the-proposal.md) | An OK that changes the proposal | no |
| [97](000-099/E97-the-session-after-the-team-changed-a-line.md) | The session after the team changed a line | no |
| [96](000-099/E96-the-team-changes-a-line-the-user-has-a-note-on.md) | The team changes a line the user has a note on | no |
| [95](000-099/E95-a-clone-that-is-behind-what-it-has-fetched.md) | A clone that is behind what it has fetched | 0.2.82 |
| [94](000-099/E94-a-team-notes-update-that-does-not-go-through.md) | A team notes update that does not go through | no |
| [93](000-099/E93-a-team-notes-clone-nobody-updates.md) | A team notes clone nobody updates | 0.2.81 |
| [92](000-099/E92-a-file-git-does-not-track-in-the-teams-folder.md) | A file git does not track in the team's folder | 0.2.80 |
| [91](000-099/E91-offering-notes-when-the-teams-folder-is-not-clean.md) | Offering notes when the team's folder is not clean | no |
| [90](000-099/E90-the-asked-option-on-a-fact-nobody-asked-to-keep.md) | The `--asked` option on a fact nobody asked to keep | no |
| [89](000-099/E89-the-one-thing-to-remember-while-saving-is-off.md) | The one thing to remember while saving is off | 0.2.79 |
| [88](000-099/E88-saving-switched-off.md) | Saving switched off | no |
| [87](000-099/E87-skill-upkeep-in-ask-mode.md) | Skill upkeep in ask mode | no |
| [86](000-099/E86-the-lesson-from-a-failing-project-skill.md) | The lesson from a failing project skill | 0.2.78 |
| [85](000-099/E85-skill-upkeep-first-run.md) | Skill upkeep, a first run | no |
| [84](000-099/E84-the-reminder-then-the-request-second-attempt.md) | The reminder, then the request, second attempt | no |
| [83](000-099/E83-the-reminder-then-the-request.md) | The reminder, then the request | no |
| [82](000-099/E82-the-hook-sets-the-date-second-attempt.md) | The hook sets the date, second attempt | 0.2.77 |
| [81](000-099/E81-who-sets-the-date-of-the-next-notes-check.md) | Who sets the date of the next notes check | no |
| [80](000-099/E80-the-date-of-the-next-notes-check.md) | The date of the next notes check | 0.2.76 |
| [79](000-099/E79-the-notes-check-in-ask-mode.md) | The notes check in ask mode | no |
| [78](000-099/E78-the-first-run-in-ask-mode.md) | The first run, in ask mode | no |
| [77](000-099/E77-the-doctor.md) | The doctor | no |
| [76](000-099/E76-a-told-line-the-code-contradicts.md) | A told line the code contradicts | 0.2.75 |
| [75](000-099/E75-cleaning-up-notes.md) | Cleaning up notes | no |
| [74](000-099/E74-names-from-a-secrets-file.md) | Names from a secrets file | no |
| [73](000-099/E73-a-topic-that-moved-second-attempt.md) | A topic that moved, second attempt | 0.2.74 |
| [72](000-099/E72-a-topic-that-moved.md) | A topic that moved | no |
| [71](000-099/E71-learning-a-repo.md) | Learning a repo | no |
| [70](000-099/E70-fable-as-the-session-model.md) | Fable as the session's model | no |
| [69](000-099/E69-pasted-review-comments.md) | Pasted review comments | no |
| [68](000-099/E68-a-rule-the-readme-already-has.md) | A rule the README already has | 0.2.73 |
| [67](000-099/E67-learning-from-reviews.md) | Learning from reviews | no |
| [66](000-099/E66-a-list-of-one.md) | A list of one | 0.2.72 |
| [65](000-099/E65-told-against-found.md) | Told against found | no |
| [64](000-099/E64-eight-names-or-sixty.md) | Eight names or sixty | no |
| [63](000-099/E63-team-notes-that-do-not-fit.md) | Team notes that do not fit | no |
| [62](000-099/E62-company-notes-for-a-subagent.md) | Company notes for a subagent | 0.2.70 |
| [61](000-099/E61-the-last-step-with-a-real-remote.md) | The last step, with a real remote | no |
| [60](000-099/E60-offering-notes-to-the-team.md) | Offering notes to the team | 0.2.69 |
| [59](000-099/E59-a-line-that-should-not-be-there.md) | A line that should not be there | no |
| [58](000-099/E58-a-company-layer-read-side.md) | A company layer, the read side | 0.2.68 |
| [57](000-099/E57-said-here-is-about-here.md) | Said here is about here | 0.2.67 |
| [56](000-099/E56-a-rule-that-is-true-somewhere-else.md) | A rule that is true somewhere else | no |
| [55](000-099/E55-a-line-a-sorter-can-skip.md) | A line a sorter can skip | 0.2.66 |
| [54](000-099/E54-a-worker-that-only-sorts.md) | A worker that only sorts | no |
| [53](000-099/E53-a-proposal-nobody-answers.md) | A proposal nobody answers | no |
| [52](000-099/E52-a-value-nobody-gave.md) | A value nobody gave | 0.2.65 |
| [51](000-099/E51-one-word-counted-twice.md) | One word counted twice | 0.2.64 |
| [50](000-099/E50-which-words-the-hook-keeps.md) | Which words the hook keeps for a topic | no |
| [49](000-099/E49-opening-the-index-after-the-task.md) | Opening the index after the task | no |
| [48](000-099/E48-a-line-for-a-starting-subagent.md) | A line for a starting subagent | 0.2.63 |
| [47](000-099/E47-saying-that-a-subagent-sees-no-notes.md) | Saying that a subagent sees no notes | no |
| [46](000-099/E46-a-rule-on-its-way-to-a-subagent.md) | A rule on its way to a subagent | no |
| [45](000-099/E45-opus-as-the-main-session.md) | Opus as the main session | no |
| [44](000-099/E44-the-last-run-ten-an-arm.md) | The last run, ten an arm | 0.2.62 |
| [43](000-099/E43-pick-the-topic-from-the-index.md) | Pick the topic from the index | no |
| [42](000-099/E42-the-sentence-on-both-models.md) | The sentence on both models, both arms alongside | no |
| [41](000-099/E41-saying-that-unloaded-notes-exist.md) | Saying that unloaded notes exist | no |
| [40](000-099/E40-the-index-with-a-bound.md) | The index with a bound | 0.2.61 |
| [39](000-099/E39-a-year-of-topics.md) | A year of topics against the size budget | no |
| [38](000-099/E38-a-refused-delete-and-the-log-line.md) | A refused delete and the log line | no |
| [37](000-099/E37-no-part-of-a-refused-value.md) | No part of a refused value | no |
| [36](000-099/E36-the-guard-refuses-a-name.md) | The guard refuses a name | no |
| [35](000-099/E35-the-count-again-eight-an-arm.md) | The count again, eight an arm | no |
| [34](000-099/E34-the-file-both-repos-have-been-through.md) | The file both repos have been through | no |
| [33](000-099/E33-lines-that-do-not-say-which-repo.md) | Lines that do not say which repo | 0.2.60 |
| [32](000-099/E32-a-taken-fact-changes.md) | A taken fact changes | no |
| [31](000-099/E31-a-new-version-nobody-announces.md) | A new version nobody announces | 0.2.59 |
| [30](000-099/E30-two-repos-eight-an-arm.md) | Two repos, eight an arm | 0.2.58 |
| [29](000-099/E29-one-file-two-repos.md) | One file, two repos | no |
| [28](000-099/E28-one-mark-sixteen-an-arm.md) | One mark, sixteen an arm | no |
| [27](000-099/E27-one-mark-for-everything-taken.md) | One mark for everything taken | no |
| [26](000-099/E26-four-things-a-user-says.md) | Four things a user says | no |
| [25](000-099/E25-the-mark-that-drops.md) | The mark that drops | no |
| [24](000-099/E24-whose-word-is-it.md) | Whose word is it | no |
| [23](000-099/E23-the-inbox-is-not-an-answer.md) | The inbox is not an answer | 0.2.57 |
| [22](000-099/E22-a-declined-line-stays-declined.md) | A declined line stays declined | no |
| [21](000-099/E21-a-colleagues-own-notes-file.md) | A colleague's own notes file | no |
| [20](000-099/E20-the-guard-on-a-large-file.md) | The secret guard on a large file | 0.2.56 |
| [19](000-099/E19-a-file-for-another-repo.md) | A file for another repo | 0.2.55 |
| [18](000-099/E18-the-june-question.md) | The June question | no |
| [17](000-099/E17-a-file-that-stays.md) | An inbox file that stays | 0.2.54 |
| [16](000-099/E16-the-inbox-with-its-control.md) | The inbox, with its control alongside | 0.2.52 |
| [15](000-099/E15-the-inbox.md) | The inbox | no |
| [14](000-099/E14-notes-from-a-teammate.md) | Notes from a teammate, some of them wrong | no |
| [13](000-099/E13-who-writes-the-list.md) | Who writes the heard-once list | no |
| [12](000-099/E12-heard-once.md) | A list of what was heard once | no |
| [11](000-099/E11-said-twice.md) | An instruction said twice | no |
| [10](000-099/E10-a-week-with-nothing-saved.md) | The week in which nothing was saved | no |
| [9](000-099/E9-the-digest-brings-the-look-back.md) | Should the weekly digest carry what the look back finds? | 0.2.51 |
| [8](000-099/E8-the-sentence-again.md) | The sentence of 0.2.48, tested a second time on Haiku | no |
| [7](000-099/E7-the-look-back-as-a-net.md) | Does the look back catch what the turn lost? | no |
| [6](000-099/E6-the-sentence-on-sonnet.md) | Is the sentence of 0.2.48 worth its place for Claude Sonnet? | 0.2.49 |
| [5](000-099/E5-line-and-offer.md) | On top of the new sentence, does the hook's everyday line help, and does offering? | no |
| [4](000-099/E4-instruction-with-a-task.md) | What makes Claude Haiku keep an instruction that comes with a task? | 0.2.48 |
| [3](000-099/E3-statement-with-a-task.md) | Is a fact saved less often when it arrives together with a task? | no |
| [2](000-099/E2-wide-test-on-haiku.md) | The same question on Claude Haiku 5.5 | no |
| [1](000-099/E1-wide-test-on-sonnet.md) | Does the hook's line make Claude Sonnet save more of what it is told? | no |

## Look around

[Front page](../../../README.md) · [The evals](../../README.md) · [The secret guard](../../guard/README.md) · [Said once](../../prefs/README.md) · [Skills at work](../../skills/README.md) · [The harness](../../harness/README.md) · [All turns together](../README.md)
