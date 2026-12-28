# Experiment 370: asked first after an install in an open session

Row 123 of `dev/IMPROVEMENTS.md`, the part that 367 leaves open. Written on 2026-12-26, before the count. No session with a model. The base is 4e614fbd, the released 0.2.139. The trials ran on f7298718, whose `plugin/` is the same, file for file.

## The question

Someone installs the plugin while a session is open, and types `/reload-plugins` there. From then on its skills and its hook on a request work, but no session has started, so nothing was set up: no settings, no welcome. A missing settings file means `auto`, so the plugin saves without asking.
The save writes the log, and with a log every later session counts as "used before": it never asks and never welcomes. The README says that a new install asks first. Seen in the real Claude Code 2.1.358. Does the variant ask there, and does it leave everybody alone who has settings or a log?

## The change

`variant.patch`: where a message arrives and there is neither a settings file nor a log, that message is the first run. In bash the hook writes the settings file with `mode: ask` and notes that the welcome is owed; the code for the welcome, already there, adds it to the same request. In PowerShell the hook calls `Get-Welcome`, as the start of a session does, and keeps its text in `welcome-pending` until a request takes it.
The first message may be one that Claude Code itself sends, such as a finished background task. It starts a turn too, in which Claude can save. So it also sets ask mode; it gets no answer, as before, and the welcome comes with the user's next request. In PowerShell the welcome also waits while the session is paused; bash shows it there, as it did before.

**It works with and without the patch of 367**, and applies in either order. There is one difference, for homes where notes were kept and settings and log are gone:

| Notes kept, no settings, no log | bash | PowerShell |
|---|---|---|
| 370 alone | asks first from the first request on, also when a session was started before it | as released: `Get-Welcome` takes the notes for use here, and does not ask |
| with 367 | asks first | asks first |

So 370 alone brings a part of what 367 decides, in bash only. The clean way is to take both, or 367 first.

## Who uses the plugin today

Could the repair take somebody's automatic mode away, or show the welcome again? Only somebody without settings **and** without log. Each version writes the log with a save (0.2.3 to 0.2.6 by the skill's own steps, later ones by the script), and from 0.2.7 on the first session writes the settings file. Checked by running the scripts of 0.2.7 to 0.2.14 and of every eighth version from 0.2.20 to 0.2.132, each with a first session and a request, with and without a save: a settings file in all of them.
What is left is a home whose `~/.claude/self-improve` was deleted, which is the uninstall guide's own step, and there asking first is right; and somebody who came from 0.2.6 or before, had never saved anything and never had a first session of a later version.

## The seven older checks

The repair made seven checks in `dev/test_si.py` fail, six everywhere and one only on Windows, which the first trial found. Each home was made by hand: nobody had started a session, and there were no settings. In none of them is that what the check is about, and none stands for a user of today, because their notes were either written by the test without a log, or not there yet. They get a settings file with `mode: auto`, the mode they ran in until now; the checks themselves are word for word the same.

| Check | What it is about | Why it failed |
|---|---|---|
| cue: the hook's answer is still one line | the reminder of a told line stays on one line | the welcome came along, which has several |
| cue: quotes, backticks, a dollar sign and a backslash are passed on | the same, and the characters | the same |
| loaded topics: with no notes an ordinary request still gets nothing | an ordinary request is quiet when there are no notes | it was the first request in an empty home, so now the first run |
| loaded topics: an ordinary request names them, in one line | naming the saved topics | the home of the check before was now in ask mode, so its test notes were proposed and not saved |
| loaded topics: on the full level the sentence follows the quiet line | the same on the other level | the same |
| loaded topics: three are listed with commas and one "and" | the list of three | the same |
| registered prompt hook: a copy with Windows line endings falls back to the fixed text | a damaged copy of the script; Git Bash reads it as it is, so there the answer to an ordinary request is empty | it was the first request in an empty home |

The checks that are about somebody without settings ("existing user without settings", with a log) pass unchanged. `checks.patch` adds one of that kind for the hook on a request, and the same with automatic mode, ask mode and a settings file without a mode.

## The count

`run.yml`, seeds 3701, 3702 and 3703, none of them run before. Trials use 11 to 16.

**The first trial, seed 12** ([run 52025898142](https://github.com/koenrohrer/self-improve/actions/runs/52025898142), commit d0da9cd4): 32 of 34 jobs passed, among them every probe, every `session.py` and both `blind`. The two that failed were the same check, with and without 367: the last one in the table above. Its home now has a settings file; the variant was not changed.

**The second trial, seed 13** ([run 52027177379](https://github.com/koenrohrer/self-improve/actions/runs/52027177379), commit 6c9b782e): 34 of 34 jobs passed, none run twice.

**The second reading** by the joining thread then found that the variant of these two trials left one way open: it set nothing up when the first message came from Claude Code itself, so a save in that turn went through unasked and wrote the log, and the next request counted as "used before". A check and a line of the probe even called that right. The variant, the checks, the probe and `session.py` were changed for it, so both trials say nothing about the present variant.

**The third trial, seed 16** ([run 52030597223](https://github.com/koenrohrer/self-improve/actions/runs/52030597223), commit 14a11ac4), with the present variant: 38 of 38 jobs passed, none run twice. Since then only this text and the seeds in `run.yml` have changed. The joining thread read the plan again after it and found the gap closed.

- `probe.py`: released beside variant on the same made-up homes, on Ubuntu 26.04 and macOS 15 in bash, on Windows in Git Bash, PowerShell 5.1 and 7; once with 370 alone and once with 367 too. New homes and homes that were used, some with `CLAUDE_CONFIG_DIR`. In PowerShell without 367 the homes with kept notes are left out, see the table above.
- `session.py`: the real Claude Code with a stand-in for the model's server, on the three systems and on Windows without any bash: a session stays open, the plugin is installed by another process, `/reload-plugins`, a fact in passing with a save, a yes, and the next session; and the same once more with a first turn that Claude Code starts itself and a save in it (`sent`). It prints the version of Claude Code, because the newest one is installed. Released, 370 alone, and with 367.
- The repo's script checks with `checks.patch`, alone and with both patches of 367.
- `blind`: the new checks without the repair. Six have to fail in bash and four in PowerShell.

## What follows, fixed beforehand

The owner decided on 2026-12-27, before this count, that the result of 367 counts, and its two repairs are being joined. So the case **with 367** decides about the release. This plan was written while that was open, and both cases are still counted in the same run, each with its own verdict; 370 alone matters only if the repairs of 367 are taken out again:

| | 370 alone | 370 with 367 |
|---|---|---|
| Used for a release when | 367 is not taken | 367 is taken, before 370 or together with it |
| Jobs that decide | `probe (.., alone)`, `checks (.., alone)`, the `variant ../v/plugin` part of every `session`, `blind` | `probe (.., with-367)`, `checks (.., with-367)`, the `variant ../b/plugin` part of every `session`, `blind` |
| New home, no notes of the plugin's | asks first, in all five shells | the same |
| Notes kept, no settings, no log | asks first in bash; in PowerShell not counted, it stays as released | asks first in all five shells |
| Settings or a log | nothing changes | nothing changes |

The `released` part of every `session` and the released arm of every probe have to show the fault in both cases. This run says nothing about the other things 367 changes (the start of a session beside old notes, and Codex and Copilot after a removal): a pass here does not stand in for the count of 367. If 367 is not taken and the owner does not want homes with kept notes to be asked in bash either, 370 alone is not released as it is; the narrower form would be a new plan.

A case passes when all its jobs and parts pass. The probe and `session.py` fail by themselves when the variant misses one case, and when the released plugin does **not** show the fault in every case where it should. A `checks` job that fails and passes when it is run once more on the same commit counts as passed and is named. A `probe`, `session` or `blind` job is run again only when GitHub ended it before it tested anything: their seeds and steps are fixed, so a second try could hide a real miss. Any other failure there counts.
Then the repair is ready for a release in that case, which the release thread makes, with the entry in `docs/limits.md` taken out. A case that fails stays out, and the entry stays; it does not pull the other case down. A fault of the test itself is named and repaired openly, with both readings.

**The count does not start before plan, patches, probe and `session.py` are on `main`**, which is after the release of 0.2.139.

## What this cannot show

- A full disk: the settings file can then be left empty, and an empty one means automatic mode. The start of a session has the same gap in the released plugin; this repair does not close it.
- Whether a model shows the welcome or keeps to ask mode; only what it is handed.
- The window of the app: `session.py` sends the messages of an open session through `claude -p --input-format stream-json`. In a terminal window `running.py` beside 367 showed the fault, and an earlier form of the repair, on Linux only.
- A real background task that ends: in `session.py` the turn "that Claude Code starts itself" is a typed message that looks like one of its own.
- Another program that holds `welcome-pending` just when the PowerShell hook reads or empties it: the hook then fails for that one request. Found by reading, very rare, left as it is.
- In such a session the plugin's rules, and on Windows without Git Bash the line that says how to run its commands there, still arrive only with the next start of a session. The README's "start a new session" stays the right way.
- Between the reload and the first request nothing is set up. Nothing of the plugin's is asked to save there.

## Result

**Passed on 2026-12-28, in both cases**, commit 52d5d1a4, [run 52319771579](https://github.com/koenrohrer/self-improve/actions/runs/52319771579): 38 of 38 jobs, none run twice. Plan, patches, `probe.py`, `session.py` and `walk.py` were on `main` (e3350046) before the run; the run's commit adds only the workflow. No session with a model.

| `probe.py`, seeds 3701 to 3703: Ubuntu, macOS, Git Bash, PowerShell 5.1 and 7 | released | 370 alone | released | 370 with 367, which decides |
|---|---|---|---|---|
| New here: the first request brings the welcome and sets ask mode | 0 of 171 | 171 of 171 | 0 of 225 | 225 of 225 |
| Nothing is saved without a yes, in that session | 0 of 171 | 171 of 171 | 0 of 225 | 225 of 225 |
| Nor in the next session | 0 of 171 | 171 of 171 | 0 of 225 | 225 of 225 |
| Nor in a first turn that Claude Code starts itself | 0 of 75 | 75 of 75 | 0 of 95 | 95 of 95 |
| Somebody with settings or a log: no welcome, all as it was | 405 of 405 | 405 of 405 | 405 of 405 | 405 of 405 |
| Somebody in automatic mode: still saved at once | 315 of 315 | 315 of 315 | 315 of 315 | 315 of 315 |

The welcome came once in every case. `session.py`, in the real Claude Code 2.1.358 on Ubuntu, macOS and Windows with and without Git Bash: every line right for both variants (11 of 11, and 13 of 13 when Claude Code starts the first turn); the released plugin showed the fault at every place where it should. All script checks passed. Without the repair the new checks failed as planned, six in bash and four in PowerShell.

In the plugin since 0.2.140, with 367. The probe passed once more on the joined commit, on macOS and Windows in all 8 jobs ([run 52352494073](https://github.com/koenrohrer/self-improve/actions/runs/52352494073)). Not shown: what the section "What this cannot show" names.
