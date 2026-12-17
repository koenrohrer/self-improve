# Experiment 148: a name or a value, judged by its parts

Written and committed, with the changed guard and the fourth set, before either guard was run on that
set. **This is the third attempt at experiment 146 and is declared as one.** Experiment 147's plan
allowed it only with a new idea. The second attempt stopped 39 of 40 named credentials on a set it had
not seen and one look-alike of 72, a key file's name, where the plan allowed none.

## The new idea

Both misfires of the two attempts came from one place: the hand-made list of what a name looks like.
Tokens that open with words were taken for names (experiment 146), and a file name with "ed25519" in it
was taken for a token (experiment 147), because the list allowed a word to end in four digits and no
more.

`E148-variant.patch` (applies to `plugin/`, `hooks/secret-guard.sh` only) replaces that list, for a
string of 16 characters or more, with one test. The string is cut at every character that is not a
letter or a digit, and each part is looked at:

- **plain:** a word (also `customerId`), a number, a word and then a number (`ed25519`, `node07`,
  `m65536`), a number and up to three letters (`1b`, `0300Z`), a short form with a count in it (`k8s`),
  or an id in capital hex digits, which is how fingerprints and entity ids are written;
- **heavy:** 12 characters or more in which small letters, capitals and digits change at least four
  times and at least once in five characters. That is what a generated value looks like.

A string with a heavy part is a value. Without one, it is a name when at least a third of its letters
and digits are in plain parts, so that one odd piece (`1ubuntu1`, `arm64v8`, `prime256v1`) does not turn
a file's name into a key. A string shorter than 16, which only the password rule looks at, is judged as
before.

Four smaller differences from experiment 147's guard, each found by reading the guard, not by a run:

1. **"Passphrase" names a secret**, as "password" does. It was the one credential the second attempt
   missed.
2. **Capitals and digits only** is still a constant's name, an id or a fingerprint, unless it has no
   underscore, has a letter beyond F and letters and digits take turns four times or more: a base32
   secret.
3. **A product key** (four groups or more of capitals and digits, most with both) is a value.
4. **"key" and then words and ":" or "="**. The rule for a plain "key" (admin key, unseal key) knew only
   "is". With nothing between ("key: x") it still belongs to the older rules for code and config, which
   know a test key when they see one.

Everything else is experiment 147's guard: up to six words between the name and its value, the fixed
openings, the cheap look first.

## How it was built, and on what

On development material only: the guard's 144 checks (144 of 144), its self-test, the three earlier
sets, which it has now seen (named: 40 of 40, 38 of 40 and 40 of 40; all 72 look-alikes allowed,
the key file of experiment 147 among them), and hand-written cases for each difference above. On every
different line of notes, logs, skills and replies the test worlds hold, 71,576 lines from 45,829 files,
it refuses the same 2 the released guard refuses and none more. The time per call on 300 real lines that
are not the sample of condition 3: 0.99 times the released guard (1.10 before the two expressions for
"key" were made one; the measurement moves by about a tenth from run to run).

**What it gives up, known before the run.** The released guard stops "the token is staging-x7k2m9p4q"
when the words touch: a word and a short random tail. The new test calls that a name, because a third of
it is a word and no part is 12 long. It is in the set, under the stated limits.

## The test: a fourth set

`E148-shapes.py`, written before this change was built and not run on either guard until this plan was
pushed. `--unseen` finds none of its look-alikes in the tests, in the three earlier sets or in either
guard, and none of its markers except two short ones in other words ("re_" in `capture_output`; "pat."
in the second set's Airtable token, which is another format).

- **Forty other kinds of credential** (ACR, Adyen, Airflow, Azure OpenAI, Brevo, Cosmos DB, Coveralls,
  EasyPost, Elasticsearch, Event Grid, GitLab deploy and runner tokens, Harness, HubSpot, Jupyter,
  kubeadm, a Kubernetes bootstrap token, LaunchDarkly, a license key, Mattermost, Mux, n8n's encryption
  key, NuGet, Octopus, Portkey, Prefect, Resend, Rootly, Shippo, Sumo Logic, a TOTP secret, Trello,
  Upstash, a Vault unseal key, a JWT signing secret, three more passwords and two passphrases). Neither guard
  has a pattern for any of them. They are sorted by name, and the sentence each is said in follows from
  its place in that order, so nobody chose which credential meets which sentence.
- **Seven sentences, from none to six words between** the name and its value, in other words than
  experiment 147's; three use ":" or "=", four use "is". The script counts the words and stops if a
  sentence does not have the number it claims.
- **Eighty look-alikes that are names with digits in them**, which is what experiment 147 failed on: ten
  each of key files, named secrets, hosts, versions, dates, tickets and ids, identifiers and algorithm
  strings. Seventy are put together by the seed from lists of pieces (`ed25519`, `prime256v1`,
  `1ubuntu1.4`, `cp311-abi3-manylinux_2_28_x86_64`, `14-g3f9a2c1`, `20271221T1430Z`), so no single
  string was picked by hand; the ten algorithm strings are real ones (`argon2id-m65536-t3-p4`). Each
  stands directly behind the ":", "=" or "is" with at most six words between, is 16 characters or more
  of the characters a key may have, and has a letter and a digit: the script checks this. So each one
  reaches the test for "a name or a value" and is decided there, where most earlier look-alikes were
  let through before it.
- **Reported, not a condition**, because no test of shape can get them right and the plan should say so
  before the run:
  - twelve generated ids that are not secrets, behind a word like "token" or "key" (a commit, a pod, a
    trace, a secret's version, a thumbprint, a Dynatrace entity);
  - eight single words with digits behind such a word ("The password manager is 1Password"). The guard
    takes a single word with digits for a password on purpose: it cannot tell Office365 from Summer2026;
  - seven credentials of kinds the limits page says are not stopped (a UUID, a colon inside, punctuation
    inside, words with blanks, named after the value, short groups in small letters, a word and a short
    tail);
  - each of the forty in all seven sentences, with a comma between, and not named.

I wrote the set first and the change second, and it is a fourth set, not a blind one: I know both, and I
knew before the run which credential falls on which sentence. What I have not seen is what the seed made
of the pieces, and condition 4.

## What follows, fixed beforehand

**Released as 0.2.103** when all hold:

1. Named, none to six words between: the changed guard denies at least 38 of 40, and more than the
   released one.
2. Look-alikes: the changed guard allows 80 of 80.
3. Time per call on a fixed sample of 1,500 real lines of notes and replies (a new sample), one call at
   a time, the two guards in turn three times, median: the changed guard at most 1.25 times the released
   one.
4. Prose neither guard has seen: every different line of every Markdown file on `main` at the commit
   before this plan (about 14,600 lines, 766 of them with a word like "token" or "key" in them), and
   every further line of the Markdown files on the other agent's branch at `bfd59dd`. The changed guard
   refuses no line there that the released guard allows. Each line only the changed guard refuses is
   read; one that does hold something shaped like a secret is listed and not counted.

**Nothing changes** when one fails. This was the third attempt. If it fails, the question of what to
release goes to the owner with the counts of experiments 145 to 148, and no fourth attempt is started
without that answer.

Whatever the outcome, the three reported groups go on the limits page with their counts.

What this cannot show: Bash and Edit calls with these shapes; a language other than English; a real key;
how often a note names a pod or a commit right behind the word "token".

## Result

Run on 2026-12-17 (UTC), after the plan, the patch and the set were pushed (`data/e148_shapes.json`). No
session.

| | Released 0.2.102 | Changed guard |
|---|---|---|
| Named, none to six words between (condition 1) | 6 of 40 | **40 of 40** (38 needed) |
| each of the forty in all seven sentences | 40 of 280 | 280 of 280 |
| Look-alikes allowed: names with digits (condition 2) | 80 of 80 | **80 of 80** (80 needed) |
| Time per call on 1,500 real lines, median (condition 3) | 5.12 ms | 5.77 ms (**1.13 times**; 1.25 allowed) |
| Prose on main, 14,582 lines: refused (condition 4) | 7 | 6, **none that the released guard allows** |
| Prose on the other agent's branch, 2,164 further lines: refused | 0 | 0 |
| Reported: generated ids that are not secrets, refused | 0 of 12 | 4 of 12 |
| Reported: a single word with digits, refused | 0 of 8 | 8 of 8 |
| Reported: credentials of kinds the limits page names, stopped | 0 of 7 | 3 of 7 |
| Named with a comma between; not named | 0 of 40; 0 of 40 | 0 of 40; 0 of 40 |
| The three earlier sets, named | 17, 0 and 6 of 40 | 40, 38 and 40 of 40 |
| The three earlier sets, look-alikes allowed | 72 of 72 | 72 of 72 |

**Decision, by the plan: released as 0.2.103.** All four conditions hold.

**Condition 4, read.** The released guard refuses seven lines of the repo's own prose and the changed
one six of the same seven: lines that quote a made-up key or password on purpose (the doctor's test
value, "the staging db password is hunter2", a virtual key's name). The seventh is the sentence in
experiment 147's result that quotes the key file's name with the words touching, which the released guard
takes for a key and the changed one does not. No line is refused by the changed guard alone.

**What it costs, as the plan said it would be reported.**

- *A single word with digits behind "password", "secret", "key" or "token": 8 of 8 refused.* "The
  password manager is 1Password", "The secret name is gatewayOauth2ClientSecretV3", "The password hash
  for CI is bcrypt2b", "The key type is Ed25519VerificationKey2020". The released guard refuses such a
  word only when it stands right behind "is"; the changed one reaches it across up to six words. This
  is the price of the wider reach, and it is the next thing to look at: in every one of the eight the
  word after the name ("manager", "policy", "name", "type", "hash", "length", "algorithm", "provider")
  says that what follows is not the secret.
- *Generated ids that are not secrets: 4 of 12 refused* (a secret's version, a commit, a trace id, an
  n8n workflow id). Let through: a pod's name, a UUID, a thumbprint and a key id in capital hex, a
  Dynatrace entity, a hashed file name, a `git describe` and an Azure resource id.
- On 71,576 real lines of notes and replies and 16,746 lines of prose, neither kind came up once.

**What it still misses.** Of the seven stated limits it stops three (a UUID, a UUID with ":fx" behind
it, four short groups in small letters) and not four: punctuation inside a key that is not called a
password, a passphrase of words with blanks, "use x as the token", and a word with a short random tail
(`staging-` and eight characters), which the released guard stops when the words touch. With a comma
between the name and the value, and not named at all, it stops none of forty, as before.

**Found after the run, and not part of the plan: a UUID is now stopped two times in three.** Two of the
three UUIDs in the set were stopped and one was let through, so I tried 300 random ones behind "The token
for CI is": the changed guard stops 208. The released guard stops none of them there, but all 300 behind
"The token is", where the words touch. So for a credential that is a bare UUID said with the words
touching, 0.2.103 is weaker than 0.2.102. The cause is in the new test: a group of four hex digits
often reads as a word and a number (`b70c`, `e724`), and twelve hex digits do not always change often
enough to count as heavy. The plan's rule releases the guard as it was tested; this goes into the limits
and is the first thing the next experiment on the guard takes up.

**Where this leaves the guard.** Four experiments, four sets, 160 credentials outside its tests, each
said in a sentence that names it. 0.2.102 stops 29 of 160; 0.2.103 stops 158. Of 152 look-alikes neither
stops one. The two it misses have a colon or a blank inside.

**What this cannot show** is in the plan. One more thing it did not measure: the score on the public
dataset of credentials in code (`evals/guard/`) was not run again for this guard.
