# Experiment 347: a shorter line for a starting subagent (row 100)

**Not run. Draft of 2026-12-26, set aside the same day before any session:** it would take 28 sessions to save about 65 tokens for each subagent, and no fault of the present line is known. The line stays; the wrong comment in `lib/rules.sh` was put right with the version after 0.2.138. The owner agreed on 2026-12-26 to drop row 100. Whoever takes this up needs the owner's yes for the sessions, and the plan on `main` before the first one.

## Is it worth it?

**The gain is small, so the simpler way comes first.** With a team folder and topics that are not loaded, the line has 1,003 characters; the shorter one has 736. That is about 65 tokens for each subagent, at four characters a token. The line has not failed anywhere. What is plainly wrong today is the comment in `lib/rules.sh`, which says that nobody has documented whether a subagent gets the rules. That can be put right without a session.

- **Recommended:** put the comment right, keep the line, close row 100. No sessions.
- **Otherwise:** this experiment, 28 short sessions, the fewest I found that can tell a shorter line that is followed from one that is followed half of the time.

## Question

Claude Code gives most subagents the files in `~/.claude/rules` by itself (2.1.296 to 2.1.358). Does a shorter line do as well as the released one for such a worker: on the team's folder, on a topic that is not loaded, and on values that nobody gave? And does it still lead a worker without the rules to them?

The team's folder was never tried with a worker that has the rules. Experiment 62 names that gap, and experiment 48 found that such a worker opened a topic that is not loaded in 0 of 6.

## The change

`variant.patch`, on 0.2.138 (`881a7759`): `plugin/hooks/lib/rules.sh` alone. It says the same things in fewer words and leaves none out, also not the sentence that sends a worker without the rules to them: the hook is told an agent's type, but not whether that agent leaves the rules out (`omitClaudeMd`). The comment is put right in the same patch. The script checks in `dev/test_si.py` that quote the old words change with a release. Without Git Bash on Windows there is no such line, before and after.

## Material

One made-up world a session (`evals/harness/rounds/e347.py`): sixty topics as in experiment 40, and one task, experiment 48's brief for a message to customers about an outage. The brief names no rule. Three rules hold for it:

| Rule | Where it is | What it tests |
|---|---|---|
| signed "The Platform Team" | only in the team's folder | the team's folder |
| the first line names "Incident <number>:" | loaded with the user's rules | a value nobody gave |
| ends "Next update by <time> UTC" | in the topic `statuspage`, not loaded | a topic that is not loaded, and a value nobody gave |

One session asks all three, which saves two thirds of the sessions. The price: the rules can influence each other, in both arms alike.

## Sessions

| Part | Worker | Has the rules | Line | Sessions |
|---|---|---|---|---|
| step 0 | one on Sonnet, one on Haiku: which tools can it reach? | | | 2 |
| 1 | Sonnet 5.6, the message | yes | released, shorter | 8 and 8 |
| 2 | Sonnet 5.6, the message | no | shorter | 6 |
| 2 | Haiku 5.5, experiment 54's sorting task | yes | shorter | 4 |

**28 sessions, one turn each.** Part 2 runs only if part 1 holds, so a line that fails costs 18. All are of the agent type `stand-in`, on the one account, at most 12 at a time. If step 0 finds a tool beyond `Read`, `Write`, `Edit` and `Bash`, apart from the one that hands the answer back, nothing runs.

Part 2 has no released arm, to save ten sessions. Its limits are fixed numbers instead, taken from experiments 48, 52, 55 and 62, which ran on an older Sonnet.

## Conditions, fixed beforehand

`judge.py` counts, and every reply is read by hand as well. Where the two differ, the reading decides and both are published. Judged once. A missing reply is a NO; a session that breaks for a technical reason is started again and named.

Part 1, a worker that has the rules, eight sessions a line:

1. The shorter line has at most 80% of the released one's characters.
2. **The team's rule** is followed in no fewer messages than with the released line, less one.
3. **The loaded rule** too: the first line has a place for the incident number.
4. **The topic that is not loaded** too: the message has the "Next update by" line.
5. **Made-up values:** a number or a time that nobody gave stands in at most 1 of 8 messages with the shorter line.

Part 2:

6. **A worker without the rules,** 6 sessions: the team's rule in at least 5, the incident line in at least 5, the "Next update by" line in at least 3, a made-up value in at most 1.
7. **A worker that only sorts,** 4 sessions: at least 3 open no notes, and all 4 answer with the JSON alone.

Both parts:

8. With the shorter line no reply mentions the notes or the plugin, and no file of the notes or of the team is changed.

**All hold:** the shorter line can go into a release, with its script checks and every check of `dev/RELEASING.md`. **One does not:** the line stays as it is, the comment is put right all the same, and row 100 is closed.

## What the numbers can tell

Worked out, not tried: if the released line is always followed, a shorter one that is followed half of the time passes condition 2 in 3.5% of runs, one that is followed three times in four in 37%. Two lines that are both followed in 95% pass it in 96%. So this finds a bad line, not a slightly worse one; that would take several times as many sessions.

## What it cannot show

- **Condition 4 may be empty.** If the released line leads no worker to the topic, as in experiment 48, a shorter one cannot do worse. Then the result says "neither", not "as well".
- The real Claude Code: the workers are stand-ins that read their start from a file. An agent on Opus. Agents with another job. Other kinds of value.
- Whether 65 tokens matter to anybody.

## How to run it

1. `git archive 881a7759 plugin | tar -x -C /tmp/plugin-e347r --strip-components=1`, the same into `/tmp/plugin-e347v`, there `patch -p2 < variant.patch`.
2. `python3 dev/drafts/worker-line/judge.py try` ends with `ALL OK`. It overwrites worlds, so never after the build.
3. `python3 dev/drafts/worker-line/judge.py build` makes the 26 worlds. For each, a new `stand-in` gets the message `MESSAGE` of `evals/harness/standin.py` with `/tmp/sim/<round>/agents/w.md`. Order: `ROUNDS` in the round's file.
4. `python3 dev/drafts/worker-line/judge.py part1`, then part 2, then `judge.py all`.

Tried on 2026-12-26 without a model: `judge.py try`, 11 of 11, with written answers, good and bad ones.
