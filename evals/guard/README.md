# The secret guard on a public dataset

The secret guard is the script that refuses to write key-shaped text into notes, skills and logs. Until 0.2.43
it had only been tested on cases we wrote ourselves. This folder scores it on [CredData](https://github.com/Samsung/CredData),
a public set from Samsung (Apache 2.0): files from 337 public GitHub repositories in which people reviewed every
line that might hold a credential and labelled it as one or not. The values are scrambled by the dataset's own
script but keep their shape.

## Method

Each labelled line is shown to the guard the way a note would be, as the text of a write to a notes file. Two numbers
come out:

- **caught**: of the lines that hold a labelled credential, the share the guard refuses;
- **false alarms**: of the lines on which every labelled value is a non-credential, the share the guard refuses.

The repositories were split in two by their id before any work started. The guard was changed while looking only at
the tuning half. The held-out half was scored after the rules were fixed; one further change was made afterwards (a
password given in a sentence may be six characters, not eight), which was not suggested by the held-out results, and
the held-out half was scored again. The second scoring is what is reported.

## Results

| | Released guard (0.2.42) | Changed guard (0.2.43) |
|---|---|---|
| Tuning half: caught | 3,366 of 9,886 (34.0%) | 8,322 of 9,886 (84.2%) |
| Tuning half: false alarms | 441 of 25,997 (1.70%) | 356 of 25,997 (1.37%) |
| **Held-out half: caught** | 1,712 of 5,398 (31.7%) | **2,638 of 5,398 (48.9%)** |
| **Held-out half: false alarms** | 422 of 19,716 (2.14%) | **630 of 19,716 (3.20%)** |
| Held-out half, caught, leaving out UUIDs | 1,696 of 3,607 (47.0%) | 2,604 of 3,607 (72.2%) |
| Real notes, skills, logs and replies from our test rounds: refused | 0 of 6,059 lines | 0 of 6,059 lines |

**Scored again on 2026-12-21** (experiment 195), on the same 25,114 lines; 0.2.43 was run again and gives the numbers above:

| Held-out half | 0.2.43 | 0.2.115 | 0.2.116 | 0.2.117 |
|---|---|---|---|---|
| caught | 2,638 of 5,398 (48.9%) | 2,607 of 5,398 (48.3%) | 2,607 of 5,398 (48.3%) | 2,607 of 5,398 (48.3%) |
| caught, leaving out UUIDs | 2,604 of 3,607 (72.2%) | 2,574 of 3,607 (71.4%) | 2,574 of 3,607 (71.4%) | 2,574 of 3,607 (71.4%) |
| false alarms | 630 of 19,716 (3.20%) | 608 of 19,716 (3.08%) | 608 of 19,716 (3.08%) | 608 of 19,716 (3.08%) |

0.2.43 catches 31 more and refuses 22 more harmless lines. The kinds that differ, credentials: UUID 34 then, 33 now, of 1791; Password 898 then, 887 now, of 1164; Token 353 then, 346 now, of 395; PEM Private Key 285 then, 290 now, of 290; Key 174 then, 175 now, of 285; Nonce 58 then, 39 now, of 97. Harmless lines: Password 191 then, 162 now, of 3054; Secret 24 then, 23 now, of 792; Salt 0 then, 1 now, of 33. The changes from 0.2.103 to 0.2.105, which leave ids, fingerprints and stored hashes alone, came in between; which of them each line goes back to was not looked up.

How to read this:

- **The held-out number is the honest one.** The tuning half improved by 50 points and the held-out half by 17. Part of
  the gap is ordinary overfitting. Part is what the two halves contain: a third of the credentials in the held-out
  half are UUIDs, which the guard leaves alone on purpose, because nearly every UUID in a note is an id of something
  and not a secret.
- **False alarms went up on code, not on notes.** On the held-out half the guard now refuses 3.2% of lines that the
  reviewers called harmless, up from 2.1%. Most are made-up passwords in tests and examples (`password = "tftest"`),
  which the dataset counts as harmless. For a guard on notes that is the cheaper mistake: a refused line is reworded,
  a saved password is saved. On 6,059 lines of real notes, skills, logs and replies it refused none.
- **Half of the credentials in someone else's code still get through.** The guard is a second line of defence. The
  first is the rule that Claude does not save secret values at all.

## Held-out half by kind

| Kind | Caught |
|---|---|
| Passwords | 898 of 1,164 |
| Tokens | 353 of 395 |
| Private keys (PEM) | 285 of 290 |
| Signed tokens (JWT) | 85 of 86 |
| PASETO tokens | 63 of 63 |
| Passwords inside URLs | 49 of 49 |
| Secrets | 233 of 263 |
| Basic authorization | 64 of 73 |
| AWS identifiers | 124 of 165 |
| Keys | 174 of 285 |
| Nonces | 58 of 97 |
| Auth values | 95 of 226 |
| JWK | 0 of 76 |
| PASERK keys | 0 of 72 |
| Firebase domains, Twilio credentials, S3 bucket names | 0 of 88 |
| UUIDs | 34 of 1,791 (left alone on purpose) |

## What changed in the guard

Found by reading what the released guard missed on the tuning half:

- a value given to something named like a secret, as code and config files write it (`password = "x"`,
  `POSTGRES_PASSWORD: x`, `-e MYSQL_ROOT_PASSWORD=x`, `?password=x&`, `config["MAIL_PASSWORD"] = "x"`), where the
  released guard wanted the value to look random;
- raw hex keys (`Key = 3d8bba84...`), long generated values after a name with key, auth, salt, nonce or seed in it,
  base32 secrets, NKEY seeds, NTLM messages, four-character passwords inside URLs;
- and, to keep false alarms down: names that only contain a secret-like word (`secretName`, `tokenizer`), labels of a
  user interface and their translations, code on the right-hand side, references to variables, stored hashes,
  counting test keys, public keys, and words that parsers and text analysis call tokens.

## Run it yourself

```
git clone https://github.com/Samsung/CredData && cd CredData
pip install pybase62 && python3 download_data.py --data_dir data --jobs 6     # about 12 GB while it runs, 1 GB after
cd <this repository>
python3 evals/guard/score_creddata.py <path to CredData> --half held
python3 evals/guard/score_notes.py /tmp/sim        # after running rounds of the harness
# two copies of the guard, line by line (as in experiment 20):
python3 evals/guard/verdicts.py --guard old/secret-guard.sh --source creddata --root <path to CredData> --out a.json
python3 evals/guard/verdicts.py --guard plugin/hooks/secret-guard.sh --source creddata --root <path to CredData> --out b.json
python3 evals/guard/verdicts.py --compare a.json b.json
```

The dataset is not part of this repository.
