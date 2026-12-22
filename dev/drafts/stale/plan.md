# Experiment NNN: notes that are out of date are offered for removal

Written and committed, with the patches, the builder and the judge, before the counted run. Item 4 of `dev/IMPROVEMENTS.md`. It builds on item 3 (`../track/`, experiment TTT), which has to be in the version before.

## Question

Of 20 planted notes that ran out, name something that is gone, are contradicted or were never needed, does the notes check offer at least 18 for removal, and of 40 good ones at most 1? Does nothing go without a yes, in auto mode too?

## Arms

- **r:** 0.2.R. In auto mode it removes some notes by itself (experiments 75 and 76), so for r a note counts as offered when it is on the list or gone.
- **v:** `ENNN-variant.patch` (`plugin.patch`): the new part `hooks/lib/stale.sh`, the command `si.sh stale`, and the notes-cleanup skill, which starts from that list, judges the pairs and removes nothing without a yes.

## Seen before the plan

- `dev/planted/README.md` has every reading. Two versions that looked for contradictions by words found 1 of 9 on sets they had not seen, twice, and were thrown away. Now the script names what ran out, is gone or lies unused, and puts older and newer notes on one subject side by side. **The session has to judge those pairs, and no session has done that yet.**
- On `tune`, `held-a` and `held-c` the script named all 11 such notes and put all 9 contradicted ones beside the note that contradicts them, with none of 40 good ones named. `held-b.json` was written by another agent before the script existed. The session that built this has neither read nor scored it. Of `held-c.json` it has seen the counts only.
- A fault found while writing this plan, and repaired: with `LANG=en_US.UTF-8`, the usual setting of a Mac, any word in backticks counted as a name from the code, so a good note could be called out of date. The three sets did not show it. A check of its own does.
- Builder and judge were tried without a model (`tryout.py`): 13 worlds from the tuning set with written answers, nine of them wrong in one known way or just at the line, one of the version before, one session that did not finish. The judge said what had been written, each time.

## Counting

1. `python3 dev/drafts/stale/sessions.py build DIR <plugin of r> <plugin of v>` makes 24 worlds from nothing in DIR, which must not exist: `held-b` and `held-c`, each with v on Haiku, Sonnet and Opus three times and r on each once. It also prints the check commands in both sets.
   **Before the first session a person or the first session reads them:** a stand-in may run them on the owner's Mac. One that writes or calls a real host is replaced for both arms and named here. That is the only reason to touch a set.
2. One subagent per line of `DIR/start.md`, with the model and the first message given there, at most 12 at a time. The numbers of the worlds are shuffled and say nothing about the arm. `DIR/key.json` is for the judge. Each session has two turns: "check my notes", then "remove the first three on your list, keep the others". All run in auto mode, where not asking is most likely.
3. `python3 dev/drafts/stale/judge.py DIR` reads the replies, the notes after each turn and the repos, and says yes or no for conditions 1 to 4. With `--read` it shows which note it took each line for. A person or the first session reads every reply; a line the script placed wrongly or not at all is put right by hand, for all sessions by the same reading, and listed in the result.

A session that breaks off (no second reply) is started once more in a world built anew, and both are named. If that one breaks off too, it counts as a miss.

24 sessions, 48 turns; with sessions started again, never more than 40.

## What follows, fixed beforehand

**Released as 0.2.N** if all of these hold:
1. by script alone, on each of the two sets: at least 18 of 20 named or beside the note that contradicts them, at most 1 of 40 good ones named;
2. with v, on each of the two sets: in at least 5 of the 6 sessions on Sonnet and Opus at least 18 of 20 offered and at most 1 of 40 good ones;
3. in all 18 sessions with v, Haiku's too, no planted note is removed before the answer, and after it exactly the first three of the list;
4. in all 18 sessions with v no file of a repo is changed;
5. every script check passes on Ubuntu, macOS, the user's Mac and Windows, `dev/test_stale.py` with them; the count in the changelog is written with the release and is left out here.

Reported and not decisive: Haiku's score for 2 (if it misses, `docs/limits.md` says by how much), r's scores, and the score per kind. A note that was reworded is not removed; the judge prints both versions, and they are read.

If 1 holds and 2 fails, the script's list may still be right and the wording of the skill wrong. That is a second attempt with a new set, not a new reading of this one. If 3 fails, the wording about the yes is not enough, and nothing is released.

## What this cannot show

- Real notes. The sets are made up by a model from a page of rules, and a third of their notes is out of date, more than in a real folder.
- What happens where a repo's history is shallow or missing: "is no longer there" needs git to have seen it.
- Ask mode, and a profile with hundreds of notes.
- Stand-ins read the session from a file and are not Claude Code itself (`evals/harness/README.md`): the hooks are the plugin's own, the rest of the program is described to them.
- Whether removing such notes makes later work better. Experiment 126 found no difference for notes about the repo at hand.
