# The version after 0.2.140: what is joined

Begun on 2026-12-28 on `koen/project-thread-gzlx75`, on the released 0.2.140 (`137c48fd`). It will be 0.2.141. An experiment goes in only when its own deciding run has passed, with its plan on `main` before that run.

| Part | What | Files under `plugin/` | State |
|---|---|---|---|
| none (rows 130 and 131) | a note cannot take the name `self-improve-index`, where it was lost; the secret guard in bash stays fast on commands with many slashes or much text in front of the folder's name | `hooks/lib/note.sh`, `hooks/win/si.ps1`; `hooks/secret-guard.sh` | repairs without an experiment of their own, up to `8f1b6a4f`, joined as one merge, `14e48d16`: `git revert -m 1` on it takes both out |

**Checked on 2026-12-28 at `70db19a6`:** GitHub's full run, 67 of 68 (run 52368414249): only `docs`, over the number of checks in the changelog (says 1640, ran 1642). `dev/drafts/slashes-131/compare.py` against the released 0.2.140, seeds 14101 and 14102, on Linux: 0 of 80,000 answers differ. With the released plugin exactly the five new checks fail that Linux can run (two for row 131, by their time; three for row 130).

**To come, each only when the coordinator says so:** the "Your Agent" wording from `koen/project-thread-b8l1nt`, after the owner's yes; 371 and 373, if their counts pass.
