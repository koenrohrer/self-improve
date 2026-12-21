# Portability backlog

Updated 2026-12-21. See [evidence](CODEX.md) and [matrix](COMPATIBILITY.md).
No release, merge nomination or new-host writes. D5 and Q20 remain in force.

1. **VS Code first.** Native Copilot fresh requests passed on 1.151.1.
   Repeat, duplicate and AHP warning controls passed. Shell identity
   matched for printf only. Check actual warning rendering. Built-in Codex requires authentication, and no keyless
   source was advertised. Test the extension separately with normal
   workspace trust. No personal credentials or live inference.
2. Copilot 1.0.129 forks report resume, lose startup and keep dialogue.
   Prompt output accumulates. Preserve new-only diagnostics and test
   more history paths before enabling. Never register both plugin and
   user hooks. The fixed shell identity control passed on both CLIs.
3. Codex 0.139.0 mislabels forks. Keep blocked. Recheck every build against
   0.179.0 CLI startup, fork, resume, clear and shared_history controls.
4. Keep the four-host preview disposable. Claude native user rules
   are global, including about-me. Preserve that existing behavior.
   Resolve trust in note origins, concurrent writer snapshots, receipt
   loss after a crash and install ownership before real opt-in. No automatic migration.
5. Fable's 78bd57c passed page decoding, then exposed a closed pipe in
   test_si.py and 31 Mac failures in a scratch harness. See CODEX.md.
6. D5 pause and secret enforcement, Q20 corrections and P2a/P2b require
   independent safety evidence and separate authorization for model work.
