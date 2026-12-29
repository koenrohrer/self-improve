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

**Time of Codex's start** (`speed.py` on GitHub's machines, 2026-12-29, medians of 8, ms; "slow" is the first form, a632d543, in which every
text was judged alone):

| Notes | Linux before / slow / now | Mac, bash 3.2 | Windows, Git Bash |
|---|---|---|---|
| 20 | 24 / 90 / 58 | 34 / 208 / 127 | 301 / 304 / 214 |
| 60 | 32 / 221 / 132 | 45 / 536 / 295 | 325 / 626 / 348 |
| 60, every third with a second line | 35 / 312 / 194 | 50 / 747 / 441 | 341 / 862 / 464 |
| 200 | 71 / 320 / 217 | 106 / 765 / 486 | 431 / 839 / 509 |

An import list of 60 lines: 147 to 140, 306 to 312, 630 to 585. A save is unchanged. All of it runs in one process and only on notes that
still fit into the message.

**Why the faster form lets nothing more through:** the guard reads the words around a value only in a text that holds one of about a dozen
words ("pass", "token", "key" ...; `word=1` in `find_secret`). Texts without one, in plain ASCII, without `\`, `<` and `{` and of at most 500
characters, are judged together; when that is refused, each alone. All others are judged alone in each form. A check in `dev/test_si.py`
compares the two lists of words. `same.py` gave both forms 48,000 mixed texts on Linux and the same 4,000 on GitHub's Linux, Mac and
Windows: the same verdict on every one (of the 48,000, 11,247 were refused, and 1,061 of these had been judged together).

**The simplest alternative** was one check of all notes in both forms at once. It still sent 72 of 150 under `vault`, since one note hides the
next one with the same words. So each is judged alone.

**A gap found by the second judging, and closed.** With a second line behind it, a note's first line was no longer judged together with
its topic alone. Under a topic such as `keys` that topic can be what names the secret. Of 8,400 made-up notes, four in five with a second
line, 11 that 0.2.140 held back went out (3 held a made-up secret of the set). Now that form is asked too: 0 newly sent in the same 8,400, in 8,400
others and in 4,800 with fewer second lines (made on a Mac, bash 3.2, against 0.2.140 and 27f153a4). It costs time only for notes with a second line: 60 notes, every
third with one, start a Codex session in 271 ms on that Mac, 238 before this and 48 with 0.2.140.

**Also repaired:** `undo` took a note that goes on in a second line for the saved note when both have the same first line.

**Not tested:** a session with a model, a real Codex or Copilot. **Stays open:** the joint checks of `sessions`, `told` and the agent's own
memory on the notes page, whose text stays on the computer.
