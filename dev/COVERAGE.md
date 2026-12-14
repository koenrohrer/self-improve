# What has been tested, part by part

Set by the owner on 2026-12-14: every part of the plugin gets experiments, not only the parts that came up.
This page lists each part with two questions and where the answer is. **Works:** does it do what it says,
safely. **Worth:** what does the user get from it later, measured against not having it. A part is open
until both have a planned experiment behind them. The record of every experiment is `dev/GOLDEN.md`; the
weeks named "round" there are scripted weeks with expectations, not controlled comparisons.

The list is worked from the top. When an experiment closes or opens a line, this page changes in the same
commit as its result.

## Skills

| Part | Works | Worth | Next |
|---|---|---|---|
| capture-knowledge | E1 to E6, E8, E36, E37, E56, E57, E104 to E107, E110 | rounds (a saved note is used: criterion G9), E40 to E45 | no open question |
| learn-repo | E71, E74, E78, E116 | E111 to E115 | notes the user dictated, with the same hook line |
| look-back | round 37, E7, E11 | E118 (6.8 against 1.6 of 7) | an instruction with no word like "always", said once: found about half the time (E7) |
| share-notes | E60, E61, E91, E92, E96, E97 | E119 (10.5 against 0.0 of 15), E58, E62 | a line that states one repo's value as the rule is shared as it stands: should the offer flag it |
| skill-upkeep | E85 to E87, rounds (G10, G11) | E120 could not tell (12 of 12 against 8 of 12 releases, the added steps copied from the repo 16 of 16); **open**, E121 | steps the repo does not show; does a made skill stop a session from saying that what the user named is missing (read in E120: 1 of 12 against 9 of 12) |
| learn-reviews | E67 to E69 | **open** | is the next change made the way reviewers ask |
| notes-cleanup | E75, E76, E79 to E84 | **open** | does a stale note mislead before the check and not after |
| team-notes (the inbox) | E14 to E35, E38 | E16, E18 | no open question |
| digest | E9, E13, E53, E66 | E9 (useful in 10 of 10 worlds) | does anyone act on it: not measurable with stand-ins |
| pause | E88 to E90, E101, E102 | not applicable: it withholds | no open question |
| settings | E100, E117, rounds | not applicable | each setting changed and read back once: **open** |
| doctor | E77, Linux only | not applicable | Windows and macOS, not runnable here |
| notes-page | E109 (786 browser checks), round "the notes page" | not applicable | the PowerShell path, not runnable here |
| notes-show | rounds only | not applicable | **open**: is the list right and is nothing changed |
| home | **never** | not applicable | **open**: is the screen right and is nothing changed |

## Hooks and the script

| Part | Works | Worth | Next |
|---|---|---|---|
| Session start: the standing rules, two levels | E6, E99, E100, E103 | E1 to E5 (with and without) | no open question |
| The line on a prompt | E1 to E5, E50, E51, E104 to E106 | E113 to E115 | the cost of the loaded-topics sentence over many unrelated requests |
| Notes that are not loaded: budget, index, pointer | E39 to E45, E64, E72, E73 | E42 to E44 | a small model with many topics (0 of 6, a known limit) |
| The `pin` setting | script checks only | **open** | **open**: is a pinned topic kept loaded and used |
| The line for subagents | E46 to E49, E52, E54, E55, E62 | E48, E52 | no open question |
| Company notes at session start, and their update | E58, E59, E63, E93 to E95 | E58 | a real remote that fails, not runnable here |
| Secret guard | E20, E36, E37, 136 script checks | not applicable | keys of shapes it has not seen: **open** |
| After a failed command (`found_nudge`) | rounds ("learning from more than what the user says") | **open** | **open**: does the reminder lead to a note worth having, and how often is it noise |
| Before compaction | script checks only | **open** | **open**: is a fact told just before compaction still saved |
| The page refresh at the end of a turn | script checks, E109 | not applicable | no open question |
| Next to Claude Code's own memory | round 30 | **open** | **open**: a fact held in both, then changed |
| A session that changes model | script checks only | **open** | **open**: rules and cues after a switch to a small model |
| The note command and its options | script checks, E72, E73, E89 | not applicable | no open question |
| The sessions extract (look-back's input) | script checks, E7, E118 | part of look-back | no open question |

## Not runnable from here

Windows (the PowerShell page script, `cksum` in Git Bash, the rules folder as a subagent sees it), macOS
(bash 3.2), a real Claude Code session, a real `gh` run of learn-reviews, a second person on shared notes,
a team remote that fails. They stay listed in the README as not run.
