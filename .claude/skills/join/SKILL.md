---
name: join
description: Join a finished branch or commit to main in this repo when nothing under plugin/ changes (experiment records, plans, docs). Use for "take this commit into main", "join experiment N", "push the plan to main".
---

# Join a finished commit to main

Only the one session that pushes to `main` does this. If `git diff --stat origin/main...COMMIT -- plugin` shows anything, stop:
that is a release, and `dev/RELEASING.md` applies.

1. **Prepare.** In a clean worktree on the newest `origin/main`:
   `export PYTHONUSERBASE="$(python3 -m site --user-base)" PYTHONDONTWRITEBYTECODE=1`
   The pictures need the `brotli` package, 1.2.1 or newer: older ones have CVE-2026-111497. `dev/node_modules` has to be there: copy it from another checkout, never install it.
   Run steps 3 and 4 in a subshell that starts with `export HOME="$(mktemp -d)"`; git and `gh` need the real one afterwards.
2. **Merge.** `git merge --no-ff --no-commit COMMIT`. For `evals/experiments.html` take either side, step 3 builds it again.
   Settle other conflicts by reading both sides.
3. **Rebuild**, if a count or a record changed: `python3 evals/build.py`, `python3 evals/experiments_page.py`,
   `python3 dev/readme_art.py`, then `git restore -- evals/charts`.
4. **Check.** `python3 dev/test_docs.py` (about two minutes; "left out" means a package or typeface is missing), then `git restore -- evals/charts` (the test redraws them);
   `python3 dev/release_audit.py`; `python3 dev/test_experiments_page.py`;
   `(cd dev && python3 -c "import release; print(release.scan())")` for secrets. Any failure stops the join.
5. **Commit and let GitHub check it.** Push the commit to a new `ci/NAME` branch and run `python3 dev/ci.py` in the background.
6. **Push.** When every job passed on exactly that commit, fetch. If `origin/main` is still the commit you merged onto,
   `git push origin COMMIT:refs/heads/main`. If it moved, merge it and go back to step 3. Never force.
7. **Report** the commit that is on `main`, and anything that failed or was not run.
