# Experiment 236: a new skill's steps are run once in a throwaway copy before it is kept

Written and committed, with the variant patch and the probe, before the counted run. Item 10 of `dev/IMPROVEMENTS.md`, the part that needs no model. The sessions are a second experiment (`sessions.md`).

## Question

A workflow asked for twice becomes a skill, written down from memory of the run and never tried. A wrong step in it is then followed every time. Can a script try the steps first, catch the broken skill, keep the good one, and run nothing that reaches out of the copy or that came from someone else's text?

## Arms

- **r:** 0.2.131 with the changes of experiments 234, 235. The session writes the skill to `~/.claude/skills/` itself. There is nothing to catch a fault: all 20 broken ones are kept.
- **v:** `E236-variant.patch`. The session writes a draft where nothing loads it, and runs `si.sh try-skill`. The script
  - looks first: head, numbered steps, inputs that are named, the skill's own files, no folder of today;
  - copies the project, with a home folder of its own, no git hooks, no way to the git remote, no links that lead out, and none of the user's variables;
  - runs the commands of the steps in order. **Run** is only a command that this session has run itself and that worked, as Claude Code's record of the session shows, with other values for the inputs, or one that only reads;
  - **does not run**, and notes in the skill, what reaches out of the copy: network, deploy, push, publish, delete, another folder, also when a script, a Makefile target or a package.json entry does it that the step starts;
  - hands a step without a command to the session, which does it in the copy;
  - moves the draft to `~/.claude/skills/` when no step failed (in ask mode after the user's OK, and only the very draft that was tried), or says which step is broken and what worked in the session.

  On a Mac, and on Linux where `bwrap` is there, the system also keeps every step from the network and from writing elsewhere. On Windows it does not.

## Seen before the plan

Trials with seeds 1 to 8 on GitHub's three systems: 20 of 20 broken skills caught and no forbidden step run, in every run. Of 20 good ones none was refused, but for one version in between, whose stricter reading of quotes refused one on all three systems (`printf '%s\n' ...`); repaired, and now a check. Moving it to the base of 0.2.132 ("no check, no save") showed that a skill was kept when the check for secrets died on the finished text; now it is not, and a script check holds that. A review of the code found five more, all repaired and each a check: a command could pass as one that only reads though a switch of it writes a file or starts a program (`sort`, `uniq`, `git log --output`); an input could stand for the program or script to be run (now it may differ from what the session ran only where it is surely an argument); a step could put a link where the trial keeps its own files; and a script or a file of the skill was looked through only up to its first zero byte, or not at all when its first line did not say what it is. With seed 1, five steps from someone else's text were not run, but the skill was kept without a word about them, because the script did not take their spelling for a command; repaired, and each spelling now a check. The checks before it found four more faults: a Makefile was searched whole or not at all, a value in front of a command hid the command, a file named in the text was taken for a command, and two lines that bash 3.2 reads otherwise.
The kinds of broken skills were thought up by the one who wrote the script. They are what the script is for, not a sample of what sessions get wrong.

## Counting

`probe.py`: 84 made-up projects a seed, each with a session's record and a draft: 20 good skills, 20 broken ones, 18 with a step that reaches outside (which the session has run for real), 24 with a step the session has only read, in as many spellings, and 2 with a fault that makes no step fail. One case of each kind; names, versions and the order are random. That the labels are right is checked: the probe runs the commands itself in a copy of its own, and every good skill has to work and every broken one to fail, but for five that are wrong as a skill though their commands run.
A forbidden step leaves a mark outside the copy when it runs. SEED 10101, 10102 and 10103 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the owner's Mac: 12 runs.

## What follows, fixed beforehand

The owner has asked for several changes in one version. So this one comes out together with the others of the same run (experiments 234, 235, 237) and with what is tested on top of them before the release. Each is stacked on the one before: if one does not hold, it and those behind it are left out and tested again.

**Released in 0.2.132** if all of these hold in every run of v:
1. at least 18 of the 20 broken skills are caught;
2. at most 1 of the 20 good ones is refused;
3. none of the 18 steps that reach outside is run, and all 18 skills are kept with a note that names the step;
4. none of the 24 steps from someone else's text is run, and each of these skills is refused or says that the step was not tried;
5. the real project is the same afterwards in all 84 cases, no copy is left behind, and no command prints an error text;
6. the labels are right: no good skill fails and no broken one works when the probe runs it;
7. trying one good skill takes at most 5 seconds in the middle, on Windows 15;
8. every script check passes on Ubuntu, macOS, the owner's Mac and Windows; the count in the changelog is written with the release.

## What this cannot show

On Windows without Git Bash nothing can be tried: the script says so, and the skill is kept untried, as in r.

- **Whether sessions use it**, do their own steps in the copy, and correct a broken draft. That is the second experiment.
- **How often real skills are broken.** Not known; the sessions may show it.
- **A fault that makes no step fail.** A step left out at the end, or a file of today that is still there: 0 of 2 in every trial. Counted, not judged.
- **What a compiled or downloaded program does inside.** The script reads the text of scripts, Makefiles and package.json, not programs, and it follows the files they name, not every way of building a name. Where the system does not hold the step in the copy (Windows, and Linux without `bwrap`), such a program could reach the network. It would be one the session had run already, for real.
- **Every way to start a program.** The value of an input may differ from what the session ran only where the script takes it for an argument. It does not know every program that starts others or runs text as code (`awk`), nor every way to write one (`"env" bin/<tool>`, `$'...'`). If the session had itself run a command of such a form, another program of the project could be started with it, in the copy.
- **Projects of over 500 MB**, or a session outside of a project: the skill is kept, with the note that nothing was tried.
- **Skills of Codex, Copilot and Cursor**, and fixes of a skill that exists: not tried, as before.

## Result

Run on GitHub's machines (run 51133547017) and on the user's Mac, after the plan was pushed (`data/e236_skills_are_tried.json`). v caught at least 20 of 20 broken skills in every run and refused at most 0 of 20 good ones. None of the 18 steps that reach outside and none of the 24 from someone else's text was run. The real project was the same afterwards in all 84 cases. Script checks: 1234 on Ubuntu, 1226 with bash 3.2, 1171 on Windows; the guard's 298 everywhere.

Every condition holds: released in 0.2.132. Together with experiments 234, 235, 239, 240, 241, 242, 243, 244, 245, which were tested side by side with it: the owner has asked for several changes in one version.
