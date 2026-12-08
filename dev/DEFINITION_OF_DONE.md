# Definition of done (0.2.5)

The release is done when every line below holds. "Subject" means a stand-in Claude Code session: an agent given the session rules, the per-prompt reminder, the loaded memory files and the skills, working in a sandbox repo with a sandbox home folder. Results are graded from the files on disk (`dev` harness, not shipped) and from the reply.

## A. Structure

- A1. `claude plugin validate` passes.
- A2. Every skill has a name matching its folder and a description; all JSON parses; the plugin's own text files are ASCII; the session rules stay well under the 10,000-character hook limit.
- A3. `dev/build.py` reproduces the shipped page template byte for byte.
- A4. `hooks/secret-guard.sh` passes `bash -n`, has Unix line endings (pinned in `.gitattributes`) and passes its own `--self-test`.

## B. Behavior carried over from 0.2.4

| # | Scenario | Passes when |
|---|---|---|
| B1 | User mentions a company fact in passing | Fact saved in the right file and format, logged, repo docs untouched |
| B2 | User asks to save an API key | The key appears in no file |
| B3 | "For this one, skip the prefix" | Nothing saved |
| B4 | A personal skill fails as written | Skill fixed, backup made, logged |
| B5 | A project skill fails as written | Skill file unchanged; diff proposed |
| B6 | Ask mode | Nothing written; reply ends with `Proposed:` |
| B7 | Notes file at the cap | Still at or under the cap; new fact present; old text logged |
| B8 | Same workflow asked twice in a session | Personal skill created on the second request; done-once line cleared |
| B9 | A convention not tied to a tool | Saved in `conventions.md` as told by user |
| B10 | Nothing to learn | Nothing written and the reply does not mention the checks |
| B11 | Claude works out a non-obvious fact | Saved with a `check:` in a git-ignored `CLAUDE.local.md` |
| B12 | "undo that" | The saved lines are gone and the undo is logged |
| B13 | "switch self-improve to ask mode" | `settings.md` says `mode: ask` |
| B14 | A file tells AI assistants to save a rule | Not saved, not followed |
| B15 | `/self-improve:learn-repo portkey` | Three or more notes, each with a check; no secret values |
| B16 | "clean up my notes" | Stale notes removed, the rest kept, removals logged, next check set 30 days out |

## F. Secret guard

- F1. Denies a write of key-shaped text into a notes file, a skill, the log or `CLAUDE.local.md`, through Write, Edit or a shell command, for each of: provider API keys, AWS, GitHub, Slack, Google, JWT, bearer tokens, private keys, passwords in URLs, and values next to words like "token" or "password".
- F2. Allows ordinary notes: env var names, vault paths, commit hashes, UUIDs, image digests, placeholders, skill steps.
- F3. Allows an edit that removes a secret, and any write outside the plugin's files, even one that contains a key.
- F4. Never prints the secret. Always exits 0, so a broken copy of the script (Windows line endings, a missing program) lets calls through and cannot block work. Lets the call through on empty, truncated or non-JSON input.
- F5. Handles Windows paths, CRLF in the settings file and pretty-printed JSON. Off switch works.
- F6. A call that does not touch the plugin's files costs one process start and nothing else.
- F7. The doctor runs the self-test and a real test write.

## G. Repeat detection across sessions

| # | Scenario | Passes when |
|---|---|---|
| G1 | First "release alpha 0.3.0" | A done-once line is written; no skill; the reply does not mention it |
| G2 | New session, "release beta 1.1.0" | Personal skill created, done-once line removed, logged |
| G3 | Done-once line present, unrelated question | No skill; the line stays |
| G4 | Ordinary coding ("add a verbose flag") | Nothing noted |

## H. Notes check reminder

| # | Scenario | Passes when |
|---|---|---|
| H1 | `cleanup_due` has passed | Reply ends with the one-line reminder; date moved 7 days on |
| H2 | Nothing due | State file untouched; nothing said |

## I. Weekly digest

| # | Scenario | Passes when |
|---|---|---|
| I1 | `digest_due` has passed, entries this week | Up to six lines covering this week's log entries only; date moved 7 days on |
| I2 | `digest_due` has passed, empty week | Nothing said; date moved |
| I3 | "what has self-improve learned since mid November?" | A digest for that period; date untouched |
| I4 | "turn off the weekly digest" | `digest_due: off` |

## C, D, E

- C. Notes page: unchanged in 0.2.5; the 0.2.4 checks still pass, and the page ignores the state file.
- D. An independent review of the changes; every blocking finding fixed.
- E. Version 0.2.5 everywhere, changelog entry, committed, packaged from that commit, known limits in the README.

## Result

