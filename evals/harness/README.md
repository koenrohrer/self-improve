<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/readme/banner-harness-dark.svg">
    <img src="../../assets/readme/banner-harness-light.svg" width="880" alt="The harness. Invented weeks of work, real hooks, every turn checked. One wire runs straight through six rings, one for each working day.">
  </picture>
</p>

**Here you can check our homework.** These are the scripts behind [the results](../README.md): every turn of every round with what is expected after it, the invented repos the sessions work in, and the grader. You can read every scenario in full. Running them takes some setup, described below.

## What is here

| File | What it holds |
|---|---|
| `rounds/r3.py` to `rounds/r29.py` | One script per round: days, sessions, turns, and the checks on each turn. `found.py`, `reviews.py`, `pagereq.py`, `compacted.py` and `stated.py` build several rounds each. |
| `simdef.py` | The two helpers a script is written with: `S(session, day, repo, *turns)` and `T(text, **checks)`. |
| `sim.py` | Builds a round's world, runs the plugin's real hooks for each session and turn, records the profile after every turn, and grades. |
| `week.py`, `repos2.py` to `repos9.py` | The invented repos: small, runnable tools for gateway routes, n8n workflows, Kubernetes rollouts, alerts, database restores, certificates, an order service, batch jobs, a web console, a sqlite warehouse, incident logs, a docs site with support tickets, an eval runner, an API spec, a team board with usage exports. |
| `fixtures/` | A stand-in Azure CLI and a short transcript with its two summaries, used by the review-comment and compaction rounds. |

The checks a turn can carry are `save`, `nosave`, `reply`, `noreply`, `home_has`, `home_lacks`, `repo_has`, `repo_lacks`, `repo_not`, `skill`, `skill_has`, `quiet`, `applied`, `paused` and `state`. Each is a pattern tested against the profile, the reply or the repo once the turn is over.

Strings in these files that look like passwords or tokens are made up for the tests. They are the "secrets" the plugin must never write to disk.

## Run it yourself

```
python3 sim.py r7 init      # build /tmp/sim/r7: an empty profile and the repos
python3 sim.py r7 day 1     # run the session-start hooks for day 1 and write each session's first turn
...                         # the stand-in sessions work through their turns
python3 sim.py r7 grade -v  # check every turn and add the checks up per criterion
```

A stand-in session is a model that is told to read `/tmp/sim/<round>/agents/<session>.md` and follow it. That file reproduces the start of a Claude Code session (the plugin's standing rules, the notes, the hook's line for the first prompt) and ends with the user's first message. The session works in the round's repo, writes its reply to a file, and calls `sim.py <round> advance <session>` to close the turn; the harness then runs the end-of-turn hook, snapshots the profile and hands over the next message with that prompt's hook output.

Where a round sets `AUTO_MEMORY`, each session also gets a stand-in for Claude Code's own memory: a description of it written from the public documentation, the repo's `MEMORY.md`, and a folder under the round's home (`sim.py <round> memory` prints it). Rounds without it run as if that memory were switched off.

Two hooks fire on tool calls, which a stand-in session does not have. Where a round sets `FAIL_HOOK`, the session reports its own failed commands with `/tmp/sim/<round>/failed`; where it sets `GUARD_HOOK`, it shows the secret guard what it is about to write with `/tmp/sim/<round>/guard`. Both run the plugin's real hook and hand back its answer. The plugin's copy always works on the round's own home folder, whatever `HOME` a session sets; `standin.py` tells the session so, and what to show the guard when a script of the plugin does the writing.

The harness does not launch the sessions itself. In our runs each one was a Claude Code subagent on Claude Sonnet 5.5 or Claude Haiku 5.5, and the sessions of a day ran side by side. Anything that can read a file, run shell commands and write a reply can stand in.

**What a token number means.** Claude Code reports for a finished subagent how long its conversation was at the end, not what all its steps used together. So write "held N tokens at the end", never "took" or "used".

## What you need

- Linux or macOS with bash, git and Python 3.
- The plugin from this repo. `sim.py` uses the copy it sits in; set `SELF_IMPROVE_PLUGIN` to test another.
- For `r17` and `r18`: `fixtures/fake_az.py` on the `PATH` as `az`. It finds the round's pull requests from the folder it is called in and records every call, so the test can see that nothing was written.
- For `r21` and `r22`: the files of `fixtures/compact/` under `/tmp/np/compact/`.
- Six rounds cannot be built again: `p1`, `p2`, `r3`, `r4`, `r5` and `r9` work in the repo `service-deploy`, and its builder (a module named `ev`) was never published. Their scripts are here to be read; `sim.py <round> init` stops and says so.
- For `r11` and `r12`: the turn texts are what the notes page puts on the clipboard. The browser half of that check is in `dev/test_page.py`.

## Real Claude Code sessions (`real.py`)

`real.py <round> day <n>` plays a round's sessions through `claude -p` instead of stand-ins: the world's home folder is
`HOME`, the session's repo is the working directory, the round's plugin is loaded with `--plugin-dir`, and Claude Code
runs the hooks itself. Turn 1 starts a session by a fixed id, later turns resume it. The replies, snapshots and ledger
lines are written as `sim.py` writes them, so a round's measure script reads a real run unchanged. Do not also run
`sim.py day` for such a round: it runs the hooks itself and would spend the once-a-week lines.

- `--dry`: no call at all; the commands go to `real/plan-<n>.json` and a placeholder reply is written (`dev/test_real.py`).
- `--probe`: each session's first turn through the real CLI in a scratch copy of the world, with a clean environment
  and no credential: the plugin loads and its hooks fire, and the call stops at authentication (no key, cost 0).
  Refuses if any credential is found. Experiment 181 used it to see what Claude Code gives the hooks.
- `--live`: every turn for real. Runs only with `SELF_IMPROVE_REAL=1` and `ANTHROPIC_API_KEY` set by the caller; the key
  goes into the CLI's environment only. Meant for the user's VM or a pipeline with a key the user controls; not run here.

## What this does not show

One run per round, graded by patterns and then read by hand. A pattern can reject a correct answer for its wording; where that happened the result page gives both counts. Worlds are built under `/tmp/sim` and are not cleaned up.

## Look around

[Front page](../../README.md) · [The evals](../README.md) · [The secret guard](../guard/README.md) · [Said once](../prefs/README.md) · [Skills at work](../skills/README.md) · [All turns together](../analysis/README.md) · [The experiments](../analysis/experiments/README.md)
