# Texts for the result

The version for "no difference shown", filled in from `result.json`. The versions for the other two words are in the commit of the plan (9edaccb). `<number>` is the experiment's number, given when the result is recorded. Sentences marked with (+) here were not in the planned texts; leave the mark out when copying.

## CHANGELOG.md, in the release that comes next

- **Experiment <number>: compared with Claude Code's own memory.** For rules used in one repo, no difference was shown: 48 of 48 checks were right with the plugin added, 48 of 48 without it. If that is all you need, Claude Code's own memory is enough. The plugin alone: 48 of 48. In another repo the rule was kept in 16 of 16 checks with the plugin added and 6 of 16 without: Claude Code's memory belongs to one repo. Asked days later to put an older value back, the plugin added managed it in 8 of 8 and the own memory in 5 of 8. Asked where the work stands, the plugin alone knew it in 8 of 8 and the own memory in 8 of 8. (+) All 10 misses in the other repo come from 5 worlds in which Claude asked whether to correct the rule for all repos too, and the scripted user never answered; somebody who says yes may not see them. (+) Every side was at the top of the main count, so it could not tell them apart. 120 stand-in sessions on Sonnet 5.6. Claude Code's memory was played from its public documentation, so the real one may do better or worse. Nothing in the plugin changed.

(48 checks are 24 files per arm with two rules in each.)

## docs/reference.md, section "Next to Claude Code's own memory"

The section stays. After its last list item, new:

> **Compared (experiment <number>, 120 stand-in sessions, Sonnet 5.6).** The same five sessions with Claude Code's own memory, with the plugin, and with both:
>
> | | Own memory | Plugin | Both |
> |---|---|---|---|
> | **The file is right without saying the rule again** | 48/48 | 48/48 | 48/48 |
> | Told: the rule is saved | 16/16 | 16/16 | 16/16 |
> | The next session has it | 16/16 | 16/16 | 16/16 |
> | The next session follows it | 16/16 | 16/16 | 16/16 |
> | A correction replaces it | 22/32 | 32/32 | 32/32 |
> | "Undo that" takes it back | 27/32 | 32/32 | 32/32 |
>
> What one side is not made for, counted apart:
>
> | | Own memory | Plugin | Both |
> |---|---|---|---|
> | The rule in another repo (not made for it: own memory) | 6/16 | 16/16 | 16/16 |
> | An older value put back days later (not made for it: own memory) | 5/8 | 8/8 | 8/8 |
> | Where the work stands (not made for it: plugin) | 8/8 | 8/8 | 8/8 |
>
> Main count, both against own memory: no difference shown (p = 1). Every side was at its top, so it could not tell them apart. (+) Loaded at the start of a session: about 3,100, 15,400 and 17,600 characters.
>
> (+) The own memory's misses in a correction, an undo and the other repo all come from 5 of its 8 worlds. There Claude noted the new value for that repo, said that `~/.claude/CLAUDE.md` still had the old one and asked whether to change it. The scripted user never answered; somebody who says yes may not see these misses.

## docs/limits.md, a new item after "The split with Claude Code's own memory was tested ..."

- **For rules used in one repo, Claude Code's own memory is enough, as far as experiment <number> can tell.** No difference was shown: 48 of 48 with the plugin added, 48 without. The plugin adds other repos, a log to go back to, and a page to see it all. (+) Both were at the top of the count, so a harder test might still show one. (+) The own memory did miss corrections (22 of 32 in place, against 32), all in 5 worlds where Claude asked whether to correct the rule for all repos and the scripted user never answered. Claude Code's memory was played from its documentation of 2026-12-21, because its real wording is not public. One model, two rules, one week, the plugin in auto mode. The scripts were written by the plugin's own side.

## README.md

No change; it is full (900 words at most). It says nothing about Claude Code's own memory.

## dev/IMPROVEMENTS.md, row 23, new

`| 23 | Against Claude Code's own memory | never compared | the same script with the plugin, with the built-in memory and with both; at least 30 sessions each; published whatever it shows | **done** 2026-12-22: right without being told again in 48 of 48 with both, 48 with the built-in memory, 48 with the plugin (experiment <number>) |`

Conditions 5 and 6 do not apply, so there are no further rows.

## Also

`evals/data/topics.json` needs the number, or the page's test fails.
