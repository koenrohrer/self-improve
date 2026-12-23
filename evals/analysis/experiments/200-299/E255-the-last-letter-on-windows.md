# Experiment 255: the last letter of a note on Windows

**Counted:** r is `8c7e5b61`, v is `ed25fac2` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/lastbyte/` are paths there; the same files lie here in `E255-set/`, and what changes from r to v in `E255-variant.patch`. Counted side by side with the other changes of 0.2.133.

Written with the variant patch and the probe, before the counted run. Item 44 of `dev/IMPROVEMENTS.md`.

## Question

A note that ended in "נ" lost its last byte in the change log on Windows. Where else does that happen, with which bytes, and is it gone with the repair, on all four systems?

## Arms

- **r:** the plugin of commit 8c7e5b61 on `side/stack-133`, which holds one commit per change of 0.2.133 on top of 0.2.132. **v:** the commit behind it, ed25fac2: one constant in `si.sh`, `INK`, which names the blanks one by one, and eight patterns that use it in place of `[^[:space:]]`: a setting (`si.sh`), `no_save` (`si.sh`, `lib/status.sh`, `lib/switches.sh`), a note without its mark (`lib/note.sh`), ask mode's look for a told line (`lib/own.sh`), a heading with closing `#` (`lib/import.sh`), a command as try-skill compares it (`lib/try.sh`).

## Seen before the plan

- **The cause.** With no language set, or with `C`, the `=~` of Git Bash (bash 5.3) goes byte by byte and takes A0 for a space. `[^[:space:]]` then cannot be the last byte of "à" (C3 A0) or "נ" (D7 A0), and the letter is cut in half. Of the bytes 80 to BF it is A0 alone. The trims without `=~` (`${x%...}`) are right, and so are Ubuntu, macOS (bash 3.2) and Windows with a UTF-8 language.
- **It is more than the log.** r was cut in 20 of 29 places on Windows: also in the answers, the list of changes, the notes page's log, a repo switched off whose folder ends in such a letter (**notes were saved there all the same**, and it could not be switched on again), and a sync folder with such a name, which was not found. The note itself was right everywhere.
- With a UTF-8 language on Windows one place was left, the heading in the import list, because `import` sets the plain language itself.
- Trials of the probe on GitHub: runs 51193809014 (r, 26 places) and 51196218645 (r and v, 29 places). v was cut nowhere. The new checks in `dev/test_si.py` gave 0 of 5 on r and 5 of 5 on v on Windows; on Ubuntu and macOS only the one that reads the scripts fails on r.
- **Setting a UTF-8 language for the whole script was not chosen:** several parts set the plain language on purpose, for speed, and would still be cut.
- Trial of the counted run on the commits above (run 51228316915): all four conditions hold. v was cut nowhere in 16 settings of system and language, r in 20 of 29 places on Windows with no language.

## Counting

`E255-probe.py <r> <v>` once on Windows Server 2025, Ubuntu 26.04, Ubuntu 24.04 and macOS 15. No seed: it tries every last byte from 80 to BF behind four kinds of letters (256 notes) through saving, the log, the history and undo, and nine letters, five of them ending in A0, through the places that take one note at a time. Each in four settings: no language, `C`, `C.UTF-8`, `en_US.UTF-8`. On Windows one job per setting (`ONLY=none` and so on), 5 to 7 minutes each. The jobs are in `run.yml`; `judge.py` applies the conditions.

## What follows, fixed beforehand

Released in 0.2.133 if all of these hold in every run:

1. v is cut in none of the 29 places, in every language on every system.
2. r on Windows without a language is cut, at A0 only. Else the run did not meet the fault and says nothing.
3. r on the other systems is cut nowhere, and on Windows with a UTF-8 language only in the import list's heading.
4. Every job of the check runs passes on the commit; `docs` may fail over the check count alone.

## Not covered

- A word cut in the middle: patterns that read a word up to the next space (`lib/try.sh`, `lib/sessions.sh`) still stop inside a word with such a letter, on Windows only. Nothing is written from them; a step may not be recognised as run.
- **The secret guard** has the same cause and is not changed here: see `texts.md`.
- No session with a model, and no Windows machine but GitHub's.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: yes, v cut in 0 places in 16 settings of system and language
condition 2: yes, r on Windows with no language is cut in 20 of 29 places
condition 3: yes, r on the other systems cut in 0, on Windows with UTF-8 in [1, 1]
condition 4: yes, 46 jobs of the checks workflow, 0 complaints
ALL HOLD
```

**released in 0.2.133**.
