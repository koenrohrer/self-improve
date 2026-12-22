# Hand-over: the notes in VS Code's Copilot on Windows

**Needs the Windows port released first**, or in the same release. The two are kept apart: the port is `origin/side/windows-3` at 1bb7725, unchanged; everything after that commit is this part. (`side/copilot-windows` is the older form, on `side/windows-2`.)

| File | What |
|---|---|
| `plugin.patch` | this part of `plugin/`, against the port: `git apply --directory=plugin plugin.patch` |
| `tests.patch` | `dev/` without drafts, and `.github/` |
| `docs.patch` | the guide, `docs/copilot-windows.md` |
| `plan.md`, `judge.md`, `probe.py`, `probe.yml` | the experiment; the conditions were written before the variant |
| `texts.md` | changelog, limits, reference, README, work list |
| `results.md` | the judged run |
| `notes.md` | the documentation with pages and date, what was seen, decisions, what is open |
