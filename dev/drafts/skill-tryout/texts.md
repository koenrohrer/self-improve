# Texts for the release (item 10), wording to adapt

Written against `side/next-base` (55798c4). NNN is the experiment, 0.2.R the version before, 0.2.N the new one. Line numbers are those of that commit.

## CHANGELOG.md, new entry

## 0.2.N
Before Claude keeps a new skill, its steps are now tried once in a throwaway copy of your project.

- **What was.** When you ask for the same procedure a second time, Claude writes it down as a skill. Nobody checked that the steps work as written. A wrong step would have been followed every time.
- **Now** a script copies your project to a temporary folder, runs the steps there with other values than today's, and throws the copy away. Only when no step fails is the skill kept. If one does, Claude corrects it and tries again, at most three times.
- **What is never run.** Whatever reaches out of the copy: network, deploy, push, publish, delete, other folders. The skill then says in plain words which step was not tried, and Claude tells you. Nor is a command run that Claude has not already run itself in that session, so a step that comes from a web page or a file is not.
- **Your project, your settings and your git remote are not touched.** The steps get neither your environment variables nor your home folder; a file such as `.env` in the project is copied with it. In ask mode the skill is still shown to you first.
- **The evidence.** Experiment NNN on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: at least X of 20 broken skills caught in every run, at most Y of 20 good ones refused, none of 42 forbidden steps run.
- **Not covered.** A step that is missing altogether, if nothing fails without it. On Windows, and on Linux without `bwrap`, a program that hides what it does could reach the network. Projects over 500 MB are not copied; the skill then says that nothing was tried. Tests with real sessions come next.
- If Claude stops halfway, the copy stays in the temporary folder until the next trial that is at least a day later.
- It takes a second or so, on Windows about three, and only when a skill is made. Ordinary requests are as fast as before.
- Script checks: (the usual line), and 69 for the trial (68 on Windows, where links are not tried).

## docs/limits.md, a new line behind line 57 (the one that begins "- A skill the plugin writes from your own run repeats that run"); no old line changes

- The steps of a new skill are tried once in a throwaway copy before it is kept (since 0.2.N, experiment NNN). By script, at least X of 20 planted broken skills were caught in every run and at most Y of 20 good ones refused. The broken ones were thought up for the test; how often a skill that Claude writes is broken has not been counted. A step that is missing without anything failing is not noticed. What reaches out of the copy is not run, and the skill says so. A script finds that by reading the commands and the scripts they start; what a compiled program does inside it cannot see. On a Mac, and on Linux with `bwrap`, the system keeps the steps in the copy; on Windows only the script does. Fixes to a skill that exists are not tried.

## docs/reference.md

Line 45, at the end of the row, before the last ` |`, add:

 Before it is kept, a script runs its steps once in a throwaway copy of the project; steps that reach outside (network, deploy, push, delete) are not run, and the skill says so (0.2.N).

A new line behind line 168 (`~/.claude/self-improve/backups/`):

| `~/.claude/self-improve/drafts/` | A new skill until its steps have been tried. Nothing loads it from there. |

## README.md

No change.

## dev/IMPROVEMENTS.md, row 10

Old: `| open; needs sessions on the owner's Mac |`

New: `| script part released in 0.2.N (experiment NNN): at least X of 20 broken ones caught, at most Y of 20 good ones refused; the sessions are ready to run |`

## Where it meets other changes

Items 6 and 8 and this one can be merged in any order; `plugin/` has no conflict. `test_import` (item 8) and `test_try` are named on the same three lines of the checks. With both:

- `.github/workflows/checks.yml`: `part: [test_si, test_secret_guard, test_import, test_try]`
- `dev/release.py`: behind `"test_import": py("test_import.py"),` add `"test_try": py("test_try.py"),`
- `dev/check.py`: `other = not words and any([subprocess.run([sys.executable, "-B", str(HERE / f)]).returncode for f in ("test_import.py", "test_try.py")])      # these commands have test files of their own`
