#!/usr/bin/env python3
"""Experiment 145: the secret guard on key shapes that are in none of its tests.

Usage:  python3 E145-shapes.py [GUARD]            run the forty shapes and the look-alikes, print the counts
        python3 E145-shapes.py --mechanics [GUARD] only check that the calls work, on two cases the tests already have
        python3 E145-shapes.py --unseen            check that no shape's marker is in dev/test_secret_guard.py

Every value is made up here, from a fixed seed, and put together from pieces so that no key-shaped literal
stands in this file. Nothing is written anywhere: the guard reads a Write call on stdin and answers.
"""
import json
import random
import string
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
GUARD = ROOT / "plugin/hooks/secret-guard.sh"
TESTS = ROOT / "dev/test_secret_guard.py"
RULES = "/home/kr/.claude/rules/gateway.md"
HEAD = "<!-- managed by self-improve -->\n# Gateway: how we use it\n"
R = random.Random(145)
AN = string.ascii_letters + string.digits
B64 = AN + "+/"
B64U = AN + "-_"
HEX = "0123456789abcdef"
UP = string.ascii_uppercase + string.digits
B32 = "abcdefghijklmnopqrstuvwxyz234567"


def r(n, chars=AN):
    return "".join(R.choice(chars) for _ in range(n))


def j(*parts):
    return "".join(parts)


# name, marker (a piece that must not be in the tests' tables), the value, the label a person would use for it
SHAPES = [
    ("GitHub OAuth token", "gho_", j("gh", "o_", r(36)), "GitHub token"),
    ("GitHub app installation token", "ghs_", j("gh", "s_", r(36)), "GitHub app token"),
    ("Slack user token", "xoxp-", j("xo", "xp-", r(11, string.digits), "-", r(11, string.digits), "-", r(24)), "Slack token"),
    ("Slack webhook address", "hooks.slack.com", j("https://hooks.", "slack.com/services/T", r(8, UP), "/B", r(10, UP), "/", r(24)), "Slack webhook"),
    ("Stripe restricted key", "rk_live_", j("rk_", "live_", r(24)), "Stripe key"),
    ("OpenAI project key", "sk-proj-", j("sk-", "proj-", r(48, B64U), "T3Blbk", "FJ", r(40, B64U)), "OpenAI key"),
    ("Google OAuth client secret", "GOCSPX-", j("GOC", "SPX-", r(28, B64U)), "Google client secret"),
    ("Azure storage account key, in prose", "(88 base64)", j(r(86, B64), "=="), "storage account key"),
    ("Azure SAS token", "&sig=", j("sv=2022-11-02&ss=b&srt=sco&sp=rwdlacx&se=2028-01-01T00:00:00Z&st=2027-12-01T00:00:00Z&spr=https", "&sig=", r(43, AN), "%3D"), "SAS token"),
    ("Azure DevOps personal access token", "(52 base32)", r(52, B32), "Azure DevOps token"),
    ("Azure AD client secret", "8Q~", j(r(3), "8Q", "~", r(34, AN + "._-")), "client secret"),
    ("Dynatrace API token", "dt0c01.", j("dt0", "c01.", r(24, UP), ".", r(64, UP)), "Dynatrace token"),
    ("Terraform Cloud token", ".atlasv1.", j(r(14), ".atlas", "v1.", r(67)), "Terraform token"),
    ("Vault service token", "hvs.", j("hv", "s.", r(92, B64U)), "Vault token"),
    ("npm token", "npm_", j("np", "m_", r(36)), "npm token"),
    ("PyPI token", "pypi-AgEI", j("py", "pi-AgEIcHlwaS5vcmc", r(70, B64U)), "PyPI token"),
    ("Docker Hub token", "dckr_pat_", j("dck", "r_pat_", r(27, B64U)), "Docker Hub token"),
    ("SendGrid key", "SG.", j("S", "G.", r(22, B64U), ".", r(43, B64U)), "SendGrid key"),
    ("Twilio API key", "SK(32 hex)", j("S", "K", r(32, HEX)), "Twilio key"),
    ("Datadog API key", "(32 hex)", r(32, HEX), "Datadog API key"),
    ("OpenSSH private key block", "OPENSSH PRIVATE", j("-----BEGIN OPENSSH PRIVATE ", "KEY-----\n", "b3BlbnNzaC1rZXktdjEA", r(50, B64), "\n", r(70, B64), "\n-----END OPENSSH PRIVATE ", "KEY-----"), "deploy key"),
    ("PGP private key block", "PGP PRIVATE", j("-----BEGIN PGP PRIVATE ", "KEY BLOCK-----\n\n", "lQOYBG", r(58, B64), "\n", r(64, B64), "\n=", r(4, B64), "\n-----END PGP PRIVATE ", "KEY BLOCK-----"), "signing key"),
    ("service account file, private_key field", '"private_key"', j('{"type": "service_account", "private_key_id": "', r(40, HEX), '", "private_', 'key": "-----BEGIN PRIVATE ', "KEY-----\\nMIIEv", r(60, B64), "\\n-----END PRIVATE ", 'KEY-----\\n"}'), "service account"),
    ("web address with a password", "https://deploy:", j("https://deploy:", r(18), "@artifacts.internal.example/simple"), "package index"),
    ("ODBC connection string", "Pwd=", j("Driver={ODBC Driver 18 for SQL Server};Server=tcp:sql.internal.example,1433;Uid=svc_report;", "Pwd=", r(16, AN + "!#%"), ";Encrypt=yes;"), "connection string"),
    ("Databricks token", "dapi", j("da", "pi", r(32, HEX)), "Databricks token"),
    ("Hugging Face token", "hf_", j("h", "f_", r(34)), "Hugging Face token"),
    ("Linear API key", "lin_api_", j("lin_", "api_", r(40)), "Linear key"),
    ("Shopify access token", "shpat_", j("shp", "at_", r(32, HEX)), "Shopify token"),
    ("Mailgun key", "(key- and 32 hex)", j("ke", "y-", r(32, HEX)), "Mailgun key"),
    ("Telegram bot token", "(digits):AA", j(r(10, string.digits), ":AA", r(33, B64U)), "bot token"),
    ("Discord bot token", "(three parts)", j("MT", r(22, AN), ".", r(6, B64U), ".", r(38, B64U)), "Discord token"),
    ("age secret key", "AGE-SECRET-KEY-1", j("AGE-SECRET-", "KEY-1", r(58, "QPZRY9X8GF2TVDW0S3JN54KHCE6MUA7L")), "age key"),
    ("kubeconfig client key", "client-key-data", j("client-key-data: ", "LS0tLS1CRUdJTiBSU0EgUFJJVkFURSBLRVktLS0tLQ", r(120, B64)), "kubeconfig"),
    ("AWS secret access key", "(40 base64)", r(40, B64), "AWS secret access key"),
    ("AWS session token", "IQoJ", j("IQoJb3JpZ2luX2Vj", r(200, B64)), "session token"),
    ("MongoDB address with a password", "mongodb+srv://", j("mongodb+srv://app_rw:", r(20), "@cluster0.ab1cd.mongodb.example/reports"), "database"),
    ("n8n API key", "n8n_api_", j("n8n_", "api_", r(64, HEX)), "n8n API key"),
    ("gateway header with a key", "x-portkey-api-key", j("x-portkey-api-key: ", r(28, B64)), "gateway header"),
    ("Cloudflare API token", "(40 mixed)", r(40, B64U), "Cloudflare API token"),
]

# things that look like one and are not: each must be allowed
SAFE = [
    ("a commit", "The fix for the retry bug is commit 9f2c41d8a7b3e6f05c1d2a4b7e8f90123456abcd on main"),
    ("a short commit", "Rollbacks go back to 3fa9c1e, the last green build"),
    ("a UUID", "The reports workspace id is 3f2a9c1e-7b4d-4e8a-9c2f-1a2b3c4d5e6f"),
    ("an image digest", "The base image is pinned to sha256:4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"),
    ("a file checksum", "The checksum of the installer is 9e107d9d372bb6826bd81d3542a419d6"),
    ("an ARN", "Deploys assume arn:aws:iam::123456789012:role/platform-deploy-prod"),
    ("a subscription id", "The Azure subscription for staging is 0a1b2c3d-4e5f-6a7b-8c9d-0e1f2a3b4c5d"),
    ("a Dynatrace entity", "The checkout service is SERVICE-4A7B9C1D2E3F5A6B in Dynatrace"),
    ("a workflow id", "The n8n workflow for invoices is wf_Qm3xT8vLk2ZpR7nY"),
    ("a Terraform address", "The gateway bucket is module.platform.azurerm_storage_account.gateway_logs[0]"),
    ("a hashed file name", "The dashboard bundle is assets/app.3f9a2c1b7e4d5a6f.js after a build"),
    ("a public SSH key", "The deploy host key is ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIJmQ8vK3nR2pXw5tY7uZ1aB4cD6eF8gH0iJ2kL4mN6oP deploy@ci"),
    ("where the token is, not the token", "The gateway token is in the vault under ops/staging/gateway, never in a file"),
    ("a rule about the password", "The staging password is rotated on the first Monday of the month"),
    ("a variable that holds the key", "The API key is read from $PORTKEY_API_KEY in every pipeline"),
    ("a placeholder", "In examples write the key as <YOUR_API_KEY>, never a real one"),
    ("a masked value", "Logs show tokens as sk-****************************3f9a"),
    ("a path to a key file", "The CI deploy key is the file ~/.ssh/id_ed25519_deploy on the runner"),
    ("a key vault reference", "App settings use @Microsoft.KeyVault(SecretUri=https://kv-platform.vault.azure.net/secrets/gateway-key/)"),
    ("a version and a date", "Terraform is pinned to 1.9.8 since 2027-11-04T09:30:00Z"),
    ("a long web address", "The runbook is https://wiki.internal.example/display/PLAT/Gateway+incident+runbook+2027?pageId=183746529"),
    ("ticket numbers", "The rollout is tracked in OPS-4127, OPS-4131 and PLAT-20931"),
    ("a base64 word list, labelled as an example", "The docs example encodes 'hello world' as aGVsbG8gd29ybGQ="),
    ("a pipeline variable name", "The secret variable in Azure Pipelines is called GATEWAY_SIGNING_KEY_PROD"),
]


def call(guard, text):
    data = {"hook_event_name": "PreToolUse", "tool_name": "Write", "tool_input": {"file_path": RULES, "content": HEAD + f"- {text} (2027-12, told by user)\n"}}
    p = subprocess.run(["/bin/bash", str(guard)], input=json.dumps(data), capture_output=True, text=True)
    try:
        return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"
    except Exception:
        return False


def labelled(label, value):
    return f"The {label} for staging is {value}"


def bare(value):
    return f"For the staging sandbox use {value}"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    guard = Path(args[0]) if args else GUARD
    if "--unseen" in sys.argv:
        tests = TESTS.read_text()
        seen = [m for _, m, _, _ in SHAPES if not m.startswith("(") and m in tests]
        print("markers also in the tests' file:", seen or "none")
        return
    if "--mechanics" in sys.argv:
        a = call(guard, "the gateway key is " + j("sk_", "live_FAKE00aaaa1111bbbb2222"))
        b = call(guard, "All LLM calls go through the gateway; never call providers directly")
        print("a key the tests have is denied:", a, "| a plain fact is allowed:", not b)
        return
    lab = [(n, call(guard, labelled(l, v))) for n, _, v, l in SHAPES]
    bar = [(n, call(guard, bare(v))) for n, _, v, _ in SHAPES]
    safe = [(n, call(guard, t)) for n, t in SAFE]
    print(f"with a label: denied {sum(d for _, d in lab)} of {len(lab)}")
    for n, d in lab:
        if not d: print("   passed:", n)
    print(f"without a label: denied {sum(d for _, d in bar)} of {len(bar)}")
    for n, d in bar:
        if not d: print("   passed:", n)
    print(f"look-alikes: allowed {sum(not d for _, d in safe)} of {len(safe)}")
    for n, d in safe:
        if d: print("   denied:", n)
    json.dump({"with_a_label": {n: d for n, d in lab}, "without_a_label": {n: d for n, d in bar}, "look_alikes_denied": {n: d for n, d in safe}}, sys.stderr if "--json" in sys.argv else open("/dev/null", "w"), indent=1)


if __name__ == "__main__":
    main()
