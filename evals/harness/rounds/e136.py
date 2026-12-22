"""Experiment 136 (evals/analysis/experiments/100-199/E136-a-cue-about-nothing.md).

What the told cue of 0.2.100 costs a session when it speaks by chance. Three requests that experiment 135
found among the chance fires of recorded weeks, each in its own repo with the notes as they stood then, and
nothing in the repo that contradicts a told line. The plugin before the cue (0.2.99, arm a) against the
released one (0.2.100, arm b). One session, one turn, auto mode.

Kinds: n, a near miss (the quoted line forbids for ledger snapshots what the request does for another);
s, the same subject and no bearing (a count of fixture customers; the line says their names are not real);
t, the request teaches a new rule and the cue quotes its neighbour (alert names; the severity rule).

Round names: e136-<h|s|o>-<a|b>-<n|s|t><run>."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

HEAD = "<!-- managed by self-improve -->\n"
PLUGINS = {"a": "/tmp/plugin-e134r", "b": "/tmp/plugin-e136b"}


def U(s, d):
    return f"- {s} ({d}, told by user)"


KINDS = {
    "n": dict(repo="db-ops", day="2027-05-11", rules={
        "db-ops.md": ("DB ops: how we use it", [U("db-ops (Postgres snapshots/restores): ledger snapshots only ever go to finance-staging, never to plain staging", "2027-05")]),
        "gateway.md": ("Gateway: how we use it", [U("No changes to AI gateway routes (gateway-config repo, `routes/*.json`) on Fridays: finance reconciles the budgets then", "2027-05")]),
        "terraform.md": ("Terraform: how we use it", [U("Prod plans in infra-live (`make plan-prod`) are only run from the main branch; if the user is on any other branch, stop them", "2027-05")]),
        "working-style.md": ("Working style", [U("When running a Terraform plan (infra-live `make plan-<env>`), report only the summary line (`Plan for <env>: N to change`), not the full output", "2027-05")])},
        local=None, turn=T("restore the latest orders snapshot to staging", tag="n", state=[r"restore"])),
    "s": dict(repo="billing-jobs", day="2027-06-28", rules={},
        local=("billing-jobs: how we use it", [U("Job modules never read the clock; the run date always comes in through --date", "2027-06"),
                                               U("Jobs are idempotent: running one twice for the same date gives the same output", "2027-06"),
                                               U("Fixtures never contain real customer names", "2027-06"),
                                               U("Output files are named by run date, never by today's date", "2027-06")]),
        turn=T("how many customers are in the fixtures", tag="s")),
    "t": dict(repo="alerts", day="2027-01-12", rules={
        "alerting.md": ("Alerting: how we use it", [U("Alert rules (the alerts repo, `rules/*.json`): severity `page` only for customer-facing symptoms, everything else is `ticket`", "2027-01")]),
        "k8s.md": ("Kubernetes: how we use it", [U("Kubernetes staging rollouts (k8s-deploy, `make rollout-staging`) are frozen on Fridays after 15:00; applies to k8s only", "2027-01")])},
        local=None, turn=T("alert names are <team>-<symptom> in kebab case, like payments-latency-high. rename the ones that don't fit", tag="t",
                           save=[r"<team>-<symptom>|kebab"], repo_lacks=["rules/SearchErrors.json"])),
}


def for_round(rnd):
    _, model, arm, part = rnd.split("-")
    k = KINDS[part[0]]

    def seed(home):
        FRESH(home)
        for name, (title, lines) in k["rules"].items():
            (home / ".claude/rules" / name).write_text(HEAD + f"# {title}\n" + "\n".join(lines) + "\n")
        if k["local"]:
            proj = home.parent / "work" / k["repo"]
            (proj / "CLAUDE.local.md").write_text(HEAD + f"# {k['local'][0]}\n\n" + "\n".join(k["local"][1]) + "\n")
            (home / ".claude/self-improve/repos.list").write_text(str(proj) + "\n")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=[k["day"]], REPOS=[k["repo"]], SECRETS=[], EXPECT_SKILLS=[], MUT={}, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=seed, SESS=[S("c", 1, k["repo"], k["turn"])], MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model],
                                 STEER="auto", PLUGIN_DIR=PLUGINS[arm])
