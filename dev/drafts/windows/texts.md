# Texts for the release

## Changelog

> ## 0.2.N
> The plugin now works on Windows without Git Bash: your notes load, saving and undo work, and secrets are kept out of notes.
>
> - **What was wrong.** On Windows without Git Bash, Claude Code uses PowerShell, which could not read the plugin's hooks. No rules came at the start of a session, and nothing checked notes for secrets. The page on limits said that a reminder would still come. That was wrong.
> - **What works there now.** Loading your notes and rules, saving, replacing, removing, undo, the list of changes, pausing, and the check for secrets. As everywhere, nothing is saved when that check gives no answer.
> - **What still needs Git for Windows.** The weekly digest, the reminder to check your notes, looking back at old sessions, noticing repeated work, the notes page that updates itself, your team's shared notes, taking over notes from other tools, switching a repo off by command, and notes for Codex and Copilot. Ask for one of these and Claude should tell you so.
> - **A little stricter there.** The check for secrets also refuses a few texts that it lets through elsewhere, for example with an unusual kind of blank in them.
> - **Everywhere else nothing changes.**
> - **The evidence.** Experiment NNN: <numbers of the counted run>.
> - **Not covered.** No real model was run on such a computer, so whether Claude always picks the right command there is not known. Tested on Windows Server, not on Windows 10 or 11. If your company blocks scripts in PowerShell, the rules still load, but nothing checks for secrets; Claude is told to say so.

## docs/limits.md

Line 22, last sentence. Old:
> A Claude Code session on Windows has not been run.

New:
> Claude Code itself was run on Windows only without Git Bash and with a stand-in for the model (experiment NNN).

Line 72, whole line. Old: begins `- The secret guard and the helper script are bash scripts. On Windows they run in Git Bash` and ends `the doctor explains what to do.` New:
> - **Windows without Git Bash.** Since 0.2.N the rules, saving, replacing, removing, undo, the history, pausing and the secret guard work there too, in PowerShell 7 and in the 5.1 that every Windows has. Before, none of it did. Not there: the weekly digest, the notes-check reminder, the look back, moving long notes out of the session, the noting of first-time procedures, the automatic rebuild of the notes page, the team's shared notes, importing notes, switching a repo off by command, and notes for Codex and Copilot. Checked by scripts and in the real Claude Code with a stand-in for the model, on GitHub's Windows Server 2025 (experiment NNN). Not checked: whether a model uses the PowerShell form of a command, Windows 10 and 11, and a computer whose administrator limits PowerShell. Where scripts are blocked, the rules arrive with a sentence that nothing checks for secrets. In a git repo without `git` on the path, a note for that repo is refused.

Line 100, last sentence. Old:
> What it is mostly for, Windows without Git Bash, is untested.

New:
> On Windows without Git Bash it is untested.

## docs/reference.md

Line 60, end. Old:
> so it needs Git Bash on Windows and nothing else.

New:
> so on Windows it needs Git Bash. Without it, saving, undo and the secret guard still work ([limits](limits.md)).

## README.md

Nothing to add.

## dev/IMPROVEMENTS.md, row 2

Old:
> | 2 | Windows without Git Bash | needs Git Bash | install, save, load, guard and undo pass on a GitHub Windows machine with Git Bash taken off the path | open |

New:
> | 2 | Windows without Git Bash | works since 0.2.N, but for the digest and other parts named in `docs/limits.md`; not tried with a model | install, save, load, guard and undo pass on a GitHub Windows machine with Git Bash taken off the path | done: experiment NNN |

## plugin/skills/doctor/SKILL.md

In `plugin.patch`: two lines that would have told the user that the guard is off when it runs in PowerShell. Not tested with a model.

## For whoever changes the guard later

A rule changed in `secret-guard.sh` has to be changed in `hooks/win/find-secret.ps1` too. `python dev/test_windows.py both` fails otherwise, on GitHub's Windows machine. The rules of 0.2.133 are in both.
