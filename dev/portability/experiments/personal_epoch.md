# Personal review lifetime without a whole-file veto

Linux offline experiment only. Run python3 personal_epoch.py /path/to/plugin
with aa76254. Compare personal_replay.py's row and held-file controls
with a third arm on the same fixtures. Apply personal_epoch.patch only
to disposable copies of the driver and revision.patch helper variant.

Use a random [revision token](https://docs.python.org/3/library/secrets.html)
per personal topic and exact row instead of restarting a numeric counter
after state loss. A synthetic reviewer holds the helper lock, checks the
reviewed bytes and creates a token only when missing. Multiple reviews
of unchanged bytes share the revision. Under that lock the helper must
match the digest and token, then retire the token before any note/log
change. A failed edit may cost another review. No counter in notes,
no host authority, model sessions or live user data.

For both synthetic host orders and both operations require all four
recreations refused and all eight unrelated edits allowed. Require
refusal on missing state, wrong token and retry after interrupting
immediately after retirement. Check note/log bytes on refusal, a
successful re-review with a different token and exact final edits.
Require the old token still fails after reissue. Fail on any mismatch.
Keep only as a candidate if all pass. No claim about power loss,
external editors, unpatched writers, symlink attacks, hostile local
callers, or recovery from a process dying while holding the lock.
