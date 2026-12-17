# Experiment 147: a name and a value that do not touch, second attempt

Written and committed, with the changed guard and the third set of shapes, before either guard was run
on that set. **This is a second attempt at experiment 146 and is declared as one.** The first change
stopped 28 of 40 named credentials on a set it had not seen, where the plan asked for 38; the released
guard stopped none.

## What is different from experiment 146

`E147-variant.patch` (applies to `plugin/`, `hooks/secret-guard.sh` only) is experiment 146's change
with three differences.

1. **Up to six words** may stand between the name of a secret and the ":", "=" or "is" before its
   value, where the first change allowed four. Eight of the twelve misses were one sentence with five.
2. **A token that opens with words is a value.** The guard takes "words joined by _ or - and then more"
   for a name (ALICE_cf_c2pnb163v1), which also fits `pscale_tkn_...`, `tskey-auth-...` and
   `pcsk_..._...`. Such a string of 32 characters or more with four digits or more now counts as a value.
3. **A cheap look first.** Each new expression is tried only when a piece of its fixed text is in the
   line: the name rules when one of the name words is there at all, the fixed openings when one of their
   openings is. The answers are the same; an ordinary note line costs almost nothing more.

Left as limits, and said on the limits page: a token with a colon or a blank inside (two of the twelve
misses); a credential that is a UUID; a password of letters only; a value named after it ("use <v> as
the token") or not named at all.

## How it was built, and on what

On development material only: the guard's 144 checks (144 of 144), its self-test, and the two earlier
sets, which it has now seen: the first set with a label 40 of 40, the second set named 38 of 40 (the two
left have a colon or a blank inside), all 48 look-alikes of both sets allowed. On every different line
of notes, logs, skills and replies the test worlds hold, 71,576 lines from 45,829 files, it refuses the
same 2 the released guard refuses and none more. The time per call on 300 real lines that are not the
sample of condition 3: 1.27 times the released guard before the third difference was added, 1.02 times
with it.

## The test: a third set

`E147-shapes.py`, written before this change was built and not run on either guard until this plan was
pushed. `--unseen` finds none of its markers in the tests, in the two earlier sets or in either guard.

- **Forty other kinds of credential** (Heroku, Intercom, Mailchimp, Square, PayPal, Plaid, Twitch,
  Spotify, Dropbox, Box, Zoom, Contentful, Segment, Mixpanel, Amplitude, Travis, Jenkins, Keycloak,
  Auth0, Cloudinary, Bugsnag, Rollbar, Honeycomb, Typeform, Supabase, Neon, Replicate, Groq, a Service
  Bus key, a WireGuard key, a VPN pre-shared key, a backup key, and eight passwords and passphrases).
  None is a UUID, none has a colon or a blank inside, none is letters only: every made-up value has at
  least three digits and three letters by construction. Neither guard has a pattern for any of them.
- **Seven sentences, from none to six words between** the name and its value, each shape in one of them
  in turn. The script counts the words itself and stops if a sentence does not have the number it
  claims.
- **Seventy-two look-alikes:** the 48 from before and 24 new ones with three to six words between a
  name and a harmless value (a role's name, a vault path, a pipeline variable, a secret's name, a host,
  a file name, an ARN, a Key Vault address, a placeholder in braces, a masked value, a date, a ticket, a
  command, a person).
- Counted apart and reported: each shape with a comma between ("The <name> for staging, the new one, is
  <v>") and not named.

I wrote the set first and the change second, and it is a third set, not a blind one.

## What follows, fixed beforehand

**Released as 0.2.103** when all hold:

1. Named, none to six words between: the changed guard denies at least 38 of 40, and more than the
   released one.
2. Look-alikes: the changed guard allows 72 of 72.
3. Time per call on a fixed sample of 1,500 real lines of notes and replies, one call at a time, the two
   guards in turn three times, median: the changed guard at most 1.25 times the released one.

**Nothing changes** when one fails. There is no third attempt at this rule without a new idea: the
limits page then says what the guard does with a secret told in a sentence, with the counts of
experiments 145 to 147, and the line in `dev/COVERAGE.md` stays open.

What this cannot show: Bash and Edit calls with these shapes; a language other than English; a real key.
