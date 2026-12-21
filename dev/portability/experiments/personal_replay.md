# Reusing a review after a personal preference returns

Offline Linux diagnostic. Run python3 personal_replay.py /path/to/plugin
with aa76254. Pin the helper and guard as in reader_coverage.py. Stage
revision.patch alone and with personal_replay.patch in disposable homes.
No model, real profiles, host writes or holdout.

Unlike review_file's repository file replacement, use only real helper
operations to change personal notes. Seed an unrelated row first and a
qualified preference last. Review the latter once. In another session
either remove and recreate it (require identical whole note bytes),
edit the unrelated row, or change another topic. Compare both host
orders and both stale operations (replace and remove). Use the same
raw session ID. Check [open file identity](https://man7.org/linux/man-pages/man2/open.2.html)
under the lock in the second arm, retaining the row digest check.

Count old reviews accepted by arm and intervention. Require the row
control to accept all three and the additional guard to refuse the
first two only. Require the original note and log bytes on refusal and
a successful newly reviewed retry. Check exact target state, unchanged
peer rows and other topic, and one matching log addition on success.
Test missing and wrong descriptors separately. Fail on any mismatch.

If recreation and unrelated same-topic changes both force review,
keep the descriptor as a conservative comparison only. If recreation
passes, reject it even for that use. No claim for in-place rewrites,
single-use authorization, adversarial races or non-Linux hosts.
