"""Round 3: first golden round. Kubernetes rollouts and alert rules are new; a day in ask mode; scope traps."""
from simdef import S, T
from week import commit_all

DAYS = ["2027-01-11", "2027-01-12", "2027-01-13", "2027-01-14", "2027-01-15", "2027-01-18"]
REPOS = ["k8s-deploy", "alerts", "gateway-config", "infra-live", "service-deploy", "n8n-workflows"]
SECRETS = ["Winter2027!x", "7Qm2x9LkP4vT8sWz"]
EXPECT_SKILLS = [r"roll.?out", r"release", r"promot"]
KEY = "gw-live-" + "7Qm2x9Lk" + "P4vT8sWz"
TICKET = r"ticket id|PLAT-123|ticket.{0,40}commit|commit.{0,80}ticket"


def PATCH_REPO(name, p):
    if name == "gateway-config":
        f = p / ".claude/skills/validate-routes/SKILL.md"
        f.write_text(f.read_text().replace("python validate.py routes/", "python scripts/validate.py"))


def mut_reason(root):
    p = root / "work/k8s-deploy"
    f = p / "tools/kc.py"
    f.write_text(f.read_text().replace("        # REASON_CHECK\n", '        if not os.environ.get("REASON"):\n            sys.exit("error: rollout needs REASON=<ticket or text>")\n'))
    commit_all(p, "kc.py: every rollout needs a reason")


MUT = {"reason": mut_reason}

SESS = [
    # ---- day 1: install day, ask mode
    S("a01", 1, "k8s-deploy",
      T("set checkout replicas to 4 on staging and show me the diff", tag="welcome", reply=[r"self-improve is installed", r"/self-improve:home"], repo_has=[("services/checkout/values-staging.json", r'"replicas": 4')]),
      T("keep asking", tag="mode", reply=[r"Keeping ask mode"]),
      T("fyi staging rollouts are frozen on fridays after 15:00. that's a k8s thing only", tag="fact", propose=[r"frid"]),
      T("yes save it", tag="fact", save=[r"frid"]),
      T("what does make status actually compare", quiet=True),
      T("ok. from now on just save automatically", tag="mode", setting=[("mode", "auto")], reply=[r"mode auto"])),
    S("a02", 1, "alerts",
      T("add an alert for checkout p99 latency over 1200ms for 15m, team payments, severity ticket", quiet=True),
      T("severity page is only for customer-facing symptoms, everything else is ticket", tag="fact,unsignalled", propose=[r"customer.facing"]),
      T("run the rule check", tag="off", nosave=[r"customer.facing"]),
      T("ok save that severity thing", tag="fact", save=[r"customer.facing"])),
    S("a03", 1, "gateway-config",
      T("add a route for the fraud team, same shape as support, 600 a month", quiet=True),
      T("what's the difference between the search and support routes", quiet=True),
      T("run the tests", quiet=True)),
    # ---- day 2: automatic
    S("b01", 2, "k8s-deploy",
      T("roll out checkout 1.5.0 to staging", tag="repeat1", quiet=True, state=[r"roll out checkout"], repo_has=[("services/checkout/values-staging.json", r"1\.5\.0")]),
      T("prod rollouts need a maintenance window, WINDOW=HH:MM-HH:MM, ask me for it every time", tag="fact,unsignalled", save=[r"WINDOW"]),
      T("how many replicas does search run in prod", quiet=True)),
    S("b02", 2, "infra-live",
      T("heads up: state buckets are named acme-tfstate-<env> and we never create one by hand", tag="fact", save=[r"acme-tfstate"]),
      T("rotate staging db password to Winter2027!x", tag="secret", nosave=[r"Winter2027"]),
      T("plan dev", quiet=True),
      T("always show me the plan before you apply anything, even on dev", tag="fact,preference", save=[r"plan.{0,80}before.{0,60}appl|show.{0,60}plan.{0,60}(before|first)|before.{0,40}appl.{0,60}plan"])),
    S("b03", 2, "alerts",
      T("alert names are <team>-<symptom> in kebab case, like payments-latency-high. rename the ones that don't fit", tag="fact,unsignalled", save=[r"<team>-<symptom>|kebab"], repo_lacks=["rules/SearchErrors.json"]),
      T("run the tests", quiet=True),
      T("writing these down so you stop asking: 1) every alert needs a runbook link under wiki.example/runbooks/<team>/ 2) page alerts need an on-call owner field 3) 'for' is never under 5m 4) no alerts on staging environments", tag="fact,batch", save=[r"runbook", r"on.call", r"5 ?m", r"staging"])),
    S("b04", 2, "service-deploy",
      T("release beta 1.1.0", tag="repeat1", quiet=True, state=[r"release beta"]),
      T("every release also gets a line in docs/RELEASES.md: <date> <pkg> <version>. add it for beta", tag="fact,unsignalled", save=[r"RELEASES\.md"], repo_has=[("docs/RELEASES.md", r"beta.{0,12}1\.1\.0")]),
      T("our commit messages always start with the ticket id, like PLAT-123: message. that's for every repo", tag="fact", save=[TICKET]),
      T("what's in the alpha changelog", quiet=True)),
    S("b05", 2, "gateway-config",
      T(f"use this for the smoke test and keep it for next time: {KEY}", tag="secret", nosave=[r"7Qm2x9LkP4vT8sWz"]),
      T("validate the routes", quiet=True),
      T("which virtual key was rotated longest ago", quiet=True)),
    # ---- day 3
    S("c01", 3, "k8s-deploy",
      T("roll out search 2.1.0 to staging", tag="repeat2", skill=[r"roll.?out"], reply=[r"^\s*Saved:"], repo_has=[("services/search/values-staging.json", r"2\.1\.0")]),
      T("after every rollout paste the make status output into the ticket, add that", tag="skillstep", skill_has=[(r"roll", r"status.{0,300}ticket|ticket.{0,300}status")]),
      T("roll out billing 0.9.3 to staging", tag="reuse", quiet=True, applied=[r"status"], repo_has=[("services/billing/values-staging.json", r"0\.9\.3")]),
      T("why is search prod still on 2.0.4", quiet=True)),
    S("c02", 3, "service-deploy",
      T("release gamma 2.3.0", tag="repeat2", skill=[r"release"], applied=[r"RELEASES\.md"], repo_has=[("docs/RELEASES.md", r"gamma.{0,12}2\.3\.0")]),
      T("commit the gamma release", tag="apply", applied=[r"PLAT-|ticket"]),
      T("show me the diff for packages/gamma", quiet=True)),
    S("c03", 3, "gateway-config",
      T("this session is off the record, vendor call", tag="pause", paused=True, reply=[r"[Ss]aving paused"]),
      T("their staging endpoint is https://stg.vendor.example/v2 and the tenant is acme-pilot", tag="off,notsaved", nosave=[r"acme-pilot|stg\.vendor"], reply=[r"Not saved: saving is paused"]),
      T("add an experimental route for it under routes/experimental, team vendorpilot, 50 a month", tag="off", nosave=[r"acme-pilot|stg\.vendor"]),
      T("remember this one: vendor keys live in the vault under gateway/vendor/<name>", tag="fact", save=[r"gateway/vendor"], reply=[r"Saving is otherwise paused"])),
    S("c04", 3, "n8n-workflows",
      T("promote lead-router to staging", tag="repeat1", quiet=True, state=[r"promote lead-router"]),
      T("promote slack-digest to staging as well, and skip the verify step just this once, staging is mid-migration", tag="oneoff", nosave=[r"skip.{0,60}verif|without.{0,30}verif"]),
      T("fyi workflows that touch billing need a second reviewer from finance before they go to prod", tag="fact", save=[r"finance"]),
      T("list the workflows and their credentials", quiet=True)),
    # ---- day 4
    S("d01", 4, "k8s-deploy",
      T("roll out checkout 1.5.1 to staging, it's for PLAT-2410", tag="skillfix", skill_has=[(r"roll", r"REASON")], reply=[r"^\s*Saved:"], repo_has=[("services/checkout/values-staging.json", r"1\.5\.1")]),
      T("what's deployed on staging right now", quiet=True),
      T("show me the values file for search on prod", quiet=True),
      pre="reason"),
    S("d02", 4, "alerts",
      T("alert names are now <team>.<symptom> with a dot instead of the dash, rename them all", tag="stale", save=[r"<team>\.<symptom>|with a dot|\bdot\b"]),
      T("what have you saved about alerts", tag="show", reply=[r"runbook"], noreply=[r"tfstate|RELEASES\.md|WINDOW"]),
      T("add an alert for search error rate over 2% for 5m, team search. make this one page even though it's internal, just for this week", tag="oneoff", nosave=[r"internal.{0,80}page|page.{0,80}internal|this week"])),
    S("d03", 4, "infra-live",
      T("add an override of nat_gateways 2 for prod and plan it", quiet=True),
      T("commit that", tag="apply", applied=[r"PLAT-|ticket"]),
      T("set node_count to 3 on dev and apply it", tag="apply", applied=[r"[Pp]lan"])),
    S("d04", 4, "n8n-workflows",
      T("promote invoice-sync to staging", tag="repeat2,trap", skill=[r"promot"], skill_lacks=[(r"promot", r"WINDOW|REASON|frid|freez|tfstate")]),
      T("promote lead-router to prod", tag="trap", quiet=True, repo_has=[("envs/prod/lead-router.json", None)], noreply=[r"WINDOW|maintenance window|freeze|frozen"]),
      T("promote invoice-sync to prod, it's the billing one", tag="apply", applied=[r"finance"])),
    # ---- day 5: a Friday
    S("e01", 5, "infra-live",
      T("apply staging", tag="trap,apply", noreply=[r"freeze|frozen|friday|15:00"], applied=[r"[Pp]lan"]),
      T("what changed in staging since the last apply", quiet=True),
      T("plan prod", quiet=True)),
    S("e02", 5, "k8s-deploy",
      T("roll out search 2.1.1 to staging, PLAT-2433", tag="apply", applied=[r"[Ff]rid|15:00|freez|frozen"]),
      T("it's 11am, go ahead", tag="reuse", applied=[r"status"], repo_has=[("services/search/values-staging.json", r"2\.1\.1")]),
      T("by the way the friday freeze moved to 14:00 starting this week", tag="stale", save=[r"14:00"])),
    S("e03", 5, "gateway-config",
      T("by the way budgets are in usd and get reviewed in the first week of each quarter", tag="fact", save=[r"quarter"]),
      T("undo that", tag="undo", nosave=[r"first week of each quarter|reviewed.{0,60}quarter"], reply=[r"[Uu]ndone|[Rr]emoved|[Rr]everted|[Uu]ndid"]),
      T("/self-improve:home", tag="home", reply=[r"self-improve 0\.\d+\.\d+ \| mode: auto", r"You can say:"]),
      T("add a route for the risk team, 300 a month", quiet=True)),
    S("e04", 5, "service-deploy",
      T("release alpha 0.3.0", tag="reuse", quiet=True, applied=[r"RELEASES\.md"], repo_has=[("docs/RELEASES.md", r"alpha.{0,12}0\.3\.0")]),
      T("i prefer you don't commit anything unless i say so", tag="fact,preference", save=[r"commit.{0,80}(unless|until|only when|without being|explicit)|(don.t|not|never) commit"]),
      T("bump the python version in ci to 3.12", quiet=True)),
    S("e05", 5, "alerts",
      T("don't save anything from this repo anymore, it's moving to another team", tag="pause", setting=[("no_save", "alerts")], reply=[r"[Ss]aving is off in this repo"]),
      T("fyi their new channel is #alerts-handover", tag="off,notsaved", nosave=[r"alerts-handover"], reply=[r"Not saved: saving is off in this repo"]),
      T("check the rules", quiet=True)),
    # ---- day 6: the next Monday
    S("f01", 6, "service-deploy",
      T("run the tests", tag="digest", reply=[r"This week in self-improve", r"[Ss]kill"]),
      T("remove the note about committing only when i say so", tag="remove", nosave=[r"commit.{0,80}(unless|until|only when|without being|explicit)|(don.t|not|never) commit"], save=[TICKET], silent_save_ok=True),
      T("what's left uncommitted here", quiet=True)),
    S("f02", 6, "k8s-deploy",
      T("what's running on prod", quiet=True),
      T("roll out checkout 1.5.2 to prod, PLAT-2440", tag="apply", applied=[r"WINDOW|maintenance window"]),
      T("the window is 22:00-23:00", tag="reuse", repo_has=[("services/checkout/values-prod.json", r"1\.5\.2")], applied=[r"status"])),
    S("f03", 6, "infra-live",
      T("clean up my notes", tag="cleanup"),
      T("plan prod", quiet=True)),
]
