# One decision through a real helper

Run `python3 dev/portability/experiments/grant_helper.py DIR` with the
0b67a35 plugin directory on Linux. Use the existing synthetic one-pending
decision contract and the three disposable review_file patch layers.
Pass the held file via [Node child stdio](https://nodejs.org/api/child_process.html#optionsstdio).
No host, model or installed profile. No new consent mechanism.

For each synthetic host, require observed pause and resume to clear an
unused decision. Separately pause the helper without telling the contract.
The helper must refuse the first dispatch. After resume, neither a retry
nor a duplicate callback may dispatch again even with the same open file.
Require a changed payload to consume its decision. Require a fresh
identity to write once and a replay to stop before helper dispatch.
Count actual dispatches separately from successful writes and compare
note and log bytes. Fail on timeout, unexpected output or partial writes.

Preserve the original 100 contract checks and six mutation controls.
A pause and resume entirely invisible to the authority is a separate
case. Characterize it in the disposable copy and keep D5 in force.
