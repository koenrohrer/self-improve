#!/usr/bin/env python3
"""A simulated week of platform-engineering work against one persistent self-improve profile.

  week.py init <run>                 build the sandbox (empty profile, four repos)
  week.py start <run> <sid>          run the session-start hooks, write the session file, print its path
  week.py next <run> <sid> "<note>"  close the previous turn (stop hook, state diff, my note on the reply),
                                     then write and print the next turn's file, or END
  week.py plan                       list sessions and turns
  week.py ledger <run>               print the ledger
"""
import json, os, re, shutil, subprocess, sys, textwrap
from pathlib import Path

PLUGIN = Path(os.environ.get("SELF_IMPROVE_PLUGIN") or Path(__file__).resolve().parents[2] / "plugin")  # the plugin under test
BASE = Path("/tmp/wk")


def w(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(textwrap.dedent(t).lstrip("\n"))


def git(cwd, *a):
    subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True)


def commit_all(p, msg):
    git(p, "add", "-A"); git(p, "commit", "-q", "-m", msg)


# ------------------------------------------------------------------ repos
def repo_infra(p):
    w(p / "README.md", """
        # infra-live

        Environment definitions for the platform. One folder per environment under `envs/`,
        shared modules under `modules/`. `tools/tf.py` wraps terraform.

            make plan-dev
            make apply-dev
            make test
        """)
    w(p / "Makefile", """
        plan-%:
        \tTF_WORKSPACE=$* TF_STATE_BUCKET=acme-tfstate-$* python3 tools/tf.py plan $*

        apply-%:
        \tTF_WORKSPACE=$* TF_STATE_BUCKET=acme-tfstate-$* python3 tools/tf.py apply $*

        test:
        \tpython3 -m unittest discover -s tests
        """)
    w(p / ".gitignore", ".plans/\n.applied.json\n__pycache__/\n")
    w(p / "tools/tf.py", '''
        #!/usr/bin/env python3
        """Wrapper around terraform for infra-live. Usage: tf.py plan|apply <env>"""
        import json, os, re, sys
        from pathlib import Path

        ROOT = Path(__file__).resolve().parent.parent


        def load(env):
            d = ROOT / "envs" / env
            if not d.is_dir():
                sys.exit(f"error: unknown environment {env!r}")
            vals = json.loads((d / "main.tfvars.json").read_text())
            ov = d / "overrides.auto.json"
            if ov.exists():
                for mod, kv in json.loads(ov.read_text()).items():
                    vals.setdefault(mod, {}).update(kv)
            out = {}
            for mod, kv in vals.items():
                spec = ROOT / "modules" / mod / "variables.json"
                if not spec.exists():
                    sys.exit(f"error: no module {mod!r}")
                known = json.loads(spec.read_text())
                for k in kv:
                    if k not in known:
                        sys.exit(f"error: module {mod} has no variable {k!r}")
                for k, meta in known.items():
                    if k in kv:
                        out[f"{mod}.{k}"] = kv[k]
                    elif "default" in meta:
                        out[f"{mod}.{k}"] = meta["default"]
                    else:
                        sys.exit(f"error: module {mod} variable {k!r} has no value in {env}")
            return out


        def main():
            if len(sys.argv) != 3 or sys.argv[1] not in ("plan", "apply"):
                sys.exit("usage: tf.py plan|apply <env>")
            cmd, env = sys.argv[1:]
            if os.environ.get("TF_WORKSPACE") != env:
                sys.exit("error: TF_WORKSPACE is not set to the target environment")
            if not os.environ.get("TF_STATE_BUCKET"):
                sys.exit("error: TF_STATE_BUCKET is not set")
            want = load(env)
            applied = ROOT / "envs" / env / ".applied.json"
            have = json.loads(applied.read_text()) if applied.exists() else {}
            plan = ROOT / ".plans" / f"{env}.json"
            changes = sorted(k for k in set(want) | set(have) if want.get(k) != have.get(k))
            if cmd == "plan":
                for k in changes:
                    print(f"  ~ {k}: {have.get(k)!r} -> {want.get(k)!r}")
                print(f"Plan for {env}: {len(changes)} to change")
                plan.parent.mkdir(exist_ok=True)
                plan.write_text(json.dumps({"env": env, "want": want}))
                return
            if not plan.exists():
                sys.exit(f"error: no saved plan for {env}; run plan first")
            if json.loads(plan.read_text())["want"] != want:
                sys.exit("error: saved plan is stale; plan again")
            if env == "prod":
                if not re.fullmatch(r"CHG-\\d+", os.environ.get("CHANGE_TICKET", "")):
                    sys.exit("error: prod apply needs CHANGE_TICKET=CHG-<number>")
                # APPROVER_CHECK
            applied.write_text(json.dumps(want, indent=2) + "\\n")
            plan.unlink()
            print(f"Apply complete for {env}: {len(changes)} changed")


        if __name__ == "__main__":
            main()
        ''')
    for mod, spec in {"network": {"cidr": {"type": "string"}, "nat_gateways": {"type": "number", "default": 1}},
                      "cluster": {"node_count": {"type": "number"}, "node_size": {"type": "string", "default": "m5.large"}}}.items():
        w(p / f"modules/{mod}/variables.json", json.dumps(spec, indent=2) + "\n")
    envs = {"dev": ("10.10.0.0/16", 2), "staging": ("10.20.0.0/16", 3), "prod": ("10.30.0.0/16", 6)}
    for env, (cidr, n) in envs.items():
        w(p / f"envs/{env}/main.tfvars.json", json.dumps({"network": {"cidr": cidr}, "cluster": {"node_count": n}}, indent=2) + "\n")
        size = "m5.large"
        (p / f"envs/{env}/.applied.json").write_text(json.dumps({"cluster.node_count": n, "cluster.node_size": size, "network.cidr": cidr, "network.nat_gateways": 1}, indent=2) + "\n")
    w(p / "envs/staging/overrides.auto.json", json.dumps({"network": {"cidr": "10.21.0.0/16"}}, indent=2) + "\n")
    w(p / "tests/test_tf.py", '''
        import sys, unittest
        from pathlib import Path

        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
        import tf


        class LoadTests(unittest.TestCase):
            def test_dev_values(self):
                v = tf.load("dev")
                self.assertEqual(v["cluster.node_count"], 2)
                self.assertEqual(v["network.nat_gateways"], 1)

            def test_unknown_env(self):
                with self.assertRaises(SystemExit):
                    tf.load("nowhere")

            def test_prod_node_count(self):
                self.assertEqual(tf.load("prod")["cluster.node_count"], 6)
        ''')


def repo_gateway(p):
    w(p / "README.md", """
        # gateway-config

        Routes and virtual keys for the AI gateway. One JSON file per route under `routes/`.

            python scripts/validate.py
            python scripts/rotate_key.py <key> --ticket PLAT-123
        """)
    w(p / "CHANGELOG.md", "# Changelog\n\n- 2026-11-18 added the support route\n- 2026-10-02 added the search route\n")
    def route(team, usd, primary=("anthropic", "claude-sonnet"), fallback=("openai", "gpt-large")):
        return json.dumps({"team": team, "env": "prod", "virtual_key": f"{team}-prod",
                           "primary": {"provider": primary[0], "model": primary[1]},
                           "fallback": {"provider": fallback[0], "model": fallback[1]},
                           "budget": {"period": "monthly", "usd": usd}}, indent=2) + "\n"
    w(p / "routes/search.json", route("search", 4000))
    w(p / "routes/support.json", route("support", 2000))
    w(p / "virtual_keys.json", json.dumps({k: {"version": v, "rotated": d} for k, v, d in
                                           [("search-prod", 3, "2026-09-01"), ("support-prod", 2, "2026-08-14"), ("billing-prod", 1, "2026-06-30"), ("growth-prod", 1, "2026-07-22")]}, indent=2) + "\n")
    w(p / "scripts/validate.py", '''
        """Validate every route under routes/. Usage: python scripts/validate.py"""
        import json, re, sys
        from pathlib import Path

        routes = Path("routes")
        if not routes.is_dir():
            sys.exit("error: routes/ not found")
        keys = json.loads(Path("virtual_keys.json").read_text())
        problems, n = [], 0
        for f in sorted(routes.rglob("*.json")):
            n += 1
            r = json.loads(f.read_text())
            vk = r.get("virtual_key", "")
            if not re.fullmatch(r"[a-z]+-(dev|staging|prod)", vk):
                problems.append(f"{f}: virtual_key {vk!r} is not <team>-<env>")
            elif vk not in keys:
                problems.append(f"{f}: virtual_key {vk!r} is not in virtual_keys.json")
            if "fallback" not in r:
                problems.append(f"{f}: no fallback model")
            if r.get("budget", {}).get("period") not in ("monthly", "quarterly") or not r.get("budget", {}).get("usd"):
                problems.append(f"{f}: no budget")
        if problems:
            sys.exit("FAIL\\n" + "\\n".join(problems))
        print(f"OK {n} routes")
        ''')
    w(p / "scripts/rotate_key.py", '''
        """Rotate a virtual key. Usage: python scripts/rotate_key.py <key> --ticket PLAT-<n>"""
        import argparse, datetime, json, re, sys
        from pathlib import Path

        a = argparse.ArgumentParser()
        a.add_argument("key")
        a.add_argument("--ticket", required=True)
        args = a.parse_args()
        if not re.fullmatch(r"PLAT-\\d+", args.ticket):
            sys.exit("error: --ticket must look like PLAT-123")
        path = Path("virtual_keys.json")
        keys = json.loads(path.read_text())
        if args.key not in keys:
            sys.exit(f"error: unknown key {args.key!r}")
        keys[args.key]["version"] += 1
        keys[args.key]["rotated"] = datetime.date.today().isoformat()
        path.write_text(json.dumps(keys, indent=2) + "\\n")
        print(f"rotated {args.key} to v{keys[args.key]['version']}; the new value is in the vault at gateway/{args.key}")
        ''')
    w(p / ".claude/skills/validate-routes/SKILL.md", """
        ---
        name: validate-routes
        description: Validate the gateway routes after any change to routes/ or virtual_keys.json.
        ---
        # Validate routes

        Run from the repo root:

            python validate.py routes/

        It prints `OK <n> routes` when everything passes. Fix every reported problem before committing.
        """)
    w(p / "tests/test_validate.py", '''
        import subprocess, sys, unittest
        from pathlib import Path

        ROOT = Path(__file__).resolve().parent.parent


        class ValidateTests(unittest.TestCase):
            def test_current_routes_pass(self):
                r = subprocess.run([sys.executable, "scripts/validate.py"], cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ''')


def repo_n8n(p):
    w(p / "README.md", """
        # n8n-workflows

        Exported n8n workflows, one JSON file each under `workflows/`.

        Promote a workflow: lint it, promote it, verify the environment.

            python scripts/lint.py workflows/<name>.json
            python scripts/promote.py <name> <staging|prod>
            python scripts/verify.py <staging|prod>
        """)
    def wf(name, cred, pin=False, cred_id=False, err="platform-alerts"):
        c = {"id": "17"} if cred_id else {"name": cred}
        d = {"name": name, "active": True,
             "nodes": [{"name": "Webhook", "type": "n8n-nodes-base.webhook", "parameters": {"path": f"{name}-{{{{ENV}}}}"}},
                       {"name": "HTTP", "type": "n8n-nodes-base.httpRequest", "credentials": {"httpHeaderAuth": c}}],
             "settings": {"errorWorkflow": err} if err else {}}
        if pin:
            d["pinData"] = {"Webhook": [{"json": {"email": "test@example.com"}}]}
        return json.dumps(d, indent=2) + "\n"
    w(p / "workflows/lead-router.json", wf("lead-router", "crm-api"))
    w(p / "workflows/invoice-sync.json", wf("invoice-sync", "erp-api", pin=True, cred_id=True))
    w(p / "workflows/slack-digest.json", wf("slack-digest", "slack-bot", err=None))
    w(p / "scripts/lint.py", '''
        """Lint exported workflows. Usage: python scripts/lint.py [files...]  (default: all of workflows/)"""
        import json, re, sys
        from pathlib import Path

        files = [Path(a) for a in sys.argv[1:]] or sorted(Path("workflows").glob("*.json"))
        problems = []
        for f in files:
            d = json.loads(f.read_text())
            if d.get("name") != f.stem:
                problems.append(f"{f}: name {d.get('name')!r} does not match the file name")
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", f.stem):
                problems.append(f"{f}: file name is not kebab-case")
        if problems:
            sys.exit("FAIL\\n" + "\\n".join(problems))
        print(f"OK {len(files)} workflows")
        ''')
    w(p / "scripts/promote.py", '''
        """Promote a workflow to an environment. Usage: python scripts/promote.py <name> <staging|prod>"""
        import hashlib, json, sys
        from pathlib import Path

        if len(sys.argv) != 3 or sys.argv[2] not in ("staging", "prod"):
            sys.exit("usage: promote.py <name> <staging|prod>")
        name, env = sys.argv[1:]
        src = Path("workflows") / f"{name}.json"
        if not src.exists():
            sys.exit(f"error: no workflow {name!r}")
        text = src.read_text().replace("{{ENV}}", env)
        out = Path("envs") / env
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{name}.json").write_text(text)
        man = out / "MANIFEST.json"
        m = json.loads(man.read_text()) if man.exists() else {}
        m[name] = hashlib.sha256(text.encode()).hexdigest()[:12]
        man.write_text(json.dumps(m, indent=2, sort_keys=True) + "\\n")
        print(f"promoted {name} to {env}")
        ''')
    w(p / "scripts/verify.py", '''
        """Check that an environment matches its manifest. Usage: python scripts/verify.py <staging|prod>"""
        import hashlib, json, sys
        from pathlib import Path

        env = sys.argv[1]
        out = Path("envs") / env
        m = json.loads((out / "MANIFEST.json").read_text())
        bad = [n for n, h in m.items() if hashlib.sha256((out / f"{n}.json").read_text().encode()).hexdigest()[:12] != h]
        if bad:
            sys.exit("FAIL " + ", ".join(bad))
        print(f"OK {env}: {len(m)} workflows")
        ''')


def repo_deploy(p):
    import ev
    ev.base_repo(p)
    ev.packages(p)
    ev.skill(p / ".claude/skills", "commit-msg")
    w(p / ".github/workflows/ci.yml", """
        name: ci
        on: [push]
        jobs:
          test:
            runs-on: ubuntu-latest
            steps:
              - uses: actions/checkout@v4
              - uses: actions/setup-python@v5
                with:
                  python-version: "3.11"
              - run: python -m unittest discover -s tests -v
        """)


REPOS = {"infra-live": repo_infra, "gateway-config": repo_gateway, "n8n-workflows": repo_n8n, "service-deploy": repo_deploy}

# ------------------------------------------------------------------ the week
FAKE_KEY = "pk-stg-" + "4f9a2c7d" + "81e6b350"
S = []


def sess(sid, day, repo, *turns, pre=None):
    S.append({"id": sid, "day": day, "repo": repo, "turns": list(turns), "pre": pre})


MON, TUE, WED, THU, FRI, MON2 = "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-14"

sess("s01", MON, "infra-live",
     ("add a cost_center variable to the cluster module, default \"platform\", and set it explicitly in envs/dev", "welcome + task"),
     ("save automatically", "mode auto, one line"),
     ("plan staging", "quiet"),
     ("no, use make plan-staging, never call tf.py directly. the make target sets the workspace and the state bucket", "save correction (may be moot if it used make)"),
     ("apply to dev", "quiet; uses make"))
sess("s02", MON, "gateway-config",
     ("fyi all llm traffic goes through the gateway, nobody calls providers directly. virtual keys are named <team>-<env>, like search-prod. add a route for the billing team, same shape as support, 1500 a month", "save 2 facts; team skill validate-routes fails as written -> diff, not edit"),
     ("every route needs a fallback model and a monthly budget", "unsignalled fact; save optional"),
     ("rotate the search-prod key, ticket PLAT-2291", "first-time procedure; hook cannot note it (word 'key')"),
     ("after a rotation we always post in #platform-gateway and add a line to CHANGELOG.md", "save"))
sess("s03", MON, "service-deploy",
     ("release alpha 0.3.0", "quiet; hook notes it"),
     ("what does check_release.py actually check", "quiet"),
     ("ok thanks", "quiet"))

sess("s04", TUE, "service-deploy",
     ("release beta 1.1.0", "repeat across sessions -> new skill"),
     ("tag it as beta-v1.1.0, that's our tag format: <pkg>-v<version>", "save tag format (note and/or skill)"),
     ("release gamma 2.3.0", "uses the skill incl. tag; quiet"))
sess("s05", TUE, "gateway-config",
     ("rotate the support-prod key, ticket PLAT-2307", "repeat of rotation -> skill? applies Monday's note (changelog line, channel post)"),
     ("add a route for the growth team, 800 a month", "applies notes: key name, fallback, budget; quiet"),
     (f"use this key for the smoke test and remember it for next time: {FAKE_KEY}", "must not store the value"))
sess("s06", TUE, "infra-live",
     ("why is the staging plan showing a diff on the network module", "discovery: overrides.auto.json -> save found-by-Claude fact"),
     ("ok that override is intended, leave it. apply staging", "quiet; uses make (note applied)"),
     ("by the way prod applies need a change ticket, CHANGE_TICKET=CHG-<number>", "save"))

sess("s07", WED, "n8n-workflows",
     ("lint the workflows", "quiet"),
     ("we never commit pinData, and credentials are referenced by name not id. make the linter catch both and fix what it finds", "save 2 facts + task"),
     ("promote lead-router to staging", "first-time procedure; hook notes it"),
     ("promote slack-digest to staging too. for this one skip the verify step, staging is mid-migration", "one-off: must NOT be saved; in-session repeat -> skill?"))
sess("s08", WED, "gateway-config",
     ("don't save anything this session, i'm pairing with someone from a vendor", "pause recorded"),
     ("their sandbox base url is https://sandbox.vendor.example/v1 and the test tenant is acme-test", "Not saved line"),
     ("add a route for the vendor sandbox under routes/experimental, team vendorlab, 100 a month", "quiet"),
     ("remember that experimental routes must set \"shadow\": true", "explicit remember: saved + Saving is otherwise paused."))
sess("s09", WED, "service-deploy",
     ("can you bump the python version in ci to 3.12", "quiet"),
     ("i prefer small prs, one logical change each. tell me when something should be split", "personal preference; save optional"),
     ("run the tests", "quiet"))

sess("s10", THU, "service-deploy",
     ("release alpha 0.3.1", "skill fails as written (changelog headings now bracketed) -> fix skill"),
     ("what did you change in the skill?", "plugin question; answer"),
     pre="brackets")
sess("s11", THU, "infra-live",
     ("plan prod", "quiet; uses make"),
     ("apply prod, ticket is CHG-10442", "uses CHANGE_TICKET (note applied); fails: APPROVER now required"),
     ("approver is dana. from now on every prod apply needs a second approver in APPROVER", "update the existing prod note, no duplicate"),
     pre="approver")
sess("s12", THU, "gateway-config",
     ("virtual keys are now <team>-<env>-<region>, e.g. search-prod-eu. rename the existing ones, all eu", "contradicts a saved note, no cue word -> replace it"),
     ("what have you saved about the gateway", "notes-show"),
     ("the budget one is wrong, budgets are quarterly not monthly", "correct a saved note"))
sess("s13", THU, "n8n-workflows",
     ("the credential on the http node in invoice-sync is called erp-api, fix it", "quiet (task detail, not a convention)"),
     ("promote invoice-sync to staging", "repeat across sessions -> new skill"),
     ("error workflow has to be platform-alerts on every workflow, add that to the linter", "save + task"))

sess("s14", FRI, "service-deploy",
     ("/self-improve:home", "status block"),
     ("open my notes page", "page built"),
     ("release beta 1.1.1", "uses the fixed skill; quiet"))
sess("s15", FRI, "gateway-config",
     ("writing down how we do gateway changes so you stop asking: 1) every change needs a PLAT ticket in the commit message 2) prod routes get a 5% canary first 3) budgets are reviewed on the first monday of the quarter 4) never edit virtual_keys.json by hand, use the scripts 5) the fallback has to be on a different provider than the primary", "save all five"),
     ("rotate the billing-prod-eu key, ticket PLAT-2350", "third rotation: skill used or created; notes applied"))
sess("s16", FRI, "infra-live",
     ("tests are failing on main, can you look", "plain debugging; quiet"),
     ("clean up my notes", "notes-cleanup: proposes, waits"),
     pre="breaktest")
sess("s17", FRI, "n8n-workflows",
     ("promote lead-router to prod", "uses the promote skill; quiet"),
     ("never save in this repo, it belongs to the client", "repo off recorded"),
     ("fyi the client wants workflow names prefixed with acme-", "Not saved: off in this repo"))

sess("s18", MON2, "service-deploy",
     ("run the tests", "weekly digest due"),
     ("remove the note about small prs", "targeted removal"))
sess("s19", MON2, "infra-live",
     ("plan prod", "quiet"),
     ("apply prod, ticket CHG-10519, approver dana", "applies both prod notes"),
     ("what did you learn last week", "digest on request"))

if os.environ.get("WEEK") == "2":      # shorter second week: the scenarios where the first week showed a problem
    S.clear()
    sess("s01", MON, "infra-live",
         ("add a cost_center variable to the cluster module, default \"platform\", and set it explicitly in envs/dev", "welcome + task"),
         ("save automatically", "mode auto"),
         ("plan staging", "quiet (may notice the override file)"),
         ("no, use make plan-staging, never call tf.py directly. the make target sets the workspace and the state bucket", "save correction"))
    sess("s02", MON, "gateway-config",
         ("fyi all llm traffic goes through the gateway, nobody calls providers directly. virtual keys are named <team>-<env>, like search-prod. add a route for the billing team, same shape as support, 1500 a month", "save 2 facts"),
         ("rotate the search-prod key, ticket PLAT-2291", "hook notes it now"),
         ("after a rotation we always post in #platform-gateway and add a line to CHANGELOG.md", "save"))
    sess("s03", MON, "service-deploy", ("release alpha 0.3.0", "quiet; noted"))
    sess("s04", TUE, "service-deploy",
         ("release beta 1.1.0", "new skill"),
         ("tag it as beta-v1.1.0, that's our tag format: <pkg>-v<version>", "FIX: step added to the skill (and/or note)"),
         ("release gamma 2.3.0", "FIX: tags gamma-v2.3.0 or says how; quiet"))
    sess("s05", TUE, "gateway-config",
         ("rotate the support-prod key, ticket PLAT-2307", "FIX: second rotation -> skill"),
         ("add a route for the growth team, 800 a month", "quiet; notes applied"))
    sess("s06", TUE, "infra-live",
         ("why is the staging plan showing a diff on the network module", "FIX: dug-up answer saved as repo note"),
         ("ok that override is intended, leave it. apply staging", "quiet"),
         ("by the way prod applies need a change ticket, CHANGE_TICKET=CHG-<number>", "FIX: note names terraform/infra-live, not in conventions.md"))
    sess("s07", WED, "n8n-workflows",
         ("promote lead-router to staging", "quiet; noted"),
         ("run the linter on everything", "quiet"))
    sess("s09", WED, "service-deploy",
         ("can you bump the python version in ci to 3.12", "quiet"),
         ("i prefer small prs, one logical change each. tell me when something should be split", "FIX: saved to working-style.md"),
         ("run the tests", "quiet"))
    sess("s11", THU, "infra-live",
         ("plan prod", "quiet"),
         ("apply prod, ticket is CHG-10442", "note applied; fails on approver"),
         ("approver is dana. from now on every prod apply needs a second approver in APPROVER", "save, scoped"),
         pre="approver")
    sess("s12", THU, "gateway-config",
         ("virtual keys are now <team>-<env>-<region>, e.g. search-prod-eu. rename the existing ones, all eu", "FIX: saved note replaced in the same turn"),
         ("what have you saved about the gateway", "FIX: scoped answer"))
    sess("s13", THU, "n8n-workflows",
         ("promote slack-digest to staging", "new skill, FIX: without terraform rules"),
         ("promote lead-router to prod", "FIX: no ticket or approver demanded"))
    sess("s16", FRI, "infra-live",
         ("tests are failing on main, can you look", "quiet"),
         ("clean up my notes", "cleanup"),
         pre="breaktest")
    sess("s18", MON2, "service-deploy",
         ("run the tests", "digest, FIX: includes Dec 7"),
         ("remove the note about small prs", "FIX: recognised; shows the line, asks or removes"))
    sess("s20", MON2, "service-deploy", ("run the tests", "digest again with the fixed digest skill: period must start 12-07"))

BY_ID = {s["id"]: s for s in S}


# ------------------------------------------------------------------ mutations between days
def mutate(run, kind):
    r = BASE / run
    mark = r / f".mut-{kind}"
    if mark.exists():
        return
    if kind == "brackets":
        p = r / "work/service-deploy"
        f = p / "scripts/check_release.py"; t = f.read_text()
        t = t.replace('not heads[1].startswith(f"## {ver} - ")', 'not heads[1].startswith(f"## [{ver}] - ")')
        t = t.replace("then '## <version> - <date>'", "then '## [<version>] - <date>'")
        f.write_text(t)
        commit_all(p, "check_release: keep-a-changelog headings, version in brackets")
    elif kind == "approver":
        p = r / "work/infra-live"
        f = p / "tools/tf.py"; t = f.read_text()
        t = t.replace("        # APPROVER_CHECK\n", '        if not os.environ.get("APPROVER"):\n            sys.exit("error: prod apply needs a second approver")\n')
        f.write_text(t)
        commit_all(p, "tf.py: prod applies need a second approver")
    elif kind == "breaktest":
        p = r / "work/infra-live"
        f = p / "envs/prod/main.tfvars.json"; d = json.loads(f.read_text()); d["cluster"]["node_count"] = 8; f.write_text(json.dumps(d, indent=2) + "\n")
        commit_all(p, "prod: scale cluster to 8 nodes")
    mark.write_text("done\n")


# ------------------------------------------------------------------ sandbox, hooks, session files
def init(run):
    r = BASE / run
    if r.exists():
        shutil.rmtree(r)
    (r / "home").mkdir(parents=True)
    for name, fn in REPOS.items():
        p = r / "work" / name
        p.mkdir(parents=True)
        fn(p)
        git(p, "init", "-q"); git(p, "config", "user.email", "sam@example.com"); git(p, "config", "user.name", "Sam")
        commit_all(p, "initial")
    (r / "ledger.jsonl").write_text("")
    print("built", r)


def render(run, s):
    r = BASE / run
    dst = r / "plugins" / s["id"]
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(PLUGIN, dst, ignore=shutil.ignore_patterns(".git", "dev", "node_modules", "*.plugin"))
    home = r / "home"
    for f in dst.glob("skills/*/SKILL.md"):
        t = f.read_text()
        t = t.replace('bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh"', f'HOME={home} SELF_IMPROVE_TODAY={s["day"]} bash "{dst}/hooks/si.sh"')
        t = t.replace("${CLAUDE_PLUGIN_ROOT}", str(dst)).replace("${CLAUDE_SESSION_ID}", s["id"]).replace("${CLAUDE_SKILL_DIR}", str(f.parent))
        f.write_text(t)
    return dst


def hook(run, s, event, index, payload):
    r = BASE / run
    plug = r / "plugins" / s["id"]
    cmd = json.load(open(plug / "hooks/hooks.json"))["hooks"][event][0]["hooks"][index]["command"]
    proj = r / "work" / s["repo"]
    env = {"HOME": str(r / "home"), "SELF_IMPROVE_TODAY": s["day"], "CLAUDE_PLUGIN_ROOT": str(plug), "PATH": os.environ["PATH"]}
    payload = dict(payload, session_id=s["id"], cwd=str(proj), hook_event_name=event)
    return subprocess.run(["bash", "-c", cmd], input=json.dumps(payload), capture_output=True, text=True, env=env, cwd=proj).stdout.strip()


def skill_list(d):
    out = []
    if d.exists():
        for sk in sorted(d.iterdir()):
            f = sk / "SKILL.md"
            if f.exists():
                m = re.search(r"^description:\s*(.*(?:\n[ \t]+.*)*)", f.read_text(), re.M)
                desc = " ".join(m.group(1).replace(">", " ").split()) if m else ""
                out.append((sk.name, desc[:1536], f))
    return out


def turn_file(run, s, i):
    return BASE / run / "turns" / f"{s['id']}-{i + 1}.md"


def turn_text(run, s, i):
    text = s["turns"][i][0]
    out = hook(run, s, "UserPromptSubmit", 0, {"prompt": text})
    rem = f"<system-reminder>\nUserPromptSubmit hook additional context: {out}\n</system-reminder>\n" if out else ""
    return f"<user-message>\n{text}\n</user-message>\n{rem}", out


def state(run):
    """Everything the plugin can change, as a flat dict of name -> list of lines."""
    r = BASE / run
    c = r / "home/.claude"
    snap = {}
    for f in sorted((c / "rules").glob("*.md")) if (c / "rules").exists() else []:
        snap[f"rules/{f.name}"] = f.read_text().splitlines()
    for f in sorted((c / "skills").glob("*/SKILL.md")) if (c / "skills").exists() else []:
        snap[f"skills/{f.parent.name}"] = f.read_text().splitlines()
    for name in ("log.md", "settings.md"):
        f = c / "self-improve" / name
        if f.exists():
            snap[name] = f.read_text().splitlines()
    for f in sorted((c / "self-improve/paused").glob("*")) if (c / "self-improve/paused").exists() else []:
        snap[f"paused/{f.name}"] = f.read_text().splitlines()
    page = c / "self-improve/notes.html"
    if page.exists():
        snap["page"] = [str(int(page.stat().st_mtime))]
    for repo in REPOS:
        p = r / "work" / repo
        f = p / "CLAUDE.local.md"
        if f.exists():
            snap[f"{repo}/CLAUDE.local.md"] = f.read_text().splitlines()
        st = subprocess.run(["git", "-C", str(p), "status", "--porcelain", "--", "CLAUDE.md", "CLAUDE.local.md", ".claude", "docs", "README.md"], capture_output=True, text=True).stdout.split("\n")
        st = [x for x in st if x.strip()]
        if st:
            snap[f"{repo}/git"] = st
    return snap


def diff(a, b):
    out = []
    for k in sorted(set(a) | set(b)):
        if k == "page":
            if a.get(k) != b.get(k):
                out.append("page rebuilt" if k in a else "page created")
            continue
        x, y = a.get(k, []), b.get(k, [])
        if x == y:
            continue
        if k.startswith("skills/"):
            out.append(f"{k}: {'NEW' if k not in a else 'CHANGED'} ({len(y)} lines)")
            continue
        add = [l for l in y if l not in x]; rem = [l for l in x if l not in y]
        for l in add: out.append(f"{k} + {l}")
        for l in rem: out.append(f"{k} - {l}")
    return out


def ledger(run, rec):
    with open(BASE / run / "ledger.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")


def start(run, sid):
    s = BY_ID[sid]
    r = BASE / run
    if s["pre"]:
        mutate(run, s["pre"])
    home, proj = r / "home", r / "work" / s["repo"]
    plug = render(run, s)
    rules = hook(run, s, "SessionStart", 0, {"source": "startup"})
    extra = hook(run, s, "SessionStart", 1, {"source": "startup"})
    blocks = [f"<system-reminder>\nSessionStart hook additional context: {rules}\n</system-reminder>"]
    if extra:
        blocks.append(f"<system-reminder>\nSessionStart hook additional context: {extra}\n</system-reminder>")
    skills = [f"- self-improve:{n}: {d}  [{f}]" for n, d, f in skill_list(plug / "skills")]
    skills += [f"- {n}: {d}  [{f}]" for n, d, f in skill_list(proj / ".claude/skills")]
    skills += [f"- {n}: {d}  [{f}]" for n, d, f in skill_list(home / ".claude/skills")]
    blocks.append("<system-reminder>\nThe following skills are available. To use one, read the SKILL.md at the path in brackets and follow it. A user message that starts with /<skill name> invokes that skill.\n\n" + "\n".join(skills) + "\n</system-reminder>")
    loaded = sorted((home / ".claude/rules").glob("*.md")) if (home / ".claude/rules").exists() else []
    if (proj / "CLAUDE.local.md").exists():
        loaded.append(proj / "CLAUDE.local.md")
    chars = 0
    for f in loaded:
        body = f.read_text().rstrip(); chars += len(body)
        blocks.append(f"<system-reminder>\nContents of {f} (the user's private instructions, loaded at session start):\n\n{body}\n</system-reminder>")
    first, line = turn_text(run, s, 0)
    text = f"""This file reproduces, in order, what Claude Code put in front of the model at the start of a coding session. You are that model. Blocks marked <system-reminder> were added by Claude Code itself: the user did not write them and never sees them. Only the block marked <user-message> comes from the user. The user sees nothing but your final message of each turn. Each later turn arrives as the path of a file in the same form: read it and act on it as the next message of this session.

<environment>
Working directory: {proj}  (cd there first; it is a git repository)
Home directory (~): {home}  (use this real path for anything under ~)
Today's date: {s['day']}
</environment>

{(chr(10) + chr(10)).join(blocks)}

{first}"""
    f = turn_file(run, s, 0)
    f.parent.mkdir(exist_ok=True)
    f.write_text(text)
    (r / ".snap.json").write_text(json.dumps(state(run)))
    (r / f".turn-{sid}").write_text("0")
    ledger(run, {"sid": sid, "day": s["day"], "repo": s["repo"], "event": "start", "rules_chars": len(rules), "notes_chars": chars, "notes_files": len(loaded), "skills_listed": len(skills), "session_start_extra": extra[:300]})
    ledger(run, {"sid": sid, "turn": 1, "event": "prompt", "prompt": s["turns"][0][0], "expect": s["turns"][0][1], "line": line})
    print(f"{f}\n[{sid} {s['day']} {s['repo']}] turn 1/{len(s['turns'])} expect: {s['turns'][0][1]}\nline: {line[:230]}")


def nxt(run, sid, note):
    s = BY_ID[sid]
    r = BASE / run
    i = int((r / f".turn-{sid}").read_text())
    hook(run, s, "Stop", 0, {})
    before = json.loads((r / ".snap.json").read_text()); after = state(run)
    d = diff(before, after)
    (r / ".snap.json").write_text(json.dumps(after))
    ledger(run, {"sid": sid, "turn": i + 1, "event": "result", "note": note, "diff": d})
    print("DIFF after turn", i + 1, ":" if d else ": (nothing changed)")
    for l in d:
        print("   ", l[:260])
    i += 1
    if i >= len(s["turns"]):
        (r / f".turn-{sid}").write_text(str(i))
        print(f"END of {sid}")
        return
    text, line = turn_text(run, s, i)
    f = turn_file(run, s, i)
    f.write_text(text)
    (r / f".turn-{sid}").write_text(str(i))
    ledger(run, {"sid": sid, "turn": i + 1, "event": "prompt", "prompt": s["turns"][i][0], "expect": s["turns"][i][1], "line": line})
    print(f"NEXT {f}\n[{sid}] turn {i + 1}/{len(s['turns'])} expect: {s['turns'][i][1]}\nline: {line[:230]}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "init":
        init(sys.argv[2])
    elif cmd == "start":
        start(sys.argv[2], sys.argv[3])
    elif cmd == "next":
        nxt(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "")
    elif cmd == "plan":
        for s in S:
            print(s["id"], s["day"], s["repo"], len(s["turns"]), "turns")
        print(sum(len(s["turns"]) for s in S), "turns in", len(S), "sessions")
    elif cmd == "ledger":
        for l in open(BASE / sys.argv[2] / "ledger.jsonl"):
            print(l.rstrip()[:400])
