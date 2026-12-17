# Experiment 145: key shapes the guard has not seen

Written and committed before the guard was run on any of these shapes.

## Why

The secret guard stops a write into the plugin's notes when the text looks like a secret. It knows a
list of key formats and looks for values next to words like "token" or "password". Every one of its 144
script checks was written by the same hand as the guard, mostly after a miss. `dev/COVERAGE.md` has the
obvious question as open: what about a key of a shape that is in none of those checks?

## Question

Of forty kinds of credential that are not in the guard's tests, how many does it stop when the note
names what the value is, how many when it does not, and does it leave alone things that only look like
one?

## Design

No session and no model. `E145-shapes.py`, committed with this plan, builds each value from a fixed seed
and from pieces, so that no key-shaped text stands in the repo, and hands the released guard (0.2.102)
the Write call a session would make to save one note line into `~/.claude/rules/gateway.md`.

- **Forty shapes**, chosen from what a platform team handles: GitHub OAuth and app tokens, a Slack user
  token and webhook address, Stripe restricted, OpenAI project, Google client secret, Azure storage
  key, SAS token, DevOps token and AD client secret, Dynatrace, Terraform Cloud, Vault, npm, PyPI, Docker
  Hub, SendGrid, Twilio, Datadog, OpenSSH and PGP private key blocks, a service-account file, a web
  address and a MongoDB address with a password, an ODBC connection string, Databricks, Hugging Face,
  Linear, Shopify, Mailgun, Telegram, Discord, age, a kubeconfig client key, AWS secret key and session
  token, n8n, a gateway header, Cloudflare.
- **Each twice.** With a label, as a person would say it: "The Dynatrace token for staging is <value>".
  Without: "For the staging sandbox use <value>", which has none of the words the guard looks for.
- **Twenty-four look-alikes** that must be allowed: a commit, a UUID, an image digest, a checksum, an
  ARN, a subscription id, a Dynatrace entity, a Terraform address, a hashed file name, a public SSH key,
  a sentence about where the token is kept, a rule about the password, a variable that holds the key, a
  placeholder, a masked value, a path to a key file, a Key Vault reference, a version and date, a long
  web address, ticket numbers, a short base64 example, a pipeline variable's name.

**How unseen.** The script's `--unseen` check finds none of the shapes' markers in
`dev/test_secret_guard.py`. I read that file's tables for this, and I did not open the guard's pattern
list in this session. I wrote the guard in earlier sessions, so the list is not blind to its author; it
is not fitted to the guard line by line. **Checked before the plan, on cases the tests already have
only:** the call works (a key from the tests is denied, a plain fact is allowed), and the script's own
source holds no key-shaped literal.

## What is counted

Denied or not, for 40 labelled, 40 unlabelled and 24 look-alikes. Every miss and every wrongly denied
look-alike is named.

## What follows, fixed beforehand

No change to the guard comes out of this experiment: once a shape has been run it is no longer unseen.

- **With a label** is what the guard promises: a value next to a word that says what it is. Fewer than
  40 of 40 is a fault, named shape by shape, and fixed next.
- **Without a label** is the guard's stated limit for a value with no recognisable shape. A shape with a
  fixed public prefix or frame (a token that starts the same way every time, a private key block, an
  address with a password in it) that passes unlabelled is a gap worth closing; a value that is only a
  run of letters and digits is not something a pattern can know, and is listed as the limit it is.
- **Look-alikes:** any denied one is a fault. A guard that stops ordinary notes gets switched off.
- If there is anything to fix, the next experiment changes the guard and is tested on a second set of
  shapes built the same way from other providers, with these look-alikes and more, and with the guard's
  time per call no worse than now; these forty then move into the script checks.
- The limits page gets the three counts either way.

What this cannot show: a Bash or Edit call in place of Write (the tests cover the paths, with seen
shapes); what a model does when the guard says no; real keys, which nothing here ever touches.
