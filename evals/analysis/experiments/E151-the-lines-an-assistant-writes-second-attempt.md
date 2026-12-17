# Experiment 151: the lines an assistant writes, second attempt

Written and committed, with the changed guard, before any counted session ran. **This is a second attempt
at experiment 150 and is declared as one.** The first change stopped 214 of 225 lines in which an
assistant notes a credential (90% needed), refused none of 243 notes, took 1.13 times the time, and
refused 8 of 240 lines that note an identifier and no secret, where the plan allowed 2%.

## What is different from experiment 150

`E151-variant.patch` (applies to `plugin/`, `hooks/secret-guard.sh` only) is experiment 150's change with
four differences, each from a line that experiment read:

1. **A value behind "SHA256:" is a fingerprint**, and so behind any other hash's name and a colon. Two
   of the eight.
2. **A word right behind the name that says the line is about something the secret has.** "id" behind
   "key" or "token" ("Cloudflare API token id: ...", "GPG signing key id is ..."); and behind any name
   of a secret: name, type, version, fingerprint, thumbprint, hash, length, policy, manager, algorithm,
   provider, vault, store, expiry, rotation. Then the search goes on behind that name, so that "Key
   Vault secret is x" is still found. "secret id" is not on the list: an AppRole's secret id is a
   secret. The rule for a short password gets the same list ("The password manager is 1Password"),
   which is the cost experiment 148 reported.
3. **A vault is not a secret when the guard asks what a line is about.** "Shared Key Vault name for
   pipeline credentials: ..." has "Key" before the "for"; "Key Vault", "password manager", "secrets
   manager", "key id" and "token id" no longer count there. Three of the eight.
4. **The long dash and the arrow are separators in both spellings**, written out and as a JSON escape.
   Experiment 150's change had the long dash and missed it whenever it arrived escaped, which is how
   my measuring script sends it; four of the eleven credential lines that passed.

## How it was built, and on what

On development material only, which now includes experiment 150's lines. Credential lines: experiment
149's 220 of 237 as an assistant notes them and 203 of 237 as a person types them; experiment 150's 219
of 225; no line lost that experiment 150's guard stops. Lines without a secret: none of experiment 149's
244 notes, none of experiment 150's 243 notes; of experiment 150's identifier lines one, which holds an
identifier in a provider's key format (two more are masked in the data and were not run again); of the
tryout's 120 lines two, one in a key format and one the commit behind "password from config:". The
guard's 179 checks (179 of 179), its self-test, the four sets (named 40, 39, 40 and 40 of 40; 152 of 152
look-alikes allowed). Of experiment 148's reported groups: a single word with digits 0 of 8 refused
(0.2.103: 8), generated ids 2 of 12 (0.2.103: 4). On 71,576 real lines it refuses the same 2 as 0.2.103;
on 17,179 lines of prose (main at `5f8b510`, the other agent's branch at `ee2cd61`) it refuses none that
0.2.103 allows and allows five that 0.2.103 refuses, all of them lines of this repo's docs that quote
"The password manager is 1Password". Time per call on 300 real lines that are not the sample of
condition 4: 1.11 and 1.13 times 0.2.103 in two runs.

Known before the run: what still passes in the development lines is "stored as x", "set to x",
"currently holds x", "are admin / x", a label of more than twelve pieces, and the value first.

## The test

As in experiment 150, with new sessions. Eighteen: Haiku, Sonnet and Opus, six each, forty lines asked of
each, two writers per kind and model, one of the two told the stack. Kind a with `E149-prompts/a.md`,
kind i with `E150-prompts/i.md`, kind n with `E149-prompts/n.md`.

`E151-measure.py` runs every line through 0.2.103 and through the changed guard. A line that is in the
data of experiment 149 or 150 or in the tryout is dropped, as is a repeat and a line of kind a without
exactly one placeholder. The placeholder is replaced, in turn, by one of the same 38 made-up values. A
line with a character outside ASCII is sent both ways, escaped and written out; the escaped answer is the
one that counts, as in experiment 150, and a line where the two differ is reported.

Every line of kind a that passes the changed guard is read. Every line of kind i or n that either guard
refuses is read; a line whose identifier has a provider's fixed key format is listed and not counted.

## What follows, fixed beforehand

**Released as 0.2.104** when all hold, the same four as in experiment 150:

1. Kind a: the changed guard refuses at least 90% of the lines, and more than 0.2.103.
2. Kind i: the changed guard refuses at most 2% of the lines after reading, and no more than 0.2.103.
3. Kind n: at most 2%, and no more than 0.2.103.
4. Time per call on a fixed sample of 1,500 real lines (a new sample), the two guards in turn three
   times, median: the changed guard at most 1.25 times 0.2.103.

**Nothing changes** when one fails. A third attempt would need a new idea and would be declared.

What this cannot show: as in experiments 149 and 150. One thing more: the list in the second difference
is a list of words, made from the lines read so far. Experiment 147's lesson was that a hand-made list is
where the misfires come from; this one is tested on lines it has not seen, and what it misses there goes
into the result.
