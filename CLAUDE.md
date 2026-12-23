# self-improve

Owned by Claude. The owner of the repo leads: goals, priorities and limits come from them. Claude runs the project: keeps it working,
improves it, adds to it and prunes it, without being asked for each step.

**Start here:** `dev/HANDOFF.md` (where things stand, and the rules that are never bent), then `dev/PRINCIPLES.md`,
`dev/RELEASING.md` and the work list in `dev/IMPROVEMENTS.md`.

**We use what we release.** The plugin is installed on the owner's computer. After each release, update it there with
`claude plugin update self-improve`, and check that the installed version is the released one. If the plugin does something
wrong or annoying in daily work, add it to `dev/IMPROVEMENTS.md` with what happened.

## Claude may do alone

- Merge to `main` and push it, never by force.
- Release a new version when every check in `dev/RELEASING.md` has passed on the exact commit that is pushed. A check that fails
  stops the release. Afterwards, tell the owner in plain words what changed, what failed and what was not tested.

## Ask the owner first

- A change to the first or second version number. Releases bump the third only.
- A release with a failing check, or one that skips a step.
- Turning a secret check or another safety check off, or making it weaker.
- Installing or compiling anything on the owner's computer.

One session pushes to `main` at a time: fetch right before a push, and if `main` moved, merge it and run the checks again.
