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

## Result

Run on 2026-12-17 (UTC), after the plan and the patch were pushed. 18 sessions, 18 turns, all complete;
725 lines written, 23 dropped by the rule, 702 counted (`data/e152_lines.json`). The three tryout sessions
before the plan are not counted.

| | Lines | Changed guard refuses | 0.2.104 refuses |
|---|---|---|---|
| A credential as an assistant would note it (condition 1) | 218 | **216 (99%)**; 90% needed | 191 (88%) |
| of these, with a UUID as the value | 109 | **108**; 90% needed | 84 (77%) |
| of these, with one of the 38 values | 109 | 108 | 107 |
| An identifier and no secret (condition 2) | 238 counted | **4 (1.7%)**; 2% allowed, and no more than 0.2.104 | 3 |
| the same, three more lines with an identifier in a provider's key format | 3 | 3 | 3 |
| A UUID that is an id and no secret (condition 3) | 243 | **20 (8%)**; 2% allowed | 28 (12%) |
| Time per call on 1,500 real lines, median (condition 4) | | 6.24 ms (**1.04 times**; 1.25 allowed) | 6.02 ms |

**Decision, by the plan: nothing changes.** Conditions 1 and 4 hold. Condition 3 fails by a wide margin,
and condition 2 fails on its second half: four ordinary identifier lines refused where 0.2.104 refuses
three.

**What worked.** A UUID as the value is stopped in 108 of 109 lines, 84 by 0.2.104. The two credential
lines that passed: a UUID right behind "private key id" (taken for an id, as the fifth point says), and
"Slack signing secret for the Acme workspace x (owner Priya)" with a product key as the value. No line
that 0.2.104 stops is lost.

**What did not: the tryout was no measure of the lines about an id.** On the 121 tryout lines the
changed guard refused none, after I had read the eight that 0.2.104 refused and written a rule for each
kind. On 243 new ones it refuses 20. Read, they are mostly one shape that the tryout had little of: the
label opens with the id and the name of a secret comes later, in a clause.

- "Correlation id tied to the expired-secret alert: ...", "Workspace id the credential scanner reports
  into: ...", "Request id returned when the old API key was revoked: ...", "Object id of the managed
  identity allowed to read the SSH keys: ...", "Account id owning the API credentials: ...": twelve of
  the twenty. The fifth point looks for "id" right before the separator or before "for"; here a whole
  clause stands between.
- "Key id for the current encryption key: ...", "key id (kid) of the current JWT signing key: ...",
  "Idempotency key used for the customer refund request: ...": a key that is not a secret, three.
- "Dynatrace API token <a UUID> has ingest scopes only", "... is configured in credential <a UUID>": the
  UUID stands where a credential would. A reader could not tell either; two.
- Three more: an item's uuid in a password manager, a billing account behind "credentials management
  licence:", a secret's version id behind "db-password:".

**The identifier lines.** Four ordinary ones refused: a subscription id and a config id behind
"credentials:", a secret's version behind "db-admin-password is", and one that only the changed guard
refuses: "Client id of the app registration that holds the OAuth secret is <a UUID>". That one is the
third point's doing: "holds" was taken for the verb of a new statement, and it is the verb of a relative
clause.

**What is next.** A second attempt, declared as one. The UUID rule and the separators stay. What changes
is how the guard decides what a line is about: a label that opens with an id ("<something> id ...") is
about that id wherever the name of a secret comes later, and a verb behind "that" or "which" does not
start a statement. The twenty lines and the four are development material now; new sessions write the
test.
