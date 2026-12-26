"""lines.py <plugin r> <plugin v>: made-up lines by the session that joins, before the count of 357, in every shell. Which harmless ones does v refuse and r not, and which with a made-up secret does r stop and v not? A look, not a count"""
import sys, re, collections
from pathlib import Path
HERE_ = Path(__file__).resolve(); s = (HERE_.parent / "probe.py").read_text(encoding="utf-8"); exec(compile(s[:s.index("KINDS = [")], str(HERE_.parent / "probe.py"), "exec"))
SEC="""the workspace/id is on the card, the token is {H}
workspace/id is on the card, the token is {M}
the api token for workspace/id is {H}
api key {H}, the workspace/id is on the card
token {H} belongs to workspace-id-prod
the secret for workspace-id-prod is {H}
workspace-id-prod uses the token {H}
password for id/uuid lookups: {P}
the id/uuid service has the api key {L}
--workspace-id which was there when the token was {H}
run it with --workspace-id of the team and the token {H}
use --client-id for the app, the client secret is {H}
client-id-prod is public, client-secret-prod is {H}
org/id and secret: {H}
org/id secret {H}
org/id, api_key={H}
set API_TOKEN={H} for workspace/id
the key/id pair is AK12 / {L}
tenant/id token {U}
the refresh token of tenant/id is {U}
the bearer token for project/id is {U}
password: {P} (the workspace/id is on the card)
password: ({P})
password: ({M})
token: ({H})
api key = ({L})
the secret is ({M})
the token is ({H})
password: ({M}) for workspace/id
token (prod): {H}
token: ({H}) and the workspace/id is on the card
secret = "{H}" for workspace-id-prod
the auth token `{H}` goes with workspace/id
db password is {P}, id/uuid is the key
webhook secret {H} for the channel/id
curl -H "Authorization: Bearer {H}" https://example.com/workspace/id
curl -u admin:{P} https://example.com/v1/workspace/id
deploy --workspace-id prod --token {H}
deploy --workspace-id-prod --api-key {H}
session token {U} for user/id
private key id/uuid: the key is {L}
workspace/id and token are {U} and {H}
the signing key of account/id: {L}
account-id-staging has the password {P}
Portkey key: ({M}) and the old one is gone
the Grafana password is  ({P})
password:   ({P}), ask Dana before you change it
staging db password: ( {P} )
token: (("{H}"))
the deploy token is (\"{M}\", valid until May)
api key: ('{L}')
secret = ( "{H}" )
password: (`{P}`)
token: (`{H}`)
token: (`{L}` from the vault)
client secret: ({U})
the client secret is ({U}).
the webhook secret is ({L}), rotate it in June
Sentry auth token (EU): ({M})
| api key | ({H}) |
- [ ] api key: ({M})
**password:** ({P})
_token_: ({L})
password: {P} (from 1Password, changed 2026-10)
token: {H} (EU), {L} (US)
api key ({H})
api key - ({L})
key: (x1) and token: ({H})
Keys (all of them):\n  api key: ({M})\n  secret: ({H})
password:\n  ({P})
the token is\n({H})
login (a) (b) (c) password: ({P})
f(x) = (a) and password: ({M})
the salt is ({H})
nonce=({H})
seed: ({L})
passphrase: ({M})
db: (user=app password={P})
connect with (token={H})
export GH_TOKEN=({M})
curl -H "X-Api-Key: ({M})" https://example.com
auth: (Bearer {M})
access key: ({H}, eu-west-1)
password: ({P}; ask Mia)
credentials: (admin / {P})
see [the vault](https://example.com/x) token: ({H})
token: ({H}\n)
Token: [({L})]
the PAT is ({L})
pw: ({P})
pwd = ("{P}")
our API key is ({M}) (2027-01, told by user)""".split("\n")
SEC=[x.replace("\\n","\n") for x in SEC]
OK="""password: (ask Dana, she has the new one from 2026)
the token (see 1Password, item 4471)
api key: (rotated on 2026-11-03)
password: (at least 12 characters)
secret: (in vault prod/db2)
the password is (as of 2026) in 1Password
token: (sha256 is enough here)
password:  (min 14, max 64)
api key: ("PORTKEY_API_KEY2" in the env)
the secret is (since v2.4.1) read from the environment
password = (os.environ["DB_PASS2"])
token = (get_token(3))
key: (x1, y1)
the workspace/id is {U}, no token needed
the token belongs to workspace/id {U}
--workspace-id which was {U} when we had the token
password: (56e33f97 was the commit)
auth: (OAuth2)
key: (F12 then F5)
passwords: (3 in total)
password: (`openssl rand 32` makes one)
token:  (see page 12 of the guide)
the key is  (row 14, column B)
secret: ("SOPS_AGE_KEY2" in GitHub)
password: ((see 1Password, item 77))
api key: ( 2 of them, both in Vault )
token: (`get_token2()` reads it)
the token is (`v2.14.0` or newer)
password: ('changeme1' is refused since v3)
key: (`ctrl+shift+4`)
the auth is (OAuth2, since 2025-11)
token = (a1 + b2)
the seed is (42)
secret: (commit 9f3c1ab2 removed it)
the primary key is (tenant_id, order_id2)
patch: (`0002-fix-login.patch`)
sort key: ("created_at2", desc)
passing grade: (6.5 or higher)
token limit: (200000 per request)
key: (https://example.com/docs/keys2)
password rules: (min. 12 signs, 1 digit)
token: ("expires_in3600" is the field)
author: (dana2, 2026)
monkey = (Bongo17, the test server)
the token is (stored under kv/prod/portkey2)""".split("\n")
H = """The wifi password for guests was changed to a weekly one, see Handbook22
Password training was moved to Room204 on Friday
The password talk was changed to Track3 at DevConf2026
We set the password length to 14chars minimum
The password policy was updated to NIST800-63B
The password expiry was changed from 90days to 180days
The password generator was switched to Correcthorse4
Password for the demo is in Vault17, not here
The admin password was reset to factory settings on 2026-03-14
The root password was changed to a key-only login in Ubuntu24.04
The password was updated to meet PCI4 rules
The password was set to expire on Mar2027
The password was reset to the one in 1Password
The password was changed to comply with ISO27001
The password reads from DB_PASS2 at start
The password was changed to use Argon2id
the password was moved to vault kv2/prod
The password store was reset to Default1 by the installer
password reset emails are sent by Postmark2
password [see Wiki2024]
password [min8max64]
password [rotated Q3-2026]
password [DB_PASSWORD2]
password [RFC8265]
| password | [Required8] |
password[data-v2]
passwords[idx1]
input[type=password2]
Beta3 is the password screen we ship
Jenkins2 was the password holder before Vault
Kerberos5 is a password protocol
Bcrypt12 is the password hash we use
Section 4.2b is the password part
2026-11-03 was the password deadline
PROJ-4411 is the password ticket
Harbor58 is the project, the password is in 1Password
Lantern63 is the server that needs a password
Copper2024 is a team with no password manager
Python3.12 is the password script's runtime
Passphrase
Diceware6

Password
OAuth2

## Password
See 1Password item 77

Password rules
8characters

Password field
Input2

Shared password
Rotate every 90days

Password length
14chars

Wifi password
see poster B12

Password (Grafana)
stored in Vault2

- password
- username2

password
username
email2

Reset password
Step2

1. Password
2. Token2FA

Password hint
Birthday1

Passwords and keys
Chapter7

Password checker
zxcvbn4

login admin / Settings2
login user / Profile3
login customer / Order2025
Users log in at portal2 / password page
The login password step is skipped on staging3
The old password works until Release24
Set the password column to varchar255 in migration 0042b
password hashes were moved to table users2
The password was changed by Dana on 2026-05-02 in ticket OPS-1234
The password was changed to PBKDF2-SHA256 hashing
The password input was switched to v4.2.1b
The passphrase was changed to six words, like in EFF2016
the password was changed to 20charsmin after the audit
The password was changed to Vaultwarden1.30 storage
The password prompt was updated to macOS15 style
password reads are logged in table audit2
The password reads as ******** in form2
Our password is rotated by job rotate-db2
The password was set in config/app2.yml
The password was switched to env var PG_PASS2
token (sha256) = 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08
password (md5): 5f4dcc3b5aa765d61d8327deb882cf99"""
HL = []
for b in H.split("\n\n"): q = b.split("\n"); HL += q if len(q) > 3 else ["\n".join(q)]
HL += ["password\nusername\nemail2"]
SECX = """the password was changed to {P}, token: {H}
password (sha256 of it: no): {P}
token (sha256) = {M}
password: {P} (hash)
secret (hash) is {M}
key (md5): {M}
token (sha256) = "{H}" and password: {P}
api key (checksum in wiki): {M}
api key (fingerprint): {U}
login admin / {P}
login: admin / {P}
login admin password: {P}
password [{H}]
password [{M}]
password: [{P}]
password is [{P}]
the password dashboard key: {M}
the password reset token is {H}
Password banner api_key={M}""".split("\n")
V = {"H": lambda: run_of(32, HEX), "L": lambda: run_of(40, HEX), "M": lambda: run_of(24), "P": lambda: value(rnd.choice(["mixed", "word, number", "word, year", "two words", "word, number, word"])), "U": lambda: "-".join(run_of(n, HEX) for n in (8, 4, 4, 4, 12))}
T = [(t, "- " + re.sub(r"\{([HLMPU])\}", lambda m: V[m[1]](), t) + "\n") for t in SEC + SECX for _ in range(6)]
G = [(t, ("- " + t if "\n" not in t else t) + "\n") for t in [x for x in OK if "{" not in x] + HL]
for e in ["bash", "powershell", "pwsh"] if NT else ["bash"]:
    for name, L in (("harmless", G), ("with a secret", T)):
        r, v = many(e, "r", [x for _, x in L]), many(e, "v", [x for _, x in L]); print("LINES", e, name, len(L), "r stops", sum(map(bool, r)), "v stops", sum(map(bool, v)), "no answer", r.count(None), v.count(None))
        bad = collections.Counter(k for (k, _), a, b in zip(L, r, v) if ((b and not a) if name == "harmless" else (a and not b))); print("LINES   ", "refused by v alone" if name == "harmless" else "let through by v alone", len(bad)); [print("LINES     ", n, repr(k)) for k, n in bad.items()]
