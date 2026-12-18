# Portability backlog

Updated 2026-12-18. D5 keeps new-host writes disabled; Q20 write variants and
P2a/P2b model work stay gated. No merge nomination. See CODEX.md for evidence.

1. Run mac_hosts.md against installed macOS Codex and isolated VS Code. Preserve
   version-specific failures; separate discovery, invocation, display and transport.
2. Automate native VS Code skills/hooks discovery, reload, duplicate and trust checks
   without a model turn. Test Copilot and Codex harnesses independently.
3. Verify native SessionStart context transport and omission warning display on each
   harness. Never use userPromptSubmitted stdout as a context fallback.
4. Capture native tool/lifecycle payloads with scripted loopback replies only where
   supported. Check session/repository isolation and fail-open behavior per build.
5. Copilot CLI: isolated official dependency only, no owner credentials or inference;
   establish native plugin registration and startup context contract.
6. P2a and P2b require a separately authorized eligible model and contained tool path;
   no live model experiments in this execution. Correction baseline likewise gated.
7. Packaging/install/upgrade/removal and performance follow verified host contracts.
   Do not expand existing consent or change released files to claim parity.
