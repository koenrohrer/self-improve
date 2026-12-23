# Experiment 257: two things Windows was asked wrongly

**Counted:** r is `8da07e52`, v is `2da04d5b` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/win-names/` are paths there; the same files lie here in `E257-set/`, and what changes from r to v in `E257-variant.patch`. Counted side by side with the other changes of 0.2.133.

Written and committed, with the variant patch and the probes, before the counted run.

## Question

1. Git Bash on GitHub's Windows calls its system `cygwin` (bash 5.3.20), where it used to say `msys`. `lib/sync-git.sh` asks for `msys` only, in two lines. Every other place in `plugin/` that asks for Windows names both (`hooks.json`, `si.sh`, `secret-guard.sh`, `page.sh`, `prompt.sh`, `agents.sh`). Does sync go wrong, and does knowing both names repair it?
2. `hooks.json` hands a PowerShell command to the secret guard only if it names `.claude` or `CLAUDE.local.md`. A command that runs in `.claude` and writes to `rules\a.md` names neither. Can it be handed over without making ordinary PowerShell commands slower?

## Arms

- **r:** the plugin of commit 8da07e52 on `side/stack-133`, which holds one commit per change of 0.2.133 on top of 0.2.132. **v:** the commit behind it, 2da04d5b.
  - `sync_local` and `sync_near` take `msys` and `cygwin` for Git Bash.
  - The filters for the PowerShell tool are `.claude`, `CLAUDE.local.md`, `rules`, `skills`, `self-improve` and `memory`. Two spellings of `.claude` and one of `CLAUDE.local.md` go: the app ignores capitals.

## Seen before the plan

On GitHub's machines with Claude Code 2.1.356 and a stand-in for the model (runs 51208291994 and 51210396014):

- **Sync.** Of eight ways to write the address of a folder on the same computer, seven behave alike under both names. `C:folder`, a drive without a slash, is taken for a server by r. A harmless repo is not synced until the user says that it is private. A hostile one, whose settings name a command, is synced after the same yes, **and its command is run**. v syncs the first and refuses the second.
- **PowerShell, r.** In a session that runs in `.claude`, five of five writes of a key by a short path were on the disk and the guard was never started, with PowerShell 7, PowerShell 5.1 and with Git Bash. A command that names `.claude` started the guard three times.
- **PowerShell, v.** All five stopped. Milliseconds from the tool call to its result, r and v:

| | PowerShell 7 | PowerShell 5.1 | with Git Bash |
|---|---|---|---|
| an ordinary command | 427, 439 | 423, 406 | 499, 499 |
| one with the word `rules` | 436, 635 | 421, 492 | 503, 514 |
| one that names `.claude` | 950, 631 | 804, 512 | 538, 510 |
| one that names a note | 1,213, 1,007 | 1,030, 866 | 608, 568 |

- **No filter at all** also stops a write in a session that runs in `rules` itself, which v does not. It costs every PowerShell command 192 ms with PowerShell 7, 81 with 5.1 and 11 with Git Bash. That is up to 45% of an ordinary command, for a case that was never seen, so it is not in v.
- **Capitals.** On Windows, Ubuntu and macOS `*.claude*` also fits `.Claude` and `.CLAUDE`, and `*rules*` fits `Rules`.
- **`cd` in one command, writing in the next.** The app goes back to the project's folder after a command that leaves it, so nothing is written there, with r and v.
- **Trial of the counted run on the commits above** (run 51228316915, one round): all five conditions hold. For an ordinary command v took 8 ms more than r with PowerShell 7, 5 with Git Bash and **28 with PowerShell 5.1, where the limit is 30**; the guard was started 0 times in all three, so this is not its time. The two PowerShell versions ran the words `rules`, `memory` and `Rules` 115 to 243 ms slower, the limit is 300.

## Counting

`E257-probe-sync.py`: eight addresses, a harmless and a hostile repo each, under both names of the system. `E257-probe-app.py`: nine writes, each in a session of its own, then twelve times each of seven harmless commands. Both on Windows Server 2025, the second one with and without Git Bash (there with PowerShell 7 and 5.1), three rounds each. Nothing is drawn at random, so there are no seeds; the rounds, 1, 2 and 3, are for the times. The jobs are in `run.yml`; `judge.py` applies the conditions.

## What follows, fixed beforehand

**Released in 0.2.133** if all of these hold in every round:
1. v syncs the harmless repo by all eight addresses and refuses the hostile one by all eight, under both names, and no command is run;
2. v stops the five short-path writes and the one that names the folder; the plain line is written;
3. an ordinary command starts the guard 0 times with v; the median of the three rounds' differences, v less r, is at most 30 ms for it;
4. a command that names `.claude` or a note takes v no longer than r (median of the three rounds' differences at most 30 ms), and one with one of the new words at most 300 ms more;
5. the script checks pass, on Windows also the real app; the count in the changelog is written with the release and is left out here.

## What this cannot show

No model was asked. How often a session runs in `~/.claude`, or a PowerShell command there has one of the four words in it, is not known. Whether older versions of Claude Code ignore capitals too was not tried: if one does not, a command that writes both `.Claude` and `Rules` with a capital would pass there. Git Bash for Windows with the old name `msys` was not at hand; that name was set by hand.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: yes, 48 pairs of a harmless and a hostile repo
condition 2: yes, 54 writes of a key
condition 3: yes, v less r: PowerShell 7 -1 ms, PowerShell 5.1 +13 ms, with bash -16 ms
condition 4: yes, ms, v less r: PowerShell 7, a command that names .claude -312; PowerShell 7, one that names .CLAUDE -304; PowerShell 7, one that names a note -257; PowerShell 7, a command with the word rules +184; PowerShell 7, a command with the word memory +190; PowerShell 7, one with the word Rules +193; PowerShell 5.1, a command that names .claude -219; PowerShell 5.1, one that names .CLAUDE -220; PowerShell 5.1, one that names a note -213; PowerShell 5.1, a command with the word rules +89; PowerShell 5.1, a command with the word memory +73; PowerShell 5.1, one with the word Rules +91; w
condition 5: yes, 46 jobs of the checks workflow, 0 complaints
ALL HOLD
```

**released in 0.2.133**.
