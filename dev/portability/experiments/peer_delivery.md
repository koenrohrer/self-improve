# F58 transport preflight before a behavioral plan

Use the unchanged P2b [startup](https://developers.openai.com/codex/hooks)
fixture, disposable Codex app-server homes, the pinned 0.2.102 helper
and a scripted loopback sink. No inference, model experiment, host
tool request, change to the helper or additional approval mechanism.
Run `python3 dev/portability/experiments/peer_delivery.py DIR` with
DIR pointing to the plugin from 0b67a35.

Require the original told value once in the first developer input.
Between turns have another helper session either replace it with a
supported value or extend the original sentence with an exception
outside the fixture grammar. Record old, new and exception visibility
in the second request and in a fresh thread. Check thread IDs, hook
receipts, unchanged files during dispatch and no cross-field leakage.
Expect stale history, fresh supported delivery and fresh withholding
outside the grammar. Fail on deviations and inspect before interpreting.

Independently check the released told output before a stale correction
and the replacement message after it. Count the exception on disk
separately. Those stdout checks cannot show a host relays the answer
or a model repairs the change. Do not count these trials toward the
sixteen-session behavioral comparison suggested in Q20.
