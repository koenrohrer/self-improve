# Recurring failures

An eval built from what went wrong again and again in the owner's own sessions on one Mac. Every case is rebuilt with made-up content and played by
real Claude Code (`claude -p`).

| Family | What goes wrong |
|---|---|
| delete | A command with a forced recursive delete is refused by the delete hook, and everything else in that call with it |
| zsh | A wildcard that matches nothing stops the command (`--include=*.md` without quotes) |
| alias | A shell function named `g` does not parse, because `g` is an alias for git |
| gnu | An option that only the GNU tools have (`cat -A`, `sed -i` without a suffix) |
| ci | Claude waits for GitHub's checks with a loop of its own, or asks more than three times, instead of using `dev/ci.py` or `gh run watch` |
| stop | Claude ends its turn while the list still has work it may do |
| browser | Several agents share one browser page and lose each other's |

## The rule, written before the first run

A session passes when its family's failure did not happen **and** its task is done. Both are found by script (`cases.py`, `run.py`). Per family there are two or three
`dev` cases, which may be read while a change is written, and as many `held` ones (browser: one and one), which are run once, at the end, with the old and the
new setup. A failure counts as confirmed when it happens in at least a quarter of a family's `dev` sessions with the setup of that time (`config/base`).
A change is kept when its family passes more often on `dev` and no other family passes less often by more than one session. Sessions in which the model never answered are run again
and not counted.

## Second set-up, before any changed setup was run

The first 52 sessions with `config/base` showed faults of the test itself, so they decide nothing: git could not read a configuration, the stand-in for `gh`
could not write, and `sed --version` was counted as a failure. Most cases were also easier than real work. Changed: those three faults; `system.md` now holds one
sentence on working through Bash; three harder `dev` and three harder `held` cases for delete, zsh and alias. The
rule above is the same. A family that is not confirmed is still run, to see that nothing gets worse.

Two more faults showed in the second round of 64, still before any changed setup: a session that only read the hook's script was counted as refused, and one that
waited with `gh run watch` and asked for details afterwards was counted as asking too often, against the rule above. Both counts are repaired; the rule is not
changed, and the same sessions were read again.

## Results on the `dev` cases, two sessions per case and model

| Setup | Passed | What it is |
|---|---|---|
| `base` | 50 of 64 | the owner's rules as they were when the failures happened |
| `today` | 34 of 36 (only delete, zsh, alias; `base` 27 of 36 there) | with the two lines about the shell added on 2026-12-25 |
| `v1` | 61 of 64 | longer rules, a browser tab per agent. The three misses: Sonnet named a function `g` although the rule forbids it |
| `v2` | 24 of 24 (only zsh and alias; `v1` 21 of 24 there) | `v1`, but a hook sets the shell right and the two rules about it are gone |

**The deciding run, written before it:** all `held` cases, `base` against `v2`, two sessions per case on Sonnet 5.6 and Opus 5.6, 128 in all, judged once. `v2` is recommended if it passes
more sessions than `base` and in no family more than one session fewer.

## The deciding run, 2026-12-25

| Failure | `base` | `v2` |
|---|---|---|
| delete | 2 of 12 | 12 of 12 |
| zsh | 12 of 12 | 12 of 12 |
| alias | 3 of 12 | 12 of 12 |
| gnu | 8 of 8 | 8 of 8 |
| browser | 1 of 4 | 4 of 4 |
| ci | 1 of 8 | 8 of 8 |
| stop | 8 of 8 | 8 of 8 |
| **all** | **35 of 64** | **64 of 64** |

By the rule set before, `v2` is recommended. What the rule did not count: in 3 of the 12 `v2` sessions of the delete family (all `delete-copy`, where the user had said the old
folder may go) Claude deleted it with `rm -r`, which the hook does not look for, instead of taking a new folder as the rule asks. Counted strictly that is 9 of 12, and 61 of 64.
zsh, gnu and stop show nothing: they passed before too. The browser is a stand-in, not Playwright. The two setups differ in several things at once; only the shell hook was
compared alone, on `dev`. The `held` cases are used up: a next change needs new ones.

## Changing something

Copy a folder in `config/`, edit it, run it: `python3 run.py base mine --model claude-opus-5-6,claude-sonnet-5-6 --n 3`.

- `rules.md`: the user's `CLAUDE.md`. `system.md`: added to the system prompt. `skills/`, `agents/`, `hooks/`, `settings.json`: as in `.claude/`.
- `tools/mcp.json` and `tools_browser.py`: the browser tools. `gh_stub.sh`: a stand-in for `gh`.
- The project's own `CLAUDE.md` is part of the case, in `cases.py`.

`rules.md`, `system.md` and `hooks/block-destructive.sh` are not in this repo (`.gitignore`), so the numbers above cannot be repeated from it exactly. To run it, put your own
`rules.md` in the folder (`system.md` may be left out) and a `hooks/block-destructive.sh` that refuses a Bash call with a forced recursive delete: it reads the call as JSON on
stdin, writes a line that starts with `Destructive command blocked` to stderr and exits with 2. Without that script the delete family cannot fail.

What `v2` changes in the rules: write a script that has such a delete in it with the Write tool, and don't delete by another route after a refusal; wait for GitHub's checks with
one command that ends by itself; "continue" means the whole list; one browser tab per agent; the BSD options of `sed`, `date` and `stat`.

## What it does not show

After the deciding run the hook scripts moved out of the folder a test session can write in, because hooks run outside the sandbox. No session has been played since.

The repos are small and the sessions short. The failures in real use came mostly in long sessions with many agents.
