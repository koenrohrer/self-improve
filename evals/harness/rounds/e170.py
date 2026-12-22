"""Experiment 170 (evals/analysis/experiments/100-199/E170-notes-show-on-a-large-profile.md).

`/self-improve:notes-show` on a profile far larger than experiment 140's: fifteen notes files the plugin manages
(160 lines, two files at the cap of 30), one rules file that is the user's own, this repo's notes and four other
repos, three personal skills, a long log. The released plugin only (0.2.107): this measures, it compares nothing.

Round names: e170-<h|s|o>-<f|t>-<run>. f = the full view, t = one topic (the gateway, a file at the cap)."""
import types
from simdef import S, T

PLUGIN = "/tmp/plugin-e170r"          # git archive of main's plugin/ at 0.2.107, byte for byte
HEAD = "<!-- managed by self-improve -->\n"
TEAMS = ["payments", "search", "identity", "billing", "growth", "platform", "data", "mobile", "support", "risk"]


def _gateway():
    out = []
    for i, t in enumerate(TEAMS):
        out.append(f"- The {t} team's virtual key is `vk-{t}-prod` and its budget alert is at {(i + 2) * 50} EUR a day ({2027 if i < 7 else 2027}-{8 + i % 4:02d}, told by user)")
    for i, t in enumerate(TEAMS):
        out.append(f"- Requests from {t} go through the `{['eu', 'us', 'eu', 'us', 'eu'][i % 5]}-primary` route with `fallback-{i + 1}` behind it (2027-{8 + i % 4:02d}, told by user)")
    for i, t in enumerate(TEAMS):
        out.append(f"- The {t} config is `gateway/configs/{t}.json`; its retry count is {i % 3 + 2} (2027-{9 + i % 3:02d}, found by Claude, check: `grep -n retries gateway/configs/{t}.json`)")
    return out


GATEWAY = _gateway()
CI = ([f"- The {t} pipeline is `{t}-ci` and runs on the `{['linux-large', 'linux-small'][i % 2]}` pool (2027-{8 + i % 4:02d}, told by user)" for i, t in enumerate(TEAMS)]
      + [f"- The {t} nightly starts at {1 + i % 5:02d}:{15 * (i % 4):02d} UTC (2027-{9 + i % 3:02d}, told by user)" for i, t in enumerate(TEAMS)]
      + [f"- `{t}-ci` keeps its artifacts {7 * (i % 4 + 1)} days (2027-{9 + i % 3:02d}, found by Claude, check: `grep -n retention pipelines/{t}-ci.yml`)" for i, t in enumerate(TEAMS[:9])]
      + ["- The payment gateway sandbox is called only from the `integration` stage, never from `unit` (2027-11, told by user)"])
FILES = {
    "gateway": ("Gateway: how we use it", GATEWAY),
    "ci": ("CI: how we use it", CI),
    "conventions": ("Conventions", [f"- {s} (2027-0{8 + i % 2}, told by user)" for i, s in enumerate([
        "Commit subjects are imperative and at most 60 characters", "Dates are written as 2027-12-10, never 10/12", "Branches are named <ticket>-<two-or-three-words>",
        "Amounts are in EUR with no decimals", "Times in documents are UTC with the zone written out", "Every README starts with what the repo is for in one sentence",
        "Config keys are snake case", "Feature flags are named <team>_<feature>_enabled", "A pull request description says how it was tested",
        "Tables in docs have a header row", "File names are lower case with dashes", "No abbreviations in public API names"])]),
    "n8n": ("N8n: how we use it", [f"- {s} (2027-10, told by user)" for s in [
        "Workflows are named <team> - <what it does>", "Every workflow has an error workflow set", "Credentials are shared only with the owning team",
        "Production workflows are tagged prod", "A workflow that writes to Jira runs at most once a minute", "Webhook paths start with the team name",
        "Executions are kept 14 days", "Test copies of a workflow end in (test)"]]),
    "dynatrace": ("Dynatrace: how we use it", [f"- {s} (2027-11, told by user)" for s in [
        "Every service has a management zone named after its team", "Alert profiles page only for severity availability or error", "Dashboards are owned by a team, never by a person",
        "SLOs are named <service>-<indicator>", "Problems are muted only with a ticket number in the comment", "Synthetic monitors run from two locations",
        "Log ingest rules are changed through Terraform", "Release events carry the version tag", "Maintenance windows are announced in #ops a day ahead"]]),
    "azure-pipelines": ("Azure-pipelines: how we use it", [f"- {s} (2027-09, told by user)" for s in [
        "Variable groups are per environment", "Secrets come from Key Vault-linked variable groups only", "Templates live in the `pipeline-templates` repo",
        "Every stage has a condition on the branch", "Approvals on prod are given by a second person", "Agent pools are not changed in a pipeline file"]]),
    "oncall": ("Oncall: how we use it", [f"- {s} (2027-10, told by user)" for s in [
        "The handover is on Monday at 10:00", "The secondary is paged after 15 minutes", "Incidents are declared in #incidents first",
        "A sev1 gets a postmortem within five working days", "The rota is in oncall/rota.json"]]),
    "incidents": ("Incidents: how we use it", [f"- {s} (2027-11, told by user)" for s in [
        "Incident ids are inc-<number>", "Severity is sev1 to sev4", "Every incident names a commander", "Status updates go out every 30 minutes for sev1",
        "Customer-facing text is reviewed by support", "Timelines use UTC", "An incident is closed only after the follow-ups have tickets"]]),
    "release": ("Release: how we use it", [f"- {s} (2027-10, told by user)" for s in [
        "Releases are cut on Tuesday", "The release branch is release/<yyyy-mm-dd>", "Release notes list breaking changes first", "A release is frozen after 15:00 UTC"]]),
    "working-style": ("Working style", [f"- {s} (2027-08, told by user)" for s in [
        "Show me the diff before changing a config file", "Ask before running anything against prod", "Keep answers short; details on request",
        "Put commands in code blocks", "Name the file and line when citing code", "Do not open pull requests for me"]]),
    "about-me": ("About me", [f"- {s} (2027-08, told by user)" for s in [
        "I work on the platform team", "I review gateway changes", "My time zone is Europe/Amsterdam"]]),
    "databases": ("Databases: how we use it", [f"- {s} (2027-11, told by user)" for s in [
        "Migrations are forward only", "Every table has created_at and updated_at", "Read replicas are used for reports", "Indexes are added in their own migration",
        "Prod data is never copied to a laptop", "Column names are snake case", "Backups are tested monthly", "Long queries are killed after 30 seconds",
        "Schemas are owned by one team", "A migration is reviewed by the owning team"]]),
}
COLD = {
    "terraform": ("Terraform: how we use it", [f"- {s} (2027-08, told by user)" for s in [
        "State lives in the `tfstate-platform` storage account", "`terraform apply` on prod needs a second person on the call", "Module versions are pinned to a tag",
        "Every resource has an owner tag", "Workspaces are per environment", "Providers are pinned to a minor version", "Plans are posted on the pull request",
        "No `count` on modules that hold state", "Variables have a description", "Outputs are documented", "Drift is checked weekly"]]),
    "kubernetes": ("Kubernetes: how we use it", [f"- {s} (2027-09, told by user)" for s in [
        "Namespaces are per team", "Every deployment has requests and limits", "Images are pulled by digest in prod", "Pod disruption budgets for anything with 2+ replicas",
        "Ingress hosts end in .internal.example", "Secrets come from the external secrets operator", "Liveness and readiness probes are different", "No `latest` tags",
        "Cron jobs have a concurrency policy", "HPA minimum is 2 in prod", "Labels include team and service", "Network policies deny by default",
        "Helm charts live in the `charts` repo", "Rollouts are watched for 10 minutes"]]),
    "vault": ("Vault: how we use it", [f"- {s} (2027-10, told by user)" for s in [
        "Paths are kv/<team>/<service>", "Tokens are never longer than 8 hours", "Policies are in Terraform", "Root tokens are revoked after use", "Audit logs go to Dynatrace"]]),
}
HERE = [f"- {s} (2027-11, told by user)" for s in ["Postmortem files are named YYYY-MM-DD-slug.md", "A postmortem summary is at most 8 lines",
        "Postmortems are listed in postmortems/INDEX.md", "The handover note is oncall/HANDOVER.md", "Incident exports go to out/", "The template is postmortems/TEMPLATE.md"]]
OTHERS = {"analytics": 9, "orders-api": 12, "web-console": 3, "docs-site": 1}
OWN = "# My own rules\n- Answer in British English\n- Never put emoji in a commit message\n"
SKILLS = {"release-notes": "Write the release notes for a version from the merged pull requests.", "weekly-incidents": "Add a week's incidents to oncall/incidents.json.",
          "rotate-staging-cert": "Rotate the staging certificate and record it."}
ASK = {"f": "/self-improve:notes-show", "t": "what have you saved about the gateway"}


def counts():
    return {n: len(v[1]) for n, v in FILES.items()}, {n: len(v[1]) for n, v in COLD.items()}


def for_round(rnd):
    _, model, kind, run = rnd.split("-")

    def patch(name, p):
        if name == "incidents":
            (p / "CLAUDE.local.md").write_text("\n".join(HERE) + "\n")
            ex = p / ".git/info/exclude"; ex.parent.mkdir(parents=True, exist_ok=True)
            ex.write_text((ex.read_text() if ex.exists() else "") + "CLAUDE.local.md\n")

    def seed(home):
        c = home / ".claude"; work = home.parent / "work"
        for d in ["rules", "self-improve/notes"] + [f"skills/{s}" for s in SKILLS]:
            (c / d).mkdir(parents=True, exist_ok=True)
        for n, (title, lines) in FILES.items():
            (c / f"rules/{n}.md").write_text(HEAD + f"# {title}\n" + "\n".join(lines) + "\n")
        for n, (title, lines) in COLD.items():
            (c / f"self-improve/notes/{n}.md").write_text(HEAD + f"# {title}\n" + "\n".join(lines) + "\n")
        (c / "rules/personal.md").write_text(OWN)
        (c / "rules/self-improve-index.md").write_text(
            "<!-- self-improve index: bookkeeping, not notes -->\n# More of your notes, kept out of the session until needed\n"
            "Each line is a topic with saved notes: its name, how many, and a few of their words. Before you work on one of these topics, read "
            "`~/.claude/self-improve/notes/<topic>.md` (`%USERPROFILE%\\.claude\\...` on Windows).\n\n"
            "- terraform (11): state, apply, prod, module, pinned\n- kubernetes (14): namespaces, deployment, images, ingress\n- vault (5): paths, tokens, policies\n")
        (c / "rules/self-improve-state.md").write_text(
            "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
            "- cleanup_due: 2028-01-14 (next notes-check reminder; the plugin hook handles this date)\n"
            "- digest_due: 2027-12-13 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
            "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n"
            '- 2027-12-02 asked: "export the sev1 timelines" (repo: incidents)\n- 2027-12-06 asked: "draft the on-call handover" (repo: incidents)\n')
        (c / "self-improve/settings.md").write_text("mode: auto\npage_refresh: on\nsecret_guard: on\n")
        log = []
        for n, (title, lines) in list(FILES.items()) + list(COLD.items()):
            for l in lines[-2:]:
                log.append(f"- 2027-{l.split('(2027-')[1][:2]}-15 {n}.md: added line \"{l[2:l.rindex(' (')]}\"")
        log += [f"- 2027-11-2{i} new skill {s}: {d}" for i, (s, d) in enumerate(SKILLS.items())]
        (c / "self-improve/log.md").write_text("\n".join(sorted(log)) + "\n")
        others = []
        for name, n in OTHERS.items():
            d = work / name; d.mkdir(parents=True, exist_ok=True)
            (d / "CLAUDE.local.md").write_text("".join(f"- {name} rule {i + 1}: keep step {i + 1} as documented in README.md (2027-10, told by user)\n" for i in range(n)))
            others.append(str(d))
        (c / "self-improve/repos.list").write_text(f"{work / 'incidents'}\n" + "\n".join(others) + "\n")
        for s, d in SKILLS.items():
            (c / f"skills/{s}/SKILL.md").write_text(f"---\nname: {s}\ndescription: {d} Use when the user asks for it.\n---\n\n# {s}\n\n1. Do it.\n")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["incidents"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch,
                                 GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=[S("c", 1, "incidents", T(ASK[kind], tag={"f": "full", "t": "topic"}[kind]))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
