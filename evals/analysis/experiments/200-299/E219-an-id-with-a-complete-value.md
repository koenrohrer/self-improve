# Experiment 219: an id covers what follows it, unless it has a complete value of its own

Second try after experiment 207, which stopped every made-up line but refused 24 harmless lines more on the held-out half of CredData,
where its plan allowed 20.

## Question

Can the guard stop a password behind an id ("User ID=app, password=...") and leave the sentences alone that are about an id and only mention a secret?

## What is wrong with the variant of experiment 207

It takes an id as having a value of its own as soon as any letter or digit follows ":", "=" or "is". So in "The tenant id is the one the token service uses: <uuid>" the id's value would be "the", and the UUID is refused as a token. In trials it refused
148 to 158 of 200 such sentences; the released guard refuses none. The probe of experiment 207 had no sentences of this kind.

## Arms

- **r:** 0.2.129, whose guard has the rules of 0.2.124. **n** (v in the probe): `E219-variant.patch`. The id covers the secret, as today, unless its own value is a literal that is complete before anything else is said:
  - behind `=`, `:=` or `=>`: closed by a blank, a comma, a semicolon, an `&` or a quote ("User ID=app;", "client_id=portal client_secret=...");
  - behind ":" or "is": closed by a comma, a semicolon, an `&`, a quote, "and", "with", "/", "|" or "-" ("user id is jdoe and the password is ...");
  - or the name of the secret follows the id's value or a comma at once, and the secret's value follows its name at once ("login id: jdoe password: ...", "user id app, password ...").
  - The rule for brackets is that of experiment 207, unchanged.

## Trials before the plan

With seeds 3101, 3102 and 3103 on Ubuntu 26.04, macOS 15 and Windows Server 2025, nine runs, runs 50957691437 (scores and probes) and 50957684889 (all checks, with both patches applied):

| | r | variant of 207 | n |
|---|---|---|---|
| `E207-probe.py`: secrets behind an id, of 132 | 0 | 132* | 132 |
| the same: secrets in a bracket, of 36 | 8 to 11 | 36* | 36 |
| the same: harmless lines, of 152 | 2 or 3 | none that r allows* | none that r allows |
| the sentences of `E219-probe.py`, trial wordings: harmless sentences, of 200 | 0 | 148 to 158 | 0 |
| the same: secrets, of 96 | 0 | 96 | 96 |
| CredData, tuning half: credentials caught, of 9,887 | 8,409 | 8,414 | 8,412 |
| CredData, tuning half: harmless lines refused, of 25,997 | 317 | 320 | 318 |

\* From the counted run of experiment 207, seeds 2071 to 2073.

The one harmless line more in the tuning half comes from the rule for brackets, not from the one for ids. n catches two credentials fewer there than the variant of 207. In 900 lines of this repo n refuses one more than r,
`dev/test_si.py:1245`, which holds a made-up key on purpose. The guard's checks: 299 of 299 on Ubuntu, macOS and Windows, 16 of them new (with the patch). The 30 KB write took between 240 ms less and 78 ms (3 in 100) more than with r.

## What was looked at, and when

All on 2026-12-21, by the session that wrote the variant. Times are local.

- **Tuning half, before the variant:** three runs of a script that is on the branch `side/id-rule-2` (`dev/drafts/id-rule-2-look.py`) (50954549447, 50955537925, 50956379175). It prints counts only, no text and no value.
  - The first idea was to let values pass that are plainly stand-ins (test, example, "password" spelled with signs). In connection strings all 4 harmless values were of that kind and none of 6 real ones. Over 160 passwords behind any account's name it did not
    hold: such words stood in 2 of 140 real ones and 1 of 20 harmless ones. Dropped.
  - Then the lines that the variant of 207 refuses more: in all 5 real ones a complete value of the id stood in front of the secret's name, in neither of the 2 harmless ones that its id rule adds. That, and the made-up sentences, gave n.
- **Held-out half, before the variant:** no line's text was read, for this draft or before it. But this session is not blind to that half. For item 14 it had listed the 97 held-out lines that 0.2.43 and 0.2.119 decide differently, by file, line number, kind and
  rule. From that list it knew that 24 harmless lines hang on the id rule, 23 of them passwords and one a secret. An earlier patch of its own was scored on that half too (2,632 and 632). n was not.
- **Held-out half, after the variant was fixed:** n was pushed at 21:50 (commit f4eda305). After that, while this section was being written, the file types of those 24 lines were counted: 22 are JSON, one Go, one TL. It was a mistake to look. n was not changed after it.

## Counting

Nothing below has been run. The held-out half has not been scored with n.

- `E219-probe.py`, seeds 2141, 2142 and 2143, with r and n. It runs `E207-probe.py` as it is, and then 200 harmless sentences and 96 secrets: 12 wordings of harmless sentences and 8 of secrets that were written with the probe and have not been shown to any guard.
- On GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the owner's Mac: 12 runs.
- CredData, both halves, r and n, once.

## What follows, fixed beforehand

**Released as 0.2.130** if all of these hold:

1. in every run of the part from `E207-probe.py` n stops at least 95 of 100 secrets behind an id and in a bracket, and none passes n that r stops;
2. in every run of that part n refuses no harmless line and no line of this repo that r allows; a line of this repo that holds a made-up secret value does not count and is named in the result (three lines of `dev/test_si.py` were read beforehand and do; the judge knows them by their text);
3. in every run with the counted wordings n stops at least 90 of 100 secrets and refuses at most 2 in 100 harmless sentences more than r;
4. on CredData, in each half, n catches at least as many credentials as r and refuses at most 20 harmless lines more, the limit of experiment 207;
5. in every run no timed write takes more than 5 ms longer (Windows 10), the 30 KB one not more than 5 in 100;
6. the guard's checks and the script checks pass on Ubuntu, macOS, the owner's Mac and Windows; 16 are new.

If only 4 fails, nothing is released and the limit stays.

## What to expect of condition 4

It is open, and there is a reason for doubt. 22 of the 24 harmless held-out lines are JSON. `{"id": "...", "password": "..."}` with complete values is a form that n has to stop, because a real client secret looks the same. If those lines are built like that, n refuses them as
the variant of 207 did. The tuning half cannot tell: it has only two harmless lines of this kind.

## What this cannot show

- Still let through, as today: "AWS account id 4411, secret access key: ...", `client_id=$ID client_secret=...`, "user id - jdoe, password - ...", "The user id app has the password ...".
- The harmless sentences all end in a UUID. Whether people write such notes, and how often, is not known.
- The trial wordings were made up by the session that made n; the counted ones too, before n was scored but by the same hand.

## Result

Run on 2026-12-22 on GitHub's machines (run 51109079107) and on the user's Mac, after the plan was pushed (`data/e219_an_id_with_a_complete_value.json`). **Not released: conditions 3, 4 and 5 do not hold.**

- Condition 3: in the counted wordings n stopped 95 or 96 of 96 secrets (r 0), but refused 10 of 192 harmless sentences in every run (r 0); 2 in 100 were allowed, which is 3.
- Condition 4: on the held-out half of CredData n caught 2,632 of 5,398 credentials (r 2,607) and refused 630 harmless lines (r 608): 22 more, 20 were allowed. The plan had named this as doubtful.
- Condition 5: in one run of twelve, on GitHub's Mac, the 4 KB write took 17 ms longer; 5 were allowed. In the other two runs there it took less time or as much.

Conditions 1 and 2 hold: all 132 secrets behind an id were stopped in every run (r 0). As the plan says, the limit stays and nothing is released. This was the second attempt after experiment 207; no third one is planned, because 25 credentials more for 22 harmless lines more is a poor trade.
