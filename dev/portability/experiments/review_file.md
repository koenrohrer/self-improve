# Offline review lifetime in linked worktrees

Run `python3 dev/portability/experiments/review_file.py DIR` with the
0b67a35 plugin directory, Linux procfs, Bash and Git supporting
[worktree add --orphan](https://git-scm.com/docs/git-worktree).
Use disposable profiles and synthetic files only. No model or installed host.

Compare the existing repo_revision variant with a separate staged patch.
Hold the file open from review through the helper call using Python
[pass_fds](https://docs.python.org/3/library/subprocess.html#subprocess.Popen).
Check file identity under the helper lock alongside the existing path,
action, Git and fact checks. Never reopen by name to recover a lost review.

For both synthetic host labels and both replace and remove, require
the path-only control to accept a byte-identical recreation. Require
the candidate to reject that recreation and a replay into the linked
checkout. Verify missing and wrong handles fail closed. Include a
replacement while input is pending. Require fresh local review to
succeed in both checkouts. On refusal both files, log and shared ignore
rules must be unchanged. Fail on partial writes or missing controls.

This tests a trusted local caller, not permission or single-use grants.
Same-file edits restored in place and external races after the check
remain outside the guarantee. Measure the cost of an unrelated atomic
rewrite separately before adopting any file-level restriction.
