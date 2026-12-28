# Experiment 372: the repairs for VS Code's Copilot on Windows, counted by the rule

Rows 126 to 128. The repairs were made in experiment 368 and lie in the join of 0.2.140: `win/apps/copilot.ps1`, and one line in `win/secret-guard.ps1`. Here they are counted once, on the joined code, with the plan on `main` first.

## Why again: 368 counts as trials

368 had four counts on 2026-12-26 and 27, and each did what its plan asked. **None of its plans ever reached `main`.** They were pushed to `koen/project-thread-qh8xsb` 2 to 4 seconds before each run, together with the repair. So the rule "the plan and the threshold were on `main` before the run that decided it" was not met, and the four are trials, no result:

| Trial | What | Run |
|---|---|---|
| 1 | rows 126 and 127 | 52016665017 |
| 2 | row 128, the short name and a file that is moved in | 52018208193; its three old jobs again in 52018941014, because the plan had a wrong digit in the id of the old commit |
| 3 | row 128, a line that goes out somewhere else | 52020210560 |
| 4 | row 128, a file that another program writes to | 52069817146 |

A run of the plugin's 14 checks in VS Code after trial 1 (52017662994) was in no plan at all; that part is in this one. The outcome is therefore expected, and this plan says so: it is a check of the joined code under conditions that can no longer be changed, not a discovery.

## What is compared

- **new:** the join of 0.2.140, `ebb5ac59251a43f25adda0d11c16aadc98434382` on `koen/project-thread-gzlx75`.
- **old:** the same, with the whole `plugin/` folder of the released 0.2.139, `4e614fbd7d873ed7a32e76cfb76b615ba7daf72c`. So it also lacks the other repairs in the join, among them those in the same guard file (rows 114, 115 and 129). The ten checks below belong to rows 126 to 128, but the comparison is not of these repairs alone.

`variant.patch` holds the repairs of rows 126 to 128 alone, against the join, and `checks.patch` their checks. Every job first checks that both come off the commit named as new (`git apply -R --check`), and that `copilot.ps1` is then that of 0.2.139.

On GitHub's Windows Server 2025, with made-up homes and fake keys. No model, no login.

## The count

`run.yml` in this folder goes to `.github/workflows/probe-372.yml` on `koen/project-thread-qh8xsb` for one push, after this folder is on `main`. Every job first checks that this folder and the workflow are the same as on `main`. Eight jobs:

- **hooks, new and old, in PowerShell 5.1 and in 7,** without Git Bash: `judge.py` runs `dev/test_copilot_windows.py hooks` of the join, 512 checks in each shell.
- **ways, new and old:** `app.cjs` in VS Code 1.151.1 itself, with the stand-in for the model under the name `gpt-5.5`, because models with that name write files by patch. Git Bash is there.
- **app, new, with and without PowerShell 7,** without Git Bash: the 14 checks of `dev/test_copilot_app.cjs`, for everything else the plugin does there.

## What follows, fixed beforehand

It passes when all four hold.

1. **hooks, new:** 512 of 512 pass in each shell.
2. **hooks, old:** 502 of 512 pass in each shell, and exactly these ten fail:
   - row 126: "a notes file that another program holds: the rules and the other notes arrive, and that one is named"
   - row 127: "a patch with a blank before the file's line"
   - row 128, the short name: "the short name of .claude", "the short name of CLAUDE.local.md", "a patch with the short name"
   - row 128, a moved file: "a file with a key moved into the notes", "the same, into the repo's notes", "moved in, and the key goes out of another file only", "moved in, and one of two equal keys goes out", "a file with a key moved into the notes while another program writes to it"
3. **ways:** with old a chat that begins while another program holds a notes file gets no rules and no notes and says that the scripts are blocked; with new it gets the rules and the other note, and names the file. Each of six patches with a key gets into the notes with old and is refused by the guard with new: a blank before the file's line, the short name, moved in, moved in while the key goes out of another file, one of two equal keys, and moved in while another program writes to it. The four patches with nothing secret are taken in both.
4. **app:** 14 checks run and 0 fail, with and without PowerShell 7. Fewer than 14 is not passed.

`judge.py` and `app.cjs` print a line "CONDITION ok" or "CONDITION NOT MET" for each, and a job is green only when its conditions hold.

**When one does not hold,** 372 has not passed, and nothing is changed and counted again under this number. The repairs of rows 126 to 128 then come out of 0.2.140: `variant.patch` and `checks.patch` in reverse, the texts on them in `docs/`, the changelog and the work list by hand, and the checks run again on what is left. The coordinator and the owner are told which condition failed.

**Which runs may be repeated.** A job only, whole, on the same commit, at most once, and only when it ended before its first check or condition for a reason outside the plugin: GitHub lost or stopped the machine, or the download of VS Code or of `ws` failed. The result names each one and why. A failed check, a time-out in the checks, a wrong id or a fault in these scripts is no such reason: then the count has not passed.

## Seen before the plan

Rehearsals of the scripts in this folder, with the last trial of 368 (`109592cd`) as new, so not on the commit that is counted:

- Run 52353874136: seven of eight jobs held. The "ways" job with old stopped at the fourth patch: VS Code asks twice about a patch on two files, and the stand-in's user answered once.
- Run 52355077266, with that repaired in `app.cjs`, "ways" alone: every condition held with new and with old.
- Run 52355822879, the two app jobs alone, after the count of 14 and the check that the patches come off were added: both held.

The ten checks named above are the ones that failed there with 0.2.139, in both shells.

## Not tested, and what stays open

- A real Copilot chat, a real model, and whether one ever writes such a patch. A company's laptop, Windows 10 and 11.
- How much longer the guard takes on a patch that moves a file: it reads that file now. Not measured.
- The rest that `docs/limits.md` names: a shell command that uses the short name, a moved file above 200 KB or one that nobody else may read, a patch that is refused as a whole, and tasks in the older "Local" kind of chat.
- Whether the join as a whole is good to release: that is for its own checks.

## Result, 2026-12-28: passed

Run [52359536322](https://github.com/koenrohrer/self-improve/actions/runs/52359536322), commit `630cb3fd`, started 18:35:43 UTC; the plan was on `main` since 18:35:21 UTC (`a094633d`). Eight jobs, each ran once, nothing was repeated. The condition lines and the names of the failed checks are in `count.txt`.

1. **hooks, new:** 512 of 512 in PowerShell 5.1 and in 7.
2. **hooks, old:** 502 of 512 in each, and the ten that fail are the ten named.
3. **ways:** with 0.2.139 all six patches brought the key into the notes, and the chat beside a held notes file got no rules and no notes. With the join all six were refused, and that chat got the rules and the other note and named the file. The four patches with nothing secret were taken in both.
4. **app:** 14 checks ran and 0 failed, with and without PowerShell 7.

Before each job the folder was the same as on `main`, both patches came off `ebb5ac59`, and `copilot.ps1` was then that of 0.2.139. The joined plugin still calls itself 0.2.139 in the logs, because its number is raised at the release. What the plan names as not tested stays so.

In the plugin since 0.2.140.
