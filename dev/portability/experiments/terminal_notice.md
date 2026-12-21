# F42. Does a reader notice reach Codex terminal output?

Run python3 terminal_notice.py with the plugin directory from edd58cd
on clean Linux with pexpect and Codex. Temporary homes only, no daemon,
trusted fixture hook only, read-only sandbox and scripted loopback
responses as in probe_lifecycle.py. No model, live editor or account.

Use the unmodified topic_transport.py startup command at 8192 bytes.
In separate terminal sessions test a damaged observation with one good
preference, a damaged observation alone, a healthy pair and revoked
delivery. Require exact hook receipts and fresh identities. Match the
expected warning text in the terminal character stream after removing
terminal controls, independently of whether the event was produced.
No notice or skipped marker in primary or auxiliary requests. Require
the exact selected context only in the primary developer message,
no note text in terminal output and unchanged notes and log.

Count exact rendered-text matches for partial and total omission and
false positives for both controls. A missing message leaves F42 open
even if the receipt is right. A terminal failure is inconclusive. A
pass supports only terminal output on the measured version, not layout,
user attention, daemon mode, VS Code or Copilot. No shipping decision.
