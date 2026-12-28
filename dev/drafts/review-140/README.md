# Review of the version after 0.2.139

The joined version (53115c0c) beside the draft of 0.2.139 (f7298718). Made-up homes, keys and notes only, no session with a model. First unpack both:

    export RV=/tmp/rv; for v in old:f7298718 new:53115c0c; do mkdir -p $RV/${v%%:*}; git archive ${v##*:} | tar -x -C $RV/${v%%:*}; done

- `old-skill.sh`: `old-notes copy` and a password behind a blank line at the border of forty lines
- `shared-mark.js`: the page puts "(shared with the team)" into a note that is changed (`node`, needs Playwright)
- `repo-topic.sh`: an edit of `rules/repo.md` changes the repo's `CLAUDE.local.md`
- `both-folders.sh`: a removed note comes back when another session holds the lock
- `scope.py SEED N`: what the guard looks at, old beside new, for folders of nine names; `PWSH=powershell` or `pwsh` asks the PowerShell guard
- `scan.py`, `edits.py new SEED N [ask]`, `copilot.py 5.1|7 SEED N`: the check of files, edits from the page, patches in Copilot on Windows

Run on macOS (bash 3.2), Git Bash and PowerShell 5.1 and 7: [run](https://github.com/koenrohrer/self-improve/actions/runs/52069305788); its workflow is taken away again. Found there in addition: a file with a key that another program has open for writing is moved into the notes by a Copilot patch without a refusal (`copilot.py`, last lines), and one made-up command of 32,000 in PowerShell 7 that the draft of 0.2.139 looked at and the joined version does not, no command a person would write.

**Second look, 0e3a6c9e:** all five faults are gone, on macOS, Git Bash and both PowerShells too ([run](https://github.com/koenrohrer/self-improve/actions/runs/52074143016)). New: `both.py SEED N` finds that a save that first joins a topic lying in both folders can move other topics out of the loaded notes without its "Moved:" line, because `layer_notes` runs twice and the second run empties `MOVED_OUT`. No note is lost. (Its three or four "replace" hits with an empty old line are the script's own: it had no note to replace.)

**Third look, 408ea76c** (after 360, 361, 362, 363, 366 and 370): nothing grave. Linux, and macOS, Git Bash and both PowerShells ([run](https://github.com/koenrohrer/self-improve/actions/runs/52354024362); its workflow is taken away again). For it, `new` is 408ea76c.

- `goes-on.sh`: notes that go on in the next line. Joining a topic that lies in both folders still works line by line: the second of two notes with the same second line loses it, and a second line that only one copy has moves behind another note. `undo`, saving the words of the first line, `old-notes copy` and what Codex gets know the first line only. The same in 0.2.139; `docs/limits.md` does not name these. New: a page edit with sync on puts an instruction for Claude into the lines the user is to see.
- `into.py`, `into_diff.py OLD NEW SEED N`, `into-few.py VERSION...`: made-up shell commands with `>` into `CLAUDE.local.md`, run for real and compared with ask mode's lock. Nothing refused in 0e3a6c9e is let through now. Still through: in backticks, behind `$'it\'s'`, and in `bash -c` with a quote later or `\ ` before the blank. 200 KB of commands with many quotes take 6.6 s on Linux and are refused after about 15 s on macOS and in Git Bash (0.2.139 on macOS: 2.6 s, let through).
- `into_ps.py 5.1|7 SEED N`: the same for PowerShell. Still through: `iex` or `Invoke-Expression` with the write in its text, 7 of 160 in 5.1 and 11 of 160 in 7. Refused though harmless: the write in a comment or a text, 16 and 6. Only the new version was run, not 0.2.139.
