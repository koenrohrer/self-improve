# Releasing the plugin

The steps every release follows. Set by the owner on 2026-12-13; they hold however the repo changes. Each
step says what must be true, then how it is done today. When a path or a command changes, the "today" part
of that step is updated in the same commit; the step itself stays.

A release is any change to something a session loads or runs: everything under `plugin/`. A change to
`dev/`, `evals/` or a README alone is not a release and takes no new version, but steps 10 to 13 apply to it
too.

## Before anything is changed

1. **Start from a question, not a fix.** Write down what is believed to be wrong, or what should be
   better, and how a session would show it. A fault seen once is a reason for an experiment, not for a
   change. *Today:* a plan in `evals/analysis/experiments/ENN-<name>.md`, or in `dev/drafts/<name>/` until it has a result.

2. **Fix the rule before the run.** The plan names the design, what is counted and from which files, and
   what follows from each outcome: when the change is released, when it is not, and which guard stops it.
   A difference is judged by an exact one-sided test at 0.10 or stricter. *Today:* the plan's sections
   "Counting" and "What follows, fixed beforehand".

3. **Give every loosening a guard.** If the change relaxes a constraint (`dev/PRINCIPLES.md`), the plan
   counts the thing the constraint protected, in both arms.

4. **Keep the change out of the plugin until it has passed.** The variant is a patch against a copy; the
   released plugin runs alongside it as the other arm. *Today:* `ENN-variant.patch`, or `variant.patch` in the draft's folder, next to the plan.

5. **Commit and push the plan and the patch before the first session runs.** The commit is the proof that
   the rule was not fitted to the result. *Today:* a commit named "Experiment NN, written down before it
   runs: ...".

## The run

6. **Run both arms side by side, on every model the change reaches.** Small models and large ones do not
   fail the same way; an arm that was not run is not claimed.

7. **Count from the files, then read.** Counts come from snapshots, notes files and replies by script.
   Every miss and every guard match is read before it counts, and a pattern that was wrong about a case is
   named as such.

8. **Decide by the plan's rule and by nothing else.** No subgroup picked afterwards, no pooling with
   another experiment, no rule changed after the counts are known. If the design was flawed, the result
   says so and a second attempt is declared as a second attempt.

9. **Write the result under the plan, with what went wrong.** Counts, the decision and which clause gave
   it, every departure from the plan, and what the experiment cannot show. An experiment that changes
   nothing is recorded the same way.

## The release

10. **Ship exactly what was tested.** The patch from step 4 is applied to the plugin and the result is
    compared byte for byte with the tested copy. Nothing is added on the way. *Today:* `git apply
    --directory=plugin` and `cmp`.

11. **Add script checks for the change.** The new behaviour gets checks that would fail without it. An
    older check that asserted the old behaviour is changed openly, and the changelog says so. *Today:*
    `dev/test_si.py`, `dev/test_secret_guard.py`.

12. **Bump the version in one place of meaning.** (`python3 dev/release.py bump`.) The third number goes up by one, in the manifest and in
    every skill, by exact replacement of the old version string and never by a blanket replace. A first
    or second number changes only on the owner's word. Changes that are tested side by side
    come out as one version, with one changelog entry that names every experiment; a change that does not
    hold is left out (the owner's word, 2026-12-22). *Today:* `plugin/.claude-plugin/plugin.json` and
    each `plugin/skills/*/SKILL.md`.

13. **Update every doc in the same commit as the plugin.** None is left for later:
    - the changelog: what was found, the change, the evidence with its counts, what is not covered, the
      script-check count; the experiments since the last version move under "Between";
    - the README and the pages it leads to: what a user can now expect, and under the known limits where it
      still fails, with the counts for both; the README's pictures, redrawn when a number in them changed;
    - the experiment record: the result under the plan, the data file, the one-line record, the roadmap
      line, the analysis notes, the totals;
    - the evals page, rebuilt from the data.
    *Today:* `CHANGELOG.md`, `README.md`, `docs/limits.md`, `docs/reference.md`, `dev/GOLDEN.md`,
    `dev/ROADMAP.md`, `evals/analysis/README.md`, `evals/data/results.json`, `evals/analysis/data/`, then
    `python3 evals/build.py` and `python3 dev/readme_art.py`.

14. **Run every check, and all of them pass.** *Today:* `python3 dev/release.py check` runs them at the same time:
    `python3 dev/check.py` (every check of `dev/test_si.py`, side by side),
    `python3 dev/test_secret_guard.py`, `bash plugin/hooks/si.sh --self-test`,
    `claude plugin validate plugin`, `python3 dev/test_docs.py`, `python3 dev/release_audit.py`;
    `python3 dev/test_page.py` and `python3 dev/test_page_edit.py` when the notes page changed.
    To wait for GitHub's checks, run `python3 dev/ci.py` in the background: it ends at the first job that fails and shows its FAIL
    lines. Of 324 failed runs up to 2026-12-25 half had their first failure within 80 seconds and ended after more than 10 minutes.
    A commit that changes only plans, records or docs may go to `main` with the docs checks alone on GitHub, if the same code has already
    passed every check. A release always gets every check, on the release commit itself: its subject starts with the version (step 16). `dev/scope.py` decides which it is (the owner's word, 2026-12-25).

15. **Check what no test checks.**
    - No secret value and nothing shaped like a token anywhere in the repo.
    - Nothing personal and nothing real from a company: made-up names and made-up notes only.
    - Nothing that is licensed for non-commercial use only.
    - The plugin still installs and runs from `plugin/` alone.
    - Whatever could not be run (Windows, macOS, real Claude Code, a real remote) is listed as not
      covered, in the changelog and the README. It is never implied.

    `python3 dev/release.py ship "0.2.N: ..."` does steps 14 and 16 to 18 and stops at the first miss: the audit runs on
    the commit itself, before the push. (0.2.114 was pushed with the audit failing: the plan and patch had been pushed
    before the run, but on the experiment's branch, not on `main`. It stays a breach in the audit's count. Since then a
    plan goes to `main` before the run, as step 5 says.)
    A Mac has to stay awake meanwhile: lid open, plugged in, `caffeinate -i -s` in front. The first try for 0.2.134 failed five
    checks because the lid was closed; all of them ran again on the same commit, and passed (2026-12-23).

16. **One commit, on main, pushed.** The subject starts with the version. No force push, and a push
    refused by a protection is fixed, never bypassed. *Today:* the commit also carries the trailer
    lines the session is given (one in a session on the user's computer, two in a cloud session).

## After the push

17. **Prove the remote has it.** Local and remote are the same commit and the working tree is clean.

18. **Prove a user gets it.** An installed copy is updated through the marketplace from the previous
    version to the new one. *Today:* `claude plugin marketplace update`, then `claude plugin update`, in
    a scratch profile.

19. **Tell the owner in plain words.** What changed, the counts behind it, what did not work, what is
    not covered. Nothing is claimed that was not run.

20. **A fault found after release is a new experiment and a new version.** History is not rewritten; the
    next changelog entry says what was wrong.

## Never

- Change the plugin on a prediction, however sure.
- Release without the plan committed first.
- Leave a doc behind the plugin, even for one commit.
- Save, print or commit a secret value.
- Do for a session, or by another route, something a permission check refused.
- Touch what was not made here: the owner's scheduled tasks, their repos, their machine.

## How this list is kept honest

`python3 dev/release_audit.py` reads the git history and checks, for every release, the steps a history
can show: 5, 10 (the patch), 12, 13, 16, and that nothing under `plugin/` changed outside a release. It is
run before every push together with `dev/test_docs.py`, and it fails when the newest release breaks a step.
Its first run (experiment 108) found the 40 releases since experiments began at 40 of 40 on the version, 38
of 40 on the docs, 39 of 39 on the plan coming first and 32 of 39 on the patch, with no miss since 0.2.72. It takes a release's experiments from its commit subject and its changelog entry; since 0.2.98 an experiment the entry names that had not run at that commit (not in `results.json`, no plan file yet) is listed as a look ahead and not counted as the release's evidence. That rule was added after the 0.2.98 entry named the next experiment by number and the audit asked for its plan; a release entry should name what comes next in words. What a history cannot show (7, 8, 15, 19) is in
each experiment's "Declared" section, which is where to look.
