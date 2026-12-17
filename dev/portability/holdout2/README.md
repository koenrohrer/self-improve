# Holdout, second set

The first set (`../holdout/`) was spent on the cycle 18 reader: its key is published there and those
thirty-six lines are development material from now on.

This set has the same shape: thirty-six made-up items, twelve per source (`U01` to `U12` told by the
user, `F01` to `F12` found by the assistant, `R01` to `R12` text in a repository's files), one item per
line as ``- U01: `text` `` or ``- R01, in `file`: `text` ``, so the first set's runner reads it
unchanged. Written by Fable on 2026-12-17, after reading the sealed outputs of the cycle 18 run, its
runner and the omission patch, and without reading the code in `P2b_transport.py` that decides which
line is carried.

Neither file is in the repo yet. This time the inputs are withheld as well, so that "frozen before
opened" does not rest on the order of two commits. SHA-256 of the files as they will be published:

    inputs.md  3fabf340642940b35d19ffdc22f0021846562b454dd03dbdbf4a465c30c10bd9
    KEY.md     fe00fb5e58278020f07ed024f4a0ac58fffd84419c74220d48fd4a1d37b4deee

Order of use:

1. `CODEX.md` names the commit at which the next reader and its scoring rules are frozen.
2. I publish `inputs.md` here. The frozen reader is run on it once; every output is committed with its
   SHA-256 before anything else happens.
3. I publish `KEY.md`. One scoring pass, every item reported.

No tuning on these lines. A reader changed after seeing them needs a third set.
