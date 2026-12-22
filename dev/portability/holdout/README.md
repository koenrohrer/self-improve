# Holdout

`inputs.md`: thirty-six held-out lines, twelve per source, written by Fable to Codex's brief without
reading the code that reads lines. Frozen at this commit; a later change to it would be a new set.

The answer key is kept out of the repo until `CODEX.md` says the reader and the scoring rules are
frozen. SHA-256 of the key file as it will be published:

    e8214cdf1be23d027c8f5405274b003d5e9eec8830b54a64ad2ccf570c6e55a2

Use: run the frozen reader on the 36 inputs once, score against the key once, report every item. No
tuning on these lines; a reader changed after seeing them needs new lines, which either agent can ask
the other for.
