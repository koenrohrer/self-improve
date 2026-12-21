# F44 native multi-topic request check

Run python3 topic_transport.py with the plugin directory from edd58cd
on clean Linux with Codex app-server. Synthetic scratch homes, locally
trusted startup command and loopback HTTP 400 sink only. No inference,
holdout, accounts, live editor or host writes. See the documented
[large hook output behavior](https://developers.openai.com/codex/hooks/#large-hook-output).
Do not assume the observed bytes per token on another build.

Use real helper rows from three topics, padding one user record with
UTF-8 text to make the selected frame exactly 8192 bytes. An observation
must lose priority with an exact warning. Test the default handler and
additionalContextLimit 1500. At the smaller host setting compare the
unchanged 8192 adapter with a probe-only 4096 cap. The latter must omit
the large user row whole, retain the smaller topics and observation,
and name the right line. Repeat with about-me consent removed, and
with delivery disabled. Do not change the reader on disk.

Require one identified fresh thread, one matching hook completion and
one request per case. Require the expected independent payload before
transport, exact warning event outside model context, unchanged store
and no excluded markers in any request or spill. For inline cases
require one complete developer frame and no spill. For the constrained
8192 diagnostic expect a preview and one byte-identical local file.
Treat spill as a failure of inline delivery even if recoverable.
Record deviations. Passing does not recommend a universal cap.
