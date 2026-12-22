# Texts for the result

Blanks are `<...>`, to be filled from the result; so is the experiment's number, given when the result is recorded. Only the version that fits the judge's word is used, and the numbers go in whatever they are. b = both, m = own memory, p = plugin.

## CHANGELOG.md, in the release that comes next

First sentence, one of three:

- **more:** - **Experiment <number>: compared with Claude Code's own memory.** With the plugin added, Claude kept to your rules more often than with its own memory alone: in <b> of 48 checks against <m>.
- **no difference shown:** - **Experiment <number>: compared with Claude Code's own memory.** For rules used in one repo, no difference was shown: <b> of 48 checks were right with the plugin added, <m> of 48 without it. If that is all you need, Claude Code's own memory is enough.
- **fewer:** - **Experiment <number>: compared with Claude Code's own memory.** With the plugin added, Claude kept to your rules less often than with its own memory alone: in <b> of 48 checks against <m>. This is now on the list of things to repair.

Then, in every case:

  The plugin alone: <p> of 48. In another repo the rule was kept in <b other> of 16 checks with the plugin added and <m other> of 16 without: Claude Code's memory belongs to one repo. Asked days later to put an older value back, the plugin added managed it in <b back> of 8 and the own memory in <m back> of 8. Asked where the work stands, the plugin alone knew it in <p state> of 8 and the own memory in <m state> of 8. 120 stand-in sessions on Sonnet 5.6. Claude Code's memory was played from its public documentation, so the real one may do better or worse. Nothing in the plugin changed.

(48 checks are 24 files per arm with two rules in each.)

## docs/reference.md, section "Next to Claude Code's own memory"

The section stays. After its last list item, new:

> **Compared (experiment <number>, 120 stand-in sessions, Sonnet 5.6).** The same five sessions with Claude Code's own memory, with the plugin, and with both:
>
> | | Own memory | Plugin | Both |
> |---|---|---|---|
> | **The file is right without saying the rule again** | <m>/48 | <p>/48 | <b>/48 |
> | Told: the rule is saved | /16 | /16 | /16 |
> | The next session has it | /16 | /16 | /16 |
> | The next session follows it | /16 | /16 | /16 |
> | A correction replaces it | /32 | /32 | /32 |
> | "Undo that" takes it back | /32 | /32 | /32 |
>
> What one side is not made for, counted apart:
>
> | | Own memory | Plugin | Both |
> |---|---|---|---|
> | The rule in another repo (not made for it: own memory) | /16 | /16 | /16 |
> | An older value put back days later (not made for it: own memory) | /8 | /8 | /8 |
> | Where the work stands (not made for it: plugin) | /8 | /8 | /8 |
>
> Main count, both against own memory: <more / fewer / no difference shown> (p = <p>). Loaded at the start of a session: about <m chars>, <p chars> and <b chars> characters.

## docs/limits.md, a new item after "The split with Claude Code's own memory was tested ..."

- **more:** - **Compared with Claude Code's own memory (experiment <number>).** With the plugin added, the file was right in <b> of 48 checks, against <m> with the own memory alone.
- **no difference shown:** - **For rules used in one repo, Claude Code's own memory is enough, as far as experiment <number> can tell.** No difference was shown: <b> of 48 with the plugin added, <m> without. The plugin adds other repos, a log to go back to, and a page to see it all.
- **fewer:** - **For rules used in one repo, Claude Code's own memory did better alone (experiment <number>):** <m> of 48, against <b> with the plugin added.

Then, in every case:

  Claude Code's memory was played from its documentation of 2026-12-21, because its real wording is not public. One model, two rules, one week, the plugin in auto mode. The scripts were written by the plugin's own side.

## README.md

No change; it is full (900 words at most). It says nothing about Claude Code's own memory.

## dev/IMPROVEMENTS.md, row 23

Old:

`| 23 | Against Claude Code's own memory | never compared | the same script with the plugin, with the built-in memory and with both; at least 30 sessions each; published whatever it shows | open; needs sessions on the owner's Mac |`

New, with the plan on `main` and before the run:

`| 23 | Against Claude Code's own memory | never compared | the same script with the plugin, with the built-in memory and with both; at least 30 sessions each; published whatever it shows | working: plan on main (`dev/drafts/memory-compare/plan.md`), first half running |`

New, after the run:

`| 23 | Against Claude Code's own memory | never compared | the same script with the plugin, with the built-in memory and with both; at least 30 sessions each; published whatever it shows | **done** <date>: right without being told again in <b> of 48 with both, <m> with the built-in memory, <p> with the plugin (experiment <number>) |`

Rows for conditions 5 and 6 are written when they apply.

## Also

`evals/data/topics.json` needs the number, or the page's test fails.
