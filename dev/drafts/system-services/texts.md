# Texts of experiment 350, written while its count ran

One form for a pass, one for a fail. `[...]` is filled in from the count's lines.

## If it passes

### CHANGELOG.md, line in the short list

- Trying a new skill no longer changes your computer's settings, your clipboard or your network settings, and on Linux no longer reaches Docker.

### CHANGELOG.md, section

### Trying a new skill reaches no other program of your computer
- **What was wrong.** Since 0.2.132 the steps of a new skill are run once more in a sandbox. It held back files and the network, but not other programs that are already running and do the work when asked. So a step such as `defaults write` really changed the setting, with the value chosen for the try, and nothing said so. On a Mac this was seen with settings, the clipboard and the DNS servers, and through small programs also with the volume and opening an app. On Linux with `bwrap` it was seen with Docker and the user's services.
- **Now** the sandbox closes these ways itself, for compiled programs too. On a Mac a step can look up six services of the system and no others. On Linux the files through which programs are asked are empty inside the sandbox. Commands known for this, such as `defaults write`, `pbcopy`, `networksetup` and `gsettings`, are not run; the skill is kept and says so.
- **Was something changed on your computer?** Only what a new skill's own steps do can be there, since 0.2.132. `~/.claude/self-improve/log.md` names each new skill that was tried.
- **The evidence.** Experiment 350, by script on GitHub's macOS 15 and Ubuntu 24.04: [0 of 39] trials reached another program, [39 of 39] before. About 40 ordinary commands per system ran as before, [20 of 20] broken skills were caught each time, and no good one was refused. A trial takes [0.0x] seconds longer.
- **Nobody attacked this repair by hand.** Three earlier repairs of the trial were attacked that way, and each time it found something the script had missed. The owner chose to release this one on the scripted test alone. So the ways listed here are closed; that there is no other is not shown.
- **Not covered.** A step can still read what it finds and can stop other programs of yours. A right skill whose program needs another service of the system can be refused as broken. Settings of a Linux desktop were not tried. No real project and no work laptop was tested.

### docs/limits.md: in place of the point "Trying a new skill can change a setting of your computer for real" and its two sub-points

- **From 0.2.132 to 0.2.138, trying a new skill could change a setting of your computer for real.** Some programs ask another one that is already running to do the work, and the sandbox did not hold that back: on a Mac settings, the clipboard, the DNS servers, the volume and opening apps; on Linux with `bwrap` Docker and the message bus. Since 0.2.139 the sandbox closes these ways (experiment 350). By script [0 of 39] trials got through, [39 of 39] before. What is left:
  - Nobody has attacked this repair by hand, as was done with the ones before it. So the ways that were tried are closed; there may be others.
  - A step can still read what it finds, and a program can stop other programs of yours. On a Mac it can send a plain notification, which carries no value.
  - A right skill whose program needs another service of the system can fail in the try and be refused as broken.
  - On Linux a program that starts to listen in the few milliseconds between the look and the start is not seen. Settings of a desktop were not tried, because the test machine has none.

In the point on the steps of a new skill: "what that does not hold is in the next point" stays. In the point on what git itself starts: "but for the gap named above" becomes "but for what is named above".

### dev/IMPROVEMENTS.md, row 108, last cell

**done** in 0.2.139 (experiment 350): by script [0 of 39] trials reached another program, [39 of 39] before; ordinary commands as before. Not attacked by hand, by the owner's choice

The line "Before them: 108 ..." in the order of work goes.

## If it fails

### CHANGELOG.md

Nothing: the repair is not in the version. In the version's own list of what is still open: "Trying a new skill can still change a setting of your computer (see `docs/limits.md`). A repair was tested and did not pass."

### docs/limits.md, a last sentence for the same point

A repair did not pass its test (experiment 350: [which condition, with its number]), so the gap is still there in 0.2.139. Ask mode does not help against it: there the steps are tried before you are asked, too.

### dev/IMPROVEMENTS.md, row 108, last cell

open; the first repair failed its count (experiment 350: [which condition, with its number]) and is not released
