# Experiment 367: asked first after a move, and nothing for other apps after a removal

Rows 123 and 124 of `dev/IMPROVEMENTS.md`. Written on 2026-12-26, before the count. No session with a model. The base is f7298718 (0.2.139 before its release).

## The question

1. **Row 123.** Someone installs the plugin where notes or its state file are there already, but no settings and no log: notes kept from an earlier install, or brought along with `~/.claude/rules` from another computer. The released plugin takes that for someone who has used it here, shows no welcome and works in automatic mode, because a missing
   settings file means `auto`. The README says that it asks first. Does the variant ask, and does it leave everybody alone who has settings or a log?
2. **Row 124.** Someone has the notes in Codex or Copilot, and then removes the plugin in Claude Code or switches it off. Claude Code leaves the plugin's files on the disk for a while, so the other app still gets the notes, which go to the company behind its model, and still saves. Does the variant stop both, and does it stop nothing
   while the plugin is installed and on?

## The change

`variant.patch`. A first run is one without settings and without a log, whatever notes are there (bash and PowerShell). `agent-start` and `agent-save` look into Claude Code's own list of installed plugins and its user settings first; where they are missing, or the plugin does not run from Claude Code's cache, all is as before.
`checks.patch` has the script checks. It changes one older check openly: a profile whose notes all lie in the second folder, without settings and log, was said not to be a first run, and now is one.

## The count

`probe.py`, released beside variant on the same made-up homes: Ubuntu 26.04 and macOS 15 in bash, Windows in Git Bash, PowerShell 5.1 and 7; seeds 3671, 3672 and 3673, none of them run before. Its second part also uses the real Claude Code (install, switch off, switch on, uninstall). Beside it run the repo's script checks with both patches.

**The trial, seed 11** (run 52016217785, and the one of the commit that adds this): the first found two faults of the test and none of the variant. The probe named the script with backslashes, which bash on Windows does not find a folder in, and its bash on the Mac was not said to be the old one. One job of the script checks needed a machine without bash;
it is left out, and runs in the ordinary checks before a release.

Beside the count `walk.py` goes through the README in the real Claude Code, with a stand-in for the model's server: install by the one line, first session, "remember that", the next session, the guard, off, on, removed. Nobody had run Claude Code on Windows **with** Git Bash before. It has to pass with the variant too.

The second trial (run 52018092487): the probe and the documents passed everywhere, the walk in five of six. In the sixth, with the released plugin, "remember that ..." was proposed and not saved. The cause is the stand-in: it answers at once, and then Claude Code has not yet written the user's message into the session's record, where ask mode reads it.
`early.py` looks at that from outside: of 12 sessions with an answer at once 8 were not saved, of 12 with one after a second all were, and the message was in the record then. So the walk waits a second, as a model does at least. `early.py` runs beside the count with 0, 0.2, 0.5 and 1 second; it decides nothing about the variant.

## What follows, fixed beforehand

It passes when on every system and seed

- the variant is right in every case of `probe.py`, the ones where nothing may change among them, and
- the released plugin is wrong in at least one case of each kind of fault (the probe checks this itself; else it proves nothing), and
- every script check passes. A check that fails and passes when the same job is run once more on the same commit counts as passed, and is named.

Then rows 123 and 124 are ready for a release, which the release thread makes. Otherwise the part that failed stays out; the two parts do not need each other. A fault of the test itself is named and repaired openly, with both readings.

## What this cannot show

That Codex or Copilot show nothing after a removal: neither is run here. How long Claude Code keeps the files of a removed plugin. Whether a model shows the welcome. A plugin that is switched off for one project only still gives its notes to the other apps.

## Result

**Passed on 2026-12-26**, commit 1c597c5f, [run 52019254956](https://github.com/koenrohrer/self-improve/actions/runs/52019254956): 22 of 22 jobs, none run twice. No session with a model.

**A departure from the rule:** plan, patch and probe were pushed before the run, but only on the branch `koen/project-thread-lggfpp`, not on `main`. The owner's rule and step 5 of `dev/RELEASING.md` ask for `main`. The run is not repeated. **The owner decided on 2026-12-27 that the result counts** ("Yes to all", to the question whether it may count although the plan was only on a branch beforehand). The next plan, 370, waits for `main` before its count.

| Five shells (Ubuntu, macOS, Git Bash, PowerShell 5.1 and 7), three seeds each | released | variant |
|---|---|---|
| Nothing chosen here before: it asks first | 90 of 315 | 315 of 315 |
| Somebody with settings or a log: no change | 270 of 270 | 270 of 270 |

The 90 are the homes without any notes of the plugin's, where the released one asks as it should. In bash, after a removal and while the plugin is off, the variant handed nothing to Codex or Copilot and saved nothing from there in every case, also with the real `claude plugin` commands; the released plugin did both in every case. While it was installed and on, both arms gave the notes and saved.

Beside the count: the walk through the README in the real Claude Code 2.1.358 passed 11 of 11 steps on Ubuntu, macOS and Windows with Git Bash, with and without the variant. `early.py`: with an answer at once 17 of 20 sessions on Ubuntu did not save what "remember that ..." asked for, 0 of 20 on macOS and Windows; with 0.2 seconds or more, 0 of 180 on the three together.

`variant.patch` and `checks.patch` are joined for the version after 0.2.139, which is not released yet. Not shown: what the section above names.
