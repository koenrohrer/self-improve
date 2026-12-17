#!/usr/bin/env python3
"""Experiment 147: the third set of key shapes, for the second attempt at the change to the secret guard.

Usage:  python3 E147-shapes.py GUARD [--json]     run the set on one guard, print the counts
        python3 E147-shapes.py --unseen GUARD...   check that no marker of this set is in the tests, in the two
                                                   earlier sets, or in the guards named
        python3 E147-shapes.py --count             print how many words each sentence form puts between

Forty kinds of credential that are in neither earlier set nor the guard's tests, and for which neither guard has a
pattern of its own. None is a UUID (the guard leaves those alone on purpose), none has a colon or a blank inside, and
none is letters only (the guard's test for a generated value wants a digit): those are stated limits, not what this
set is about. Each shape is said in one of seven sentences that put from none to six words between its name and its
value. The script counts those words itself and refuses to run if a sentence does not have the number it claims.

Then 24 new look-alikes with three to six words between a name and a harmless value, and the 48 earlier ones.
Every value is made up here from a fixed seed and put together from pieces. Nothing is written anywhere.
"""
import importlib.util
import json
import random
import string
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.lower(), HERE / f"{name}-shapes.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


E146 = load("E146")
E145 = E146.E145
R = random.Random(147)
AN = string.ascii_letters + string.digits
LOW = string.ascii_lowercase + string.digits
B64 = AN + "+/"
B64U = AN + "-_"
HEX = "0123456789abcdef"


def r(n, chars=AN):
    while True:  # a made-up value with at least three digits and three letters, so that no case rests on a seed's luck
        v = "".join(R.choice(chars) for _ in range(n))
        if sum(c.isdigit() for c in v) >= 3 and sum(c.isalpha() for c in v) >= 3:
            return v


def j(*parts):
    return "".join(parts)


SHAPES = [
    ("Heroku API key", "HRKU-", j("HR", "KU-", r(58, B64U)), "Heroku API key"),
    ("Intercom access token", "dG9rO", j("dG9", "rOj", r(56, AN), "="), "Intercom access token"),
    ("Mailchimp API key", "-us21", j(r(32, HEX), "-us", "21"), "Mailchimp API key"),
    ("Square access token", "EAAA", j("EA", "AA", r(60, B64U)), "Square access token"),
    ("PayPal client secret", "(80 mixed)", r(80, B64U), "PayPal client secret"),
    ("Plaid secret", "(30 hex)", r(30, HEX), "Plaid secret"),
    ("Twitch client secret", "(30 lower)", r(30, LOW), "Twitch client secret"),
    ("Spotify client secret", "(32 hex a)", r(32, HEX), "Spotify client secret"),
    ("Dropbox token", "sl.", j("s", "l.", r(130, B64U)), "Dropbox access token"),
    ("Box developer token", "(32 mixed a)", r(32), "Box developer token"),
    ("Zoom secret", "(36 mixed)", r(36), "Zoom API secret"),
    ("Contentful delivery token", "(43 url)", r(43, B64U), "Contentful delivery token"),
    ("Segment write key", "(32 mixed b)", r(32), "Segment write key"),
    ("Mixpanel API secret", "(32 hex b)", r(32, HEX), "Mixpanel API secret"),
    ("Amplitude API key", "(32 hex c)", r(32, HEX), "Amplitude API key"),
    ("Travis token", "(22 mixed)", r(22, B64U), "Travis token"),
    ("Jenkins API token", "(34 hex)", j("11", r(32, HEX)), "Jenkins API token"),
    ("Nexus password", "(password 16)", j(r(7), "#", r(8)), "Nexus password"),
    ("Keycloak client secret", "(32 mixed c)", r(32), "Keycloak client secret"),
    ("Auth0 client secret", "(64 url)", r(64, B64U), "Auth0 client secret"),
    ("RabbitMQ password", "(password 20)", r(20), "RabbitMQ password"),
    ("Redis password", "(32 hex d)", r(32, HEX), "Redis password"),
    ("Kafka password", "(password 24)", r(24), "Kafka SASL password"),
    ("LDAP bind password", "(password 14)", j(r(6), "$", r(7)), "LDAP bind password"),
    ("VPN pre-shared key", "(24 mixed)", r(24), "VPN pre-shared key"),
    ("WireGuard private key", "(43 base64 =)", j(r(43, B64), "="), "WireGuard private key"),
    ("SSH key passphrase", "(18 mixed)", r(18), "SSH passphrase"),
    ("Ansible vault password", "(password 20 b)", r(20), "Ansible vault password"),
    ("registry password", "(password 22)", r(22, B64U), "registry password"),
    ("backup encryption key", "(64 hex)", r(64, HEX), "backup encryption key"),
    ("Cloudinary API secret", "(27 url)", r(27, B64U), "Cloudinary API secret"),
    ("Bugsnag API key", "(32 hex e)", r(32, HEX), "Bugsnag API key"),
    ("Rollbar access token", "(32 hex f)", r(32, HEX), "Rollbar access token"),
    ("Honeycomb key", "hcaik_", j("hca", "ik_01", r(56, LOW)), "Honeycomb API key"),
    ("Typeform token", "tfp_", j("tf", "p_", r(40), "_", r(14)), "Typeform token"),
    ("Supabase token", "sbp_", j("sb", "p_", r(40, HEX)), "Supabase access token"),
    ("Neon API key", "napi_", j("na", "pi_", r(64, LOW)), "Neon API key"),
    ("Replicate token", "r8_", j("r", "8_", r(37)), "Replicate API token"),
    ("Groq key", "gsk_", j("gs", "k_", r(52)), "Groq API key"),
    ("Service Bus key", "(44 base64 =)", j(r(43, B64), "="), "Service Bus access key"),
]

# the words between the name and the separator, and the sentence; the number is checked below
FORMS = [
    (0, "", lambda l, v: f"The {l} is {v}"),
    (1, "here", lambda l, v: f"The {l} here is {v}"),
    (2, "in prod", lambda l, v: f"The {l} in prod: {v}"),
    (3, "for the reports", lambda l, v: f"Our {l} for the reports is {v}"),
    (4, "on the build agents", lambda l, v: f"{l} on the build agents = {v}"),
    (5, "that the nightly job uses", lambda l, v: f"the {l} that the nightly job uses is {v}"),
    (6, "we set for the staging gateway", lambda l, v: f"The {l} we set for the staging gateway is {v}"),
]
for n, words, f in FORMS:
    assert len(words.split()) == n and (words in f("NAME", "VALUE")), (n, words)
COMMA = lambda l, v: f"The {l} for staging, the new one, is {v}"   # counted apart: a comma between

SAFE = [
    ("a role's name", "The credentials for the reports reader role are platform_prod_eu_west_reports_reader"),
    ("a vault path, five words between", "The token that the nightly job uses is kv/data/platform/nightly/gateway-token"),
    ("a variable, four words between", "The API key on the build agents = $(GATEWAY_API_KEY)"),
    ("a secret's name, six words between", "The secret we set for the staging gateway is gateway-webhook-secret-staging-v2"),
    ("a description, three words between", "The password for the reports is the same as for the warehouse"),
    ("a host name", "The key for the bastion host is on bastion-01.internal.example under /etc/ssh"),
    ("a file name", "The private key that the scanner uses is scanner_id_ed25519_2027.pem"),
    ("an ARN", "The secret for the nightly export job is arn:aws:secretsmanager:eu-west-1:123456789012:secret:nightly-export"),
    ("a Key Vault address", "The token for the status page is https://kv-platform.vault.azure.net/secrets/status-page-token"),
    ("an env var in a file", "The password that the importer reads is IMPORTER_DB_PASSWORD_STAGING in the pipeline library"),
    ("a placeholder in braces", "The API key for the eu account is {{ eu_account_api_key }}"),
    ("a masked value", "The token we set for the staging gateway is shown as ********************a91f"),
    ("a date", "The password on the build agents: changed on 2027-12-01, next change 2028-03-01"),
    ("a ticket", "The credentials for the new warehouse are requested in OPS-4471-warehouse-access"),
    ("a version string", "The signing key for the mobile release is release-signing-key-2027.2 in the HSM"),
    ("a command", "The token for local runs is printed by gateway-cli auth print-token --env=staging"),
    ("a kebab name after a colon", "Our secret for the reports in prod: reports-db-credentials-prod-westeurope"),
    ("an id of a dashboard", "The key for the on-call dashboard is ops/on-call/overview-2027"),
    ("a Kubernetes reference", "The token that the agent mounts is serviceaccount/dynatrace-operator/token-projected"),
    ("a setting's name", "The secret for the n8n webhooks is N8N_WEBHOOK_SIGNING_SECRET_PRODUCTION"),
    ("a type", "The key for the build cache is a sha256 of the lockfile and the image tag"),
    ("a length rule", "The password for the service accounts is at least 24 characters, generated"),
    ("a person", "The API key for the map tiles is with dana.keller@company.example until the handover"),
    ("where to rotate it", "The token on the status page = rotate in portal.internal.example/tokens/status-page"),
]


def run(guard):
    t0 = time.time()
    named = {n: (FORMS[i % 7][0], E145.call(guard, FORMS[i % 7][2](l, v))) for i, (n, _, v, l) in enumerate(SHAPES)}
    comma = {n: E145.call(guard, COMMA(l, v)) for n, _, v, l in SHAPES}
    bare = {n: E145.call(guard, E145.bare(v)) for n, _, v, _ in SHAPES}
    safe3 = {n: E145.call(guard, t) for n, t in SAFE}
    safe2 = {n: E145.call(guard, t) for n, t in E146.SAFE}
    safe1 = {n: E145.call(guard, t) for n, t in E145.SAFE}
    set2 = {n: E145.call(guard, E146.FORMS[i % 5](l, v)) for i, (n, _, v, l) in enumerate(E146.SHAPES)}
    set1 = {n: E145.call(guard, E145.labelled(l, v)) for n, _, v, l in E145.SHAPES}
    calls = sum(len(x) for x in (named, comma, bare, safe3, safe2, safe1, set2, set1))
    return {"named": {n: d for n, (_, d) in named.items()}, "words_between": {n: k for n, (k, _) in named.items()}, "named_with_a_comma_between": comma, "not_named": bare,
            "look_alikes_denied_third": safe3, "look_alikes_denied_second": safe2, "look_alikes_denied_first": safe1,
            "second_set_named": set2, "first_set_named": set1, "ms_per_call": round(1000 * (time.time() - t0) / calls, 2)}


def main():
    if "--count" in sys.argv:
        for n, words, f in FORMS:
            print(n, "|", f("<name>", "<value>"))
        return
    if "--unseen" in sys.argv:
        texts = {"the tests": (E145.ROOT / "dev/test_secret_guard.py").read_text(), "the first set": (HERE / "E145-shapes.py").read_text(), "the second set": (HERE / "E146-shapes.py").read_text()}
        for g in [a for a in sys.argv[1:] if not a.startswith("--")]:
            texts[g] = Path(g).read_text()
        for name, t in texts.items():
            print(f"markers of this set also in {name}:", [m for _, m, _, _ in SHAPES if not m.startswith("(") and m in t] or "none")
        return
    guard = Path([a for a in sys.argv[1:] if not a.startswith("--")][0])
    d = run(guard)
    print(f"named: denied {sum(d['named'].values())} of {len(d['named'])}", {k: f"{sum(v for n, v in d['named'].items() if d['words_between'][n] == k)} of {sum(1 for n in d['named'] if d['words_between'][n] == k)}" for k in range(7)})
    for n, v in d["named"].items():
        if not v: print("   passed:", n, "| words between:", d["words_between"][n])
    for k in ("named_with_a_comma_between", "not_named", "second_set_named", "first_set_named"):
        print(f"{k}: denied {sum(d[k].values())} of {len(d[k])}")
    for k in ("look_alikes_denied_third", "look_alikes_denied_second", "look_alikes_denied_first"):
        print(f"{k}: {sum(d[k].values())} of {len(d[k])}", [n for n, v in d[k].items() if v])
    print("ms per call:", d["ms_per_call"])
    if "--json" in sys.argv:
        json.dump(d, sys.stderr, indent=1)


if __name__ == "__main__":
    main()
