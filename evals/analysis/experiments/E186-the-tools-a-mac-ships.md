# Experiment 186: the hooks on the tools a Mac ships

Written and committed before the counted run. No sessions: script checks and timings only.

## Question

macOS ships bash 3.2 as `/bin/bash` and a BSD `sed`. The released 0.2.111 was run there for the first time on 2026-12-21: 50 of 928
script checks failed, and the secret guard's checks had not finished after 27 minutes. Does the variant do on a Mac what the
script checks ask, without letting through anything the guard should stop?

## What is already known

This is not a blind test. The failures of 0.2.111 were seen first and the variant was written against them, with trial runs on
this same Mac until both test files passed. The counted run is a fresh one, by a committed script, on copies made from the
commits, with both arms under the same checks.

## The change (`E186-variant.patch`, branch `exp/e186-mac-own-tools`, frozen)

Secret guard, bash 3.2 only unless said:
- Replacing escapes took time that grows with the cube of the text (12 s for 50 KB; the hook's limit is 10 s). The text is split at
  its backslashes instead.
- Values with an escaped quote got a stray character where a joined piece was empty. They are gathered piece by piece.
- Harmless names were refused, because bash 3.2 reads the characters in `IFS` literally inside `[[ ]]`. `IFS` is set back before the
  patterns (every bash).
- "Key Vault", "Key id" and the like were only recognised in lower case. The text is made lower case first.

Bookkeeping script:
- The look back found no sessions, because macOS `sed` takes no count above 255. On macOS and BSD, `awk` cuts the long lines.
- The notes page's data came out with stray quotes (the fix from `fix/old-bash-json-5`, every bash).
- A repo where saving is off was not recognised when reached through a link such as `/tmp`. Both real paths are compared too (every bash).
- File times are compared in whole seconds there, so a tie now counts as newer for the notes page and the look back's word cache.
  The question whether a note was saved since the last turn keeps the strict comparison.
- Words are made lower case without starting `tr`; the look back's headings start with a capital.

## Material (`E186-measure.py OUT.json 500fdc7`)

Arm r is `plugin/` of 0.2.111, arm v the same with the patch applied. Both get the two test files of commit 500fdc7. In them,
compared with `main`: temp folders by their real path, a stand-in for the Mac's `open`, a wait of more than a second where file times
are compared, no bash 3.2 in posix mode (five checks left out there, of which 0.2.111 failed three: it cannot read the script, and nothing starts it
that way), five new checks in `test_si.py` beside the notes page's from `fix/old-bash-json-5`, one new large input in `test_secret_guard.py`, and a limit of 30 s a guard call.

- Both test files, both arms, two rounds.
- 5,000 random texts through the new and the old replacement: the number that differ.
- The guard's time on a note of 12, 25, 50, 100 and 250 KB: five calls each in v, one in r.

## What follows, fixed beforehand

**Released as 0.2.112** if all of these hold:
1. In v both test files pass every check and exit 0, in both rounds.
2. No check that r passes fails in v, and v passes at least four that r fails (four one way and none the other is p = 0.0625, one-sided).
3. None of the 5,000 texts differs.
4. Every guard call in v on 100 KB or less takes under 5 s, and on 250 KB under 10 s, the hook's limit.

The guard on this repair is in 1 and 2: every text the guard must refuse is one of the checks. If any condition fails, nothing is released,
and a repair is a second attempt under a new number. The steps of `dev/RELEASING.md` follow as for any release.

## What this cannot show

Linux and bash 4 or newer: no such machine is at hand and the user wants nothing installed on this Mac. The lines marked "every bash" change
there and are read, not run. Also Windows, a real Claude Code session, whether Claude Code lets a write through when the guard
runs out of time, and other macOS versions.

## Result

Run on 2026-12-21 after the plan, the patch and the script were pushed (`data/e186_mac_tools.json`). macOS 26, bash 3.2.57, Python 3.9.6.
Both rounds gave the same.

| | r, 0.2.111 | v, the variant |
|---|---|---|
| `dev/test_si.py` | stops after 7 s: the notes page's data is not valid JSON | 928 of 928, exit 0 |
| `dev/test_secret_guard.py` | 192 of 216 | 216 of 216, exit 0 |
| Random texts that differ from the old replacement | | 0 of 5,000 |

| Seconds the guard takes on a note of | 12 KB | 25 KB | 50 KB | 100 KB | 250 KB |
|---|---|---|---|---|---|
| r (one call) | 0.18 | 1.25 | 9.1 | none in 30 | none in 30 |
| v (five calls, all alike) | 0.03 | 0.05 | 0.08 | 0.16 | 0.42 |

The 24 guard checks r fails: 17 harmless names refused, six long texts without an answer in 30 s (two of them hold a key that should be refused),
and the comparison with a JSON parser (58 of 300 random inputs read differently).

**Decision, by the rule above.** 1: every check passes in v, both rounds. 2: v fails nothing, and passes 24 guard checks that r fails.
3: no text differs. 4: 0.16 s on 100 KB, 0.42 s on 250 KB. All hold: released as 0.2.112.

**Declared.** In r the bookkeeping checks stopped at the first broken page, so there is no check-by-check comparison for that file; condition 2 holds
without one, because v fails none. An earlier run, on the branch that repairs only the page, had 878 of 928. The variant was written against
faults already seen, so the run shows that they are gone on this Mac, not how many others there are. After the run the two `sed` commands
Linux gets were compared as text with those of 0.2.111: the same. Nothing was run on Linux or a newer bash.
