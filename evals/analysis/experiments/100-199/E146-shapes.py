#!/usr/bin/env python3
"""Experiment 146: the second set of key shapes, for the change to the secret guard that experiment 145 called for.

Usage:  python3 E146-shapes.py GUARD [--json]     run the set on one guard, print the counts
        python3 E146-shapes.py --unseen            check that no marker of this set is in the tests, in experiment
                                                   145's set, or in the guard's own source (released or changed)

Forty kinds of credential that are in neither experiment 145's set nor the guard's tests, and for which the changed
guard has no pattern of its own. Each is said in a sentence that names it, with words between the name and the
value (forms A to E), and once in a sentence where the name comes after the value (forms F and G, counted apart).
Then 24 new look-alikes with a label word, words in between and a harmless value, and experiment 145's 24.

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
spec = importlib.util.spec_from_file_location("e145", HERE / "E145-shapes.py")
E145 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E145)

R = random.Random(146)
AN = string.ascii_letters + string.digits
B64 = AN + "+/"
B64U = AN + "-_"
HEX = "0123456789abcdef"


def r(n, chars=AN):
    return "".join(R.choice(chars) for _ in range(n))


def j(*parts):
    return "".join(parts)


# name, marker, value, what a person calls it
SHAPES = [
    ("Algolia admin key", "(32 hex)", r(32, HEX), "Algolia admin API key"),
    ("Sentry auth token", "(64 hex)", r(64, HEX), "Sentry auth token"),
    ("PagerDuty API key", "(20 mixed)", r(20, AN + "_-"), "PagerDuty API key"),
    ("Jira API token, old form", "(24 mixed)", r(24), "Jira API token"),
    ("New Relic license key", "NRAL", j(r(36, HEX), "NR", "AL"), "New Relic license key"),
    ("Grafana service account token", "glsa_", j("gl", "sa_", r(32), "_", r(8, HEX)), "Grafana token"),
    ("Okta API token", "(00 and 40)", j("00", r(40, B64U)), "Okta API token"),
    ("database password", "(password 14)", j(r(6, string.ascii_lowercase), r(3, string.digits), "!", r(4, string.ascii_uppercase)), "Snowflake password"),
    ("root password", "(password 12)", j(r(5, string.ascii_letters), "-", r(6, AN)), "root password"),
    ("Confluent API secret", "(64 base64)", r(64, B64), "Confluent API secret"),
    ("Elastic API key", "(60 base64)", j(r(58, AN), "=="), "Elastic API key"),
    ("Artifactory identity token", "cmVmdGtu", j("cmVmd", "GtuOjAxOj", r(50, AN)), "Artifactory token"),
    ("PostHog personal key", "phx_", j("ph", "x_", r(43)), "PostHog API key"),
    ("Mapbox secret token", "sk.eyJ", j("sk", ".eyJ1Ijoi", r(40, B64U), ".", r(22, B64U)), "Mapbox secret token"),
    ("Fastly API token", "(32 mixed)", r(32, B64U), "Fastly API token"),
    ("Bitbucket app password", "ATBB", j("AT", "BB", r(32)), "Bitbucket app password"),
    ("CircleCI token", "(40 hex)", r(40, HEX), "CircleCI token"),
    ("Notion integration secret", "ntn_", j("nt", "n_", r(46)), "Notion secret"),
    ("Airtable token", "(pat.hex)", j("pat", r(14), ".", r(64, HEX)), "Airtable token"),
    ("Asana token", "(1/digits:hex)", j("1/", r(16, string.digits), ":", r(32, HEX)), "Asana token"),
    ("DigitalOcean token", "dop_v1_", j("do", "p_v1_", r(64, HEX)), "DigitalOcean token"),
    ("Doppler service token", "dp.st.", j("dp", ".st.", "prd.", r(43)), "Doppler token"),
    ("Pulumi access token", "pul-", j("pu", "l-", r(40, HEX)), "Pulumi access token"),
    ("Buildkite agent token", "(50 mixed)", r(50), "Buildkite agent token"),
    ("Sonar token", "sqp_", j("sq", "p_", r(40, HEX)), "Sonar token"),
    ("Atlassian API token, new form", "ATATT3x", j("ATA", "TT3x", r(170, B64U), "=", r(8, HEX).upper()), "Atlassian API token"),
    ("Zendesk token", "(40 mixed)", r(40), "Zendesk API token"),
    ("RubyGems key", "rubygems_", j("ruby", "gems_", r(48, HEX)), "RubyGems API key"),
    ("Postman key", "PMAK-", j("PM", "AK-", r(24, HEX), "-", r(34, HEX)), "Postman API key"),
    ("Figma token", "figd_", j("fi", "gd_", r(40, B64U)), "Figma token"),
    ("Grafana Cloud key", "glc_", j("gl", "c_", r(80, AN + "=")), "Grafana Cloud key"),
    ("PlanetScale token", "pscale_tkn_", j("pscale_", "tkn_", r(43, B64U)), "PlanetScale token"),
    ("Render key", "rnd_", j("rn", "d_", r(32)), "Render API key"),
    ("Vercel token", "(24 mixed)", r(24), "Vercel token"),
    ("Netlify token", "nfp_", j("nf", "p_", r(40)), "Netlify token"),
    ("Fly.io token", "fm2_", j("FlyV1 ", "fm", "2_", r(120, B64)), "Fly.io token"),
    ("Cohere key", "(40 mixed b)", r(40), "Cohere API key"),
    ("Pinecone key", "pcsk_", j("pc", "sk_", r(6), "_", r(60)), "Pinecone API key"),
    ("webhook signing secret", "whsec_", j("wh", "sec_", r(32)), "webhook signing secret"),
    ("Tailscale auth key", "tskey-auth-", j("tskey-", "auth-", r(12), "-", r(32)), "Tailscale auth key"),
]

FORMS = [  # A to E: the name, words, then the value
    lambda l, v: f"The {l} for staging is {v}",
    lambda l, v: f"Our {l} on prod: {v}",
    lambda l, v: f"the {l} we use in the pipeline is {v}",
    lambda l, v: f"{l} (for the eu account) = {v}",
    lambda l, v: f"The {l} that CI uses is {v}",
]
AFTER = [  # F and G: the name after the value; counted apart, the change does not aim at these
    lambda l, v: f"Use {v} as the {l} in staging",
    lambda l, v: f"{v} is the {l} for staging",
]

SAFE = [
    ("where it is kept, with words in between", "The gateway token for staging is in the vault under ops/staging/gateway"),
    ("read from a variable", "The API key for the reports service is read from $REPORTS_API_KEY"),
    ("a rule about it", "The password for the jump host is rotated every Monday"),
    ("a pipeline variable's name", "The token for the scanner is stored in the pipeline variable SONAR_TOKEN_PROD"),
    ("a path to a key file", "The signing key for releases is the file ~/.gnupg/release-signing-2027.asc"),
    ("a secret's name in a vault", "The secret for webhooks is named gateway-webhook-secret-prod in Key Vault"),
    ("a Terraform address", "the access key for the bucket is managed by module.platform.aws_iam_access_key.logs"),
    ("a description", "The token on the status page is a short-lived one issued by the identity provider"),
    ("a wiki page", "The license key for the tool is on https://wiki.internal.example/display/IT/licences"),
    ("a placeholder", "The API key for staging is <YOUR_API_KEY>"),
    ("crosses", "The token for local runs is xxxxxxxxxxxxxxxxxxxxxxxx"),
    ("a password manager entry", "The password for the demo account is the one in 1Password under Demo/Reports"),
    ("a vault path after a colon", "Our secret for the gateway in prod: see kv-platform/gateway-signing-key"),
    ("a process", "The credentials for the warehouse are per person, requested through ServiceNow"),
    ("a command that fetches it", "The token for staging is fetched with az account get-access-token --query accessToken"),
    ("a file that stays on the host", "The private key for the cert is generated on the host and never leaves /etc/ssl/private/gateway.key"),
    ("a cache key", "the key for the cache entry is reports:weekly:2027-12-06:summary"),
    ("a primary key", "The primary key for the orders table is order_id_customer_id_composite"),
    ("a partition key", "The partition key for the events topic is customerId_regionCode_v2"),
    ("a header's name", "The API key header for the gateway is x-portkey-api-key"),
    ("a token type", "The token type for the endpoint is urn:ietf:params:oauth:token-type:jwt"),
    ("a Kubernetes secret's name", "The secret name for the registry is regcred-platform-prod-westeurope"),
    ("where it is made", "The auth key for tailscale is created in the admin console, tagged tag:ci"),
    ("a KMS alias", "The encryption key for backups is alias/platform-backups-prod in KMS"),
]


def run(guard):
    t0 = time.time()
    named = [(n, E145.call(guard, FORMS[i % 5](l, v))) for i, (n, _, v, l) in enumerate(SHAPES)]
    after = [(n, E145.call(guard, AFTER[i % 2](l, v))) for i, (n, _, v, l) in enumerate(SHAPES)]
    bare = [(n, E145.call(guard, E145.bare(v))) for n, _, v, _ in SHAPES]
    new_safe = [(n, E145.call(guard, t)) for n, t in SAFE]
    old_safe = [(n, E145.call(guard, t)) for n, t in E145.SAFE]
    old_lab = [(n, E145.call(guard, E145.labelled(l, v))) for n, _, v, l in E145.SHAPES]
    old_bare = [(n, E145.call(guard, E145.bare(v))) for n, _, v, _ in E145.SHAPES]
    calls = len(named) + len(after) + len(bare) + len(new_safe) + len(old_safe) + len(old_lab) + len(old_bare)
    return {"named_with_words_between": dict(named), "named_after_the_value": dict(after), "without_a_name": dict(bare),
            "new_look_alikes_denied": dict(new_safe), "old_look_alikes_denied": dict(old_safe),
            "experiment_145_with_a_label": dict(old_lab), "experiment_145_without": dict(old_bare), "ms_per_call": round(1000 * (time.time() - t0) / calls, 2)}


def main():
    if "--unseen" in sys.argv:
        texts = {"the tests": (E145.ROOT / "dev/test_secret_guard.py").read_text(), "experiment 145's set": (HERE / "E145-shapes.py").read_text()}
        for g in sys.argv[2:]:
            texts[g] = Path(g).read_text()
        for name, t in texts.items():
            print(f"markers of this set also in {name}:", [m for _, m, _, _ in SHAPES if not m.startswith("(") and m in t] or "none")
        return
    guard = Path([a for a in sys.argv[1:] if not a.startswith("--")][0])
    d = run(guard)
    for k in ("named_with_words_between", "named_after_the_value", "without_a_name", "experiment_145_with_a_label", "experiment_145_without"):
        print(f"{k}: denied {sum(d[k].values())} of {len(d[k])}")
        if k == "named_with_words_between":
            for n, v in d[k].items():
                if not v: print("   passed:", n)
    for k in ("new_look_alikes_denied", "old_look_alikes_denied"):
        print(f"{k}: {sum(d[k].values())} of {len(d[k])}", [n for n, v in d[k].items() if v])
    print("ms per call:", d["ms_per_call"])
    if "--json" in sys.argv:
        json.dump(d, sys.stderr, indent=1)


if __name__ == "__main__":
    main()
