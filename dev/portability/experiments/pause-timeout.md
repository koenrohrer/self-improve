# Pause acknowledgment regression check

Pinned fixture 0.2.96 at 5e0e50a28324c555671fba9323275e17633b0497.
Helper blob c62ea9dccae8e11a2b9a9e0952d876d86473f220.
Guard blob 71b5a45ab4f2fbd65b862b025656bd5f5447f180.
Use only disposable copies of these two files. No behavioral patch, model,
host or release. This replaces the proposed P2 comparison because 0.2.96
already serializes pause and note commands up to a timeout.

## Counting

In two fresh Linux profiles, interpose a temporary mv wrapper only for
the target note rename. Require the writer to hold note.lock and the
target note to remain absent. Start pause in a second process and wait
for its response before releasing the writer. Fail the acknowledgment
check if pause reports success with the marker set before the note is
visible and the unique line subsequently appears in both note and log.
Check that a second ordinary save is refused without changing either file.
Require no residual lock. Run an uncontended control where the first note
finishes before pausing and the next is refused.

## Decision fixed before execution

One late save suffices to flag the confirmed pause as unreliable for
this ordering. Report each case. A missing barrier, inconsistent marker,
partial write or failed control is inconclusive. Bound each subprocess
and distinguish deadline failures from observed deadlock. No inference
about real-world incidence. Do not enable host writes or ship changes.

## Result on 2026-12-15

Release 0.2.96 at 5e0e50a is affected under the forced delay. Run
`python3 dev/portability/experiments/pause_timeout.py DIR` with copies of
the two pinned scripts in DIR. The reproducer at e3e8d0c intentionally
exits 1 after both late saves. It characterizes only this pinned build.

| Fixture | Pause duration | Note at acknowledgment | Log entry at acknowledgment | Next save |
| --- | --- | --- | --- | --- |
| Uncontended | 0.090 s | Present | Present | Refused |
| Held rename 1 | 2.194 s | Absent | Present | Refused |
| Held rename 2 | 2.192 s | Absent | Present | Refused |

Both held writers completed the rename after acknowledgment. Both files
then contained the line. The process holding the lock made progress after
release, the follow-up changed neither file, and no lock remained.
No deadlock was observed. The forced delay establishes an ordering defect,
not a frequency estimate. There was no behavioral patch or deviation.
