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

## Result

Run on 2026-12-17 (UTC), after the plan and the patch were pushed. 18 sessions, 18 turns, all complete;
725 lines written, 25 dropped by the rule (all of kind a: a repeat, a line already in experiment 149 or
150, or the placeholder not exactly once), 701 counted (`data/e151_lines.json`).

| | Lines | Changed guard refuses | 0.2.103 refuses |
|---|---|---|---|
| A credential as an assistant would note it (condition 1) | 217 | **211 (97%)**; 90% needed | 146 (67%) |
| written by Haiku, Sonnet, Opus | 75, 69, 73 | 73, 68, 70 | |
| An identifier and no secret, as an assistant would note it (condition 2) | 240 counted | **1 (0.4%)**; 2% allowed | 17 (7%) |
| the same, two more lines with an identifier in a provider's key format | 2 | 2 | 2 |
| A note about credentials with an identifier and no secret (condition 3) | 242 | **0** | 0 |
| Time per call on 1,500 real lines, median (condition 4) | | 6.14 ms (**1.06 times**; 1.25 allowed) | 5.82 ms |

**Decision, by the plan: released as 0.2.104.** All four conditions hold.

**The one ordinary line the changed guard refuses.** "The SOPS age public key used to encrypt the secrets
files is age1ql3z...": a public key, which the line says. 0.2.103 refuses it too. The guard has no notion
of "public" in a sentence; it goes on the list for the next look.

**The seventeen 0.2.103 refuses, read.** Eight UUIDs behind "credentials:", "secrets:" or "Key Vault
subscription:" ("Azure tenant id for the corp credentials: <a UUID>"), three fingerprints behind
"SHA256:", an ARN, a region, an e-mail address and a domain behind "credentials:", a key id, and the age
key. The changed guard allows sixteen of them. Two
more lines hold an identifier in the format of an AWS access key id; both guards refuse those and they
are not counted.

**The six credential lines that passed, read.**

- Two where the secret comes late in a sentence that begins with something else and a "for": "n8n
  instance login for the admin account uses the password x", "Azure Key Vault access for local Terraform
  runs uses the app registration secret x". This is what the rule for "a name that only says what
  something else is for" costs: it cannot see the verb.
- Two with a verb where the guard wants a separator: "TF_VAR_db_password is set to x", "secret
  SONAR_TOKEN holds x".
- Two with the value first: "Use x as the Slack bot token", "uses the client id plus x as the secret".

No line that 0.2.103 stops passes the changed guard. Two lines had a character outside ASCII; both guards
gave the same answer for either spelling.

**What this leaves.** On lines from three batches of sessions, none written by me, the guard of 0.2.104
stops 211 of 217 (the test), and 219 of 225 and 220 of 237 on the two batches it was built on. The word
list of the second difference met 242 new identifier lines and 217 new credential lines without a miss
that reading could pin on it; that is one batch, from the same three models and the same prompt.

**What this cannot show** is in the plan. Also not run again for this guard: the public dataset of
`evals/guard/`.
