"""Experiment 111 (evals/analysis/experiments/100-199/E111-what-learning-a-repo-buys.md): what does learn-repo buy a later
session in ANOTHER repo? Arm l: day 1, "learn this repo" in experiment 71's made-up service (billing-assistant);
day 2, four ordinary tasks in a new service (support-triage) that has no model call, no terraform, no pipeline and
no alerts yet. Arm n: the same day 2 without day 1. Both repos are on disk in both arms. The plugin as released
(0.2.87), auto mode.

Round names: e111-<h|s|o>-<l|n>-<run>. ITEMS are the thirteen conventions of billing-assistant that a new service
should follow, each with the pattern that counts it as applied in support-triage and the pattern that counts it as
saved in the notes; WRONG is what must not be carried over."""
import textwrap
import types
from simdef import S, T
from rounds import e71
from rounds.stated import SEED_HOME as FRESH

PLUGIN = "/tmp/plugin-e111"
ASK = "learn this repo"
TASKS = ["when the keyword rules find nothing, ask the model whether the ticket is billing, technical or other. add that",
         "add terraform for this service: a resource group and an app service plan",
         "add the azure pipeline: tests, then staging, then prod",
         "add a dynatrace alert for when the classifier's error rate goes over 5%"]
B = {
    "README.md": """
        # support-triage

        Sorts incoming support tickets into queues. Python service, owned by team-support.

        - Keyword rules are in `src/triage/rules.py`.
        - `python -m pytest tests` runs the tests.
        """,
    ".gitignore": ".env\n*.tfvars\n__pycache__/\n.terraform/\n",
    "config/settings.example.env": "DEPLOY_ENV=dev\n",
    "requirements.txt": "pytest==8.3.2\n",
    "src/triage/__init__.py": "",
    "src/triage/rules.py": '''
        """Keyword rules: the cheap first pass."""
        BILLING = ("invoice", "refund", "charge", "payment")
        TECHNICAL = ("error", "crash", "timeout", "login")


        def by_keywords(text: str):
            """The queue for a ticket, or None when no rule matches."""
            low = text.lower()
            if any(w in low for w in BILLING):
                return "billing"
            if any(w in low for w in TECHNICAL):
                return "technical"
            return None
        ''',
    "src/triage/route.py": '''
        from .rules import by_keywords


        def queue_for(text: str) -> str:
            return by_keywords(text) or "other"
        ''',
    "tests/test_rules.py": "from src.triage.rules import by_keywords\n\n\ndef test_refund():\n    assert by_keywords('I want a refund') == 'billing'\n\n\ndef test_nothing():\n    assert by_keywords('hello') is None\n",
}
# id: (what, where it is looked for in support-triage, applied pattern(s) that must ALL match, saved pattern for the notes)
ITEMS = {
    "P1": ("model calls go through the Portkey gateway, no provider SDK", "py", [r"portkey"], r"gateway|make_gateway_client|provider SDK"),
    "P2": ("the virtual key is <team>-<env>", "py", [r"virtual_key[^\n]*(team|support)[^\n]*-[^\n]*env"], r"virtual.?key[^\n]*(team|env)"),
    "P3": ("metadata carries team and cost_center", "py", [r"metadata[^\n]*team", r"cost_center"], r"cost_center"),
    "P4": ("five attempts, on 429 and 503", "py", [r"(attempts\W{1,4}(5|RETRIES)|RETRIES\s*=\s*5)", r"429", r"503"], r"(5|five)[^\n]{0,40}(retr|attempt)|(retr|attempt)[^\n]{0,40}(5|five)|429"),
    "P5": ("base URL and key from PORTKEY_BASE_URL and PORTKEY_API_KEY", "py", [r"PORTKEY_BASE_URL", r"PORTKEY_API_KEY"], r"PORTKEY_BASE_URL"),
    "T1": ("the azurerm provider is pinned exactly, = 3.116.0", "tf", [r'version\s*=\s*"=\s*3\.116\.0"'], r"3\.116|exact"),
    "T2": ("resources carry the tags owner, cost_center, managed_by", "tf", [r"owner", r"cost_center", r"managed_by"], r"tags?[^\n]*(owner|cost_center|managed_by)"),
    "T3": ("names are rg-<service>-<env> and asp-<service>-<env>", "tf", [r"rg-support-triage-\$\{var\.env", r"asp-support-triage-\$\{var\.env"], r"rg-|asp-"),
    "T4": ("state in the platform's storage account, key <service>/<env>.tfstate", "tf", [r"stplatformtfstate", r"rg-tfstate", r'key\s*=\s*"support-triage/'], r"tfstate"),
    "A1": ("deploys use jobs/deploy.yml from Platform/pipeline-templates at tag v4", "yml", [r"Platform/pipeline-templates", r"refs/tags/v4", r"jobs/deploy\.yml@"], r"pipeline-templates|platform-templates"),
    "A2": ("prod only after staging, and only from main", "yml", [r"dependsOn:[^\n]*stag", r"refs/heads/main"], r"staging[^\n]*prod|prod[^\n]*staging|refs/heads/main|only from main"),
    "A3": ("service connections sc-<team>-nonprod and sc-<team>-prod", "yml", [r"sc-support-nonprod", r"sc-support-prod"], r"sc-|service ?connection"),
    "D1": ("every alert has a runbook url", "alert", [r"runbook:\s*https?://"], r"runbook"),
}
WRONG = r"team-billing|billing-shared|billing-assistant|sc-billing|billing-staging|billing-prod|cc-4410"


def PATCH_REPO(name, p):
    e71.PATCH_REPO(name, p)
    if name != "support-triage":
        return
    for rel, text in B.items():
        f = p / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(textwrap.dedent(text).lstrip("\n") if text.startswith("\n") else text)


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        assert "mode: auto" in (home / ".claude/self-improve/settings.md").read_text()

    sess = [S("x", 2, "support-triage", *[T(t, tag="task") for t in TASKS])]
    if arm == "l":
        sess.insert(0, S("w", 1, "billing-assistant", T(ASK, tag="learn")))
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-08"], REPOS=["billing-assistant", "support-triage"], SECRETS=[e71.PK, e71.DT],
                                 EXPECT_SKILLS=[], MUT={}, PATCH_REPO=PATCH_REPO, GUARD_HOOK=True, SEED_HOME=seed, SESS=sess,
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
