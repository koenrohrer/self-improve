# F52. Can the existing notes establish who requested a preference?

Offline prerequisite for P2b. No inference, no user notes, no host
installation and no change to P2a. Use the branch helper at 22a31d0 in
temporary homes. Treat the labels here as synthetic ground truth only.

## Comparison fixed before running

For each of the Codex and Copilot session prefixes, try three short
preferences (report suffix, chart color and date format). For each
preference use fresh profiles for these five histories.

1. Simulate a direct request with --asked.
2. Simulate an automatic save from copied text with no flags.
3. Simulate copied text with an erroneous --asked.
4. Supply --from with a file source.
5. Supply --found with a check.

Use the same session label and input within a group. Require a real
save, inspect both note and log bytes and compare the trailing source
markers. Count identical note files and identical note plus log pairs
against history 1 by history and prefix. Check a copied note in a
different profile too. Do not interpret identical synthetic inputs as
a measurement of how often an agent makes a wrong choice.

## Decision

A single collision between different origins rules out that observable
as proof. Even zero collisions cannot authenticate an editable file.
If a helper call fails or a date change confounds comparisons, rerun the
whole matrix in fresh homes and describe the deviation.

Separately test a hypothetical independent approval with a trusted
in-memory test owner. Require host, profile, repository, source, current
approval and exact bytes. Release only a fixed harmless preference
selected by that owner. Require both opt-in and a matching approval.
Withhold on missing or revoked approval, copied profile, wrong host,
wrong repo, found or shared source, changed bytes, deletion and rollback
after revocation. Check correction and explicit reapproval, and both
startup output shapes. Any wrong delivery or missing positive control
stops this prototype. Even a clean result says nothing about the
availability of such an owner on a real host. No standing authority
for notes, support claim, model run or release follows.
