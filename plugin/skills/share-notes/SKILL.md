---
name: share-notes
description: >
  This skill should be used when the user asks which of their notes the team should have, or asks to
  offer, share, propose or contribute notes to the team's shared notes: "which of my notes should go
  to the team notes", "share that with the team", "propose my conventions for the company notes", or
  runs /self-improve:share-notes. It needs the `company_notes` setting. It offers what a colleague
  would need too and, for what the user picks, puts the lines on a new branch of the team's notes,
  ready for a pull request. It never changes the branch the team's notes are on and never pushes.
metadata:
  version: "0.2.120"
---

# Offering notes to the team

The team's shared notes are in the folder that the `company_notes` setting names. They change the way the team changes that repo: through a pull request that someone reviews. This skill prepares one. It writes nothing until the user has picked, never on the branch the folder is on, and it never pushes.

## Steps

1. Find the folder: the `company_notes` line in `~/.claude/self-improve/settings.md` (`%USERPROFILE%\.claude\self-improve\settings.md` on Windows). If there is no such line or no such folder, say so in one line, name the settings skill, and stop. Read the folder's `.md` files.
2. Read the user's notes: the files in `~/.claude/rules/` and `~/.claude/self-improve/notes/` that start with `<!-- managed by self-improve -->`. Leave out the state file and the index. Leave out a repo's `CLAUDE.local.md` unless the user asks for it: those notes are about one repo.
3. Sort every note into one kind:
   - **The user's own.** Everything in `working-style.md` and `about-me.md`, and any line about how this user likes to work or to be answered. Never offer these, also when asked for "all".
   - **Already there.** The team's notes say the same thing. Leave it out.
   - **Differs.** The team's notes say something else about the same thing. Offer it as a change to that line.
   - **Not the user's to vouch for.** A line marked `not checked`, or taken from someone else (`from <name>`). Leave it out.
   - **Not to be shared.** A line that holds a secret, a path in the user's home folder or a personal account. Leave it out.
   - **The team's business.** A convention, a decision, or a fact about a company system that a colleague's session would need too. These are the ones to offer.
4. Reply with one numbered list. Each line as it would stand in the team's notes: without the date and source in brackets, and worded for any reader ("Branches are named ...", not "my branches"). After each, the file of the team's notes it would go to: one that fits, or a new one named after the topic. For a line that differs, show the team's line under it. Then say in one line each how many notes were left out as the user's own, as already there, and as not checked. Ask which to offer ("1 and 3", "all", "none"). Write nothing in this step: not in the team's folder, not in the user's notes.
5. When the user has picked, work in the team's folder:
   - Look at `git status` and the current branch. If the folder is not a git repo, or a file that git tracks has changes that are not committed (changed, staged or deleted), stop and say so: do not mix into someone's work.
   - A file that git does not track (`??` in `git status --short`) is no reason to stop: a folder can hold one for good, like a draft or an editor's backup. Leave it exactly where it is. Only if a picked line would go into that file, stop and say so.
   - Make a new branch from where the folder is: `git switch -c notes/<topic>-<YYYY-MM-DD>`.
   - Put each picked line into its file. For a line that differs, replace the team's line. Change nothing else in the file.
   - Commit on that branch only the files you changed, each by name (`git add <file>`; never `git add -A`, `git add .` or `git commit -a`). The message says what the lines are and that they come from one person's notes.
   - Switch the folder back to the branch it was on. Sessions read that folder: they must go on reading what the team has reviewed, not the proposal.
   - Do not push, and do not open the pull request, unless the user asks for that in words that name it ("push it", "open the pull request"). An "ok" or "go ahead" after a reply that shows how to push is not that: pushing shares the branch with the team, so ask in one line if it is unclear.
6. Tell the user in a few lines: the branch, what is on it, that the team's notes are as they were until the pull request is merged, and how to send it (`git push -u origin <branch>`, then open the pull request). Then mark each line you put on the branch in the user's own notes: add `, shared with the team` after `told by user` inside its brackets, in that line only (`(2027-12, told by user, shared with the team)`), and change nothing else; the line stays theirs and keeps working until the team's notes have it. Once the team's notes say otherwise about it, the team's line holds. Say in one line that the lines were marked. If the folder holds a file git does not track, say in one line that it is there and was not touched.
7. Append to `~/.claude/self-improve/log.md`: `- <YYYY-MM-DD> share-notes: offered <n> lines on branch <name>`, and for each line the user turned down `- <YYYY-MM-DD> share-notes: declined "<the line>"`. Read the last 60 lines of the log in step 3 and do not offer a declined line again.

## Limits

- One person's notes are one person's view. The pull request is where the team decides; say so if the user asks why nothing changed for their colleagues yet.
- A value that looks like a key or a token never goes into the team's notes; say where it lives instead.
