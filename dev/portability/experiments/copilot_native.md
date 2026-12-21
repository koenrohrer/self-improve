# Offline Copilot CLI command transport

Test the isolated official @github/copilot 1.0.129 binary in offline mode
with a custom OpenAI-compatible loopback provider rejecting every POST.
No GitHub authentication, tool approval, real model or personal settings.
Use disposable home and trusted synthetic Git directory only.

Hypothesis from prior docs and command fixtures is that sessionStart
top-level additionalContext reaches the outgoing prompt once and
userPromptSubmitted stdout does not. Installed help suggests the latter
may have changed. Use separate synthetic markers. Run absent, installed
and removed .github/hooks cases. Require zero receipts and markers for
both controls. For the installed case require one receipt per event,
matching cwd and nonempty shared session ID. Report field types and
source, compare to the existing eligibility gate. Count markers in
the primary outgoing messages. A duplicate, missing or leaked marker
blocks that route. Record any unexpected prompt delivery independently.
Do not enable a prompt fallback or infer recall. An absent request or
unrecognized event remains inconclusive. Preserve all consent checks.

## Follow-up after fresh run

Fresh CLI 1.0.129 produced new, with both markers once. Pin that
observation. Try --resume with the captured synthetic ID after rejection.
Require the same ID, a distinct source and correct cwd to distinguish
resume. Count both markers again. A missing session or absent startup
event is inconclusive for source discrimination. Also test SessionStart
using the documented compatibility spelling, top-level additionalContext
and session_id. Keep the synthetic reader gate unchanged until history
and fork behavior are understood. This is a diagnostic follow-up.
