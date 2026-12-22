# Experiment 207: an id with a value of its own does not cover the secret behind it

Written and committed, with the variant patch and the probe, before the counted run. Found while item 14 of `dev/IMPROVEMENTS.md` was being explained line by line.

## The fault

Since 0.2.105 a line that names an id before the secret is taken to be about that id: "Request id returned when the old API key was revoked: ..." is no secret. The rule looks for an id anywhere before the name of the secret, also one that already has its
value. So `User ID=app, password=...`, `client_id=portal client_secret=...` and "user id is jdoe and the password is ..." pass with the password in them; 0.2.43 refused them. A second rule, made for "API key id (not the key value) is ...", lets
`Portal (API token: ...)` pass.

## Arms

- **r:** 0.2.124. **v:** `E207-variant.patch`: the id no longer covers the secret when a value follows the id directly (behind `=`, `:` or "is"), or when a comma ends what is said about the id and the value comes right behind the secret's name. A name in an open
  bracket is a remark only if the value stands outside of that bracket.

## Seen before the plan

The comma was first tried without looking at what follows the name; that refused "Correlation id from the gateway, token refresh failed: ...", so it was narrowed. After that, in trials with other seeds, v stopped all secrets behind an id with a value, r none,
and refused no harmless line that r allows. The public lines were not scored with v before this plan. A first, wider patch for the same fault was scored on the held-out half by another session: 25 credentials more (2,607 to 2,632 of 5,398) and 24 harmless lines more refused (608 to 632 of 19,716). v differs from it by the narrower
  rule for the comma; whether that keeps it under the limit of 20 below is not known.

## Counting

`E207-probe.py`, per seed: 132 made-up lines with a secret behind an id with a value (11 forms), 36 with a secret in a bracket, 152 harmless lines about ids (19 forms, UUIDs as values); 900 lines of this repo that name an id or hold a bracket together with the
name of a secret; the time of four writes. SEED 2071, 2072 and 2073 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. One more job scores r and v on CredData, both halves, as in experiment 195.

## What follows, fixed beforehand

**Released as 0.2.125** if all of these hold:
1. in every run v stops at least 95 of 100 secrets behind an id with a value and in a bracket, and none passes v that r stops;
2. in every run v refuses no harmless line and no line of this repo that r allows; a line of this repo that does hold a made-up secret value does not count, and is named in the result;
3. on CredData, in each half, v catches at least as many credentials as r and refuses at most 20 harmless lines more (0.1 in 100 of the held-out half);
4. in every run no timed write takes more than 5 ms longer (Windows 10), the 30 KB one not more than 5 in 100;
5. the guard's checks and the script checks pass on Ubuntu, macOS, the user's Mac and Windows; 12 are new.

## What this cannot show

"The user id app has the password x" still passes: there is neither a separator nor a comma. The held-out half has been scored often by now, and the idea for this change came from its lines; the made-up lines are the test, the public ones the check against
harm.

## Result

Run on 2026-12-21 on GitHub's machines (run 50952482440) and on the user's Mac, after the plan was pushed (`data/e207_an_id_with_a_value.json`). **Not released: condition 3 does not hold.** On the held-out half of CredData v refused 632 of 19,716 harmless lines, r 608: 24 more, where the plan allows 20. It caught 2,632 of 5,398
credentials there, r 2,607; on the tuning half 8,414 of 9,887 (r 8,409), with 320 of 25,997 harmless lines refused (r 317).

The other conditions hold in all 12 runs: per seed v stopped 132 of 132 secrets behind an id with a value (r none) and 36 of 36 in a bracket (r 3 to 9), and refused no harmless made-up line that r allows. Of the lines of this repo that r allows it refused two, `test_si.py:1495` and `test_si.py:243`; both hold made-up secret
values, as the plan foresaw. The limit stays where it was: a narrower rule needs a new plan.
