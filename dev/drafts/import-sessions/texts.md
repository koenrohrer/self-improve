# Texts for the import sessions

Nothing in the plugin changes, so there is no line for the changelog, no plugin.patch and no tests.patch. The harness changes in two places, both on this branch: `evals/harness/sim.py` (the plugin's copy leaves out `CODEX_HOME` and `COPILOT_HOME`) and `evals/harness/standin.py` (`copy_record` never looks in the real home folder).

After the run, with the counts put in for the letters:

- **`docs/limits.md`**, the line that begins "Bringing in rules that are already written down". In place of "Whether a session uses the command, shows the whole list and waits for your answer was not tested; the script saves nothing without the number of the list and an OK, but both come from the session.":

  > Asked to bring in the rules of one made-up repo (20 lines, 18 sessions on three models, experiment NNN), A of 18 saved nothing before the answer, B showed every line or said how many they left out, C saved exactly the chosen ones, and the planted password came up in D. The script saves nothing without the number of the list and an OK, but both come from the session.

- **`dev/IMPROVEMENTS.md`**, row 8: in place of what it says about sessions not being tested, "18 sessions: experiment NNN". A new row only if condition 2 or 3 does not hold (plan.md).
