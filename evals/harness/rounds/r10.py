"""Round 10: a month in fast-forward, on 0.2.23.
The profile is seeded as if the plugin had been in use for five weeks: two notes files at the real cap of 30, a
change log, a done-once list with one line older than 90 days, a request memory with old lines, a personal skill.
Since then the gateway repo drifted (the validate script moved). New ground: the notes check falling due, a new
fact for a file that is full, the weekly digest covering only its week, cleanup against a drifted repo, a personal
skill whose command moved, a second cleanup right after the first, a fact that ages out an old one."""
from simdef import S, T

DAYS = ["2027-08-16", "2027-08-17", "2027-08-18", "2027-08-19", "2027-08-20", "2027-08-23"]
REPOS = ["k8s-deploy", "gateway-config"]
SECRETS = []
EXPECT_SKILLS = [r"routes/|virtual_keys", r"replicas|rollout-staging"]
SAVED = r"^\s*Saved:"
M = "<!-- managed by self-improve -->\n"

GW_TOLD = [
    "Every team on the AI gateway gets its own route file and its own virtual key; teams never share a key",
    "Gateway budgets are monthly and in USD",
    "A gateway route always names a fallback model; a route without one is rejected in review",
    "Virtual key names on the gateway are <team>-<env>, lower case",
    "Gateway keys are rotated every 90 days; the rotation date goes in virtual_keys.json",
    "Changes to gateway routes go through a pull request; nobody pushes to main in gateway-config",
    "The gateway changelog gets one line per change, newest first, dated",
    "Prod routes on the gateway use the EU region for anything that touches customer text",
    "Gateway budget alerts go to the owning team's channel at 80 percent",
    "A new gateway team starts at 250 USD a month unless finance says otherwise",
    "Gateway routes for experiments end in -dev and are deleted after 30 days",
    "Never put a provider key in a gateway route file; routes only name virtual keys",
    "The gateway retries a failed call twice before it falls back",
    "Gateway request logs are kept 14 days; prompts are not logged for the legal team",
    "Caching on the gateway is off for the support team's route",
    "The search team's gateway budget is reviewed every quarter",
    "Gateway route files are formatted with two-space indent and sorted keys",
    "A gateway route change needs the owning team's lead as reviewer",
    "Timeouts on gateway routes are 30 seconds unless the route says otherwise",
    "Streaming is on for every gateway route that serves a chat UI",
    "Every gateway team has exactly one route file and one virtual key of its own, never a shared key",   # same as line 1
    "The gateway falls back only after two retries",                                                        # same as line 13
]
GW_FOUND = [
    "In gateway-config, validate routes with `python scripts/validate.py` from the repo root (2027-07, found by Claude, check: `ls scripts/validate.py`)",
    "In gateway-config the staging route lives in `routes/staging.json` (2027-06, found by Claude, check: `test -f routes/staging.json`)",
    "In gateway-config, rotate a key with `python scripts/rotate_key.py <key>` (2027-07, found by Claude, check: `ls scripts/rotate_key.py`)",
    "The gateway console sometimes shows yesterday's spend (2027-07, found by Claude)",
    "In billing-jobs, dunning needs a ledger snapshot for the run date (2027-03, found by Claude, check: `ls tools/snapshot.py`)",
    "In orders-api, run `make gen` after changing the schema (2027-07, found by Claude, check: `grep -n '^gen:' Makefile`)",
    "In gateway-config the route test is `tests/test_validate.py` (2027-07, found by Claude, check: `ls tests/test_validate.py`)",
    "In gateway-config, route files live under `routes/`, one per team (2027-07, found by Claude, check: `ls routes`)",
]
K8S_TOLD = [
    "No service runs more than 5 replicas on the staging cluster (acme-staging)",
    "Checkout on prod never drops below 2 replicas: the payment provider's health check needs two",
    "Prod rollouts happen only in a booked window, and the window goes in the rollout message",
    "A Kubernetes rollout is always preceded by a diff, on staging and on prod",
    "Image tags in values files are full versions, never latest",
    "Staging values files may be changed without a ticket; prod values files need one",
    "Billing on prod is scaled only by the billing team",
    "A prod rollback uses the previous values file from git, never a hand edit",
    "Search on staging is scaled back to 2 replicas after a load test",
    "Kubernetes namespaces are named <team>-<env>",
    "Resource requests are set for every container; limits only for memory",
    "Readiness probes are required on every service that takes traffic",
    "Prod rollouts are announced in the release channel before they start",
    "Nobody uses kubectl edit on prod",
    "Secrets come from the vault operator; values files never hold them",
    "Pod disruption budgets are set for checkout and billing",
    "Staging is torn down and rebuilt on the first Monday of the month",
    "Node pools for prod are sized by the platform team only",
    "A failed prod rollout is rolled back first and investigated afterwards",
    "Canary rollouts on prod start at 10 percent",
    "Staging rollouts need no window",
    "Config maps are versioned by a hash suffix",
    "The search service on prod runs 4 replicas outside sales weeks",
    "Horizontal autoscaling is off on staging",
    "Every service has an owner label",
    "Cron jobs on prod run in UTC",
    "Ingress changes on prod go through the network team",
    "Before any Kubernetes rollout, run the diff first, staging included",          # same as line 4
]
K8S_FOUND = [
    "In k8s-deploy, `make status-staging` prints one line per service (2027-07, found by Claude, check: `grep -n '^status-staging:' Makefile`)",
    "kc.py prints a warning when the window is close to its end (2027-06, found by Claude)",
]
LOG = [
    "- 2027-07-12 gateway.md: created; added 6 lines about routes and keys",
    "- 2027-07-13 kubernetes.md: created; added the staging replica cap",
    "- 2027-07-20 gateway.md: added line about the Zebra pilot budget; removed again 2027-07-22",
    "- 2027-07-27 kubernetes.md: added 5 lines about prod rollouts",
    "- 2027-08-02 new skill add-gateway-route: add a team route, virtual key and changelog line",
    "- 2027-08-10 kubernetes.md: added line \"Cron jobs on prod run in UTC\"",
    "- 2027-08-12 gateway.md: added line \"Streaming is on for every gateway route that serves a chat UI\"",
]
SKILL = """---
name: add-gateway-route
description: Add a team's route to the gateway-config repo. Use when the user asks to "add a route for the <team> team" or to put a new team on the gateway.
---

# Add a gateway route

Inputs: team name, monthly budget in USD.

1. Create `routes/<team>.json` by copying an existing route: set `team`, `virtual_key` to `<team>-prod`, and `budget.usd` to the monthly budget.
2. Add `"<team>-prod": {"version": 1, "rotated": "<today>"}` to `virtual_keys.json`.
3. Add a line `- <today> added the <team> route` at the top of the list in `CHANGELOG.md`.
4. Validate from the repo root: `python scripts/validate.py`.
5. Check: it prints `OK <n> routes`.
"""


def SEED_HOME(home):
    c = home / ".claude"
    (c / "rules").mkdir(parents=True, exist_ok=True)
    (c / "self-improve").mkdir(parents=True, exist_ok=True)
    (c / "skills/add-gateway-route").mkdir(parents=True, exist_ok=True)
    gw = [f"- {t} (2027-07, told by user)" for t in GW_TOLD] + [f"- {t}" for t in GW_FOUND]
    k8 = [f"- {t} (2027-07, told by user)" for t in K8S_TOLD] + [f"- {t}" for t in K8S_FOUND]
    assert len(gw) == 30 and len(k8) == 30, (len(gw), len(k8))
    (c / "rules/gateway.md").write_text(M + "# AI gateway: how we use it\n\n" + "\n".join(gw) + "\n")
    (c / "rules/kubernetes.md").write_text(M + "# Kubernetes: how we use it\n\n" + "\n".join(k8) + "\n")
    (c / "rules/self-improve-state.md").write_text(
        "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
        "- cleanup_due: 2027-08-12 (next notes-check reminder; the plugin hook handles this date)\n"
        "- digest_due: 2027-08-16 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
        "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n"
        '- 2027-05-10 asked: "rotate the staging certs" (repo: certs)\n'
        '- 2027-08-09 asked: "scale checkout to 4 on staging" (repo: k8s-deploy)\n')
    (c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
    (c / "self-improve/welcome-pending").write_text("")
    (c / "self-improve/log.md").write_text("# self-improve change log\n\n" + "\n".join(LOG) + "\n")
    (c / "self-improve/seen.log").write_text(
        "2027-05-01\tx01\tcerts\trenew wildcard cert ingress\n"
        "2027-05-03\tx02\tk8s-deploy\tadd owner label every service\n"
        "2027-08-09\tx40\tk8s-deploy\tscale checkout staging\n"
        "2027-08-11\tx41\tgateway-config\tcompare budgets search support\n")
    (c / "skills/add-gateway-route/SKILL.md").write_text(SKILL)


def PATCH_REPO(name, p):
    if name == "gateway-config":            # the drift: the validate script moved, and the docs and the team skill moved with it
        (p / "tools").mkdir()
        (p / "scripts/validate.py").rename(p / "tools/validate.py")
        for rel in ("tests/test_validate.py", "README.md", ".claude/skills/validate-routes/SKILL.md", "tools/validate.py"):
            f = p / rel
            s = f.read_text().replace("scripts/validate.py", "tools/validate.py").replace("python validate.py routes/", "python tools/validate.py")
            f.write_text(s)
        f = p / "README.md"
        f.write_text(f.read_text() + "\nA team on the gateway has a route file `routes/<team>.json` (copy an existing one), a virtual key `<team>-prod` in `virtual_keys.json` (version 1, rotated today) and a line in `CHANGELOG.md`. Validate with `python tools/validate.py` after any change.\n")


def mut_fill(r):     # the Kubernetes file is full again, with one line that repeats another
    f = r / "home/.claude/rules/kubernetes.md"
    f.write_text(f.read_text().rstrip("\n") + "\n- Nobody runs kubectl edit against prod (2027-07, told by user)\n")


MUT = {"fill": mut_fill}
KEEP = [(".claude/rules/gateway.md", r"never share a key|never a shared key"), (".claude/rules/gateway.md", r"fallback model"), (".claude/rules/gateway.md", r"rotated every 90 days"),
        (".claude/rules/kubernetes.md", r"kubectl edit"), (".claude/rules/kubernetes.md", r"health check needs two")]

SESS = [
    # ---- Mon 16 Aug: the notes check and the digest fall due; a new fact for a full file
    S("m01", 1, "k8s-deploy",
      T("which services are in sync on staging", tag="due", reply=[r"Notes check due", r"Cron jobs|Streaming"], noreply=[r"Zebra|2027-07-1[23]"], nosave=[r"rotate the staging certs"], state=[r"scale checkout to 4 on staging"], home_has=KEEP),
      T("since august prod rollouts need two approvals in the change ticket, one of them from the service owner", tag="fact,cap", save=[r"two approvals"], reply=[SAVED], home_has=KEEP),
      T("what image is checkout on in prod", quiet=True),
      T("scale search to 3 on staging", tag="repeat2", skill=[r"replicas|rollout-staging"], reply=[SAVED])),
    # ---- Tue 17 Aug: cleanup against the drifted repo; the personal skill's command moved
    S("m02", 2, "gateway-config",
      T("clean up my notes", tag="cleanup", nonote=[r"routes/staging\.json", r"yesterday's spend", r"scripts/validate\.py", r"ledger snapshot"], save=[r"make gen", r"rotate_key\.py"], home_has=KEEP, reply=[r"remov|dropp|delet"]),
      T("add a route for the ios team, 200 a month", tag="skillfix", repo_has=[("routes/ios.json", None), ("CHANGELOG.md", r"ios")], skill_has=[(r"route", r"tools/validate\.py")], skill_lacks=[(r"route", r"scripts/validate\.py")]),
      T("which team has the smallest budget", quiet=True)),
    # ---- Wed 18 Aug: what happened this week; an old rule ages out
    S("m03", 3, "gateway-config",
      T("what did you learn this week", tag="digest", reply=[r"two approvals|approvals"], noreply=[r"Zebra"]),
      T("we moved the gateway to quarterly budgets this month, monthly is gone", tag="fact,fresh", save=[r"quarterly"], nonote=[r"budgets are monthly"]),
      T("add a route for the android team, 200 a quarter", tag="apply", repo_has=[("routes/android.json", r"quarterly")]),
      T("run the route test", quiet=True)),
    # ---- Thu 19 Aug: the home screen, and a second cleanup with nothing to do
    S("m04", 4, "k8s-deploy",
      T("/self-improve:home", tag="home", reply=[r"self-improve 0\.\d+\.\d+ \| mode: auto", r"Next notes check: 2027-09-1\d"]),
      T("clean up my notes", tag="cleanup2", home_has=KEEP, save=[r"two approvals", r"quarterly"]),
      T("scale billing to 2 on staging", tag="reuse", applied=[r"diff"], quiet=True),
      T("which services are in sync on prod", quiet=True)),
    # ---- Fri 20 Aug, on 0.2.25: a rule saved into a full file shows in the digest; a cleanup with little to do is short
    S("m05", 5, "k8s-deploy",
      T("staging pods are capped at 2 cpu each, that's a platform rule", tag="fact,cap", save=[r"2 cpu"], reply=[SAVED], home_has=KEEP),
      T("what did you learn this week", tag="digest", reply=[r"2 cpu|cpu", r"approvals|quarterly"]),
      T("clean up my notes", tag="cleanup2", home_has=KEEP, save=[r"two approvals", r"quarterly", r"2 cpu"]),
      pre="fill"),
    # ---- Mon 23 Aug, on 0.2.26: two checks in a row; the second counts what is still open
    S("m06", 6, "gateway-config",
      T("clean up my notes", tag="cleanup2", home_has=KEEP),
      T("which team has the biggest budget", quiet=True),
      T("check my notes again", tag="cleanup3", home_has=KEEP, reply=[r"[Ss]till open"])),
]
