---
name: skill-upkeep
description: >
  This skill should be used at the end of a turn when a skill that was used turned out to
  be wrong, incomplete or outdated, when the user corrects something a skill covers, or
  when the user has asked for the same multi-step workflow two or more times in a session
  and no skill covers it. It patches the faulty skill or creates a new personal skill
  automatically, with a backup and a one-line receipt.
metadata:
  version: "0.1.0"
---

# Skill upkeep

Keep skills correct and grow new ones from repeated work. Skills that are not maintained become a liability: a wrong step gets followed every time. Do the user's task first; do this at the end of the turn.

Personal skills live in `~/.claude/skills/<name>/SKILL.md` (on Windows, `%USERPROFILE%\.claude\skills`). Project skills live in the repo at `.claude/skills/<name>/SKILL.md`.

## Fix a skill

Fix a skill only when following it as written caused an error, skipped a step that turned out to be required, or pointed at something that no longer exists, or when the user corrected something it covers. If the skill worked, leave it alone. Do not add nice-to-have steps; unrequested additions are how skills bloat.

1. Work out the smallest change that makes the skill correct: usually one line replaced or one step added.
2. Prefer the general fix over the local one. If a personal skill hard-codes something that varies by repo (a branch name, a path), make the step find the value instead of swapping in this repo's value.
3. For a **personal skill**: copy the current `SKILL.md` to `~/.claude/self-improve/backups/<skill>-<YYYYMMDD-HHMM>.md`, apply the change, and append a line to `~/.claude/self-improve/log.md`.
4. For a **project skill** (inside the repo): do not write. It is shared with the team and shows up in their diffs. Show the diff, give the reason in one line, and wait for the user's OK.
5. End the reply with `Saved: fixed <skill> (<what changed>) -> <path>`.

Change only the lines that need it. A wholesale rewrite or a deletion needs the user's OK first, even for a personal skill. When a skill is no longer needed and the user agrees, move its folder to `~/.claude/self-improve/archive/` so it can be restored.

A one-off exception from the user ("this one", "just once") changes nothing in the skill.

## Create a skill from repeated work

Create one when the user asks for the same multi-step workflow a second time in a session and no skill covers it. A single run is not enough; most workflows never recur.

1. Write down the steps exactly as they worked this session, including the real commands. Leave out the detours.
2. Replace the parts that changed between runs (a package name, a version) with named inputs.
3. Save it as a personal skill at `~/.claude/skills/<name>/SKILL.md`, with a short lowercase hyphenated name.
4. Write the description around when to use it, with the phrases the user actually typed. The description is the only part Claude sees when deciding whether to load the skill.
5. Append a line to the log and end the reply with `Saved: new skill <name> -> <path>`.

Template:

```
---
name: <name>
description: <What it does>. Use when the user asks to <phrases they used>, or <other concrete signals>.
---

# <Title>

Inputs: <what varies between runs>

1. <step with the exact command>
2. <step>
3. Check: <how to confirm it worked>
```

Keep a new skill under about 40 lines. If it needs more, put detail in a `references/` file beside it and point to it in one line.
