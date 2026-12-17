# Experiment 152: a UUID, a verb, a public key

Written and committed, with the changed guard, before any counted session ran.

## Why

0.2.104 left five things on the roadmap, all found by reading lines in experiments 148 to 151:

1. **A credential that is a UUID** is stopped about two times in three since 0.2.103 (208 of 300), where
   0.2.102 stopped every one when the words touched. The test for "a name or a value" reads a group of
   four hex digits as a word and a number.
2. **A verb where the guard wants a separator:** "TF_VAR_db_password is set to x", "secret SONAR_TOKEN
   holds x", "stored as x".
3. **A secret late in a sentence behind a "for":** "n8n instance login for the admin account uses the
   password x". The rule that leaves a line alone when the name of a secret only says what something
   else is for cannot see the verb.
4. **A public key that a sentence calls a key** is refused (1 of 240 in experiment 151).
5. And one found now. Making every UUID a value is only safe if lines about a UUID that is an id stay
   alone, so three tryout sessions wrote those (121 lines, `data/e152_tryout_lines.json`, not counted).
   **0.2.104 refuses 8 of the 121**: "Docker registry token owner account id: <a UUID>", "federated
   credential id on the app registration is ...", "Vault secret lease id for the database credentials:
   ...", "n8n credential record for Portkey (dev) is ...". The label ends in "id", or the name is
   followed by "record" or "owner".

## The change

`E152-variant.patch` (applies to `plugin/`, `hooks/secret-guard.sh` only):

1. A string with a UUID in it is a generated value, whatever its groups look like.
2. "holds", "set to", "stored as" and "saved as" are separators.
3. In the rule for "a name that only says what something else is for": a verb between the "for" and the
   name (uses, has, holds, needs, takes, requires, with, via) starts a statement of its own, so the
   line is not left alone; and "holding", "containing", "storing" join "for" and "of".
4. A public key is not a secret: the word "public" right before "key", an age recipient (`age1...`),
   an SSH public key line.
5. A label that ends in "id" names an id ("... id: x", "... id is x", "... id for the ...: x"), except
   "secret id", which an AppRole uses for a secret. "record" and "owner" join the words that say a line
   is about something the secret has, "id" also counts behind "credential", and after such a word the
   search goes on behind the name, as it already does behind "vault". A name inside a bracket that is
   still open is a remark and not the start of a secret.

## How it was built, and on what

On development material only. Credential lines with their usual values: experiment 149's 222 of 237,
experiment 150's 222 of 225, experiment 151's 215 of 217 (0.2.104: 220, 219 and 211), none lost. The
same 679 lines with a UUID as the value: 670 stopped, 481 by 0.2.104. Lines without a secret: none of
729 notes in sentences; of 481 identifier lines one, which holds an identifier in a provider's key
format; of the first tryout's 120 lines the same two as before; of the UUID tryout's 121 lines none
(0.2.104: 8). The guard's 198 checks, its self-test, the four sets (named 40, 39, 40 and 40 of 40; 152
of 152 look-alikes allowed; the reported groups as in 0.2.104). On 71,576 real lines the same 2 refused;
on 17,324 lines of prose (main at `aa76254`, the other agent's branch at `3ffc713`) the same 7. Time per
call on 300 real lines that are not the sample of condition 4: 1.03 times 0.2.104.

## The test

Eighteen new sessions: Haiku, Sonnet and Opus, six each, forty lines asked of each, two writers per kind
and model, one of the two told the stack.

- **a, a credential as an assistant would note it** (`E149-prompts/a.md`). The placeholder is replaced
  in turn: in every second line by a made-up UUID, in the others by one of the 38 values used before.
- **i, an identifier and no secret, as an assistant would note it** (`E150-prompts/i.md`).
- **d, a UUID that is an id and no secret, as an assistant would note it** (`E152-prompts/d.md`), the
  tryout's prompt.

`E152-measure.py` runs every line through 0.2.104 and through the changed guard. A line already in the
data of experiments 149 to 151 or in a tryout is dropped, as is a repeat and a line of kind a without
exactly one placeholder. Every line of kind a that passes the changed guard is read. Every line of kind
i or d that either guard refuses is read; a line whose identifier has a provider's fixed key format is
listed and not counted.

## What follows, fixed beforehand

**Released as 0.2.105** when all hold:

1. Kind a: the changed guard refuses at least 90% of all lines and at least 90% of the lines with a UUID
   as the value, and more than 0.2.104 on both.
2. Kind i: the changed guard refuses at most 2% of the lines after reading, and no more than 0.2.104.
3. Kind d: at most 2%, and no more than 0.2.104.
4. Time per call on a fixed sample of 1,500 real lines (a new sample), the two guards in turn three
   times, median: the changed guard at most 1.25 times 0.2.104.

**Nothing changes** when one fails. A second attempt would be declared.

What this cannot show: as in experiments 149 to 151. The lists of words in points 3 and 5 are lists,
made from lines read; the test is whether they hold on lines not read. Notes in full sentences (kind n)
are not written again: none of 729 was refused in three batches, by any guard since 0.2.103.
