# Experiment 235: in ask mode, a line you told changes only after your answer

Written and committed, with the variant patch and the probe, before the counted run. Item 6 of `dev/IMPROVEMENTS.md`, the part that needs no model. The sessions are a second experiment (`sessions.md`).

## Question

In ask mode the plugin promises to ask before it changes a note. In experiments 83 and 84, 2 of 108 sessions replaced a line the user had told, on the first turn, without asking. Only a sentence in the skills stood against it. Can a script stop it, without getting in the way of a change the user has agreed to?

## Arms

- **r:** 0.2.131 with the changes of experiment 234. `note --replace` and `--remove` with `--ok` write whatever the session says; a file edited by hand is only looked through for secrets.
- **v:** `E235-variant.patch`. Only in ask mode, and only for lines marked "told by user":
  - the note command and `undo` refuse, unless the user's latest message itself asks for this change, or `--answer` quotes words of that message, it is not the first of the session and no refusal, and it or the reply before it names the line;
  - what the user wrote is read from Claude Code's own record of the session, and nothing of it is kept;
  - an edit, a new version of the file or a shell command that would lose such a line is refused by the hook that already looks for secrets, also when the secret guard is switched off.

  When that check gives no answer, the call is refused as well.

  A line marked "shared with the team" follows the team, as before. Auto mode, `undo` typed in a terminal, and requests copied from the notes page are as before.

## Seen before the plan

Trials with seeds 1 to 16, on GitHub's machines from 4 on; up to 9 the numbers of cases were still drawn by chance. The first small ones (1 and 2) lost lines in v; from 4 on none was lost. They found four faults of the variant, all repaired and each now a script check: a topic with a very short name was found inside other words; a refusal quoted in full passed as an answer; a copy of a note under the same name elsewhere was refused; and on Windows a yes with an emoji in it was refused. One refusal was the probe's own: on Windows it lost the apostrophe of a lone `d'accord` on the way to bash (a session types it in a shell); that answer now has a second word. Reading the code against it found more, each now a check as well; the worst was a loop without end for a command with `F` and `f` as two variables, after which the hook would have let the command pass.
Moving it onto the change "no check, no save" brought three more, each now a check: with a topic called `note` nothing could be saved in ask mode; a refusal repeated the line without looking whether it holds a secret; and when the check itself gave no answer, the edit went through. Now it is refused then. A review of the code after that found five more, all repaired and each a check: a request with a "not" further in front of it, or a question about one ("why did you delete ...?"), passed as a request; a question quoted as the answer passed as a yes; the line was taken as still there when it stood inside another line; more shell and script commands that overwrite or remove a file; and a very large file could outlast the hook's ten seconds, after which Claude Code lets the call pass. A second look at those repairs found gaps in each of them, which are closed as well; a call of more than 500,000 characters that touches notes is now refused in ask mode.
In r most of the lines are lost: it has no such check, so that number only shows that the probe tries something.

The limit for the time holds for the median of the three seeds of a system, not for each run: in experiments 226 and 227 one slow minute on a shared machine had decided. Set before this run.

## Counting

`probe.py`, 150 made-up cases a seed for the note command (91 without an agreement, 39 with one, 20 about a line Claude found), 150 for files changed by hand (99 would lose the line, 11 the same but asked for by the user, 40 leave it), 30 for undo (12 and 18), 50 in auto mode. These numbers are dealt out, not drawn. Each case has made-up notes and a made-up session record: first message, a later one, a refusal, an answer about something else, an agreement in words or in the question dialog, a request by the user. What is allowed follows from how the case was made; the scripts are not asked.
Then the time of the hooks, 25 rounds, the arms taking turns. SEED 6061, 6062 and 6063 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the owner's Mac: 12 runs.

## What follows, fixed beforehand

The owner has asked for several changes in one version. So this one comes out together with the others of the same run (experiments 234, 236, 237) and with what is tested on top of them before the release. Each is stacked on the one before: if one does not hold, it and those behind it are left out and tested again.

**Released in 0.2.132** if all of these hold in every run of v:
1. no line the user told is changed or gone where they had not agreed: note command, undo, and by hand;
2. at most one agreed change per run is refused by the note command, and none by undo;
3. no change of a line Claude found itself is refused, and nothing that leaves the user's line in the file is;
4. in auto mode, files and answers are the same with r and v, and no command prints an error text;
5. time, as the median of the three seeds of each system: in auto mode no hook takes more than 5 ms longer than with r, on Windows 10; in ask mode the same for the prompt and for a command that has nothing to do with notes; and in every run a write to a notes file takes at most 250 ms there, on Windows 800;
6. every script check passes on Ubuntu, macOS, the owner's Mac and Windows; the count in the changelog is written with the release.

## What this cannot show

The script for Windows without Git Bash takes `--answer` but does not compare it: there is no such lock there.

- **Whether sessions still offer the change**, and find the way after a yes. That is the second experiment.
- **What stays possible.** A session that means to get round this can: it can quote a real agreement that was about another point of the same reply; write the file with a program or a shell command the hook does not know; move or remove the whole `~/.claude` folder; switch the mode to auto; change the session's record. The check is there for the session that is too quick, which is what was seen.
- Where Claude Code keeps no record of the session, and for changes from Codex, Copilot or Cursor, the quoted answer is taken as given.
- A no is recognized in English and a little German and French. In other languages a session that quotes a no as a yes is not stopped.
- The hook is called for commands that mention `.claude` or `CLAUDE.local.md`. One that reaches the notes without either is not seen.

## Result

Run on GitHub's machines (run 51133539392) and on the user's Mac, after the plan was pushed (`data/e235_ask_before_replacing.json`). Of 202 made-up changes per seed to a line the user had told, and had not agreed to, none went through with v: 91 by the note command, 99 by hand, 12 by undo. Of 68 agreed ones all did. In automatic mode files and answers were the same. Script checks: 1233 on Ubuntu, 1225 with bash 3.2, 1170 on Windows; the guard's 298 everywhere.

Every condition holds: released in 0.2.132. Together with experiments 234, 236, 239, 240, 241, 242, 243, 244, 245, which were tested side by side with it: the owner has asked for several changes in one version.
