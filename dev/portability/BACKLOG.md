# Portability backlog

Updated 2026-12-21. See [evidence](CODEX.md) and [matrix](COMPATIBILITY.md).
No release, merge nomination or new-host writes. D5 and Q20 remain in force.

1. **VS Code first.** The 1.151.1 test host exposed OpenAI in an empty
   window only. Obtain normal workspace trust for the synthetic fixture,
   check actual Copilot runtime and Codex invocations, IDs, warnings and
   outgoing loopback requests. Repeat paired_hosts.py controls in each
   editor. Recheck second-folder live hook discovery after restart.
2. Copilot 1.0.129 resumes lose startup and accumulate prompt frames.
   Keep prompt fallback off. Test plugin root, duplicate commands, shell
   identity and interactive fork semantics before qualifying new.
3. Codex 0.139.0 mislabels forks. Keep blocked. Recheck every build against
   0.179.0 CLI startup, fork, resume, clear and shared_history controls.
4. Keep the paired CLI prototype disposable. Resolve trust in note origins,
   concurrent writer snapshots, crash recovery, omission visibility and
   install ownership before real opt-in. No automatic migration.
5. Fable's 78bd57c passed page decoding, then exposed a closed pipe in
   test_si.py and 31 Mac failures in a scratch harness. See CODEX.md.
6. D5 pause and secret enforcement, Q20 corrections and P2a/P2b require
   independent safety evidence and separate authorization for model work.
