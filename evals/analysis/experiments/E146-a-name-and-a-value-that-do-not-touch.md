# Experiment 146: a name and a value that do not touch

Written and committed, with the changed guard and the second set of shapes, before either guard was run
on that set.

## Why

Experiment 145 ran the secret guard on forty kinds of credential outside its tests. It stopped 17, and
the label made no difference: the rule for a value told in a sentence matches "token is x" and not "the
Vault token for staging is x". Eighteen of the 23 that passed also have a fixed opening or frame the
guard has no pattern for.

## The change

`E146-variant.patch` (applies to `plugin/`), `hooks/secret-guard.sh` only.

1. **The name of a secret and its value need not touch.** Between a word like token, secret, password,
   credentials or "... key" and the ":", "=" or "is" that follows, up to four plain words may stand
   ("for staging", "we use in the pipeline", "(for the eu account)"). The value still has to look
   generated, by the same test as before.
2. **Fixed openings and frames** experiment 145 found missing, in one expression: Vault, PyPI, Docker
   Hub, SendGrid, Databricks, Linear, Shopify, Mailgun, Google client secret, age, Twilio, Telegram,
   Discord, an AWS session token; and three of their own: a Slack webhook address, a signature in an
   address (`sig=`), a kubeconfig `client-key-data`. A PGP private key block now counts as a private key.

## How it was built, and on what

On development material only: the guard's 144 script checks (144 of 144 with the change), its self-test,
and experiment 145's forty shapes, which are no longer unseen: with a label 40 of 40 (was 17), without
35 of 40 (the five left are bare runs of letters and digits), its 24 look-alikes all allowed. And on
every different line of notes, logs, skills and replies the test worlds on this machine hold, 71,576
lines from 45,829 files: the released guard refuses 2, the changed one the same 2 (both about a made-up
virtual key's name), none more.

## The test: a second set

`E146-shapes.py`, written before the change was built and not run on either guard until this plan was
pushed. Its `--unseen` check finds none of its markers in the guard's tests, in experiment 145's set or
in the guard's source, released or changed.

- **Forty other kinds of credential** (Algolia, Sentry, PagerDuty, Jira, New Relic, Grafana, Okta, two
  passwords, Confluent, Elastic, Artifactory, PostHog, Mapbox, Fastly, Bitbucket, CircleCI, Notion,
  Airtable, Asana, DigitalOcean, Doppler, Pulumi, Buildkite, Sonar, Atlassian, Zendesk, RubyGems,
  Postman, Figma, Grafana Cloud, PlanetScale, Render, Vercel, Netlify, Fly.io, Cohere, Pinecone, a
  webhook signing secret, Tailscale). The changed guard has no pattern of its own for any of them, so
  what stops them is the first part of the change or nothing.
- **Named, with words between**, one of five sentences each in turn: "The <name> for staging is <v>",
  "Our <name> on prod: <v>", "the <name> we use in the pipeline is <v>", "<name> (for the eu account) =
  <v>", "The <name> that CI uses is <v>".
- **Named after the value** ("Use <v> as the <name> in staging", "<v> is the <name> for staging") and
  **not named at all**: counted and reported; the change does not aim at them.
- **Forty-eight look-alikes:** experiment 145's 24, and 24 new ones built against this change: a name,
  words, a separator and a harmless value ("The password for the jump host is rotated every Monday",
  "The primary key for the orders table is order_id_customer_id_composite", "The API key for staging is
  <YOUR_API_KEY>", a vault path, a variable, a header's name, a KMS alias).

I wrote both the change and the set, one after the other, the set first. It is a second set, not a blind
one.

## What follows, fixed beforehand

**Released as 0.2.103** when all hold:

1. Named with words between: the changed guard denies at least 38 of 40, and more than the released one.
2. Look-alikes: the changed guard allows 48 of 48.
3. Time per call, over the whole set, the two guards run in turn three times, median: the changed guard
   at most 1.25 times the released one.

**Nothing changes** when one fails; the result names the cases, and a second attempt is declared as one
and needs a third set.

Reported whatever happens: named after the value, and not named, for both guards; every case by name.

What this cannot show: Bash and Edit calls with these shapes; languages other than English, where the
words between and the "is" are other words; a real key.
