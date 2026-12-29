# A word in front of a note hid a secret from the check (repaired for 0.2.141)

**No counted experiment.** There was no plan on `main` before the runs. It repairs a fault in how the guard was used, found by the
reviews before the release of 0.2.141, and was measured by script before and after, on Linux, in made-up homes with made-up secrets.
The guard itself (`secret-guard.sh`) is unchanged.

**The rule:** whatever is put in front of a text or joined to it, the text is also checked as the user wrote it: the lines together and
each alone. It is refused when any form is. So the check only gets stricter.

**Before** is 27f153a4, **after** is the commit this file came with (`count.py`):

| Let through | Before | After |
|---|---|---|
| Codex, "The login for the build is <secret>", topic `vault`, of 150 | 106 | 4 |
| the same, topic `request-id` | 119 | 4 |
| the same, topic `release-notes` | 106 | 4 |
| the same, topic `gw` (says nothing to the guard) | 4 | 4 |
| Codex, a first line and a password on the second, of 270 pairs | 40 | 30 |
| the reply "Already saved" to the first line, of 270 | 270 | 30 |
| history and log after `note --remove`, of 270 | 40 | 30 |
| `old-notes copy`, of 270 | 40 | 30 |
| offered by `import` under a heading such as "1Password", of 54 | 18 | 6 |

The rest is what the guard doesn't see in any form: the 30 and the 6 are all "db login: admin / <value>", which it also passes alone.

**Harmless text held back:** none newly. Of 120 harmless notes 120 still go to Codex under each topic. Of 240 harmless pairs of lines 234
go to Codex, to the history and into a copy, and 234 are offered by `import`, as before. The reply shows 234 instead of 240.

**Time** (`speed.py`, median of 12, Linux): Codex's start with 20, 60 and 200 notes 43, 57 and 127 ms before, 172, 388 and 566 after; only
notes that still fit into the message are checked. An import list of 60 lines 311 and 436 ms. A save is unchanged.

**The simplest alternative** was one check of all notes in both forms at once. It still sent 72 of 150 under `vault`, since one note hides the
next one with the same words. So each is judged alone.

**Also repaired:** `undo` took a note that goes on in a second line for the saved note when both have the same first line.

**Not tested:** a session with a model, a real Codex or Copilot. **Stays open:** the joint checks of `sessions`, `told` and the agent's own
memory on the notes page, whose text stays on the computer.
