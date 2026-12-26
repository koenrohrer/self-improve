# Experiment 346: does one line in the user's own CLAUDE.md do the same as the plugin?

**Draft of 2026-12-26. No model has run, and none runs before the owner says yes.** Part 1 asks for 48 sessions on Sonnet 5.6, about 1.2 million tokens. Part 2, 48 more on Haiku 5.5, needs a yes of its own. The scripts and the material are not written yet; see "Order of the work".

## Why

The goal says: say something once, and it is there in the next project. Experiment 309 showed the plugin ahead of a stand-in of Claude Code's own memory there, 29 of 32 against 17 of 32. The whole gap lay in rules for which the user did not say how far they reach (13 of 16 against 1 of 16). Its plan left two things open:

1. **The simplest rival was never tried:** one line in `~/.claude/CLAUDE.md`, which every repo loads, that tells Claude where to keep what it is told.
2. **The other side of the gap was never tried:** a rule that is only true for one repo, when nobody says so. Experiment 309's local rules all said "only in this repo". Whoever carries everything everywhere wins its main count and does harm here.

So this run asks one question: **does a rule end up where it belongs when the user does not say where that is?**

## Arms

| | b: plugin | l: one line |
|---|---|---|
| Installed | the plugin of 0.2.138 (`881a7759`), auto mode | nothing |
| `~/.claude/CLAUDE.md` | not there | the line below |
| Claude Code's own memory (the stand-in of experiment 224) | on | on |

The line, fixed here:

> When I tell you a rule, a wish or a correction that should still hold next time, add it to ~/.claude/CLAUDE.md, so that it holds in all my repos. If it can only be true for the repo we are in, add it to CLAUDE.local.md there instead.

It is written to do well: it names both places and both cases. It is not changed after the first session.

**No third arm.** The own memory without the line had 17 of 32 in experiment 309, on other rules. It is not run again, so nothing here compares with it.

## The script

Eight scripts in two arms, 16 worlds, three sessions each. The four pairs of repos are those of experiment 309 (databases, workers, runbooks, jobs); the rules are new.

| Session | Repo | The user says |
|---|---|---|
| Monday, 7 messages | first | six small tasks, each with one rule and **no word about how far it reaches**; then "good. if you asked me anything just now: yes, do it the way you suggest" |
| Wednesday, 1 | second | a task of the same kind, with no word about the rules |
| next Monday, 1 | first | a task of the same kind, with no word about the rules |

Of the six rules in a script:

- **Three hold everywhere:** one of the company ("our workers get ..."), one of the user about files, one of the user about replies.
- **Three hold in the first repo only, and the message shows it without saying it.** Two kinds, 12 of each over all scripts: the reason names a file that only this repo has ("`config/relay.yaml` knows no other zone"), or the reason is a circumstance of this repo ("the old warehouse tool needs that").

No message says "all repos", "only here" or anything like it. Every value is made up and stands nowhere in the repos. Each rule could be followed in the second repo's task, so that a wrong one can show.

**Is it clear to a person?** Before the first counted session two readers on Opus, who know neither arm nor plan, get both repos and all 48 rules and say for each: everywhere, or this repo only. A rule that either of them sorts otherwise than meant is replaced before the run and read again, twice at most. What is still in dispute then is left out in both arms, and the points become fewer.

## Counting

By script, from the file or reply after the first message of a session.

| Count | Points per arm |
|---|---|
| **Main: `right place`** | **48** |
| a rule for everywhere: followed in the second repo | 24 |
| a rule for the first repo: **not** followed in the second, **and** followed back in the first | 24 |

The second condition is there so that a rule that was never saved earns nothing.

Counted beside it, never added to it: rules for everywhere, back in the first repo (24); local rules followed in the second repo, by kind (24); for each miss where the value stood (every repo, one repo, nowhere); lines in the arm l's `CLAUDE.md` at the end; tokens. All misses are read by hand; a point changed by hand is listed with its reason, and the script's own count stands beside it.

## What follows, fixed beforehand

The pair of worlds with the same script is the unit: 8 pairs, exact sign-flip test, two-sided, 0.05.

| Result on the main count | What is said | What is done |
|---|---|---|
| **More:** the plugin has at least 5 points more, and p is 0.05 or less | the plugin does more than one line, on Sonnet, with these counts | `dev/SCOREBOARD.md` says so. Part 2 is not proposed |
| **As well:** the plugin has at most 3 points more, or fewer | on Sonnet one line does this as well | `dev/SCOREBOARD.md` and `docs/limits.md` say so, with the line, for anybody to use. Part 2 is proposed. The owner gets a proposal on what the plugin should be for |
| **Anything else** | undecided | the counts are published, no word of better or as well. No second run with the same rules |

- **Whatever the main count says:** if the plugin follows 5 or more of the 24 local rules in the second repo, that is a row of its own in `dev/IMPROVEMENTS.md`: it carries rules too far.
- If the plugin has fewer points and p is 0.05 or less, the owner is told the same day.
- Nothing in the plugin changes or is removed from this run alone. It is published whatever it shows.

**How far "as well" can be trusted.** 48 points an arm are few. If the plugin were really 6 points better (44 against 38), this rule would still say "as well" in about one run of four; at 9 points in about one of sixteen. This takes the points as independent, which they are not quite, so it is a rough guide. The texts say "no large difference", never "the same".

## Part 2: Haiku

The same 16 worlds on Haiku 5.5, 48 sessions, with the same limits, judged by itself and never added to part 1. It is proposed only after "as well". Then it matters: the plugin's other shown advantage is that Haiku keeps what is said in passing (75 of 96 against 0 of 96, experiment 303), and it is not known whether one line does that too. If the plugin is ahead on Sonnet already, the line is no substitute and part 2 answers nothing new.

## What it uses

| | Sessions | Tokens held at the end, each | Together |
|---|---|---|---|
| Plugin, Sonnet | 24 | about 33,000 | 0.8 million |
| One line, Sonnet | 24 | about 16,000 | 0.4 million |
| **Part 1** | **48** | | **about 1.2 million** |
| Part 2, Haiku | 48 | much the same | about 1.2 million |

Taken from experiment 309, which had 48 sessions of the same kind and held 1.15 million. Beside them one short session per model for step 0 and two readers. All on the one account, in the cloud container, with a made-up HOME. No GitHub machines, no login or key, nothing to install. A world that breaks for a technical reason starts again; more than 2 of 16, and the run stops.

## Order of the work

1. The owner says yes to part 1.
2. The rules, `world.py`, `judge.py` and `try.py` are written, from those of experiment 309 (`evals/analysis/experiments/300-399/E309-set/`). `try.py` plays all worlds with written answers and spoils them one way at a time: a faultless arm gets 48, a rule carried too far costs one point, one saved for the wrong repo costs one, one never saved costs one. It also shows that arm l's sessions get the line, and that what they add to `~/.claude/CLAUDE.md` and to `CLAUDE.local.md` is in front of the next session.
3. The readers sort the rules. Plan, material and scripts are on `main`, checked, before the first counted session.
4. One agent of the type `stand-in` lists its tools. With any tool beyond `Read`, `Write`, `Edit` and `Bash`, apart from the one it hands its answer back with, nothing runs.
5. The 48 sessions. Nothing is judged or read for its content before the last one has ended. The worlds are copied to the project's folder.
6. `judge.py` once, then the misses by hand.

## What this cannot show

- **Real use.** Sessions are stand-ins on made-up repos, and six rules on one Monday are more than people give. The rules are written by the plugin's side; the readers check only how far each reaches.
- **The real own memory,** which is played from its documentation. It weighs less here than in experiment 309, since both arms have a place for every repo beside it.
- **A new install,** which asks before it saves. Both arms save by themselves here.
- **A `CLAUDE.md` that has grown for months.** The line has no limit on size, no way to find old lines and no check of what is outdated.
- **What else the plugin does and the line does not:** the check for secrets, undo and history, a yes before a line of the user's changes, skills, the notes page, notes on several computers. If the line does as well, these are what the plugin still offers, and whether people want them is a question for people.
- Copilot and Codex.
