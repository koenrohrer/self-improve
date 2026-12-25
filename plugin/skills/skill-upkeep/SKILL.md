---
name: skill-upkeep
description: >
  This skill should be used at the end of a turn when a skill that was used turned out to
  be wrong, incomplete or outdated, when the user corrects something a skill covers, or
  when the user asks for a named multi-step workflow that no skill covers (noted the first
  time, made into a skill the second time, in this or a later session). It patches the
  faulty skill or creates a new personal skill
  with a backup and a one-line receipt, automatically unless the user has switched
  self-improve to ask mode.
metadata:
  version: "0.2.137"
---

# Skill upkeep

Keep skills correct and grow new ones from repeated work. Skills that are not maintained become a liability: a wrong step gets followed every time. Do the user's task first; do this at the end of the turn.

Personal skills live in `~/.claude/skills/<name>/SKILL.md` (on Windows, `%USERPROFILE%\.claude\skills`). Project skills live in the repo at `.claude/skills/<name>/SKILL.md`. A skill that belongs to a plugin, this plugin's own skills included, is neither: do not write to it in either mode, because a plugin update overwrites the change or collides with it. Say in one line what is wrong and wait for the user's OK.

Use the settings the standing rules describe: `mode` from `~/.claude/self-improve/settings.md`, read once per session. Without that file the mode is auto. In ask mode, nothing is written until the user says OK: end the reply with `Proposed:` and the diff (for a fix) or the full text (for a new skill), and stop. Two exceptions are written in either mode (see below): the done-once lines in the state file, which are bookkeeping, and the draft of a new skill.

## Fix a skill

Fix a skill only when following it as written caused an error, skipped a step that turned out to be required, or pointed at something that no longer exists, or when the user corrected something it covers. If the skill worked, leave it alone. Do not add nice-to-have steps; unrequested additions are how skills bloat.

A step the user adds counts as a correction. If they follow a workflow that a personal skill covers with "tag it as beta-v1.1.0, that's our tag format" or "you forgot to post in the channel", add that step to the skill, even when the skill was created a moment ago and even if the same fact also becomes a note. Otherwise the next run leaves the step out again.

1. Work out the smallest change that makes the skill correct: usually one line replaced or one step added.
2. Put the fix where the fault is. A script in the skill's own folder is part of the skill: when the correction is about what the script does (a wrong factor, a missing case), change the script, after copying it to the backups folder like the `SKILL.md`, and run it once to see that the step now works as written. Never leave the script as it was and add a step that says not to trust it: the next run starts with the script.
3. Prefer the general fix over the local one. If a personal skill hard-codes something that varies by repo (a branch name, a path), make the step find the value instead of swapping in this repo's value.
4. For a **personal skill**: in ask mode, get the user's OK first. Then copy the current `SKILL.md` to `~/.claude/self-improve/backups/<skill>-<YYYYMMDD-HHMM>.md`, apply the change, and append a line to `~/.claude/self-improve/log.md` (create it if missing): `- <YYYY-MM-DD> <skill> skill: fixed <what changed>`.
5. For a **project skill** (inside the repo): do not write, in either mode. It is shared with the team and shows up in their diffs. Do two things in the same turn:
   - Keep the lesson. The diff may never be applied, so save what you learned (the working command, the missing step) as a note for this repo. Run the note command; do not write a file yourself, because a file of your own making is one no later session reads:

     ```
     bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" note repo --session ${CLAUDE_SESSION_ID} --found "<the cheapest read-only check>" <<'FACT'
     <repo>: <what works>; the <name> project skill still says <what does not>
     FACT
     ```

     It writes this repo's `CLAUDE.local.md`, keeps to the mode, and prints the `Saved:` or `Proposed:` line your reply ends with.
   - Show the diff, give the reason in one line, and wait for the user's OK. Offer the diff once. If a note for this repo already says the skill's step is wrong, the offer was made in an earlier session: use what the note says and leave the diff out, unless the user asks about the skill.
6. End the reply with `Saved: fixed <skill> (<what changed>) -> <path>`.

Change only the lines that need it. A wholesale rewrite or a deletion needs the user's OK first, even for a personal skill. When a skill is no longer needed and the user agrees, move its folder to `~/.claude/self-improve/archive/` so it can be restored.

A one-off exception from the user ("this one", "just once") changes nothing in the skill.

## Create a skill from repeated work

A workflow is a named procedure with several steps that the user is likely to ask for again: a release, a deploy, a version bump, a report, a migration. Ordinary coding, a question or a one-off fix is not one. Neither is a task that comes down to a single command, however often it is asked for ("export the orders to csv" is one command with a flag): if something about that command was hard to find, save it as a note with the capture-knowledge skill, and remove its done-once line. A single run is not enough for a skill, because most workflows never recur, so the first run is only noted.

**First time.** Nothing to do. When a request reads like a procedure ("release alpha 0.3.0", "deploy staging"), the plugin's hook notes it by itself under `## Done once` in the state file `~/.claude/rules/self-improve-state.md`:

```
- <YYYY-MM-DD> asked: "<the request>" (repo: <folder name>)
```

The hook writes only plain words and version numbers; `...` stands for anything else in the request (a path, an id, a mixed string). A request worded differently ("set up the legal team on the gateway") is not noted the first time; the hook remembers its plain words, and when a similar request comes in a later session it puts the earlier one on the list itself.

Do not add, reword or mention these lines. If the user asks you to note a workflow for later ("remember how we did this release"), add a line in the same form yourself, with the steps after the request text.

**Second time.** The request matches a workflow done earlier in this session, or a done-once line from an earlier session (same procedure, different arguments: "release alpha 0.3.0" then "release beta 1.1.0"). A line that only shares a word with the request is not a match. Do the task first. Then:

1. Write down the steps exactly as they worked, including the real commands, each in backticks as it ran. Leave out the detours. Put in only what this workflow needed in the runs you did, plus what the user said about this workflow. Do not import rules from notes about another tool or system: a rule for Terraform applies does not belong in a skill that promotes n8n workflows, however similar the word "prod" looks. Do not copy notes into the skill at all unless the user gave them as a step of this workflow: notes load in every session anyway, and a second copy goes stale. That covers general conventions such as the commit message format. A one-off exception ("skip verify just this once") leaves no sentence in the skill.
2. Make the first step of the skill a look, not a change. The run you just did found something in place without checking for it: the change to release was committed, the file to import existed, the branch to deploy was there. A later run may not find it, and a skill that only lists the steps carries them out all the same and reports the work as done. So step 1 says what a run has to find before it changes anything, with the command that shows it, and that the run stops and tells the user when it is not there. For a release that is: the changes the user names are in the commits since the last release.
3. Replace the parts that changed between runs (a package name, a version) with named inputs. The folders of this run are such parts too: name the skill's own files as `~/.claude/skills/<name>/...` and the data as an input, never by the full path they had today. The skill has to work from another folder, and for a colleague it is shared with.
4. If the run left something unsettled (a choice between two readings of the request, a value you could not confirm, a part you left as it was), put it in the skill under `Not settled:`, one line each, with what you chose. A later run then tells the user it is still open, instead of repeating your choice as if it had been checked. When the user settles it, fix the skill and drop the line.
5. Write the description around when to use it, with the phrases the user actually typed. The description is the only part Claude sees when deciding whether to load the skill.
6. Write it as a draft to `~/.claude/self-improve/drafts/<name>/SKILL.md`, with a short lowercase hyphenated name and its own files beside it, in either mode: nothing loads a draft. Then have its steps tried once, from the project's folder, with a `--with` for each input and a value the next run could have, not today's:

   ```
   bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" try-skill <name> --session ${CLAUDE_SESSION_ID} --with "<input>=<value>"
   ```

   It runs the commands in a throwaway copy of the project and moves the draft to `~/.claude/skills/<name>/` when they work. It runs only what worked in this session, and nothing that reaches out of the copy (network, deploy, push, delete); the skill then says which steps were not tried. Do what it answers:
   - `Step N is yours`: make that step's change in the copy it names and nowhere else, then run the same command with `--next`.
   - `Broken`: correct the draft by what worked in this session and run it again. After the third time stop, and tell the user in one line that the skill was not kept and why. Never put a skill in place by hand instead.
   - `Not finished`, or no answer at all: the trial was cut off, which says nothing about the skill. Run the same command once more, without `--next`. If it happens again, the skill is not kept; tell the user in one line.
   - `Proposed` (ask mode): show the full text and wait. After the user's OK run the same command with `--ok`.
7. Remove the workflow's line from the done-once list. That is bookkeeping: do not mention the list or the line in the reply.
8. End the reply with the `Saved: new skill <name> -> <path>` line the script printed, and one line on the steps it did not try, if any. The log is written already. If you add a reason, say "you have asked for this before"; the first time may have been in another session.

Template:

```
---
name: <name>
description: <What it does>. Use when the user asks to <phrases they used>, or <other concrete signals>.
---

# <Title>

Inputs: <what varies between runs>

1. Before anything is changed: <what this run has to find in place, and the command that shows it>. If it is not there, stop and tell the user.
2. <step with the exact command>
3. <step>
4. Check: <how to confirm it worked>

Not settled: <what the first run chose without confirmation; tell the user each time until they settle it. Leave the line out when there is nothing>
```

Keep a new skill under about 40 lines. If it needs more, put detail in a `references/` file beside it and point to it in one line.

## The notes page

Leave it alone. If one exists, the plugin's hook rebuilds it after the turn; do not run its script and do not mention it.
