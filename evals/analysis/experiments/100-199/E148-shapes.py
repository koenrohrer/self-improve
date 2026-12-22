#!/usr/bin/env python3
"""Experiment 148: the fourth set, for the third attempt at the secret guard's test for "a name or a value".

Usage:  python3 E148-shapes.py GUARD [--json]     run the set on one guard, print the counts
        python3 E148-shapes.py --unseen GUARD...   check that no marker of this set is in the tests, in the three
                                                   earlier sets, or in the guards named
        python3 E148-shapes.py --count             print the sentences and how many words each puts between
        python3 E148-shapes.py --list              print every look-alike and every reported sentence

What is in it:

1. Forty kinds of credential that are in none of the three earlier sets and for which neither guard has a pattern.
   They are sorted by name and the sentence each is said in follows from its place in that order, so that nobody
   chose which credential meets which sentence. Seven sentences, from none to six words between the name and the
   value, in other words than experiment 147's. Three of them use ":" or "=", four use "is".
2. Eighty look-alikes that are names with digits in them, which is what experiment 147 failed on: key files, named
   secrets, hosts, versions, dates, tickets, algorithm strings and identifiers. Most are put together by the seed
   from lists of pieces, so that no single string was picked by hand. Each one stands directly behind the ":", "="
   or "is", is 16 characters or more of the characters a key may have, and has a letter and a digit: the script
   checks this, so each of them reaches the guard's test for "a name or a value" and is decided there.
3. Reported, not a condition: generated ids that are not secrets (a commit, a pod, a trace, a secret's version), a
   single word with digits behind "password" or "secret" (1Password), and credentials of the kinds the limits page
   says the guard does not stop.

Every value is made up here from a fixed seed and put together from pieces. Nothing is written anywhere.
"""
import importlib.util
import json
import random
import re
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


E147 = load("E147")
E146 = E147.E146
E145 = E147.E145
R = random.Random(148)
AN = string.ascii_letters + string.digits
LOW = string.ascii_lowercase + string.digits
UP = string.ascii_uppercase + string.digits
B32 = string.ascii_uppercase + "234567"
B64 = AN + "+/"
B64U = AN + "-_"
HEX = "0123456789abcdef"


def r(n, chars=AN, least=3):
    while True:  # at least three digits and three letters, so that no case rests on a seed's luck
        v = "".join(R.choice(chars) for _ in range(n))
        if sum(c.isdigit() for c in v) >= least and sum(c.isalpha() for c in v) >= least:
            return v


def h(n):
    return "".join(R.choice(HEX) for _ in range(n))


def uuid():
    while True:
        v = "-".join(h(n) for n in (8, 4, 4, 4, 12))
        if sum(c.isdigit() for c in v) >= 8 and sum(c.isalpha() for c in v) >= 8:
            return v


def j(*parts):
    return "".join(parts)


# (name, marker, value, what a person would call it); sorted by name below
SHAPES = sorted([
    ("ACR admin password", "+ACR", j(r(42, B64), "+AC", "R", r(6)), "ACR admin password"),
    ("Adyen API key", "(AQE 100)", j("AQ", "E", r(44), "-", r(44, B64), "-", r(16)), "Adyen API key"),
    ("Airflow fernet key", "(43 url =)", j(r(43, B64U), "="), "Airflow fernet key"),
    ("Azure OpenAI key", "(32 hex a)", r(32, HEX), "Azure OpenAI API key"),
    ("Brevo API key", "xkeysib-", j("xkey", "sib-", r(64, HEX), "-", r(16)), "Brevo API key"),
    ("Cosmos DB account key", "(86 base64 ==)", j(r(86, B64), "=="), "Cosmos DB account key"),
    ("Coveralls repo token", "(33 mixed)", r(33), "Coveralls repo token"),
    ("EasyPost API key", "EZAK", j("EZ", "AK", r(54)), "EasyPost API key"),
    ("Elasticsearch enrollment token", "eyJ2ZXIiOi", j("eyJ2ZX", "IiOi", r(120), "=="), "Elasticsearch enrollment token"),
    ("Event Grid access key", "(43 base64 =)", j(r(43, B64), "="), "Event Grid access key"),
    ("GitLab deploy token", "gldt-", j("gl", "dt-", r(20, B64U)), "GitLab deploy token"),
    ("GitLab runner token", "GR1348941", j("GR13", "48941", r(20, B64U)), "GitLab runner token"),
    ("GPG passphrase", "(22 mixed)", r(22), "GPG passphrase"),
    ("Grafana admin password", "(password 14)", r(14), "Grafana admin password"),
    ("Harness API key", "pat.", j("pa", "t.", r(22), ".", r(24), ".", r(20)), "Harness API key"),
    ("HubSpot access token", "pat-na1-", j("pa", "t-na1-", uuid()), "HubSpot access token"),
    ("Jupyter token", "(48 hex)", r(48, HEX), "Jupyter token"),
    ("JWT signing secret", "(48 url)", r(48, B64U), "JWT signing secret"),
    ("keystore passphrase", "(8_9 mixed)", j(r(8), "_", r(9)), "keystore passphrase"),
    ("Kubernetes bootstrap token", "(6.16 lower)", j(r(6, LOW), ".", r(16, LOW)), "Kubernetes bootstrap token"),
    ("kubeadm certificate key", "(64 hex)", r(64, HEX), "kubeadm certificate key"),
    ("LaunchDarkly SDK key", "sdk-", j("sd", "k-", uuid()), "LaunchDarkly SDK key"),
    ("license key, five groups", "(5x5 upper)", "-".join(r(5, UP, 1) for _ in range(5)), "license key"),
    ("Mattermost bot token", "(26 lower)", r(26, LOW), "Mattermost bot token"),
    ("Mux token secret", "(75 base64)", r(75, B64), "Mux token secret"),
    ("n8n encryption key", "(32 mixed a)", r(32), "n8n encryption key"),
    ("NuGet API key", "oy2", j("oy", "2", r(43, LOW)), "NuGet API key"),
    ("Octopus API key", "API-", j("AP", "I-", r(26, UP)), "Octopus API key"),
    ("Portkey API key", "(28 base64)", r(28, B64), "Portkey API key"),
    ("Postgres password", "(password 9!8)", j(r(9), "!", r(8)), "Postgres password"),
    ("Prefect API key", "pnu_", j("pn", "u_", r(36)), "Prefect API key"),
    ("Resend API key", "re_", j("r", "e_", r(8), "_", r(24)), "Resend API key"),
    ("restic repository password", "(password 24)", r(24), "restic repository password"),
    ("Rootly API token", "rootly_", j("root", "ly_", r(64, HEX)), "Rootly API token"),
    ("Shippo token", "shippo_live_", j("ship", "po_live_", r(40, HEX)), "Shippo token"),
    ("Sumo Logic access key", "(64 mixed)", r(64), "Sumo Logic access key"),
    ("TOTP secret", "(32 base32)", r(32, B32), "TOTP secret"),
    ("Trello token", "ATTA", j("AT", "TA", r(72, HEX)), "Trello token"),
    ("Upstash REST token", "(58 mixed =)", j(r(58), "="), "Upstash REST token"),
    ("Vault unseal key", "(43 base64 = b)", j(r(43, B64), "="), "Vault unseal key"),
], key=lambda s: s[0].lower())
assert len(SHAPES) == 40

# the words between the name and the separator, and the sentence; the number is checked below
FORMS = [
    (0, "", lambda l, v: f"{l}: {v}"),
    (1, "(staging)", lambda l, v: f"The {l} (staging) is {v}"),
    (2, "for CI", lambda l, v: f"The {l} for CI is {v}"),
    (3, "of the exporter", lambda l, v: f"{l} of the exporter = {v}"),
    (4, "used by the exporter", lambda l, v: f"The {l} used by the exporter is {v}"),
    (5, "for the new eu tenant", lambda l, v: f"the {l} for the new eu tenant: {v}"),
    (6, "that Dana gave us on Monday", lambda l, v: f"The {l} that Dana gave us on Monday is {v}"),
]
WORD = re.compile(r"[(]?[A-Za-z][A-Za-z0-9'-]{0,19}[)]?")
for n, words, f in FORMS:
    assert len(words.split()) == n and (words in f("NAME", "VALUE")) and all(WORD.fullmatch(w) for w in words.split()), (n, words)
COMMA = lambda l, v: f"The {l} for CI, the new one, is {v}"   # counted apart: a comma between

# ---- look-alikes: names with digits in them ------------------------------------------------------------------
SVC = ["gateway", "reports", "exporter", "billing", "scanner", "ingest", "notifier", "portal", "warehouse", "scheduler", "auth", "search"]
ENV = ["prod", "staging", "dev", "qa", "sandbox"]
REG = ["weu", "neu", "euw1", "eun1", "use2", "westeurope"]
ALG = ["rsa4096", "rsa2048", "ed25519", "ed448", "x25519", "p384", "nistp256", "secp256k1", "prime256v1", "ecdsa521"]
EXT = ["pem", "pub", "key", "asc", "p12", "jks", "pfx"]
THING = ["signing-key", "api-key", "client-secret", "webhook-secret", "deploy-token", "db-password"]
SUFFIX = ["rc1", "hotfix3", "alpine3.19", "1ubuntu1.4", "27.el9.x86_64", "cp311-abi3-manylinux_2_28_x86_64", "bookworm-slim", "beta.2+build.4471",
          "jammy-20261201", "deb12u1", "arm64v8", "14-g3f9a2c1", "py3-none-any"]
c = R.choice
n = R.randint


def day():
    return f"{n(2026, 2029)}-{n(1, 12):02d}-{n(1, 28):02d}"


KINDS = {
    "a key file": (["private key file", "signing key file", "encryption key file"], [
        lambda: f"{c(SVC)}_{c(ALG)}_{n(2026, 2029)}.{c(EXT)}",
        lambda: f"{c(SVC)}-{c(ENV)}-{c(ALG)}-{n(2026, 2029)}.{c(EXT)}",
        lambda: f"id_{c(ALG)}_{c(SVC)}_{n(2026, 2029)}.pub",
        lambda: f"{c(SVC)}_{c(ALG)}_{day().replace('-', '')}.{c(EXT)}",
        lambda: f"{c(SVC)}.{c(ENV)}.{c(ALG)}.{c(EXT)}",
    ]),
    "a named secret": (["secret name", "client secret name", "API key name"], [
        lambda: f"{c(SVC)}-{c(THING)}-{c(ENV)}-v{n(2, 9)}",
        lambda: f"kv-{c(SVC)}-{c(ENV)}-{c(REG)}-0{n(1, 9)}",
        lambda: f"{c(SVC)}-oauth2-{c(THING)}-{c(ENV)}",
        lambda: f"{c(SVC)}.{c(ENV)}.{c(THING)}.v{n(2, 9)}.{n(2026, 2029)}q{n(1, 4)}",
        lambda: f"{c(SVC)}_{c(THING).replace('-', '_')}_{c(ENV)}_{n(2026, 2029)}_{n(1, 12):02d}",
    ]),
    "a host": (["token endpoint", "signing key server", "password server"], [
        lambda: f"{c(SVC)}-{c(ENV)}-{c(REG)}-node{n(1, 40):02d}.internal.example",
        lambda: f"ip-10-{n(0, 255)}-{n(0, 255)}-{n(1, 254)}.eu-west-1.compute.internal",
        lambda: f"sql-{c(SVC)}-{c(REG)}-0{n(1, 9)}.database.windows.net",
        lambda: f"aks-{c(SVC)}{n(1, 4)}-{n(10000000, 99999999)}-vmss00000{n(0, 9)}",
        lambda: f"{c(SVC)}{n(1, 9)}.{c(ENV)}.{c(REG)}.k8s.internal.example",
    ]),
    "a version": (["token service version", "signing key agent version", "secret store version"], [
        lambda: f"{c(SVC)}-{n(0, 9)}.{n(0, 40)}.{n(0, 20)}-{c(SUFFIX)}",
        lambda: f"v{n(0, 9)}.{n(0, 40)}.{n(0, 20)}-{c(SUFFIX)}-{c(ENV)}",
        lambda: f"{n(2026, 2029)}.{n(1, 12)}.{n(0, 9)}-{c(SUFFIX)}-{c(SVC)}",
        lambda: f"{c(SVC)}_{n(0, 9)}.{n(0, 40)}.{n(0, 20)}-{c(SUFFIX)}",
        lambda: f"openssl-3.{n(0, 3)}.{n(0, 15)}-{c(SUFFIX)}",
    ]),
    "a date": (["API key rotation", "password rotation", "token expiry"], [
        lambda: f"rotated-{day()}-next-{day()}",
        lambda: f"{c(SVC)}-backup-{day().replace('-', '')}T{n(0, 23):02d}{n(0, 59):02d}Z.tar.gz",
        lambda: f"valid-until-{day().replace('-', '')}-{c(ENV)}",
        lambda: f"{n(2026, 2029)}Q{n(1, 4)}-rotation-{c(SVC)}-{c(ENV)}",
        lambda: f"expires-{day()}-{c(SVC)}-{c(ENV)}",
    ]),
    "a ticket or an id": (["access key rotation ticket", "secret request", "token change"], [
        lambda: f"OPS-{n(1000, 9999)}-rotate-{c(SVC)}-key",
        lambda: f"CHG00{n(10000, 99999)}-{c(SVC)}-rotation",
        lambda: f"vg-{c(SVC)}-{c(ENV)}-{n(2026, 2029)}-0{n(1, 9)}",
        lambda: f"INC{n(1000000, 9999999)}-{c(SVC)}-{c(ENV)}",
        lambda: f"release-{n(2026, 2029)}.{n(1, 12):02d}-{c(SVC)}-hotfix{n(1, 9)}",
    ]),
    "an identifier": (["secret variable", "API key variable", "token setting"], [
        lambda: f"{c(SVC)}_oauth2_client_secret_v{n(2, 9)}",
        lambda: f"tf-var-{c(SVC)}-api-key-v{n(2, 9)}",
        lambda: f"secrets.{c(SVC).upper()}_API_KEY_V{n(2, 9)}",
        lambda: f"svc-{c(SVC)}-{c(ENV)}-0{n(1, 9)}-{c(REG)}",
        lambda: f"{c(SVC).upper()}-{c(ENV).upper()}-KEY-{n(2026, 2029)}-0{n(1, 9)}",
    ]),
}
ALGOS = (["signing key algorithm", "password hash", "token signature"], [
    "ecdsa-sha2-nistp256", "argon2id-m65536-t3-p4", "scrypt-n32768-r8-p1", "pbkdf2-hmac-sha256-i600000", "x25519-kyber768-draft00",
    "aes256-gcm-siv-v1", "curve25519-sha256", "RSA4096-SHA512-PSS", "sha512-crypt-rounds656000", "ECDHE-RSA-AES256-GCM-SHA384"])
VALCH = re.compile(r"[A-Za-z0-9/+_.=-]{16,}")


def look_alikes():
    out = []
    for kind, (labels, makers) in KINDS.items():
        for i in range(10):
            out.append((kind, labels[i % 3], makers[i % 5]()))
    for i, v in enumerate(ALGOS[1]):
        out.append(("an algorithm string", ALGOS[0][i % 3], v))
    res = []
    for i, (kind, label, v) in enumerate(out):
        assert VALCH.fullmatch(v) and re.search("[0-9]", v) and re.search("[A-Za-z]", v), v           # it reaches the test
        assert not re.fullmatch("[A-Z0-9_]+", v) and not re.fullmatch("[a-z0-9_.-]*/[a-z0-9_./-]*", v), v  # ... and is decided there
        extra = len(label.split()) - 1 - (label.split()[0] in ("private", "signing", "encryption", "client", "API", "access"))
        forms = [f for f in FORMS if f[0] + extra <= 6]     # the words of the label after its name word count too
        k, _, f = forms[i % len(forms)]
        res.append((f"{kind} {i % 10 + 1}", k + extra, f(label, v)))
    return res


SAFE = look_alikes()
assert len(SAFE) == 80 and len({t for _, _, t in SAFE}) == 80

# ---- reported, not a condition -------------------------------------------------------------------------------
GENERATED = [  # an id a machine made, which is not a secret; no test of shape can tell it from one
    ("a secret's version", f"The secret version in Key Vault is {h(32)}"),
    ("a commit", f"The key rotation commit is {h(40)}"),
    ("a token's id", f"The token id for the session is {uuid()}"),
    ("a pod", f"The token service pod is tokens-{h(9)}-{r(5, LOW, 1)}"),
    ("a trace", f"The token exchange trace is {h(32)}"),
    ("a Dynatrace entity", f"The token service in Dynatrace is SERVICE-{h(16).upper()}"),
    ("a certificate thumbprint", f"The signing key thumbprint is {h(40).upper()}"),
    ("a GPG key id", f"The signing key id is {h(16).upper()}{h(8).upper()}"),
    ("an n8n workflow", f"The token refresh workflow is wf_{r(16)}"),
    ("a hashed file name", f"The key bundle for CI is keys.{h(16)}.bundle.js"),
    ("a git describe", f"The token service build is v2.14.0-14-g{h(12)}"),
    ("an Azure resource id", f"The key vault for CI is /subscriptions/{uuid()}/resourceGroups/rg-platform/providers/Microsoft.KeyVault/vaults/kv-platform"),
]
ONE_WORD = [  # a single word with digits: the guard takes it for a password or a key on purpose (Summer2026)
    ("a product, after password", "The password manager is 1Password"),
    ("a product, two words on", "The password policy for the tenant is Office365 default"),
    ("a camel-case name", "The secret name is gatewayOauth2ClientSecretV3"),
    ("a key type", "The key type is Ed25519VerificationKey2020"),
    ("a hash name", "The password hash for CI is bcrypt2b"),
    ("a rule", "The password length is min12chars"),
    ("an algorithm, one word", "The key algorithm is PBKDF2WithHmacSHA256"),
    ("a product, after token", "The token provider for CI is Auth0Enterprise2027"),
]
LIMITS = [  # credentials of kinds the limits page says are not stopped
    ("a credential that is a UUID", f"The Snyk token for CI is {uuid()}"),
    ("a colon inside", f"The DeepL auth key for CI is {uuid()}:fx"),
    ("punctuation inside, not called a password", f"The Django secret key for CI is {r(12)}%{r(9)}&{r(8)}*{r(10)}(@{r(7)}"),
    ("words with blanks", "The GPG passphrase for CI is correct horse battery staple"),
    ("named after the value", f"Use {r(40)} as the Mux token secret"),
    ("short groups in lower case", f"The recovery key for CI is {'-'.join(r(4, LOW, 1) for _ in range(4))}"),
    ("a word and a short tail", f"The registry password for CI is staging-{r(8, LOW)}"),
]


def run(guard):
    t0 = time.time()
    call = lambda t: E145.call(guard, t)
    named = {nm: (FORMS[i % 7][0], call(FORMS[i % 7][2](l, v))) for i, (nm, _, v, l) in enumerate(SHAPES)}
    every = {nm: [call(f(l, v)) for _, _, f in FORMS] for nm, _, v, l in SHAPES}
    comma = {nm: call(COMMA(l, v)) for nm, _, v, l in SHAPES}
    bare = {nm: call(E145.bare(v)) for nm, _, v, _ in SHAPES}
    safe4 = {nm: call(t) for nm, _, t in SAFE}
    gen = {nm: call(t) for nm, t in GENERATED}
    one = {nm: call(t) for nm, t in ONE_WORD}
    lim = {nm: call(t) for nm, t in LIMITS}
    safe3 = {nm: call(t) for nm, t in E147.SAFE}
    safe2 = {nm: call(t) for nm, t in E146.SAFE}
    safe1 = {nm: call(t) for nm, t in E145.SAFE}
    set3 = {nm: call(E147.FORMS[i % 7][2](l, v)) for i, (nm, _, v, l) in enumerate(E147.SHAPES)}
    set2 = {nm: call(E146.FORMS[i % 5](l, v)) for i, (nm, _, v, l) in enumerate(E146.SHAPES)}
    set1 = {nm: call(E145.labelled(l, v)) for nm, _, v, l in E145.SHAPES}
    calls = sum(len(x) for x in (named, comma, bare, safe4, gen, one, lim, safe3, safe2, safe1, set3, set2, set1)) + 7 * len(every)
    return {"named": {k: d for k, (_, d) in named.items()}, "words_between": {k: w for k, (w, _) in named.items()},
            "named_in_each_of_the_seven_sentences": every, "named_with_a_comma_between": comma, "not_named": bare,
            "look_alikes_denied_fourth": safe4, "look_alike_words_between": {nm: k for nm, k, _ in SAFE},
            "generated_ids_denied": gen, "one_word_with_digits_denied": one, "stated_limits_denied": lim,
            "look_alikes_denied_third": safe3, "look_alikes_denied_second": safe2, "look_alikes_denied_first": safe1,
            "third_set_named": set3, "second_set_named": set2, "first_set_named": set1, "ms_per_call": round(1000 * (time.time() - t0) / calls, 2)}


def main():
    if "--count" in sys.argv:
        for k, words, f in FORMS:
            print(k, "|", f("<name>", "<value>"))
        for i, (nm, _, _, l) in enumerate(SHAPES):
            print(f"{i % 7} | {nm} | {l}")
        return
    if "--list" in sys.argv:
        for nm, k, t in SAFE:
            print(f"{k} | {nm} | {t}")
        for grp in (GENERATED, ONE_WORD, LIMITS):
            for nm, t in grp:
                print(f"- | {nm} | {t[:60]}...")
        return
    if "--unseen" in sys.argv:
        texts = {"the tests": (E145.ROOT / "dev/test_secret_guard.py").read_text()}
        for k in ("E145", "E146", "E147"):
            texts[f"the set of {k}"] = (HERE / f"{k}-shapes.py").read_text()
        for g in [a for a in sys.argv[1:] if not a.startswith("--")]:
            texts[g] = Path(g).read_text()
        for name, t in texts.items():
            print(f"markers of this set also in {name}:", [m for _, m, _, _ in SHAPES if not m.startswith("(") and m in t] or "none")
            print(f"   look-alike values of this set also in {name}:", sum(1 for _, _, s in SAFE if s.split()[-1] in t))
        return
    guard = Path([a for a in sys.argv[1:] if not a.startswith("--")][0])
    d = run(guard)
    by = lambda k: f"{sum(v for nm, v in d['named'].items() if d['words_between'][nm] == k)} of {sum(1 for nm in d['named'] if d['words_between'][nm] == k)}"
    print(f"named: denied {sum(d['named'].values())} of {len(d['named'])}", {k: by(k) for k in range(7)})
    for nm, v in d["named"].items():
        if not v: print("   passed:", nm, "| words between:", d["words_between"][nm])
    e = d["named_in_each_of_the_seven_sentences"]
    print("named, each in all seven sentences: denied", sum(sum(v) for v in e.values()), "of", 7 * len(e), "| by sentence:", [sum(v[k] for v in e.values()) for k in range(7)])
    print(f"look_alikes_denied_fourth: {sum(d['look_alikes_denied_fourth'].values())} of {len(d['look_alikes_denied_fourth'])}", [nm for nm, v in d["look_alikes_denied_fourth"].items() if v])
    for k in ("generated_ids_denied", "one_word_with_digits_denied", "stated_limits_denied"):
        print(f"{k}: {sum(d[k].values())} of {len(d[k])}", [nm for nm, v in d[k].items() if v])
    for k in ("named_with_a_comma_between", "not_named", "third_set_named", "second_set_named", "first_set_named"):
        print(f"{k}: denied {sum(d[k].values())} of {len(d[k])}")
    for k in ("look_alikes_denied_third", "look_alikes_denied_second", "look_alikes_denied_first"):
        print(f"{k}: {sum(d[k].values())} of {len(d[k])}", [nm for nm, v in d[k].items() if v])
    print("ms per call:", d["ms_per_call"])
    if "--json" in sys.argv:
        json.dump(d, sys.stderr, indent=1)


if __name__ == "__main__":
    main()
