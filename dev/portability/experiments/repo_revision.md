# Offline review replay across worktrees

Run `python3 dev/portability/experiments/repo_revision.py DIR` with
the 0b67a35 plugin directory on Linux. Stage pinned files in a disposable
profile. Apply revision.patch alone as control and then layer the repo
variant in a separate copy. No host, model or install.

Seed identical personal facts in two ignored CLAUDE.local.md files in
different Git worktrees with the same basename. For both synthetic host
namespaces, try a reviewed replacement and undo of an addition in the
other worktree. Require the line-only control to demonstrate replay.
Require the scoped variant to refuse replay without changing either note,
the shared log or ignore rules, and to accept the same operation locally.
Reject a changed operation, wrong directory, links, tracked or no longer
ignored targets. Include a change of Git status during pending input.

Use a trusted synthetic working directory with a clean environment.
Resolve the [worktree root](https://git-scm.com/docs/git-rev-parse)
and check the [index](https://git-scm.com/docs/git-ls-files) and
[ignore status](https://git-scm.com/docs/git-check-ignore) under the
helper lock. Do not auto-ignore a file to make an edit eligible.
A digest is a consistency check only. Identical recreation, hostile
filesystem races and live authorization remain outside this trial.
