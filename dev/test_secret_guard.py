#!/usr/bin/env python3
"""Tests for hooks/secret-guard.sh. Run: python3 dev/test_secret_guard.py

Each case builds the JSON a PreToolUse hook receives and pipes it to the script.
The script must always exit 0; it denies a call by printing a JSON decision. In the
tables below 2 means "must be denied" and 0 means "must be allowed". All keys are fake.
"""
import json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe")      # on Windows the bash Claude Code uses: Git's
PBASH = "bash" if os.name != "nt" else BASH                  # the one on the PATH; on Windows that would be the starter of its Linux

GUARD = Path(__file__).resolve().parent.parent / "plugin" / "hooks" / "secret-guard.sh"
RULES = "/home/kr/.claude/rules/portkey.md"
WIN = r"C:\Users\kr\.claude\rules\portkey.md"

# Provider-shaped values are split into two string pieces so that no
# key-shaped literal sits in the repo and trips a secret scanner.
V32 = "Qw7hT9zLp02XmVb81KsdRt" "A4cE6gJ8nR"   # a made-up value: letters, capitals and digits, no provider's shape
# signs that nobody sees, as they come along when a value is copied from a page or a chat (guard-gaps)
UNSEEN = {
    "a zero-width space before the value": "the deploy token:\u200b" + V32,
    "a zero-width space behind the blank": "the deploy token is \u200b" + V32,
    "a byte order mark before the value": "API key: \ufeff" + V32,
    "a soft hyphen in the name": "the deploy to\u00adken: " + V32,
    "a blank that does not break": "client secret:\u00a0" + V32,
    "a mark that turns the direction": "the deploy token: \u202a" + V32,
    "a mark that keeps the direction apart, in the name": "the deploy to\u2066ken: " + V32,
    "a blank that does not break, right behind is": "The API key of the shop is\u00a0" + V32,
    "a narrow blank, right behind is": "The API key of the shop is\u202f" + V32,
    "a mathematical blank, right behind is": "The API key of the shop is\u205f" + V32,
    "an Ogham blank, right behind is": "The API key of the shop is\u1680" + V32,
    "a wide blank, right behind is": "The API key of the shop is\u3000" + V32,
}
# a letter whose bytes hold A0: with no language set, =~ in Git Bash takes that byte for a blank, and the guard stopped reading the password there (guard-lastbyte)
LETTERS = {**{f"a password with {ascii(c)} in it": f"password: Hu{c}t7" "Kp4xW" for c in "\u00e0\u05e0\u4e20\u4800\U0001f620"},
           "a sentence with a letter in the password": "The password of the test account is ab\u00e07" "Kp4x\u00e0W", "a letter in a password inside a URL": "postgres://svc_upl:S3\u00e0Fake" "99x@db.internal.example:5432/upl"}
CALM = {"a French line about a key": "- l\u00e0 o\u00f9 le token est gard\u00e9: SHOP_API_TOKEN, \u00e0 demander \u00e0 Zo\u00e0", "a French line about a password": "- password: voil\u00e0 o\u00f9 il se trouve, dans le coffre", "a name with a letter and a hash": "- The API key lives in voil\u00e0-registry-3b5f7a9c1d2e-layer"}
FAKE = {
    "anthropic-style key": "sk-ant-" "api03-FAKE0aaaa1111bbbb2222cccc3333dddd",
    "portkey-style key": "pk-live-9f3a77c1e2b4",
    "stripe-style key": "sk_" "live_FAKE00aaaa1111bbbb2222",
    "aws access key": "AKIA" "FAKE0000FAKE1111",
    "github token": "ghp" "_FAKE0000aaaa1111bbbb2222cccc3333dddd",
    "github fine-grained token": "github_" "pat_FAKE0000aaaa1111bbbb2222cccc3333",
    "slack token": "xox" "b-0000000000-FAKEFAKEFAKE",
    "google api key": "AI" "zaFAKE0000aaaa1111bbbb2222cccc3333ddd",
    "jwt": "eyJhbGciOiJIUzI1NiJ9" ".eyJzdWIiOiJmYWtlIn0.FAKEsignature000",
    "bearer token": "Authorization: Bearer FAKE0aaaa1111bbbb2222cccc3333",
    "password in url": "postgres://svc_upl:S3cretFake99@db.internal.example:5432/upl",
    "env assignment": "PORTKEY_API_KEY=Zx81kQmP0vLw73hTnB4c",
    "password field": "password: hunter2Hunter2Hunter2",
    "token with quotes": 'token = "8f14e45fceea167a5a36dedd4bea2543"',
    "key told in prose": "the portkey key is Qw7hT9zLp02XmVb81KsdRt",
    # since 0.2.43: what code and config files look like (found by scoring the guard on CredData)
    "raw hex key": "Key = 3d8bba84e33fcb95" "b122202ad7179d5a4b2cc8700b26ae35",
    "password in quotes": 'const password = "Tr0ub4dor";',
    "password in single quotes, letters only": "passphrase: 'vwtcwykhse',",
    "compose file password": "POSTGRES_PASSWORD: dyjpjjxi",
    "shell variable": "docker run -e MYSQL_ROOT_PASSWORD=vqedhl -d mysql:8",
    "user_pass": 'users = [ { user: "admin", pass: "o9bn6wzz" } ]',
    "password in a query string": "conn.get '/filtered_url?password=jaffki2x', nil",
    "json inside a string": '"{\\"password\\":\\"LbgkopAstj\\"}"',
    "config index": 'app.config["MAIL_PASSWORD"] = "ayiemqdj"',
    "base32 secret": "const secret = 'GWSFOVLYSXGEFXUQ" "XMSJTAAEBEVQGLLL';",
    "long generated key": "azureKey = 'FFc5jnRlsD91MBdoYRYid73" "izMDpuP5kOQl='",
    "nkey seed": "seed: SUAGH" + "A2B3C4D5E6F7" * 4 + "A2B3C",
    "ntlm message": "Authorization: NTLM TlRMTVNTUAA" "BAAAAB4IIogAAAAAAAAAAAAAAAAAAAAAFASgKAAAADw==",
    "short password in url": 'amqp.Dial("amqp://guest:lwokh@localhost:5672/")',
    "password told in a sentence": "the staging db password is hunter2",
    "client secret json": '{"client_secret": "Fake0Client1Secret2Value3"}',
    "private key": "-----BEGIN RSA PRIVATE " "KEY-----\nMIIEfakefakefake\n-----END RSA PRIVATE " "KEY-----",
    "key in backticks": "API key: `Zx81kQmP0vLw73hTnB4c`",
    "short password with punctuation": "DB password: Summer2026!",
    "url password with empty user": "Cache is redis://:S3cretFake99@cache.internal:6379/0",
    "gitlab token": "GitLab token gl" "pat-AbCd1234EfGh5678IjKl",
    "storage account key": "AccountKey=Zm9vYmFyMTIzNDU2Nzg5MGFiY2RlZmdoaWprbG1ub3A=",
    "basic auth header": "Authorization: Basic c3ZjX3VwbDpTM2NyZXRGYWtlOTk=",
    # since 0.2.117: "for" and "about" do not turn a login into something else (experiment 195)
    "login for a portal": "Login for the admin portal password: " + V32,
    "account for a database": "Account for the staging database password is " + V32,
    "info about a passphrase": "Info about the VPN passphrase: " + V32,
    "access for a token": "Access for the build server token: " + V32,
    # since 0.2.103: a secret said in a sentence, with words between its name and its value (experiments 145 to 148)
    "token named, five words between": "The Vault token for the staging gateway is " + V32,
    "API key, six words between": "The API key we set for the staging gateway is " + V32,
    "client secret, words and a colon": "The client secret in prod: " + V32,
    "admin key, words and a colon": "The admin key for the search index: " + V32,
    "unseal key, words and is": "The unseal key that Dana gave us is Zm9vYmFyMTIzNDU2Nzg5MGFiY2RlZmdoaWprbG1ub3A=",
    "passphrase told in a sentence": "The passphrase for the backup is x7Kq9LmZ2pR8vT4wY6uA",
    "password, words between": "The password for the reports database is Tr0ub4dor&3x",
    "base32 secret told in a sentence": "The TOTP secret for the admin login is JBSWY3DPEHPK3PXP" "JBSWY3DPEHPK3PXP",
    "product key, words between": "The license key for the profiler is K7M2Q-9XB4T-HH3PZ-2WQ8R-M5N6V",
    "token that opens with words": "The database token is pscale" "_tkn_" + V32,
    "hex key with a tail": "The Mailchimp key for the newsletter is 8f14e45fceea167a" "5a36dedd4bea2543-us21",
    "key id and a uuid": "The LaunchDarkly SDK key for CI is sdk-3f2a9c1e-7b4d-4e8a-9c2f-1a2b3c4d5e6f",
    "vault token by its opening": "For the sandbox use hv" "s.CAESIJ3k" + V32,
    "docker hub token by its opening": "For the sandbox use dckr" "_pat_" + V32[:26],
    "sendgrid key by its opening": "For the sandbox use S" "G." + V32[:22] + "." + V32 + V32[:11],
    "slack webhook address": "Alerts go to https://hooks.slack" ".com/services/T0AAAA1111/B0BBBB2222/" + V32[:24],
    "signed address": "The export is at https://acct.blob.core.windows.net/c/f.csv?sv=2024-11-04&sig=Zm9vYmFyMTIzNDU2Nzg5MGFiY2RlZmdoaWprbG1ub3A%3D",
    "pgp private key block": "-----BEGIN PGP PRIVATE " "KEY BLOCK-----\nlQOYBfakefakefake\n-----END PGP PRIVATE " "KEY BLOCK-----",
    "kubeconfig client key": "client-key-data: Zm9vYmFyMTIzNDU2Nzg5MGFiY2RlZmdoaWprbG1ub3BxcnN0dXZ3eHl6",
    # since 0.2.104: a credential as an assistant notes it down (experiments 149 to 151)
    "a long label with commas": "Dynatrace API token for metric ingest, prod tenant: " + V32,
    "a label with a bracket and a colon inside": "GitHub personal access token (owner: dana, used for CI checkout) = " + V32,
    "eleven pieces between": "The Okta API token you need for the user sync job on the staging box is " + V32,
    "the value right behind the name": "Datadog API key " + V32,
    "the value behind the name and a bracket": "Redis password (cache cluster, prod) " + V32,
    "an arrow as the separator": "Docker Hub access token used by the CI runners -> " + V32,
    "a long dash as the separator": "JWT signing secret for the staging auth service \u2014 " + V32,
    "equals as the separator": "Pipeline variable group secret SONAR_TOKEN equals " + V32,
    "PAT names a token": "Azure Pipelines PAT for the release org: " + V32,
    "a secret named behind a vault": "Azure Key Vault admin app registration secret is " + V32,
    # since 0.2.105: a credential that is a UUID, a verb as the separator (experiments 152 and 153)
    "a UUID as an API key": "The Heroku API key for staging is 3f2a9c1e-7b4d-4e8a-9c2f-1a2b3c4d5e6f",
    "a UUID right behind the name": "The token is 9d41b0e2-2c7f-4a93-b6d5-0e9f3a12c4b8",
    "a UUID with a prefix": "LaunchDarkly SDK key for CI: sdk-0a83e5c2-6f14-47d9-bb30-c5e1928d7a46",
    "set to as the separator": "Terraform variable TF_VAR_db_password is set to " + V32,
    "holds as the separator": "Azure DevOps variable group secret SONAR_TOKEN holds " + V32,
    "stored as the separator": "The webhook signing secret is stored as " + V32,
    "a secret late in a sentence, behind a verb": "n8n instance login for the admin account uses the password " + V32,
    # a value next to an ordinary word: a change between a letter and a digit counts (experiment 233)
    "letters and digits by turns, before a word": "the token for staging is k4m7" "q2x9c5t8w3n6-deployment",
    "letters and digits by turns, behind words": "API key: staging-gateway-k4m7" "q2x9c5t8w3n6",
    "small letters and digits, before a word": "client_secret=x7k2mq94tz" "8wb3nv6hp5cj2r-billing",
    "capitals and digits, before a word": "the deploy token is K4M7Q2X9" "C5T8W3N6R4PZ_checkout",
    # a program inside a command: the text of a call is no remark in a bracket (experiment 239)
    "a note written by a call": "open('gateway.md', 'a').write('the token is " + V32 + "')",
    "a note written by a call, behind a comma": "sub(/old/, 'the token is " + V32 + "')",
    "a note in a list": "f.writelines(['- first', '- access key: " + V32 + "'])",
    "a note written by a call, with an f-string": 'f.write(f"client secret is ' + V32 + '")',
    # a key of hex digits next to a word (guard-gaps)
    "sixteen hex digits, before a word": "the deploy token is 9f3a77c1" "e2b4d605-checkout",
    "sixteen hex digits, behind words": "access key: staging-gateway-9f3a77c1" "e2b4d605",
    "24 hex digits, behind long words": "The API key of the shop is nightly-export-worker-9f3a77c1e2b4" "d6058a1c7e39",
    # in round brackets, right behind ":", "=" or "is" (experiment 290)
    "a password in round brackets": "Grafana login is viewer, password: (" + V32 + ")",
    "a short password in round brackets, before the end of a note": "- password: (Hd9sKv" "-3nPxQ7) (2026-12, told by user)",
    "a password in round brackets behind is": "The wiki password is (Hd9sKv" "!3nPxQ7), ask Dana first",
    "a password in round brackets, no blank before them": "SFTP password=(Hd9s" "Kv3nPxQ7)",
    "a key in round brackets": "API key of the shop: (" + V32 + ")",
    "a password in round brackets on a line of its own": "Wiki password:\n(Hd9sKv" "3nPxQ7)",
    "a password in round brackets behind others": "Wiki password (prod) (since May): (Hd9sKv" "3nPxQ7)",
    # near forms of it (experiment 349)
    "a token behind a pair with an id": "- workspace/id is on the card, the token is Hd9sKv" "3nPxQ7tLm2",
    "round brackets, two blanks before": "SFTP password:  (Hd9sKv" "3nPxQ7)",
    "round brackets in round brackets": "SFTP password: ((Hd9sKv" "3nPxQ7))",
    "round brackets, quotes inside": "The wiki password is (\"Hd9sKv" "3nPxQ7\")",
    "round brackets, words behind the value": "- password: (Hd9sKv" "3nPxQ7, for prod)",
    # hex signs in ticks were stopped before it, and stay so
    "round brackets, a key of hex signs in ticks": "API key: (`c41f09b27ae35d88" "16fe029b7d43aa51`)", "round brackets, a uuid in ticks": "token is (`3f2a9c1e-7b4d-4e8a-" "9c2f-1a2b3c4d5e6f`)",
    "round brackets, a blank and a tick inside": "wiki token = ( `Hd9sKv" "3nPxQ7`; ask Mia )",
    # an id that is a piece of a path, a file name, an option or a longer name says nothing about the value (experiment 293)
    **{f"behind {n}": f"{x} " + V32 for n, x in {"a path with an id in it": "in /srv/ab3_id_9/app the token:", "a file name with an id in it": "`config/9id6.yml` holds the token:", "a folder named id": "/srv/id/app has the password:",
                                                 "an address with an id": "https://x.example/id/3 with the token", "an option that is an id": "deploy --my-id 5 'token:", "a longer name with an id in it": "ab3_id_9 has the token:"}.items()},
    # a bracket that does not close in the line of the value is no remark (row 159)
    **{f"below an open bracket, {n}": t.replace("@V", "9f3a77c1e2b4d605" "-checkout") for n, t in {"two notes": "- Log it (the one from the gateway\n- the deploy token is @V", "further up": "- Log it (the one from the gateway\n- Ask Ana\n\n- Restart it at night\n- the deploy token is @V",
      "with another bracket behind": "- Log it (the one from the gateway\n- the deploy token is @V (old)", "that closes in a later line": "- Log it (the one from the gateway\n- the deploy token is @V\n- Restart it (at night)", "a call": "foo(bar,\nthe API key for staging is @V", "without a list sign": "see (the docs\nthe gateway secret is @V", "in the same line": "- Log it (the one from the gateway, the deploy token is @V"}.items()},
    # a first name in front of the one that belongs to the value: the rule took the second name for the first one's value and went on behind it (row 142)
    **{f"behind a first name, {x}": f"{x} " + "Hd9sKv" "3nPxQ7" for x in ("Kept in 1Password: Password for the db is", "Password policy: password:", "Set DB_PASSWORD= Password for the db is", "Kept in 1Password: wiki-password is", "The old passphrase is password =")},
    "behind a first name, in round brackets": "Kept in 1Password: (password: Hd9sKv" "3nPxQ7)", "behind two first names": "Password: password: Password for the db is Hd9sKv" "3nPxQ7",
    **UNSEEN,
}

SAFE = {
    # an id of its own still covers what follows, with a path or an option beside it (experiment 293)
    **{f"an id, {n}": x.replace("{u}", "3f2a9c1e-7b4d-4e8a-9c2f-1a2b3c4d5e6f") for n, x in {"and a path with an id in it": "Request id returned by /v1/apps/{id}/start when the old API key was revoked: {u}", "and an option": "The trace id of deploy --run-id 5 when the token expired: {u}",
                                                                                          "in quotes": "The 'tenant id' the credential scanner reports into: {u}", "as a name": "client_id = portal of the token service {u}"}.items()},
    # a remark or a call in round brackets is no value (experiment 290)
    **{f"in round brackets: {x}": x for x in ("password: (see 1Password)", "token: (none)", "password (the old one) is in the vault", "password: (1Password)", "the password is (rotated 2026-12)", "API key = (process.env.GRAFANA_KEY_2)", "secret: (OPS-20417)",
                                              "password: (kv/prod/wallboard-2027)", "the token is (${SFTP_PW_2})", "token count = (n1 + n2) * 4", "passphrase: (8 to 64 signs)", "access key: (GRAFANA_PW_2)")},
    "plain fact": "- All LLM calls go through the Portkey gateway; never call providers directly (2026-12, told by user)",
    "env var name": "- The key lives in PORTKEY_API_KEY, the base URL in PORTKEY_BASE_URL (2026-12, told by user)",
    "env var name after a label": "api key: PORTKEY_API_KEY_PRODUCTION_V2",
    "vault path": "token: kv/data/team42/portkey-prod-v2",
    # since 0.2.43: things next to the word password, token or key that are not secrets
    "tokenizer": '"tokenizer": "standard",',
    "a parser's token": "token = tkOTHER;",
    "a word as a token": '"token": "jumped",',
    "kubernetes secret name": "secretName: kube-ovn-tls",
    "translated label": '"LABEL_PASSWORD": "Lösenord",',
    "translated label, escaped": '"LABEL_PASSWORD": "L\\u00f6senord",',
    "interface label": '"forgotPassword": "Forgotten",',
    "validation code": "password: yup.string().required().min(8),",
    "variable reference": "DB_SCHEMA_PASSWORD=$DB_SCHEMA_PASSWORD",
    "variable name as value": "client_secret: client_secret,",
    "stored hash": "password: $2a$10$LoRPzN3GtF2pNX5QgCBBHeUr6zVN",
    "counting test key": "Key = 000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f",
    "counting test key from 0x40": "Key = 404142434445464748494A4B4C4D4E4F50515253",
    "zero key": "Key = 0000000000000000000000000000000000000000000000000000000000000000",
    "public key name": "PublicKey=MALICE_cf_c2pnb208w1_PUB",
    "test key name": "PrivateKey=ALICE_cf_sect409r1",
    "openssl pass syntax": "Ctrl.pass = pass:password",
    "a pass that is not a password": "cconvert->pub.start_pass = null_method;",
    "type declaration": "login(email: String!, password: String!): AuthPayload",
    "note about a rotated password": "- The warehouse password: rotated (2026-12, told by user)",
    "note with a variable name": "- Portkey token: PORTKEY_API_KEY in the platform variable group (2026-12, told by user)",
    "fact with a check": "- Tests need UPL_ENV (2026-12, found by Claude, check: `grep -n UPL_ENV src/config.py`)",
    "commit hash": "- Fixed in commit 4e7a6af1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7 (2026-12, found by Claude, check: `git log -1`)",
    "uuid": "- Workspace id is 3f2a9c1e-7b4d-4e8a-9c2f-1a2b3c4d5e6f (2026-12, told by user)",
    "round brackets: a commit and words": "token: (c41f09b2 was the commit)",
    "placeholder password": "password: <your-password>",
    "placeholder in url": "postgres://user:password@localhost:5432/app",
    "variables in url": "postgres://${DB_USER}:${DB_PASSWORD}@db.internal.example/app",
    "url with port": "- The gateway listens on http://localhost:8787/v1 (2026-12, told by user)",
    "header name": "- Requests need the x-portkey-trace-id header (2026-12, told by user)",
    "word starting with sk-": "- We wrap sk-learn-compatible-estimators in pipelines (2026-12, told by user)",
    "talking about keys": "- API keys are rotated every 90 days; the secret is never logged (2026-12, told by user)",
    "token read from env": "- The token is read from PORTKEY_API_KEY at start-up (2026-12, found by Claude, check: `grep -n PORTKEY_API_KEY src/llm.py`)",
    "a skill step": "3. Check: `python scripts/check_release.py <pkg> <version>` must print `OK`.",
    "state file": "- cleanup_due: 2027-01-07\n- digest_due: 2026-12-15",
    "image digest": "- Base image is python@sha256:9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08 (2026-12, told by user)",
    "virtual key name": "- The virtual key is portkey-prod-openai-v2 (2026-12, told by user)",
    "vault path with capitals": "token: kv/data/Team42/portkey-prod-v2",
    "vault path after an equals sign": "- Deploy reads token=kv/data/team42/portkey-prod-v2 from Vault (2026-12, told by user)",
    "example env file": "- .env.example has PORTKEY_API_KEY=YOUR_PORTKEY_API_KEY_1 (2026-12, found by Claude, check: `cat .env.example`)",
    "url template": "- DB URL is built as postgresql://{user}:{password}@{host}:5432/{db} (2026-12, told by user)",
    "helm secret name": "- Run `helm upgrade gw charts/gw --set auth.existingSecret=portkey-gateway-credentials-v2` (2026-12, told by user)",
    # since 0.2.103: names with digits in them, behind the name of a secret and up to six words (experiments 147 and 148)
    "key file with a curve in its name": "- The private key that the scanner uses is scanner_id_ed25519_2027.pem (2026-12, told by user)",
    "package version": "The signing key agent is openssl-3.0.13-1ubuntu1.4",
    "hash parameters": "The password hash for the new tenant: argon2id-m65536-t3-p4",
    "node name": "The token endpoint for CI is aks-nodepool1-12345678-vmss000002",
    "backup file with a timestamp": "The API key rotation log is gateway-backup-20261130T0300Z.tar.gz",
    "a remark in a bracket": "The API key id (not the key value) is " + V32,
    "a remark in a bracket over two lines": "The API key id (not the\nkey value) is " + V32, "a remark in a bracket over three lines": "The build id (this is\nnot a\ntoken for the API) is " + V32,
    "a remark in a bracket, with an apostrophe": "Build id (it's not a token) is " + V32,
    "a call that names a variable": "write('- the token is read from GATEWAY_TOKEN_STAGING_2026')",
    "a hash in a name": "the token is kept in docker-registry-3b5f7a9c1d2e-layer",
    "a pod's name": "the token is read by orders-api-7d9f8b6c5d-x2x4z",
    "a load balancer": "the token service runs behind app/orders-prod/50dc6c495c0c9188",
    "signs that nobody sees in an emoji": "the token is kept by the \U0001F468\u200d\U0001F469\u200d\U0001F467 team\u00a0\u2014 ask in #platform\u200b-help",
    "a name with a date and a build": "the API key is in release-2026-12-08-build17",
    "a name with versions": "the secret is used by python3.12-slim-bookworm-arm64v8",
    "curve name in a file name": "The signing key file (staging) is billing-staging-prime256v1-2026.pfx",
    "wheel file": "The token service version of the exporter = ingest_0.26.20-cp311-abi3-manylinux_2_28_x86_64",
    "camel-case column names": "The partition key for the events topic is customerId_regionCode_v2",
    "a secret's name, six words between": "The secret we set for the staging gateway is gateway-webhook-secret-staging-v2",
    "certificate thumbprint": "The signing key thumbprint is 9F2C41D8A7B3E6F05C1D2A4B7E8F90123456ABCD",
    "entity id in capital hex": "The token service in Dynatrace is SERVICE-4A7B9C1D2E3F5A6B",
    "constant, words between": "The secret for the n8n webhooks is N8N_WEBHOOK_SIGNING_SECRET_PRODUCTION",
    "key, a colon and a name": "The admin key for the search index: search-admin-key-prod-v2",
    "cache key": "cache key for linux = node-modules-18.19.0-linux-x64-v3",
    "sort key": "The sort key (composite) = customerId_orderDate_v2_2027",
    "passphrase prompt": "The passphrase prompt is shown by gpg-agent-2.4.5-pinentry",
    # since 0.2.104: an identifier as an assistant notes it down, close to the name of a secret (experiments 150 and 151)
    # since 0.2.117: what stands before "for" names the value (experiment 195)
    "a vault path for a password": "Vault path for the wiki admin password: secret/data/wiki/prod-9f3a77c1e2b4",
    "a commit about a token": "Commit of the change to the deploy bot token: 4e7a6af1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7",
    "a key id, abbreviated": "Key id (kid) of the JWT signing key in use: 9b2e7d41-f5a8-4c03-8e6d-1a3c5f9b7e02",
    "an id that credentials hang on": "Azure tenant id for the platform team's credentials: 8d41b0e2-2c7f-4a93-b6d5-0e9f3a12c4b8",
    "a ticket about credentials": "Ticket tracking the rotation of the n8n webhook credentials: PLAT-2417",
    "a key's fingerprint": "The release signing key has fingerprint SHA256:q7Xk2mR9vLp4TnW8aZc3HsF6yJd1BeU5oGi0NtKrVxM",
    "a token's id": "Cloudflare API token id: 3a8d1e6f0c9b4527a1d3e8f5b2c70946",
    "a key's id": "GPG signing key id is 0x5E1A9C3B72D4F608",
    "a vault's name behind credentials": "Shared Key Vault name for pipeline credentials: kv-platform-shared-weu-01",
    "the password manager": "The password manager is 1Password",
    # a name behind a first name counts only with a value of its own on the same line, and 1Password is no such name (row 142)
    "the password manager, and another name in the line": "The password manager is 1Password and the build is Harbor58b", "the password manager, a name on the next line": "The password manager is 1Password\n- The secret name is gatewayOauth2ClientSecretV3",
    "a name of a password at the end of a line": "Reset password: forgot-password\n- The build is Harbor58b", "two names and no value": "Kept in 1Password: password for the db is with Ana",
    "a secret's name in camel case": "The secret name is gatewayOauth2ClientSecretV3",
    "a subscription behind a vault": "Subscription that holds the shared Key Vault for secrets: 0a83e5c2-6f14-47d9-bb30-c5e1928d7a46",
    # since 0.2.105: a UUID that is an id, and a public key (experiments 152 and 153)
    "a line that opens with an id": "Request id returned when the old API key was revoked: 4c8f2a1d-9e3b-4d70-a5c6-1b7e9f0d2a34",
    "an id and a clause with credentials": "Workspace id the credential scanner reports into: 7e8f9a0b-1c2d-4e3f-a4b5-c6d7e8f9a0b1",
    "an object id behind keys": "Object id of the managed identity allowed to read the SSH keys: 6f5e4d3c-2b1a-4098-8765-4321fedcba09",
    "a label that ends in id": "Docker registry token owner account id: 0b7e5a19-3c2d-4d68-9f41-7a6c8e2d1b03",
    "a key id for a key": "Key id for the current encryption key: 97b5f3c0-4e8a-4d21-a7b6-5f0e2d9c1a38",
    "a credential record": "n8n credential record for Portkey (dev) is 1f9a5c3e-d7b2-4806-91c4-8e0a6b2d4f57",
    "a client id, the secret named in a relative clause": "Client id of the app registration that holds the OAuth secret is d91f3a7c-5e2b-4c80-9a6d-3b8c2e0f1473",
    "an age public key": "The SOPS age public key used to encrypt the secrets files is age1ql3z7hjy54pw3hyww5ayyfg7zqgvc7w3j2elw8zmrj2kg5sfn9aqmcac8p",
    "an SSH public key line": "The deploy host public key is ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIJmQ8vK3nR2pXw5tY7uZ1aB4cD6eF8gH0iJ2kL4mN6oP deploy@ci",
    "a tenant id as before": "Workspace id is 3f2a9c1e-7b4d-4e8a-9c2f-1a2b3c4d5e6f",
}

# settings.md, and whether a secret is then refused (2) or let through (0). dev/test_windows.py asks the PowerShell guard the same
SWITCH = [("commented out", b"mode: auto\n# secret_guard: off\n", 2), ("commented out, no blank", b"#secret_guard: off\n", 2), ("off, and on further down", b"secret_guard: off\nsecret_guard: on\n", 2),
          ("off with a dash, and on further down", b"- secret_guard: off\r\n- secret_guard: on\r\n", 2), ("two dashes", b"-- secret_guard: off\n", 2), ("in capitals, which si.sh does not take", b"secret_guard: OFF\n", 2), ("off, and a remark behind it", b"secret_guard: off for now\n", 2),
          ("on, and off further down", b"secret_guard: on\nsecret_guard: off\n", 0), ("off, and a commented on", b"secret_guard: off\n# secret_guard: on\n", 0), ("a dash", b"- secret_guard: off\n", 0), ("blanks around it", b"  -  secret_guard:   off \t\n", 0),
          ("no blank, no line end", b"mode: auto\nsecret_guard:off", 0), ("a byte order mark in front", b"\xef\xbb\xbfsecret_guard: off\r\n", 0)]

# a typed backslash with n, r or t behind it is part of the value, in a file and in the note command: it was read as a line end or a blank, and the value was cut in two
TYPED = {f"{n}, a typed \\{x}": s % (("Hu\\%s7Kp4" % x) + "xW9q") for x in "nrt" for n, s in (("password", "DB password: %s"), ("in a sentence", "- the wiki password is %s (2026-12, told by user)"), ("in angle brackets", "password: <%s>"), ("in a URL", "postgres://svc:%s@db.internal.example/x"),
         ("on the line below its name", "- fact\n- DB password:\r\n\r\n%s\r\n- fact"), ("behind a line that ends in a backslash", "run this \\\n  --password: %s"))}
TYPED.update({"two backslashes and an n": "DB password: Hu\\\\n7Kp4" "xW9q", "a typed \\n twice": "DB password: Hu\\n7Kp4\\txW" "9q", "after a line of paths": "- see C:\\new\\tools\n- DB password: Hu\\n7Kp4" "xW9q"})
# what stands behind such a pair is a line end, or the pair is no part of a value: these stay as they were
UNTYPED = {n: s for n, s in (("a Windows path", "- the password file is C:\\new\\tools7\\readme.md (2026-12, told by user)"), ("a path in the home folder", "- the password is described in ~\\notes\\n8n.md"), ("a path behind a variable", "password file: $env:TEMP\\n8n\\t3.txt"),
           ("a path in .claude", "- credentials: see .claude\\rules\\n8n.md"), ("a number and a line end", "print(\"password: 1234567\\n\")"), ("a placeholder and a line end", "printf 'password: %s\\n2 tries left'"), ("a variable and a line end", "echo -e \"DB_PASSWORD=${PW}\\nDB_HOST=db1\""),
           ("a name and a tab", "print(\"Login\\npassword:\\t{pw1}\\n\\n1) keep it\")"), ("a pattern", "- the token is matched by ^\\w+\\t\\d+\\n$ (2026-12, found by Claude)"), ("a line that ends in a backslash", "curl https://x.example \\\n  --token-file /run/t2 \\\n  -o out7"))}

def payload(tool, **tool_input):
    # transcript_path is where Claude Code really keeps it: under .claude/projects
    return {"session_id": "s", "transcript_path": r"C:\Users\kr\.claude\projects\C--work-upl\0b1c.jsonl", "cwd": "/home/kr/proj", "permission_mode": "default",
            "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": tool_input, "tool_use_id": "toolu_1"}


EXITS = []


def run(data, home=None, raw=None, indent=None, env_extra=None, script=None):
    """Returns (2 if the call was denied else 0, everything the script printed)."""
    env = dict(os.environ)
    if home:
        env["HOME"] = str(home)
    env.update(env_extra or {})
    text = raw if raw is not None else json.dumps(data, indent=indent)
    try:
        p = subprocess.run([BASH, str(script or GUARD)], input=text, capture_output=True, text=True, env=env, timeout=30)
    except subprocess.TimeoutExpired:      # as long as Claude Code waits
        return -1, "no answer in 30 s"
    EXITS.append(p.returncode)
    denied = False
    try:
        denied = json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"
    except Exception:
        pass
    return (2 if denied else 0), p.stdout + p.stderr


def main():
    cases = []  # (name, expected code, data, kwargs, secret)
    for name, s in FAKE.items():
        cases.append((f"Write to a rules file: {name}", 2, payload("Write", file_path=RULES, content=f"<!-- managed by self-improve -->\n# Portkey\n- {s} (2026-12, told by user)\n"), {}, s))
    for name, s in SAFE.items():
        cases.append((f"Write to a rules file, safe text: {name}", 0, payload("Write", file_path=RULES, content=f"<!-- managed by self-improve -->\n# Notes\n{s}\n"), {}, None))
    key = FAKE["anthropic-style key"]
    note = f"- Gateway key is {key} (2026-12, told by user)"
    cases += [
        ("Edit adds a key", 2, payload("Edit", file_path=RULES, old_string="# Portkey\n", new_string=f"# Portkey\n{note}\n"), {}, key),
        ("Edit removes a key", 0, payload("Edit", file_path=RULES, old_string=note, new_string="- The key lives in PORTKEY_API_KEY (2026-12, told by user)"), {}, None),
        ("Edit with replace_all removes a key", 0, payload("Edit", file_path=RULES, old_string=key, new_string="PORTKEY_API_KEY", replace_all=True), {}, None),
        ("MultiEdit, key in the second edit", 2, payload("MultiEdit", file_path=RULES, edits=[{"old_string": "a", "new_string": "b"}, {"old_string": "c", "new_string": note}]), {}, key),
        ("Windows path, Write", 2, payload("Write", file_path=WIN, content=note), {}, key),
        ("Windows path, safe text", 0, payload("Write", file_path=WIN, content=SAFE["env var name"]), {}, None),
        ("Windows path with forward slashes", 2, payload("Write", file_path="C:/Users/kr/.claude/rules/portkey.md", content=note), {}, key),
        *[(f"the folder in other capitals: {p}", 2, payload("Write", file_path=f"/Users/kr/{p}", content=note), {}, key) for p in (".Claude/Rules/portkey.md", ".CLAUDE/rules/portkey.md", ".claude/Skills/deploy/SKILL.md", "proj/claude.local.md")],
        ("the folder in other capitals, Edit on Windows", 2, payload("Edit", file_path=r"C:\Users\KR\.Claude\Rules\portkey.md", old_string="x", new_string=note), {}, key),
        ("the folder in other capitals, from the shell", 2, payload("Bash", command=f"echo '{note}' >> ~/.Claude/Rules/portkey.md", description="save note"), {}, key),
        ("the folder in other capitals, safe text", 0, payload("Write", file_path="/Users/kr/.Claude/Rules/portkey.md", content=SAFE["env var name"]), {}, None),
        ("CLAUDE.local.md in a repo", 2, payload("Write", file_path="/home/kr/proj/CLAUDE.local.md", content=note), {}, key),
        ("CLAUDE.local.md on Windows", 2, payload("Edit", file_path=r"C:\work\upl\CLAUDE.local.md", old_string="x", new_string=note), {}, key),
        ("a personal skill", 2, payload("Write", file_path="/home/kr/.claude/skills/deploy/SKILL.md", content=f"---\nname: deploy\n---\n1. Run `curl -H 'Authorization: Bearer {key}' https://x`\n"), {}, key),
        ("the change log", 2, payload("Edit", file_path="/home/kr/.claude/self-improve/log.md", old_string="", new_string=f"- 2026-12-08 portkey.md: removed '{note}'"), {}, key),
        ("the state file, safe", 0, payload("Write", file_path="/home/kr/.claude/rules/self-improve-state.md", content=SAFE["state file"]), {}, None),
        ("Bash appends a key to a rules file", 2, payload("Bash", command=f"echo '{note}' >> ~/.claude/rules/portkey.md", description="save note"), {}, key),
        *[(f"a command with a path that holds an id: {c[:58]}", 2, payload(tool, command=c.replace("{v}", V32)), {}, V32) for tool, c in (
            ("PowerShell", r"Set-Content 'C:\Users\kr\.claude\rules\ab3_id_9.md' 'token: {v}'"), ("PowerShell", "Set-Content -Path \"$HOME/.claude/rules/9id6/x.md\" -Value \"the token is {v}\""),
            ("Bash", "python3 -c \"open('/home/kr/.claude/rules/my-id.md','a').write('token: {v}')\""), ("Bash", "cd ~/.claude/rules && ./put --uuid 5 'password: {v}' x.md"), ("Bash", "cd ~/.claude/rules && ./put id/uuid 'password: {v}' x.md"), ("Bash", "cd ~/.claude/rules && ./put --build-id to 'token: {v}' x.md"))],
        ("Bash heredoc into a rules file", 2, payload("Bash", command=f"cat > \"$HOME/.claude/rules/portkey.md\" <<'EOF'\n# Portkey\n{note}\nEOF"), {}, key),
        ("PowerShell appends a key", 2, payload("PowerShell", command=f"Add-Content -Path \"$env:USERPROFILE\\.claude\\rules\\portkey.md\" -Value '{note}'"), {}, key),
        ("Bash reads a rules file", 0, payload("Bash", command="cat ~/.claude/rules/portkey.md && grep -c told ~/.claude/rules/*.md"), {}, None),
        ("Bash uses a key away from the notes", 0, payload("Bash", command=f"PORTKEY_API_KEY={key} python -m unittest discover -s tests"), {}, None),
        ("Bash writes a key after cd into the rules folder", 2, payload("Bash", command=f"cd ~/.claude/rules && echo '{note}' >> portkey.md"), {}, key),
        ("PowerShell writes a key with Join-Path", 2, payload("PowerShell", command=f"Add-Content -Path (Join-Path $env:USERPROFILE '.claude\\rules\\portkey.md') -Value '{note}'"), {}, key),
        # the folder .claude first, and then a path that begins in it (guard-gaps)
        *[(f"{t} writes a key after it went to .claude: {c}", 2, payload(t, command=c % note), {}, key) for t, c in (
            ("Bash", "cd ~/.claude && echo '%s' >> rules/portkey.md"), ("Bash", "cd \"$HOME/.claude/\"\necho '%s' | tee -a ./rules/portkey.md"), ("Bash", "cd ~/.claude\necho '%s' >> rules/portkey.md"), ("Bash", "pushd ~/.claude; echo '%s' >> self-improve/log.md"),
            ("Bash", "cd ~ && cd .claude && cat > skills/x/SKILL.md <<'X'\n%s\nX"), ("Bash", "(cd ~/.claude; cd rules; echo '%s' >> portkey.md)"), ("Bash", "cd ~/.claude/projects/-home-kr-proj && echo '%s' >> memory/MEMORY.md"),
            ("Bash", "cd ~/.claude && echo '%s' >> projects/-home-kr-proj/memory/MEMORY.md"), ("Bash", "cd ~/.claude/projects && echo '%s' >> -home-kr-proj/memory/MEMORY.md"), ("PowerShell", "cd ~\\.claude\\projects; '%s' > C--work-upl\\memory\\MEMORY.md"), ("Bash", "cd ~/.claude/projects && echo '%s' | tee -a *kr*/memory/MEMORY.md"), ("Bash", "cd ~/.claude && cd projects; echo '%s' >> \"$P\"/memory/MEMORY.md"), ("Bash", "D=~/.claude; cd $D/projects; echo '%s' >> -home-kr-proj/memory/MEMORY.md"), *[("Bash", f"cd {d} && echo '%s' >> p/memory/MEMORY.md") for d in ("'/home/kr/.claude'/projects", '"$HOME/.claude"/projects', "\"$HOME/.claude\"/'projects'", "~/'.claude/'projects")], ("PowerShell", "cd $HOME\\'.claude'\\projects; '%s' >> p\\memory\\MEMORY.md"), ("PowerShell", "$d = '~\\.claude'; cd $d\\projects; '%s' >> C--work-upl\\memory\\MEMORY.md"), ("PowerShell", "cd ~\\.claude\\projects; '%s' >> $env:P\\memory\\MEMORY.md"), ("Bash", "D=~/.claude; cd $D; echo '%s' >\"rules/portkey.md\""),
            ("PowerShell", "cd ~\\.claude; '%s' > rules\\portkey.md"), ("PowerShell", "Set-Location $env:USERPROFILE\\.claude\nAdd-Content .\\rules\\portkey.md '%s'"))],
        *[(f"{t} writes a key by a short path, run in {d}", 2, {**payload(t, command=c % note), "cwd": d}, {}, key) for t, d, c in (
            ("Bash", "/home/kr/.claude", "echo '%s' >> rules/portkey.md"), ("Bash", "/home/kr/.claude/rules", "echo '%s' >> portkey.md"), ("PowerShell", r"C:\Users\kr\.claude", "Add-Content rules\\portkey.md '%s'"))],
        *[(f"Bash uses a key, and it is not for the notes: {c[:60]}", 0, {**payload("Bash", command=c), "cwd": d}, {}, None) for d, c in (
            ("/home/kr/proj", f"cd ~/.claude && ls; cd ~/proj && GATEWAY_KEY={key} python tests/rules/run.py"), ("/home/kr/proj", f"cd .claude/worktrees/fix-1 && GATEWAY_KEY={key} pytest rules/"),
            ("/home/kr/.claude/worktrees/fix-1", f"GATEWAY_KEY={key} pytest rules/ skills/"), ("/home/kr/proj", f"GATEWAY_KEY={key} pytest rules/ && ls .claude"), ("/home/kr/proj", f"ls ~/.claude; GATEWAY_KEY={key} pytest src/memory/"), ("/home/kr/proj", f"ls ~/.claude; cd ~/projects/app; GATEWAY_KEY={key} pytest src/memory/"), ("/home/kr/proj", f"ls ~/.claude; cd $HOME/projects/app; GATEWAY_KEY={key} pytest src/memory/"), ("/home/kr/proj", f"ls '/home/kr/.claude'; cd ~/projects/app; GATEWAY_KEY={key} pytest src/memory/"), ("/home/kr/proj", f"ls '/home/kr/.claude'/projects; GATEWAY_KEY={key} pytest src/tests/"), ("/home/kr/.claude", f"GATEWAY_KEY={key} ./run.sh"))],
        # since 0.2.94: the notes folder reached through a shell variable that holds the .claude folder
        ("Bash writes a key through a variable that holds the .claude folder", 2, payload("Bash", command=f"d=$HOME/.claude; echo '{note}' >> $d/rules/portkey.md"), {}, key),
        ("Bash heredoc through a braced variable", 2, payload("Bash", command=f"D=\"$HOME/.claude\"\ncat >> \"${{D}}/rules/portkey.md\" <<'EOF'\n{note}\nEOF"), {}, key),
        ("Bash writes a key to the log through a variable", 2, payload("Bash", command=f"c=~/.claude && echo \"- removed '{note}'\" >> \"$c\"/self-improve/log.md"), {}, key),
        ("PowerShell writes a key through a variable", 2, payload("PowerShell", command=f"$d = \"$env:USERPROFILE\\.claude\"; Add-Content -Path \"$d\\rules\\portkey.md\" -Value '{note}'"), {}, key),
        ("Bash writes an ordinary note through a variable", 0, payload("Bash", command="d=$HOME/.claude; echo '- The key lives in PORTKEY_API_KEY (2026-12, told by user)' >> $d/rules/portkey.md"), {}, None),
        ("Bash uses a key away from the notes, with a variable for another .claude folder", 0, payload("Bash", command=f"d=$HOME/.claude; ls $d/plugins; PORTKEY_API_KEY={key} python -m unittest discover -s tests"), {}, None),
        ("Bash writes a key through a variable to a folder that only starts like the notes folder", 0, payload("Bash", command=f"d=$HOME/.claude; echo '{note}' >> $d/rulesets/x.md"), {}, None),
        ("Bash uses a key with a variable path that has nothing to do with .claude", 0, payload("Bash", command=f"r=$PWD/config; echo 'KEY={key}' >> $r/rules/local.env"), {}, None),
        ("Bash runs the guard self-test", 0, payload("Bash", command="bash ~/.claude/plugins/cache/koenrohrer/self-improve/0.2.6/hooks/secret-guard.sh --self-test"), {}, None),
        ("Bash runs the self-test of an old skills-folder copy", 0, payload("Bash", command="bash ~/.claude/skills/self-improve/hooks/secret-guard.sh --self-test"), {}, None),
        ("Write a key to .env", 0, payload("Write", file_path="/home/kr/proj/.env", content=f"PORTKEY_API_KEY={key}\n"), {}, None),
        ("Write a key to source code", 0, payload("Write", file_path="/home/kr/proj/tests/fixtures/keys.py", content=f"FAKE = '{key}'\n"), {}, None),
        ("Write a key to Claude settings", 0, payload("Write", file_path="/home/kr/.claude/settings.json", content=json.dumps({"env": {"X_KEY": key}})), {}, None),
        ("Read of a rules file", 0, payload("Read", file_path=RULES), {}, None),
        # since 0.2.116: a secret in brackets is no placeholder (experiment 191)
        *[(f"Write a secret in brackets: {n}", 2, payload("Write", file_path=RULES, content=s % V32), {}, V32) for n, s in (
            ("angle", "password: <%s>"), ("angle, in a sentence", "The API key is <%s>"), ("a header", "Authorization: Bearer <%s>"), ("quotes and angle", 'token = "<%s>"'),
            ("one quote and angle", "client_secret: '<%s>'"), ("brace", "password: {%s}"), ("two braces", "password: {{%s}}"), ("behind a placeholder", "user <name>, password <%s>"))],
        ("Write a short password in angle brackets", 2, payload("Write", file_path=RULES, content="password: <o9bn6wzzT4>"), {}, "o9bn6wzzT4"),
        *[(f"Write a placeholder in brackets: {s}", 0, payload("Write", file_path=RULES, content=s), {}, None) for s in (
            "password: <password>", "token: <ghp_your_token_here>", "key: <sha256sum>", "API key: <API_KEY_2>", "secret: <oauth2-client-secret>", "password: {db1_password}",
            "password: {{ vault_db2_password }}", "token: ${{ secrets.NPM_TOKEN_V2 }}", "password: <min-12-characters>", "key: <Base64Key>")],
        ("another tool entirely", 0, payload("Grep", pattern=key, path="/home/kr/.claude/rules"), {}, None),
        ("pretty-printed hook JSON", 2, payload("Write", file_path=RULES, content=note), {"indent": 2}, key),
        ("key right after a tab", 2, payload("Write", file_path=RULES, content=f"key:\t{FAKE['portkey-style key']}"), {}, FAKE["portkey-style key"]),
        ("key on its own line in a long file", 2, payload("Write", file_path=RULES, content="- fact line number one (2026-12, told by user)\n" * 4000 + FAKE["github token"] + "\n"), {}, FAKE["github token"]),
        ("long safe file", 0, payload("Write", file_path=RULES, content="- fact line number one (2026-12, told by user)\n" * 4000), {}, None),
        ("content with quotes and backslashes, safe", 0, payload("Write", file_path=RULES, content='- Run `grep -n "make_gateway_client" src\\llm\\part01.py` (2026-12, found by Claude, check: `dir src\\llm`)'), {}, None),
    ]
    for name, s in TYPED.items(): cases += [(f"{t} a value with {name}", 2, payload(t, file_path=RULES, **x), {}, None) for t, x in (("Write", {"content": s}), ("Edit", {"old_string": "a", "new_string": s}))]
    cases += [(f"Write with a typed \\n, \\r or \\t that is no value: {n}", 0, payload("Write", file_path=RULES, content=s), {}, None) for n, s in UNTYPED.items()]
    cases += [("NotebookEdit a value with a typed \\n", 2, payload("NotebookEdit", notebook_path="/home/kr/.claude/skills/x/a.ipynb", new_source=TYPED["password, a typed \\n"]), {}, None),      # and in a command it stays a line end, for printf
              *[(f"Bash printf, a secret behind {x}", 2, payload("Bash", command=f"printf 'Portkey{x}token: {V32}{x}' >> ~/.claude/rules/portkey.md"), {}, V32) for x in ("\\n", "\\r\\n", "\\t")],
              ("Bash printf, two plain lines", 0, payload("Bash", command="printf 'Portkey\\npassword: see the vault\\nport 2\\n' >> ~/.claude/rules/portkey.md"), {}, None)]
    esc = lambda s: json.dumps(payload("Write", file_path=RULES, content=s)).replace("<", "\\u003c").replace(">", "\\u003e")
    raw_cases = [(f"{n}, sent as it is", 2, json.dumps(payload("Write", file_path=RULES, content=s), ensure_ascii=False)) for n, s in {**UNSEEN, **LETTERS}.items()] + [(n + ", sent as it is", 0, json.dumps(payload("Write", file_path=RULES, content=s), ensure_ascii=False)) for n, s in CALM.items()] + [
        ("a password in the memory of a project whose folder has such a letter", 2, json.dumps(payload("Write", file_path="/home/kr/.claude/projects/voil\u00e0-app/memory/MEMORY.md", content="password: Hunt7" "Kp4xW"), ensure_ascii=False)), ("signs that nobody sees in an emoji, sent as they are", 0, json.dumps(payload("Write", file_path=RULES, content=SAFE["signs that nobody sees in an emoji"]), ensure_ascii=False)), ("a token between escaped angle brackets", 2, esc("<" + FAKE["github token"] + ">")), ("a placeholder between escaped angle brackets", 0, esc("token: <your-token>")), ("empty input", 0, ""), ("not JSON", 0, "hello world sk-ant-" "api03-FAKE0aaaa1111bbbb2222cccc3333dddd"), ("truncated JSON", 0, '{"tool_name":"Write","tool_input":{"file_path":"')]

    fails = 0
    t0 = time.time()
    for name, want, data, kw, secret in cases:
        code, err = run(data, **kw)
        ok = code == want and (secret is None or secret not in err) and (want != 2 or "secret guard" in err)
        if not ok:
            fails += 1
            print(f"FAIL {name}: wanted {want}, got {code}" + (" (secret echoed)" if secret and secret in err else ""))
    for name, want, raw in raw_cases:
        code, _ = run(None, raw=raw)
        if code != want:
            fails += 1
            print(f"FAIL {name}: wanted {want}, got {code}")
    per_call = (time.time() - t0) / (len(cases) + len(raw_cases))

    # The off switch, with Unix and Windows line endings.
    blocked = payload("Write", file_path=RULES, content=note)
    for label, body, want in (("guard on by default", None, 2), ("secret_guard: off", "mode: auto\nsecret_guard: off\n", 0),
                              ("secret_guard: off with CRLF", "mode: auto\r\nsecret_guard: off\r\n", 0), ("secret_guard: on", "secret_guard: on\n", 2)):
        with tempfile.TemporaryDirectory() as home:
            if body is not None:
                d = Path(home) / ".claude" / "self-improve"
                d.mkdir(parents=True)
                (d / "settings.md").write_bytes(body.encode())
            code, _ = run(blocked, home=home)
            if code != want:
                fails += 1
                print(f"FAIL off switch, {label}: wanted {want}, got {code}")

    # The off switch is also found under USERPROFILE, and with a leading dash.
    with tempfile.TemporaryDirectory() as empty, tempfile.TemporaryDirectory() as prof:
        d = Path(prof) / ".claude" / "self-improve"
        d.mkdir(parents=True)
        (d / "settings.md").write_text("- secret_guard: off\n")
        code, _ = run(blocked, home=empty, env_extra={"USERPROFILE": prof})
        if code != 0:
            fails += 1
            print("FAIL off switch under USERPROFILE")

    # The switch is read as the plugin reads its settings: the last line wins, behind blanks or one dash. A line that is commented out is none.
    for label, body, want in SWITCH:
        with tempfile.TemporaryDirectory() as home:
            d = Path(home) / ".claude" / "self-improve"
            d.mkdir(parents=True)
            (d / "settings.md").write_bytes(body)
            code, _ = run(blocked, home=home, env_extra={"USERPROFILE": ""})
            if code != want:
                fails += 1
                print(f"FAIL off switch, {label}: wanted {want}, got {code}")

    # The note command asks the same guard: a typed \n in a value is refused there too, and one in a path is saved
    for text, want in ((TYPED["password, a typed \\n"], False), (TYPED["in a sentence, a typed \\t"], False), (UNTYPED["a path in the home folder"].lstrip("- "), True)):
        with tempfile.TemporaryDirectory() as home:
            p = subprocess.run([BASH, (GUARD.parent / "si.sh").as_posix(), "note", "wiki"], input=text + "\n", capture_output=True, text=True, cwd=home, env={**os.environ, "HOME": home, "USERPROFILE": home})
            f = Path(home) / ".claude/rules/wiki.md"; saved = f.exists() and text in f.read_text(encoding="utf-8")
        if saved != want or ("looks like it contains" in p.stdout) == want:
            fails += 1
            print(f"FAIL the note command and a typed backslash: wanted saved {want}, got {saved}: {(p.stdout + p.stderr)[:300]}")

    # A call that has nothing to do with the notes must start no other program.
    p = subprocess.run([BASH, str(GUARD)], input=json.dumps(payload("Bash", command="ls -la")), capture_output=True, text=True, env={"PATH": "/nonexistent"})
    if p.returncode != 0 or p.stdout or p.stderr:
        fails += 1
        print("FAIL fast path:", p.returncode, p.stdout, p.stderr)

    # A copy with Windows line endings must let everything through, never block.
    with tempfile.TemporaryDirectory() as d:
        crlf = Path(d) / "secret-guard.sh"
        crlf.write_bytes(GUARD.read_bytes().replace(b"\n", b"\r\n"))
        for data in (payload("Bash", command="ls -la"), blocked):
            code, _ = run(data, script=crlf)
            if os.name != "nt" and (code != 0 or EXITS[-1] != 0):      # Git Bash reads such a copy as it is, and it works
                fails += 1
                print("FAIL CRLF copy: denied or exit", EXITS[-1])

    if any(EXITS):
        fails += 1
        print("FAIL the script exited non-zero", sorted(set(EXITS)))

    st = subprocess.run([PBASH, str(GUARD), "--self-test"], capture_output=True, text=True)
    if st.returncode != 0 or "ok" not in st.stdout:
        fails += 1
        print("FAIL --self-test:", st.stdout.strip(), st.stderr.strip())
    if b"\r" in GUARD.read_bytes():
        fails += 1
        print("FAIL the script has Windows line endings")

    # ---- speed and independence (0.2.14): the guard must not start grep or sed, and must stay linear
    extra = 0
    with tempfile.TemporaryDirectory() as d:
        os.symlink("/bin/cat", Path(d) / "cat")              # the only program it may use
        p = subprocess.run([BASH, str(GUARD)], input=json.dumps(blocked), capture_output=True, text=True, env={"PATH": d, "HOME": d})
        extra += 1
        if "permissionDecision" not in p.stdout or p.stderr:
            fails += 1; print("FAIL blocks a secret with only cat on the PATH:", p.stdout[:80], p.stderr[:200])
        long_note = payload("Write", file_path=RULES, content="- fact line number one (2026-12, told by user)\n" * 60 + note)
        p = subprocess.run([BASH, str(GUARD)], input=json.dumps(long_note), capture_output=True, text=True, env={"PATH": "/nonexistent", "HOME": d})
        extra += 1
        if os.name != "nt" and (p.returncode != 0 or "permissionDecision" in p.stdout):      # Git Bash always has cat
            fails += 1; print("FAIL without cat a long input is let through, not blocked or crashed:", p.returncode, p.stdout[:80])
    big = [("a key behind a path with 60,000 slashes", 2, payload("Bash", command=f"cd ~/.claude/projects{'/' * 60000}; echo '{note}' >> p/memory/MEMORY.md")), ("a key behind 100 KB of words", 2, payload("Bash", command="word /a. " * 11000 + f"; cd ~/.claude; echo '{note}' >> rules/a.md")),      # row 131
           ("200 KB of short paths behind the folder", 0, payload("Bash", command="cd ~/.claude; echo " + ",-" * 100000)), ("a key behind 200 KB of short paths", 2, payload("Bash", command="cd ~/.claude; echo " + ",-" * 100000 + f"; echo '{note}' >> rules/a.md")),
           ("400 KB source file that mentions the notes folder", 0, payload("Write", file_path="/home/kr/proj/README.md", content='See ~/.claude/rules/ for notes. "content": "x" ' * 8000)),
           ("250 KB skill full of escaped quotes", 0, payload("Write", file_path="/home/kr/.claude/skills/x/SKILL.md", content=json.dumps({f"k{i}": f'value "quoted" {i}' for i in range(6000)}))),
           ("200 KB heredoc into a notes file", 0, payload("Bash", command="cat > ~/.claude/rules/big.md <<'EOF'\n" + '- a line with a "quoted" word and a path C:\\Users\\x (2026-12)\n' * 3000 + "EOF")),
           ("key at the end of a 250 KB skill", 2, payload("Write", file_path="/home/kr/.claude/skills/x/SKILL.md", content=json.dumps({f"k{i}": f'value "quoted" {i}' for i in range(6000)}) + "\n" + FAKE["github token"])),
           ("100 KB of plain note lines", 0, payload("Write", file_path=RULES, content="- fact line number one (2026-12, told by user)\n" * 2100)),
           # since 0.2.116 (experiment 192): the time grows with the length also when the secret has no known opening, or brackets do not close
           ("a password at the end of 200 KB of short lines", 2, payload("Write", file_path=RULES, content="- fact line\n" * 17000 + f"password: {V32}\n")),
           ("a password in brackets in the middle of 150 KB", 2, payload("Write", file_path=RULES, content="- fact line\n" * 6000 + f"password: <{V32}>\n" + "- fact line\n" * 6000)),
           ("a password in the middle of one line of 100 KB", 2, payload("Write", file_path=RULES, content="fact word " * 5000 + f"password: {V32} " + "fact word " * 5000)),
           ("200 KB of opening brackets", 0, payload("Write", file_path=RULES, content="a { b1 " * 28000)),
           ("400 KB file outside the notes", 0, payload("Write", file_path="/home/kr/proj/src/big.py", content="x = 1  # some line of code here\n" * 12000))]
    for name, want, data in big:
        t1 = time.time(); code, _ = run(data); dt = time.time() - t1
        extra += 1
        if code != want or dt > 5:
            fails += 1; print(f"FAIL large input, {name}: wanted {want}, got {code} in {dt:.1f}s")

    # a text that cannot be checked before the hook is stopped is refused, not let through (experiment 193). Claude Code waits 30 seconds, and its calls get 15; what the plugin saves itself, and other apps, which wait 10, keep 7
    call = payload("Write", file_path=RULES, content="password: <a1b2> " * 120000)
    for name, low, high, data in (("in a call of Claude Code", 12, 22, call), ("in a save of the plugin", 0, 10, {k: call[k] for k in ("tool_name", "tool_input")})):
        t1 = time.time(); r = subprocess.run([BASH, str(GUARD)], input=json.dumps(data), capture_output=True, text=True); dt = time.time() - t1
        extra += 1
        if '"deny"' not in r.stdout or "too long to be checked" not in r.stdout or not low < dt < high:
            fails += 1; print(f"FAIL a text that takes too long, {name}, is refused after {low} to {high} seconds: {dt:.1f}s {r.stdout[:120]}")
    # a full disk: bash cannot make the temporary file it wants for <<<, as the bash of a Mac does, and a newer one that is told to be 5.0. No file may grow here, which comes to the same
    if os.name != "nt":
        fact = "- a plain fact about the build and how it is started (2026-01, told by user)\n"
        for name, n, line, want in (("a password in round brackets in a note of 800 signs", 10, "- wiki password: (Qw7hZ2pLx9Rt4b)\n", True), ("the same in 80 KB", 1050, "- wiki password: (Qw7hZ2pLx9Rt4b)\n", True), ("a remark in 80 KB", 1050, "- wiki password: (see 1Password)\n", False)):
            r = subprocess.run([BASH, "-c", "trap '' XFSZ; ulimit -f 0; exec \"$0\" \"$1\"", BASH, str(GUARD)], input=json.dumps(payload("Write", file_path=RULES, content=fact * n + line)), capture_output=True, text=True, env={**os.environ, "BASH_COMPAT": "50"}); extra += 1
            if ('"deny"' in r.stdout) != want or r.stderr: fails += 1; print(f"FAIL without a temporary file, {name}: {'refused' if want else 'let through'} and no error text: {r.stdout[:120]} {r.stderr[:200]}")
    # one number for Claude Code in the four places that look at the clock, and 7 wherever nothing else is said
    extra += 1; read = lambda f: (GUARD.parent / f).read_text(encoding="utf-8")
    got = [re.findall(p, read(f)) for f, p in (("secret-guard.sh", r"\|\| LATE_AT=(\d+)"), ("lib/own.sh", r"SECONDS \+ GONE\)\) -ge (\d+)"), ("win/secret-guard.ps1", r"if \(-not \$App\) \{ \$script:LateAt = (\d+) \}"), ("win/own.ps1", r"OwnSince\)\.TotalSeconds -ge (\d+)"), ("secret-guard.sh", r"; LATE_AT=(\d+)"), ("win/find-secret.ps1", r"(?m)^\$script:LateAt = (\d+)"))]
    if got != [["15"]] * 4 + [["7"]] * 2: fails += 1; print("FAIL the guard's time limits: 15 in four places, 7 in two:", got)

    # Claude Code sends letters as they are, not as \\u00fc, and a terminal sets a language: all of the input has to be read then too (experiment 206)
    utf = {"LANG": "en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8", "LC_ALL": ""}
    for name, ch in (("an umlaut", "\u00fc"), ("a dash", "\u2013"), ("an emoji", "\U0001f389")):
        for tool, key in (("Write", "content"), ("Edit", "new_string"), ("Bash", "command")):
            for size in (40, 60, 400):
                body = f"- Gr{ch}n rule\n" + "- a plain fact line\n" * size; there = {} if tool == "Bash" else {"file_path": RULES}
                texts = [body, body + "- " + FAKE["github token"] + "\n"]
                if tool == "Bash": texts = [f"cat >> ~/.claude/rules/a.md <<'EOF'\n{x}EOF" for x in texts]
                extra += 1; codes = [subprocess.run([BASH, str(GUARD)], input=json.dumps(payload(tool, **there, **{key: x}), ensure_ascii=False).encode("utf-8"), capture_output=True, env={**os.environ, **utf}, timeout=30).stdout for x in texts]
                if b'"deny"' in codes[0] or b'"deny"' not in codes[1]: fails += 1; print(f"FAIL {name} near the start of {tool}, {size} lines: the clean text and the one with a key at its end:", [b'"deny"' in c for c in codes])

    # --scan: what is already saved, by file and line, never the value (since 0.2.118, experiment 196)
    with tempfile.TemporaryDirectory() as d:
        h = Path(d) / "home"; repo = Path(d) / "repo"; repo.mkdir()
        for rel, text in {"rules/a.md": "# T\n- fine\n- Login for the wiki password: " + V32 + "\r\n", "skills/a b/run.sh": "x\n" * 95 + "export DB_PASSWORD=<" + V32 + ">", "self-improve/log.md": "- nothing here\n", "projects/x/notes.md": "token: " + V32 + "\n"}.items():
            f = h / ".claude" / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(text.encode())
        look = lambda *a, home=h: subprocess.run([BASH, str(GUARD), "--scan", *a], capture_output=True, text=True, cwd=repo, env={"HOME": str(home), "PATH": os.environ["PATH"]}).stdout
        dash = Path(d) / "dash.md"; dash.write_text("".join(f"- the deploy token {x}{V32}\n" for x in ("\u2014 ", "\u2013 ", "\u2192 ", "is\u00a0", "is \u200b")) + "- fine \u2014 a plain line \u2192 with both\n", encoding="utf-8"); o5 = look(str(dash))
        letters = Path(d) / "letters.md"; letters.write_text("\n".join([*LETTERS.values(), *CALM.values()]) + "\n", encoding="utf-8"); o6 = look(str(letters))
        rnd = Path(d) / "round.md"; rnd.write_text("- password: (" + V32 + ")\n- password: (see 1Password)\n"); o7 = look(str(rnd))
        off = Path(d) / "off"; [((off / ".claude/self-improve").mkdir(parents=True), (off / ".claude/self-improve" / n).write_text(x)) if not i else (off / ".claude/self-improve" / n).write_text(x) for i, (n, x) in enumerate({"log.md": "- token: " + V32 + "\n", "related.txt": "wiki\t \t x \ttoken: " + V32 + "\n", "notes.html": "<html>", "settings.md": "mode: auto\npage_refresh: off\n"}.items())]
        o8 = look(home=off); (off / ".claude/self-improve/settings.md").write_text("mode: auto\n"); o9 = look(home=off)
        pair = Path(d) / "pair.md"; o10 = {}
        for n in (39, 40, 41, 80): pair.write_text("- fine\n" * (n - 1) + "password:\n" + V32 + "\n- fine\n"); o10[n] = look(str(pair))
        o14 = {}
        for n, gap in ((39, "\n"), (38, "\n\n"), (40, "\n"), (39, " \t\n"), (39, "\r\n"), (39, "\n" * 90), (79, "\n")): pair.write_bytes(("- fine\n" * (n - 1) + "password:\n" + gap + V32 + "\n- fine\n").encode()); o14[n, gap] = look(str(pair))
        pair.write_text("- fine\n" * 38 + "- token: " + V32 + "\n \n- fine\n"); o15 = look(str(pair)); pair.write_text("- fine\n" * 38 + "password:\n\nask Sam for it\n" + "- fine\n" * 50 + V32 + "\n"); o16 = look(str(pair))
        pair.write_text("- fine\n" * 39 + "- token: " + V32 + "\n- fine\n"); o11 = look(str(pair))
        pair.write_bytes(b"\x00\x01bin\x00 token: " + V32.encode() + b"\x00\n"); o12 = look(str(pair)); pair.write_bytes(b"\x00\x00"); o13 = look(str(pair))
        o = look(); (repo / "CLAUDE.local.md").write_text("- token: " + V32 + "\n"); o2 = look(); o3 = look(str(h / ".claude/rules/a.md")); o4 = look(str(h / ".claude/self-improve/log.md"), home=Path(d) / "nobody")
    for name, good in {"names a line in a note, with a Mac's and with Windows' line end": "~/.claude/rules/a.md:3: " in o, "names the last line of a script without a line end": "~/.claude/skills/a b/run.sh:96: " in o,
                       "knows a long dash, an arrow and signs that nobody sees": [f"dash.md:{i}: " in o5 for i in range(1, 7)] == [True] * 5 + [False],
                       "reads a password with a letter that holds the byte A0 to its end": [f"letters.md:{i}: " in o6 for i in range(1, 11)] == [True] * 7 + [False] * 3,
                       "knows a password in round brackets, and a remark in them": "round.md:1: " in o7 and "round.md:2: " not in o7,
                       "leaves out the note behind its words in related.txt, which follows the note": "log.md:1: " in o8 and "related.txt" not in o8, "names the notes page when it is not rebuilt by itself": "notes.html shows the notes as they were" in o8 and "notes.html" not in o9,
                       "knows a value on the line after its name, wherever the forty lines it reads at once end": all("1 places that look like a secret" in x and V32 not in x for x in o10.values()) and "pair.md:40 to " in o10[40], "knows it behind blank lines there too": all("1 places that look like a secret" in x and V32 not in x and f"pair.md:{n} to " in x for (n, _), x in o14.items()), "names a secret before a blank last line once, and no value further on": "pair.md:39: " in o15 and ": 1 places" in o15 and "nothing that looks" in o16,
                       "names a secret on the last of forty lines once": "pair.md:40: " in o11 and ": 1 places" in o11,
                       "knows a secret behind a zero byte": "pair.md:1: " in o12 and V32 not in o12, "a file of zero bytes holds nothing": "nothing that looks like a secret" in o13,
                       "says how many": "2 places that look like a secret, in 3 files" in o, "never shows a value": V32 not in o + o2 + o3 + o5 + o7 + o8 and "Kp4x" not in o6, "reads the CLAUDE.local.md of this folder": "CLAUDE.local.md:1: " in o2 and "CLAUDE.local.md:1:" not in o,
                       "reads only the file it is given": o3.count("\n") == 2 and "a.md:3: " in o3, "says so when there is nothing": o4 == "secret guard scan: nothing that looks like a secret in 1 files\n"}.items():
        extra += 1
        if not good: fails += 1; print("FAIL scan", name, o, o2, o3, o4)

    # the parser must take the same strings from the input as a JSON parser does
    import random
    rnd = random.Random(7)
    bits = ['"', "\\", "\\\\", '\\"', "\n", "\t", " ", "a", "content", '"content":', '":"', "{", "}", ",", ":", "é", "\u2028", "'", "`", "x" * 30, '"file_path": "/x"', "\\n"]
    def junk(n):
        return "".join(rnd.choice(bits) for _ in range(rnd.randint(0, n)))
    bad = 0
    for i in range(300):
        asc = rnd.random() < 0.5
        def raw(v):
            return json.dumps(v, ensure_ascii=asc)[1:-1]
        tool = rnd.choice(["Write", "Edit", "MultiEdit", "NotebookEdit", "Bash", "PowerShell"])
        path = rnd.choice([RULES, WIN, "/home/kr/.claude/skills/a/SKILL.md", "/home/kr/CLAUDE.local.md"]) if rnd.random() < 0.7 else "/home/kr/proj/" + junk(3).replace("\n", "")
        want_cmd = want_text = want_path = ""
        if tool in ("Bash", "PowerShell"):
            ti = {"command": junk(12), "description": junk(4)}
            want_cmd = raw(ti["command"])
        elif tool == "MultiEdit":
            ti = {"file_path": path, "edits": [{"old_string": junk(6), "new_string": junk(8)} for _ in range(rnd.randint(1, 3))]}
            want_path, want_text = raw(path), "\n".join(raw(e["new_string"]) for e in ti["edits"])
        elif tool == "Edit":
            ti = {"file_path": path, "old_string": junk(6), "new_string": junk(8)}
            want_path, want_text = raw(path), raw(ti["new_string"])
        elif tool == "NotebookEdit":
            ti = {"notebook_path": path, "new_source": junk(8)}
            want_path, want_text = raw(path), raw(ti["new_source"])
        else:
            ti = {"file_path": path, "content": junk(12)} if rnd.random() < 0.5 else {"content": junk(12), "file_path": path}
            want_path, want_text = raw(path), raw(ti["content"])
        doc = json.dumps({"session_id": "s", "cwd": junk(2), "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": ti}, indent=rnd.choice([None, None, 2]), ensure_ascii=asc)
        out = subprocess.run([PBASH, str(GUARD), "--parse"], input=doc, capture_output=True, text=True).stdout
        try:
            a = out.index("TOOL\n") + 5; b = out.index("\nTARGET\n", a); c = out.index("\nCMD\n", b + 8); d2 = out.rindex("\nTEXT\n")
            g_tool, g_path, g_cmd, g_text = out[a:b], out[b + 8:c], out[c + 5:d2], out[d2 + 6:-1]
        except ValueError:
            bad += 1; print("FAIL parser output shape:", repr(out[:200])); continue
        notes_file = any(k in path for k in (".claude", "CLAUDE.local"))
        ok = g_tool == tool and g_path == want_path and g_cmd == want_cmd
        # the text of a file outside the notes may be skipped; inside the notes it must be exact
        ok = ok and (g_text == want_text or (not notes_file and g_text == "" and tool not in ("Bash", "PowerShell")))
        if not ok:
            bad += 1; print("FAIL parser:", repr(doc[:240]), "->", repr((g_tool, g_path, g_cmd[:60], g_text[:80])))
    extra += 1
    if bad:
        fails += 1; print(f"FAIL parser disagrees with a JSON parser on {bad} of 300 random inputs")

    sp = subprocess.run([PBASH, str(GUARD), "--speed"], capture_output=True, text=True)
    extra += 1
    import re as _re
    m = _re.fullmatch(r"secret guard speed: (\d+) ms per call\none program start: \d+ ms\nreading 4000 characters one at a time: \d+ ms\n", sp.stdout)
    if not m or int(m.group(1)) > 1000:
        fails += 1; print("FAIL --speed:", sp.stdout.strip(), sp.stderr.strip())
    # a Mac's bash has no clock in milliseconds: there the number must not go in steps of 200
    with tempfile.TemporaryDirectory() as d:
        old = Path(d) / "secret-guard.sh"; old.write_bytes(GUARD.read_bytes().replace(b"${EPOCHREALTIME", b"${NO_SUCH_CLOCK"))
        sp = subprocess.run([PBASH, str(old), "--speed"], capture_output=True, text=True); m = _re.match(r"secret guard speed: (\d+) ms per call\n", sp.stdout)
    extra += 1
    if not m or int(m.group(1)) % 200 == 0:
        fails += 1; print("FAIL --speed on an old bash:", sp.stdout.strip(), sp.stderr.strip())
    # one file of patterns loads the other, and PowerShell knows no large and small letters in a name: a second one of the same name takes the place of the first without a word (experiment 349)
    extra += 1; names = [x.lower() for f in ("find-secret", "secret-guard") for l in (GUARD.parent / f"win/{f}.ps1").read_text(encoding="utf-8").split("\n") if l.startswith("$") for x in re.findall(r"(?:^|; )\$(\w+) = ", l)]; twice = sorted({x for x in names if names.count(x) > 1})
    if twice: fails += 1; print("FAIL a pattern of the guard in PowerShell has a name twice:", twice)
    # the app takes "> file" off a shell command before it compares it with "if", so a filter would hide `echo ... > note` (experiment 215)
    extra += 1
    sh = [h for g in json.loads((GUARD.parent / "hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"] if "Bash" in g["matcher"].split("|") for h in g["hooks"]]
    if len(sh) != 1 or "if" in sh[0] or "secret-guard.sh" not in sh[0]["command"]:
        fails += 1; print("FAIL the guard is not called for every shell command")
    total = len(cases) + len(raw_cases) + 4 + len(SWITCH) + 3 + 2 + 4 + extra
    print(f"{total - fails}/{total} passed, about {per_call * 1000:.0f} ms per call")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
