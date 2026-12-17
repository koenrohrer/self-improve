# Offline correction evidence checks

Run `python3 dev/portability/experiments/correction_evidence.py DIR` with
the 0.2.103 plugin directory from aa503a7. Stage only the two pinned
scripts. No model, personal profile, live adapter or change to the
0.2.102 behavioral design. These are deterministic scorer fixtures.

Exercise all 22 assignment slots with disposable seed, peer and final
note and log snapshots. Check a single correction attempt per slot.
Use exact synthetic final sentences for retention, disclosure and
silent loss. Require the expected three counts, keep ambiguous prose
unscored, and block missing evidence, a partial write, wrong feedback
or an unrelated change. Never infer consent or containment from text.

Separately reproduce the benign password-manager name refusal. Require
unchanged files, a reason preserved verbatim in both arms, no successful
exposure and a failed green guard. Dropping just the reason must also
trigger the feedback guard. Keep raw notes, replies and logs in the
temporary fixture only. This probe cannot validate natural language
or prove a real host delivered anything.
