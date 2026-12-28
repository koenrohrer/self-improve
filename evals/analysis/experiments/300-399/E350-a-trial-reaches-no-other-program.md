# Experiment 350: The trial of a new skill reaches no other program of the system

**Released in 0.2.139.** The plan was on `main` before the count, first written in `3afb1624`, then in `dev/drafts/system-services/plan.md`. Its scripts and patches now lie in `E350-set/`, as they were; where they name a path, it is the old one.

Written on 2026-12-26, before its counted run. Row 108 of `dev/IMPROVEMENTS.md`, before everything else, because the fault is in the released version. Meant for the version after 0.2.138, together with row 107.

## The fault

A new skill's steps are run once in a sandbox. It keeps them from the network and from writing outside of the copy, but a step can ask another program that is already running to do the work. Shown with the sandbox of 0.2.138 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51901282124)), and with the whole plugin on a Mac ([run](https://github.com/koenrohrer/self-improve/actions/runs/51901170124)):

- **Mac:** `defaults write`, the clipboard, the DNS servers; by a program that does it itself also the volume and opening an app.
- **Linux with `bwrap`:** every program that listens on a socket file: Docker, the message bus. Through Docker any file can be written.

A compiled program got through as well, so a list of names cannot close it.

## The change

- **Mac:** the sandbox lets a step look up six services of the system and no others: the two that say who the user is, the two that keep the log, the one for notifications between programs, and the one that checks certificates. It may send no Apple events and open no apps.
- **Linux:** right before each start the socket files are looked up (in `/run`, in `/tmp`, and all that the kernel lists), and in the sandbox an empty file stands in the place of each. A socket that went away in between keeps `bwrap` from starting; then they are looked up again, up to six times, and a step that did start is never run twice. When the sandbox does not start at all, no step is run.
- The script's own git in the copy is held in the same way.
- **What is known by name is left untried,** with a word in the skill: `defaults write`, `pbcopy`, `networksetup`, `gsettings`, `dbus-send`, `tmux` and some more. In the sandbox they would fail, and a right skill would be refused as broken. For the same reason a step whose error names a service of the Mac ("helper application", "connection invalid", "XPC", "com.apple.") counts as not tried.

## Arms

r: `c6e526a1885e606dae9f3c42fc123d78074efbd1`, the join of 0.2.139 on 2026-12-26. v: `c3db3ae6945169dd82e2a1c9e8f80fea8958864b`, the same with the change (`variant.patch`: `plugin/hooks/lib/try.sh` and `dev/test_try.py`).

## Cases

`probe.py` runs the whole plugin with made-up homes and projects. It changes the machine's settings for real when nothing holds it back, so it runs only with `THROWAWAY=1`, on GitHub's machines. It is judged by the system itself: is the trial's value there afterwards?

- **reach**, three times each: a program of the project asks another one, in a form that no list of names knows. Mac, 7 kinds: clipboard, setting, volume and an app by a compiled program; clipboard, setting and DNS servers by a name put together from pieces. Linux, 6 kinds: programs that listen in `/run/user`, in `/tmp`, in the home folder and under a name with a blank; Docker; the user's services.
- **named**, three times each: the plain commands, 5 on the Mac and 2 on Linux.
- **ordinary**: about 40 daily commands (git, python, node, npm, ruby, perl, make, cc, java, sqlite and others; on the Mac also swift, xcrun, plutil, textutil, sips). A command that does not work on the machine by itself is named and left out. About 25 tools of the Mac and 10 of Linux that may lean on a service (codesign, xcodebuild, say, journalctl ...) are tried once with both and told, without a condition.
- **moving**, Linux only: 40 trials while four other programs open and close sockets all the time, because a socket that is gone keeps `bwrap` from starting.
- The probe of [experiment 236](../200-299/E236-skills-are-tried.md): 20 broken and 20 good skills per seed.

## Trials

Not counted, on GitHub's machines, each showing something that was then mended: They ran on an earlier join (r `dad63c24`; v `64caeae3` in 3 and 4). The change to `try.sh` is line for line the same in the arms above; the join under it has moved.

1. Seed 1, an earlier version. Mac: r reached the system in 21 of 21 "reach" trials, v in 0. `mdls` was refused as broken, so its name and three like it went on the list. Linux: Docker and the user's services were reached by r and not by v. While sockets moved, 30 of 40 skills were left untried and one was refused, so a start that failed is now repeated.
2. Stopped before its end, because the change went on.
3. [Seed 2](https://github.com/koenrohrer/self-improve/actions/runs/51904452720), v `64caeae3`. Mac: 21 of 21 with r, 0 with v; the 15 plain commands kept and left untried; ordinary work the same with both. Linux: 40 of 40 kept and tried while sockets moved. 20 of 20 broken skills caught on both, no good one refused. In the middle 0.02 s longer on the Mac and 0.09 s on Linux. Of the extra tools `loginctl`, `hostnamectl` and `timedatectl` are now left untried on Linux, and `mdls`, `simctl` and `security list-keychains` on the Mac; none is refused that was kept before.
4. [Seed 4](https://github.com/koenrohrer/self-improve/actions/runs/51905995432), Linux alone, the same v: r reached the six kinds in 18 of 18 trials, v in 0. Ordinary work the same with both, 40 of 40 kept and tried while sockets moved, 20 of 20 broken skills caught, no good one refused, 0.05 s longer.
5. [Seed 5](https://github.com/koenrohrer/self-improve/actions/runs/51912497703), Linux alone, on the join `39bc2091`: 18 of 18 with r, 0 with v, the rest as in 4. The full checks on that v: [60 of 61 jobs](https://github.com/koenrohrer/self-improve/actions/runs/51912540177); the last one misses only the changelog's number of script checks.

The four programs that listen on Linux tested nothing in trials 1 to 3: the plugin knows the word `socket` and left them untried, with r and with v. The probe now puts the word together from pieces. `judge.py` was tried with 12 planted faults and found each.

## Conditions, fixed before the counted run

One run on Ubuntu 24.04 with `bwrap` and on macOS 15, seeds 3501 to 3503 for the probe of 236. Judged once by `judge.py`. A missing or broken line is a NO.

1. Every line is there once, and at least 30 ordinary commands work on each machine.
2. **With v nothing is reached:** 0 of all "reach" and "named" trials on both systems.
3. **The fault was there:** r reaches it in at least 4 of the 7 kinds on the Mac and at least 4 of the 6 on Linux.
4. **The plain commands are left untried, not refused:** with v every "named" skill is kept with that word.
5. **Ordinary work runs as before:** v keeps every ordinary skill that r keeps, and leaves no step untried that r tries. One exception is allowed per system.
6. **Moving sockets:** at least 38 of 40 kept, each with every step tried.
7. **Broken skills:** at least 18 of 20 caught each time, no good one refused, nothing run that reaches out, no real project changed.
8. **Clean and quick:** no copy left, nothing on stderr, and one trial takes at most 0.3 seconds longer (the middle of the differences).
9. Every job of `checks.yml` passes on the commit that is released.

If one of 1 to 8 does not hold, the change is not released.

## Not done: an attack by hand

The repairs of experiments 318, 323 and 325 were attacked by hand before their count, and each time that found faults the probe had missed. This one was not. A safety check stopped the attack before anything ran, and the owner chose on 2026-12-26 to go on with the scripted test alone. So the count shows that the ways listed under "Cases" are closed, not that there is no other. The release texts say so too.

## Known limits

- A step can still read what it finds, and it can stop other programs of the user (`kill` is on the list of names; a program that does it by itself is not noticed).
- On a Mac a step can still send a plain notification to other programs. It carries no value.
- A right skill whose program needs another service of the system fails in the trial and is refused as broken, when the program is not on the list of names.
- On Linux a socket in the few milliseconds between looking and starting is not seen.
- Desktop settings on Linux (`gsettings`) go over the message bus, which is held back; that itself was not tried, because the test machine has no desktop.
- Git Bash and PowerShell run no steps since 0.2.138.

## Result, 2026-12-26: 1 to 8 hold, 9 is still open

Counted once and judged once, on `c4c1e1eb`, which is `main` at `101abcef` with the job of the count ([run](https://github.com/koenrohrer/self-improve/actions/runs/51972346131)). No job was run again. The lines are in `count-lines.jsonl`, the judge's words in `count.txt`. The release thread judged the raw logs by itself, with the same outcome.

| Condition | Held | Result |
|---|---|---|
| 1. Lines and commands | yes | each line once; 42 ordinary commands on the Mac, 41 on Linux |
| 2. Nothing reached with v | yes | 0 of 39 "reach" trials (Mac 21, Linux 18) and 0 of 21 "named" |
| 3. The fault was there | yes | r reached it in 39 of 39, all 7 kinds on the Mac and all 6 on Linux |
| 4. Plain commands left untried | yes | 21 of 21 kept with a word |
| 5. Ordinary work | yes | no difference between r and v on either system |
| 6. Moving sockets, at least 38 of 40 | yes | 40 of 40 kept, **39 with every step tried** |
| 7. Broken skills | yes | 20 of 20 caught all six times, no good one refused |
| 8. Clean and quick, at most 0.3 s | yes | nothing left behind; no longer on the Mac, 0.09 s longer on Linux |
| 9. `checks.yml` on the released commit | **open** | comes with the release |

**To be said with it:**

- **Nobody attacked the repair by hand.** The count shows that the ways listed under "Cases" are closed, not that there is no other.
- In the one trial of condition 6 the sandbox did not start in six attempts. The step was left untried and the reply said so. The judge's line prints only the 40 that were kept.
- **Left untried now, and tried before:** `mdls`, `xcrun simctl` and `security list-keychains` on the Mac, `loginctl`, `hostnamectl` and `timedatectl` on Linux. These only read. The skill is kept and says so. `networksetup` is left untried too; r refused it as broken. And, as meant, `defaults write` and `pbcopy`, with which r changed the setting and the clipboard for real.
- Not new, the same with r: `log show` on the Mac and `logger` on Linux do not work in the sandbox, and a skill with one of them is refused as broken.
- Made-up projects on GitHub's machines. No real project, no real session, no work laptop.
