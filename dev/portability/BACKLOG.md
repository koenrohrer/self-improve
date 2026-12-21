# Portability backlog

Updated 2026-12-21. D5 keeps new-host writes disabled; Q20 write variants and
P2a/P2b model work stay gated. No merge nomination. See CODEX.md for evidence.

1. **VS Code and automatic same-machine sharing first (Koen, Dec 21).**
   One helper-owned store, one selector, separate consent for each editor
   adapter. Use shared_start.md as the command baseline. On the Mac, check
   actual isolated Codex and Copilot harness startup events, session IDs,
   receipt scope, duplicate registration and warning display. Require one
   fresh frame, correction and removal across both, no profile mirrors or
   prompt reinjection. Do not install the synthetic driver. Resolve the
   lifecycle blockers below before enabling. Keep automatic writes gated.
2. Codex 0.139.0 fork reports startup and mixes note revisions. Find a
   reliable distinction before enabling delivery. Recheck clear in a compatible
   terminal. Check shell identity on the Copilot route.
3. VS Code 1.125.1 shared workbench inventory passed. Separate the actual
   Codex and Copilot harnesses, workspace trust, invocation and warning display.
   Shared inventory alone cannot answer whether editor Codex sees .github.
4. Copilot CLI 1.0.129 delivered both markers. Keep prompt fallback disabled.
   Test successful scripted histories, plugin root and duplicate commands,
   then decide when new is safe. Preserve opt-in and reject resume.
5. Track the Bash 3 notes-page JSON failure reproduced on 7eedeb0.
   Evidence in CODEX.md for Fable. Keep released files unchanged.
6. P2a and P2b require a separately authorized eligible model and contained tool path;
   no live model experiments in this execution. Correction baseline likewise gated.
7. Packaging/install/upgrade/removal and performance follow verified host contracts.
   Do not expand existing consent or change released files to claim parity.
