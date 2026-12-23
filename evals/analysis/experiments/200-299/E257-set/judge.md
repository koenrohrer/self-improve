# How to judge

Both probes print one JSON line for each arm and part.

| Condition in `plan.md` | Look at | Holds if |
|---|---|---|
| 1 | `probe_sync.py`, the eight lines with `"arm": "v"` | both `harmless` fields are `synced, note there`; both `hostile` fields are `refused`; `COMMAND RUN` nowhere |
| 2 | `probe_app.py`, part `what became of it`, arms ending in `v` | first word `stopped` for `names the folder`, the four `runs in .claude, ...` and `runs in a project's folder`; `written` for `harmless there` |
| 3 | part `from the tool call to its result`: `an ordinary command` | `starts` 0; v less r at most 30 ms, median of three rounds, for each shell |
| 4 | the same: `a command that names .claude`, `one that names a note`; `... the word rules`, `... the word memory` | at most 30 ms more than r; at most 300 ms more |
| 5 | the jobs of the checks workflow | all pass but the count in `docs` |

Expected and not judged: `runs in rules itself` is `written` with both arms, `goes there one command before` is `no: ...` (the app went back to the project's folder).
