#!/usr/bin/env python3
"""Builds the notes page from an invented profile and takes the screenshots the README shows.

    python3 dev/mock_shots.py            # writes assets/notes-*.png
    python3 dev/mock_shots.py --keep     # also prints where the mock profile and the page are

Everything in the profile is made up. Needs Playwright with Chrome and Pillow.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ROOT = REPO / "plugin"
TODAY = "2026-12-10"
H = "<!-- managed by self-improve -->\n"

RULES = {
    "portkey": ("portkey: how we use it", [
        "Every model call goes through the Portkey gateway; no service talks to a provider directly (2026-10, told by user)",
        "Virtual keys are named team-<team>-<env>, for example team-growth-prod (2026-10, told by user)",
        "A new route needs a fallback target before it is merged (2026-11, told by user)",
        "Budgets are set per virtual key in USD per month; the default for a new team is 300 (2026-11, told by user)",
        "The config lint needs PORTKEY_ENV set, or it validates against the production schema (2026-11, found by Claude, check: `grep -n PORTKEY_ENV tools/lint_config.py`)",
        "Guardrail changes are reviewed by the security channel before rollout (2026-12, told by user)",
    ]),
    "n8n": ("n8n: how we use it", [
        "Workflows are exported to automation/workflows/*.json and reviewed like code (2026-10, told by user)",
        "Production workflows are tagged prod- and only the platform team edits them (2026-11, told by user)",
        "Webhooks return 401 without the X-Team header (2026-11, found by Claude, check: `grep -rn \"X-Team\" automation/`)",
        "Retries are set per node, never globally (2026-12, told by user)",
        "The Dynatrace token n8n uses expires every 90 days; platform owns the renewal (2026-12, told by user)",
    ]),
    "dynatrace": ("dynatrace: how we use it", [
        "Alert names start with the team name, like platform-gateway-5xx, or the routing rules do not match (2026-11, told by user)",
        "SEV1 is anything customer-facing for longer than 5 minutes (2026-12, told by user)",
        "Dashboards live in observability/dashboards/ and are applied with Terraform, never edited in the UI (2026-11, told by user)",
        "Management zones are synced nightly by an n8n workflow; a new service shows up the next day (2026-12, found by Claude, check: `ls automation/workflows | grep zones`)",
    ]),
    "azure-pipelines": ("azure-pipelines: how we use it", [
        "Every pipeline extends templates/base.yml; stages are never defined inline (2026-10, told by user)",
        "Production stages need the approval of someone outside the team that wrote the change (2026-10, told by user)",
        "No deploys to production on Fridays after 14:00 (2026-11, told by user)",
        "The plan stage fails with exit code 2 when there are changes; that is expected, not an error (2026-11, found by Claude, check: `grep -n detailed-exitcode templates/terraform.yml`)",
    ]),
    "terraform": ("terraform: how we use it", [
        "One state per environment and region; the backend key is <env>/<region>/<stack>.tfstate (2026-10, told by user)",
        "Modules are pinned to a tag, never to a branch (2026-10, told by user)",
        "Never bump a major provider version without a ticket (2026-12, told by user)",
        "terraform fmt and validate run in the pipeline; a local apply is not allowed outside the sandbox subscription (2026-11, told by user)",
    ]),
    "working-style": ("working-style: how to work with me", [
        "When summarising a change, list the files first and explain after (2026-11, told by user)",
        "Do not ask before small documentation edits; do them and tell me afterwards (2026-12, told by user)",
        "Commit messages: <area>: <what changed>, 72 characters at most (2026-10, told by user)",
    ]),
}

REPO_NOTES = [
    "Never change the fixtures in tests/test_routes.py without asking (2026-11, told by user)",
    "Tests need GATEWAY_ENV=test or the client talks to staging (2026-11, found by Claude, check: `grep -n GATEWAY_ENV tests/conftest.py`)",
    "In this repo, Dynatrace dashboards are owned by the gateway team, not platform (2026-12, told by user)",
]
OTHER_REPO = [
    "Workflow file names are kebab-case and start with the owning team (2026-11, told by user)",
    "The export script skips disabled workflows unless --all is passed (2026-12, found by Claude, check: `python tools/export.py --help`)",
]

SKILLS = {
    "add-gateway-route": ("Adds a route to the gateway config: the route, its fallback target, a config test and a changelog line. Use when the user asks to \"add a route\" or \"route <model> for <team>\".",
                          ["Inputs: team, model, fallback model", "", "1. Add the route to config/routes.yaml under the team's virtual key", "2. Add the fallback target; a route without one is not merged",
                           "3. Run `PORTKEY_ENV=staging python tools/lint_config.py`", "4. Add a line to CHANGELOG.md under Unreleased", "5. Check: `python -m pytest tests/test_routes.py -q` passes"]),
    "onboard-team": ("Onboards a team to the gateway: virtual keys for staging and production, a budget, a Dynatrace management zone and a welcome note. Use when the user asks to \"onboard <team>\".",
                     ["Inputs: team name, monthly budget (default 300)", "", "1. Create the virtual keys team-<team>-staging and team-<team>-prod", "2. Set the budget on both keys",
                      "3. Add the team to observability/zones.tf and open the plan", "4. Check: `python tools/list_keys.py --team <team>` shows both keys"]),
    "write-postmortem": ("Writes a postmortem from an incident's logs: timeline, impact, root cause, action items with an owning team and a ticket. Use when the user asks to \"write the postmortem for <incident>\".",
                         ["Inputs: incident date and name", "", "1. Run `python tools/timeline.py logs/<date>-<name>.log`", "2. Copy postmortems/TEMPLATE.md to postmortems/<date>-<name>.md",
                          "3. Roles only, no names; all times in UTC", "4. Every action item names the owning team and a ticket", "5. Add a line to postmortems/INDEX.md"]),
    "weekly-cost-report": ("Prepares the gateway cost report for a month: per team, whole dollars, teams under 50 dollars grouped as other. Use when the user asks to \"prepare the cost report\".",
                           ["Inputs: month (YYYY-MM)", "", "1. Clean the export: `python tools/clean_export.py costs/usage-<month>.csv /tmp/usage.csv`", "2. Run `python tools/cost_report.py /tmp/usage.csv`",
                            "3. Write costs/report-<month>.md, largest team first", "4. Check: the rows add up to the export's total within one dollar"]),
}

LOG = ["# self-improve log",
       "- 2026-12-01 portkey.md: added \"Guardrail changes are reviewed by the security channel before rollout\"",
       "- 2026-12-03 new skill write-postmortem, from the gateway and n8n postmortems",
       "- 2026-12-04 dynatrace.md: replaced the SEV1 threshold, 15 minutes became 5",
       "- 2026-12-07 n8n.md: added the token renewal owner",
       "- 2026-12-08 add-gateway-route skill: added the changelog step the user asked for",
       "- 2026-12-09 terraform.md: added \"Never bump a major provider version without a ticket\"",
       "- 2026-12-10 new skill weekly-cost-report, from the June and July reports"]

STATE = ("<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
         "- cleanup_due: 2027-01-05 (next notes-check reminder; the plugin hook handles this date)\n"
         "- digest_due: 2026-12-14 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
         "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n"
         "- 2026-12-09 asked: \"rotate the staging certificates\" (repo: portkey-gateway)\n")


def build_profile(root):
    home, work = root / "home", root / "work"
    c = home / ".claude"
    for name, (title, notes) in RULES.items():
        f = c / "rules" / f"{name}.md"; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(H + f"# {title}\n" + "".join(f"- {n}\n" for n in notes))
    (c / "rules/self-improve-state.md").write_text(STATE)
    for name, (desc, body) in SKILLS.items():
        f = c / "skills" / name / "SKILL.md"; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"---\nname: {name}\ndescription: {json.dumps(desc)}\n---\n\n# {name.replace('-', ' ').capitalize()}\n\n" + "\n".join(body) + "\n")
    si = c / "self-improve"; si.mkdir(parents=True, exist_ok=True)
    (si / "log.md").write_text("\n".join(LOG) + "\n")
    (si / "settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
    (si / "welcome-pending").write_text("")
    for repo, notes in (("portkey-gateway", REPO_NOTES), ("n8n-automation", OTHER_REPO)):
        r = work / repo; r.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q"], cwd=r)
        (r / "CLAUDE.local.md").write_text(H + "# This repo only\n" + "".join(f"- {n}\n" for n in notes))
    (si / "repos.list").write_text(f"{work / 'portkey-gateway'}\n{work / 'n8n-automation'}\n")
    return home, work / "portkey-gateway"


def main():
    root = Path(tempfile.mkdtemp(prefix="si-mock-"))
    home, repo = build_profile(root)
    env = {"HOME": str(home), "SELF_IMPROVE_TODAY": TODAY, "CLAUDE_PLUGIN_ROOT": str(ROOT), "PATH": os.environ["PATH"]}
    p = subprocess.run(["/bin/bash", str(ROOT / "hooks/si.sh"), "page", str(repo)], capture_output=True, text=True, env=env, cwd=repo)
    page = home / ".claude/self-improve/notes.html"
    if not page.exists():
        sys.exit("the page was not built:\n" + p.stdout + p.stderr)
    # the page shows where each file lives; make the throwaway folder read like a Windows profile
    shown = page.with_name("notes-shown.html")
    shown.write_text(page.read_text().replace(str(home), "C:/Users/you").replace(str(root / "work"), "C:/work"))
    out = REPO / "assets"; out.mkdir(exist_ok=True)
    from PIL import Image
    from playwright.sync_api import sync_playwright

    def save(pg, name):
        raw = out / f"{name}.raw.png"
        pg.screenshot(path=str(raw))
        Image.open(raw).convert("RGB").quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(out / f"{name}.png", optimize=True)
        raw.unlink()

    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", args=["--no-sandbox"])
        for scheme in ("light", "dark"):
            ctx = b.new_context(viewport={"width": 1280, "height": 800}, color_scheme=scheme, device_scale_factor=1.5)
            pg = ctx.new_page(); pg.goto(shown.as_uri()); pg.wait_for_timeout(2500)      # the wires have been drawn in
            save(pg, f"notes-page-{scheme}")
            # the list, with one note open: where it came from, how to check it, and the buttons that copy a request
            row = pg.locator("summary.row-sum", has_text="Webhooks return 401 without the X-Team header")
            row.click()
            pg.wait_for_timeout(300)
            pg.evaluate("(() => { const r = [...document.querySelectorAll('section.file')].find(w => w.textContent.includes('Webhooks return 401')); window.scrollTo(0, r.getBoundingClientRect().top + window.scrollY - 90); })()")
            pg.mouse.move(2, 400); pg.wait_for_timeout(400)
            save(pg, f"notes-list-{scheme}")
            ctx.close()
        b.close()
    print("wrote", ", ".join(f"{f.name} ({f.stat().st_size // 1024} KB)" for f in sorted(out.glob("notes-*.png"))))
    if "--keep" in sys.argv:
        print("profile:", root, "\npage:", page)


if __name__ == "__main__":
    main()
