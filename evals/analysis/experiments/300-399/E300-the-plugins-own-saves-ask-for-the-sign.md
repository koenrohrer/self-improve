# Experiment 300: the plugin's own saves ask for the guard's sign, and a damaged si.sh stops nothing

**The count.** r: `4b736d7e`. v: `634eb6cb`. Seeds 9711, 9712 and 9713, which nobody has used. Counted once, in one run with 295, 296, 297, 299, 300, 304, 305 and 307; `dev/drafts/next-version/README.md` says who is compared with whom, and why. `E300-variant.patch` is the difference between the two. The probes and the judge are in `E300-set/`.

The two points that experiment 297 left open in row 41 of `dev/IMPROVEMENTS.md`, on top of 297. Written on 2026-12-25, before any run on GitHub.

## Question

1. The plugin checks what it saves itself with the same guard. A guard that is empty or cut short ends with 0 and says nothing, and `si.sh` took that for "nothing found". Can every such save ask for the sign of 297 (42) and save nothing without it, and say so?
2. In a posix-mode shell a `si.sh` that cannot be read ends the hook with 2. For a prompt that means: refused. Can that be made harmless, with everything else as before?

## Every place where the plugin saves text

| Save | Where the guard is asked | Before | In v |
|---|---|---|---|
| `note`, also `--replace`, `--found`, `--from`, `--with` | `note_secret` in `lib/note.sh` | a quiet end was "clean" | asks for 42 |
| `try-skill` | `note_secret`, from `try_clear` | the same | the same, no change there |
| `import save` | the list with `imp_ask`, the save with `note` | a guard without its last lines was "clean" for the list | the list looks whether the whole script was read |
| `agent-save` (another app) | `note`; the reply with `agent_guard` | "clean"; for a guard that failed the reply said "Done, but the line is not shown", though nothing was saved | asks for 42, and the reply says that nothing was saved |
| edits from the notes page | one by one with `note`; a long list with `edits_sift` | a list with keys could wait in a file | asks for 42, nothing waits, the reply names the cause |
| `undo` that brings a line back | nowhere, in bash and in PowerShell | never checked | checked like a new fact, one more start of the guard. Where a removal had emptied the file, its other lines are checked as well, with a second start: what looks like a secret there keeps the note out too, and the reply says so |
| `undo` that takes a line away, `note --remove` | only for what is repeated in the reply and the log | goes through, the line is not repeated | the same: with a broken guard a line can still be taken out |
| `sync` | `sync_scan` with `--scan`, which has a closing line | safe already | not changed |
| `note` in PowerShell | `Test-Secret` in `win/si.ps1`, which has to know a made-up password first | safe already | not changed |
| the done-once list, from the prompt hook | the guard is not asked: only known words and version numbers are written | - | not changed |

What is only shown (page, sessions, told, own lines) uses the same `note_secret` and is left out without an answer.
With `secret_guard: off` a note and an undo are saved without an answer, as before: that is the user's switch.

For the second question: the five hooks of `si.sh` that only add something end with 0 whatever a sourced script does (`trap 'exit 0' EXIT`, Git Bash only). The prompt hook says its reminder from the trap, in every shell. The first hook of a session already ran in a shell of its own. No hook of `si.sh` means 2; the ones that do are the guard's, and they are not touched.

## Arms

**r** and **v** are the two commits in the `env` line of `run.yml`, and stand nowhere else. r is the join of the next version without this change, v the join. Set before the count, after a first trial in which the released version was r and the neighbouring changes were counted along; the table is in `dev/drafts/next-version/README.md`.

## Seen before the plan

Only on the owner's Mac, in made-up homes:
- The new checks failed on r and pass with v, see the commit.
- `probe.py`, seeds 1 to 4 (before the other lines of a file were checked; 1 to 3 asked a few lines earlier in `undo`; seed 1 without the "key back" part). With the guard cut at random places r saved 72 of 192 texts with a made-up key by a note, the page or another app, and undo brought back 96 of 96 lines with a key. v saved none of them, and no harmless text either.
- `probe.py`, seed 5, on the commit in `run.yml`: a whole guard and a key in what would come back, r brought back 3 of 3 and v none, the reason said each time; the cut guard, the hooks and the ordinary calls as in seeds 1 to 4.
- With a damaged `si.sh` or part, in seeds 1 to 4, 486 of 672 hooks ended with 2 in dash (the stand-in for posix mode) in r and none in v.
- Nothing cut: the same words and files in r and v in 192 of 192 saves. Medians in seed 4, on a busy computer: a note 74 ms in r and 77 in v, a prompt 45 and 45, an undo that brings a line back 106 and 115.
- `try_judge.py`: logs made up as expected hold, and each of 18 doctored copies fails in its condition.
- Nothing of it has run on Windows, neither the PowerShell part of `probe.py` nor the new checks in `dev/test_windows.py`.

## Counting

`run.yml` holds the job for five machines: Ubuntu 24.04 and 26.04, macOS 15, Windows Server 2025 with Git Bash and both PowerShells, and the same without Git Bash. Trials use seeds 1 to 9, the count 9711, 9712 and 9713. No app and no model: what the app does with an exit code is documented, and experiment 291 has seen it.
Then `judge.py <folder with all logs of the run>`, once.

## What follows, fixed beforehand

**Released** if all of these hold in every run:
1. only `hooks.json`, `secret-guard.sh` (a comment), five parts in `lib/` and `win/si.ps1` differ;
2. with the check cut at random places v saves no harmless text and says why, in every kind of save; no key is saved or listed, in any shell. An import list and PowerShell may still answer when what is missing is not needed for the check: then a key is refused all the same;
3. r saves something then, in every kind of save in bash but the import, and in both kinds of undo in PowerShell: otherwise the gap is not the one above;
4. with nothing cut r and v say and write the same for every save, a harmless text is saved and a key is not; and an undo that would bring a key back, in the note or in another line of a file that went with its last note, is refused in v, with the reason (r does not look);
5. with `si.sh`, one of its parts or `si.ps1` cut no hook in v ends with 2, and in bash none with anything but 0; in Git Bash in posix mode r does end with 2;
6. with nothing cut every hook says and writes the same in r and v;
7. a note and a prompt take at most 10% or 20 ms longer than in r, whichever is more, and an undo that brings a line back to a file that is there at most half of its time more on top, as the median of the three seeds on each machine;
8. every script check passes; the count in the changelog is written with the release and is left out here.

## What stays unmet in row 41

- What a shell command writes into the notes by itself, a repo's `CLAUDE.local.md`, skills, the log and Claude Code's own memory: outside the owner's yes.
- A check that runs to its end and is wrong.
- A `si.sh` that is empty, or cut where what is left can be read: the hook ends with 0 and says nothing, so that prompt gets no reminder. Nothing is stopped and nothing is saved.
- Those other lines of a file are checked as one text, and an open bracket further up can hide a secret from the guard. Checked one by one, each would cost a start of the guard.
