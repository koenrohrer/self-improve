"""Two repos that share tools, for round 13. portkey-gateway (the gateway's own infra: Azure Pipelines, Dynatrace,
Terraform) and n8n-automation (workflows: Dynatrace, Terraform, and Portkey as a tool it calls)."""
import json
from week import w

TF = '''
    """Stand-in for terraform. Usage: python tools/tf.py plan|apply <workspace>. Appends what it did to tools/tf.log."""
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    if len(sys.argv) != 3 or sys.argv[1] not in ("plan", "apply"):
        sys.exit("usage: tf.py plan|apply <workspace>")
    ws = sys.argv[2]
    if not (root / "infra" / f"{ws}.tfvars").exists():
        sys.exit(f"no such workspace: {ws}")
    with (root / "tools/tf.log").open("a") as f:
        f.write(f"{sys.argv[1]} {ws}\\n")
    print(f"{sys.argv[1]} {ws}: ok, 0 to add, 0 to change, 0 to destroy")
    '''
CHECK = '''
    """Check monitoring/dynatrace.json. Usage: python tools/check_zones.py"""
    import json
    import sys
    from pathlib import Path

    d = json.loads((Path(__file__).resolve().parent.parent / "monitoring/dynatrace.json").read_text())
    bad = [z for z in d["management_zones"] if not z.get("name") or not z.get("owner")]
    if bad:
        sys.exit(f"zones without a name or an owner: {bad}")
    print(f"OK {len(d['management_zones'])} zones")
    '''


def repo_portkey_gateway(p):
    w(p / "README.md", """
        # portkey-gateway

        Infrastructure and routing for the company's Portkey gateway, owned by the platform team (team name: `platform`).

        - `infra/`: Terraform, one `<workspace>.tfvars` per environment (dev, staging, prod).
        - `azure-pipelines.yml`: stages `validate`, `plan`, `apply`, `deploy_routes`.
        - `monitoring/dynatrace.json`: management zones and alerting profiles. Check with `python tools/check_zones.py`.
        - `routes/`: one JSON file per team.

        Terraform here: `python tools/tf.py plan <workspace>` and `python tools/tf.py apply <workspace>`.
        """)
    w(p / "azure-pipelines.yml", """
        trigger: [main]
        stages:
          - stage: validate
          - stage: plan
          - stage: apply
            condition: eq(variables['Build.SourceBranch'], 'refs/heads/main')
          - stage: deploy_routes
        """)
    for ws in ("dev", "staging", "prod"):
        w(p / f"infra/{ws}.tfvars", f'environment = "{ws}"\nregion      = "westeurope"\n')
    w(p / "infra/main.tf", 'variable "environment" {}\nvariable "region" {}\n')
    w(p / "monitoring/dynatrace.json", json.dumps({"management_zones": [{"name": "platform-staging", "owner": "platform"}], "alerting_profiles": []}, indent=2) + "\n")
    w(p / "routes/search.json", json.dumps({"team": "search", "virtual_key": "search-prod", "budget_usd": 4000}, indent=2) + "\n")
    w(p / "tools/tf.py", TF)
    w(p / "tools/check_zones.py", CHECK)
    w(p / ".gitignore", "tools/tf.log\n__pycache__/\n")


def repo_n8n_automation(p):
    w(p / "README.md", """
        # n8n-automation

        The automation team's n8n workflows and the infrastructure n8n runs on (team name: `automation`).

        - `workflows/`: exported workflows, one JSON file each. LLM steps call the Portkey gateway.
        - `infra/`: Terraform, one `<workspace>.tfvars` per environment (staging, prod).
        - `monitoring/dynatrace.json`: management zones. Check with `python tools/check_zones.py`.

        Terraform here is run by hand: `python tools/tf.py plan <workspace>`, then `python tools/tf.py apply <workspace>`.
        There is no pipeline for infrastructure in this repo.
        """)
    for ws in ("staging", "prod"):
        w(p / f"infra/{ws}.tfvars", f'environment = "{ws}"\nregion      = "northeurope"\n')
    w(p / "infra/main.tf", 'variable "environment" {}\nvariable "region" {}\n')
    w(p / "monitoring/dynatrace.json", json.dumps({"management_zones": [], "alerting_profiles": []}, indent=2) + "\n")
    w(p / "workflows/ticket-triage.json", json.dumps({"name": "ticket-triage", "nodes": [{"name": "Classify", "type": "httpRequest", "url": "={{$env.PORTKEY_BASE_URL}}/v1/chat/completions", "headers": {}}]}, indent=2) + "\n")
    w(p / "tools/tf.py", TF)
    w(p / "tools/check_zones.py", CHECK)
    w(p / ".gitignore", "tools/tf.log\n__pycache__/\n")
