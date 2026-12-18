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
