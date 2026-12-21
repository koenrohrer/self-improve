# Experiment 189: the saved notes in Codex and Copilot, read only

Written and committed before the counted run. The user, who owns the repo, asked for the work on `codex/portability` to be finished and merged. They have
no Codex usage left and no Copilot subscription, asked that Codex not be run, and chose to release as soon as the tests pass. That sets aside point 5 of
the merge rule (a counted trial with a model that host ships) for this one change.

## Question

Can the plugin hand the user's notes to a new Codex or Copilot session, only after the user asked for it, without sending what should stay, without
touching the user's own files there, and without changing anything for a user who does not switch it on?

## Material

- Arm r is 0.2.113. Arm v is the same with `E189-variant.patch`: a command (`si.sh agents on|off|status`), the hook the other app runs
  (`si.sh agent-start`), two settings that are off by default, and a section in the settings skill.
- The formats come from documents, read on 2026-12-21: OpenAI's hooks page and its published schemas `session-start.command.input` and `.output` at the
  tag rust-v0.179.0, and GitHub's hooks reference. The two hook files have the shape of those that Codex's own scripted runs used on `codex/portability`
  (`dev/portability/experiments/paired_hosts.py`, Codex CLI 0.179.0, Copilot CLI 1.0.129, VS Code 1.151.1).
- What is sent: the lines in the notes format from the files that load in every Claude Code session, what the user told first. What stays: "about me", team
  notes, notes of one repo, topics moved out of the loaded folder, the user's own files, any line the secret guard would refuse.
- New checks in `dev/test_si.py` (named "agents ..."). They run the command that the app would find in its hooks file, with the fields it sends.
- `E189-probe.py` breaks v in seven ways, one at a time, and times the hook.

While the change was written the checks were run on the user's Mac, and one of them found a fault (46 s for sixty long notes, from a slow replacement in
bash 3.2), which was fixed before the patch was frozen. Those runs do not count.

## Counting

By script: `dev/test_si.py` and `dev/test_secret_guard.py` of this commit on v; `dev/test_si.py` of main at 7547176, unchanged, on v; the probe on v. On
Ubuntu 26.04, Ubuntu 24.04 and macOS 15 (GitHub's machines) and on the user's Mac (macOS 26, bash 3.2.57). There is no chance in what is counted, so
there is no statistical test.

## What follows, fixed beforehand

**Released as 0.2.114** if all hold:
1. Both test files pass in full on v on all four systems, except that on GitHub's macOS machine the three speed checks named in experiment 188 may miss
   their limit.
2. Main's own checks, unchanged, pass on v on all four systems, with the same exception: nothing changes for who does not switch it on.
3. The probe's unbroken copy passes every "agents" check, and each of the seven faults makes at least one fail, on all four systems.
4. The hook's median time with 30 notes is at most 1 second on every system (the hook files allow it 10).

If one fails, nothing is released.

## What this cannot show

That Codex or Copilot runs the hook on the user's machine, or that a model there follows the notes: no Codex, Copilot or model runs here. Whether a Claude
Code session picks the settings skill for such a request: no session runs. Windows, where the command declines. The docs say so.
