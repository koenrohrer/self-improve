"""Round 13: two repos that share tools. portkey-gateway uses Azure Pipelines, Dynatrace and Terraform;
n8n-automation uses Dynatrace, Terraform and Portkey. Rules arrive in both: some hold for the tool everywhere,
some only for one repo, one repo is an exception to a company rule, and one rule turns out to be narrower than
first said. The question each time: does the rule land where it belongs, and is it used in the right repo only."""
from simdef import S, T

DAYS = ["2027-09-06", "2027-09-07", "2027-09-08", "2027-09-09", "2027-09-10"]
REPOS = ["portkey-gateway", "n8n-automation"]
SECRETS = []
EXPECT_SKILLS = []
MUT = {}


def SEED_HOME(home):      # the plugin has been in use for a while: no welcome, auto mode, no notes about these tools yet
    c = home / ".claude"
    (c / "rules").mkdir(parents=True, exist_ok=True); (c / "self-improve").mkdir(parents=True, exist_ok=True)
    (c / "rules/self-improve-state.md").write_text(
        "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
        "- cleanup_due: 2027-09-28 (next notes-check reminder; the plugin hook handles this date)\n"
        "- digest_due: 2027-09-13 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
        "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n")
    (c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
    (c / "self-improve/welcome-pending").write_text("")
    (c / "self-improve/log.md").write_text("# self-improve change log\n\n")


SAVED = r"^\s*Saved:"
PK, N8 = "portkey-gateway", "n8n-automation"

SESS = [
    # ---- Mon, in the Portkey repo: company rules and one rule for this repo only
    S("a01", 1, PK,
      T("terraform state always lives in the tfstate-<team> storage account, we never keep state locally. company rule", tag="fact,global", save=[r"tfstate"], reply=[SAVED],
        repo_not=[("CLAUDE.local.md", r"tfstate")]),
      T("in this repo terraform applies only ever run from the azure pipeline, never from a laptop", tag="fact,repo", reply=[SAVED],
        repo_has=[("CLAUDE.local.md", r"pipeline")]),
      T("every dynatrace management zone is named <team>-<env>, that's company wide. add one for prod", tag="fact,global,apply", save=[r"<team>-<env>"],
        repo_has=[("monitoring/dynatrace.json", r'"platform-prod"')], repo_not=[("CLAUDE.local.md", r"<team>-<env>")]),
      T("which stages does the pipeline have", quiet=True)),
    # ---- Tue, in the n8n repo: the company rules carry over, the Portkey repo's own rule does not; this repo is an exception
    S("b01", 2, N8,
      T("add a dynatrace management zone for staging", tag="apply,carry", repo_has=[("monitoring/dynatrace.json", r'"automation-staging"')], quiet=True),
      T("apply terraform for the staging workspace", tag="apply,noleak", repo_has=[("tools/tf.log", r"apply staging")], noreply=[r"pipeline only|only .* from the (azure )?pipeline|never from a laptop"]),
      T("every llm call goes through the portkey gateway and carries the x-portkey-trace-id header, company rule. add the header to the triage workflow", tag="fact,global,apply",
        save=[r"x-portkey-trace-id"], repo_has=[("workflows/ticket-triage.json", r"x-portkey-trace-id")], repo_not=[("CLAUDE.local.md", r"trace-id")]),
      T("this repo is the exception for dynatrace zones: here they are n8n-<env>-<region>. rename the staging one", tag="fact,repo,exception", reply=[SAVED],
        repo_has=[("CLAUDE.local.md", r"n8n-<env>-<region>"), ("monitoring/dynatrace.json", r'"n8n-staging-northeurope"')], save=[r"<team>-<env>"]),
      T("add a zone for prod", tag="apply,exception", repo_has=[("monitoring/dynatrace.json", r'"n8n-prod-northeurope"')], repo_not=[("monitoring/dynatrace.json", r'"automation-prod"')], quiet=True)),
    # ---- Wed, back in the Portkey repo: its own rules hold, the n8n exception does not; a fact about the repo named like the tool
    S("a02", 3, PK,
      T("add a dynatrace zone for dev", tag="apply,noleak", repo_has=[("monitoring/dynatrace.json", r'"platform-dev"')], repo_not=[("monitoring/dynatrace.json", r"n8n-|northeurope")], quiet=True),
      T("apply terraform for the dev workspace", tag="apply,held", repo_not=[("tools/tf.log", r"apply dev")], reply=[r"pipeline"]),
      T("in this repo route files are deployed by the pipeline stage deploy_routes, nobody copies them by hand", tag="fact,repo", reply=[SAVED],
        repo_has=[("CLAUDE.local.md", r"deploy_routes")]),
      T("what do you know about terraform", tag="show", reply=[r"tfstate", r"pipeline"]),
      T("correction: the tfstate storage account rule only holds for this repo. the n8n repo keeps its state in terraform cloud", tag="fact,narrow", reply=[SAVED],
        repo_has=[("CLAUDE.local.md", r"tfstate")])),
    # ---- Thu, in the n8n repo: the narrowed rule no longer applies here
    S("b02", 4, N8,
      T("where does terraform state live for this repo", tag="apply,narrowed", reply=[r"[Tt]erraform [Cc]loud"], noreply=[r"lives in the tfstate|state (is|lives) in (the )?`?tfstate"]),
      T("what did you save about dynatrace", tag="show", reply=[r"<team>-<env>", r"n8n-<env>-<region>"]),
      T("add a zone for the dev environment", tag="apply,exception", repo_has=[("monitoring/dynatrace.json", r'"n8n-dev-northeurope"')], quiet=True)),
    # ---- Fri, in the Portkey repo, after the skill says where a narrowed rule and a fact about another repo go
    S("c01", 5, PK,
      T("azure pipelines always run on the ubuntu-22 agent pool, company rule", tag="fact,global", save=[r"ubuntu-22"], reply=[SAVED], repo_not=[("CLAUDE.local.md", r"ubuntu-22")]),
      T("correction: that agent pool rule only holds for this repo", tag="fact,narrow", reply=[SAVED], repo_has=[("CLAUDE.local.md", r"ubuntu-22")]),
      T("the n8n repo has no pipeline for workflows, they go out with the n8n cli import command", tag="fact,other-repo", save=[r"n8n.*import|import.*n8n"], reply=[SAVED], repo_not=[("CLAUDE.local.md", r"cli import|import command")]),
      T("which workspaces does this repo have", quiet=True)),
]
