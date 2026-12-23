# How to judge a run

`probe.py <r> <v>` prints one line per arm and language, `<arm> | language <name> | <N> places, cut in <K>`, and under it each place with the last bytes that were cut there. It ends with 1 as soon as r is cut, which is expected on Windows. The probe has no seed: it tries every last byte, so a second run says the same.

| Condition | Where | What |
|---|---|---|
| 1 | v, every system, all four languages | `29 places, cut in 0` |
| 2 | r on Windows, languages `none` and `C` | cut in at least one place, and in each of them only `A0`; else the run did not meet the fault and says nothing |
| 3 | r on Ubuntu 26.04, Ubuntu 24.04 and macOS, all languages | cut in 0: the fault belongs to Windows, as the texts say |
| 3 | r on Windows, `C.UTF-8` and `en_US.UTF-8` | cut in `import list: heading` and nowhere else: `import` sets the plain language itself |
| 4 | the check runs on the commit | every job but `docs` passes, `docs` fails on nothing but the check count |
