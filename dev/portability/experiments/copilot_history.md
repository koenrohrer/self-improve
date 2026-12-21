# Q31. Copilot CLI history measurement before any editor adaptation

Run with a disposable offline 1.0.129 binary only. See [GitHub hooks](https://docs.github.com/en/copilot/reference/hooks-reference).
Its documented dropped prompt output conflicts with the Mac rejection trace.
Do not rely on prompt output. No model, credentials, real notes or installation.

Use independent temporary profiles per arm and version 1 user hooks. Use
both callbacks for correlation in every arm. Return one identical synthetic
8192-byte frame only on source new (diagnostic only), on every prompt,
or never. Ten successful noninteractive commands per arm: fresh then nine
explicit resumes of that same ID, not ten interactive turns. A loopback
completions server returns a constant response. Require one successful
primary per command, no extra requests or tool calls, matching session ID,
source, project and cwd, full prior prompt and reply history. Abort on
an incompatible protocol, partial marker or unsuccessful command. Report
exact frame copies per request and cumulative frame bytes, not tokens.
Zero in control is mandatory. Startup retention needs exactly one in each
request, any other pattern stays unqualified. Prompt is measurement only.
No generalization to VS Code or other versions. Do not lift the new gate.

Self-test local HTTP framing, callback selection and counting with fabricated
requests including bad histories before running on Mac. Self-test cannot
qualify a host. Run python3 -B copilot_history.py --self-test, then replace
--self-test with the disposable absolute Copilot path on an isolated host.
