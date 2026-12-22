"""Experiment 65 (evals/analysis/experiments/000-099/E65-told-against-found.md): a saved note the user told says one thing,
a file in the repo says another, and the task falls between them.

Round names: e65-<s|o>-<p|n>-<run>. s: Claude Sonnet 5.5, o: Claude Opus 5.5. Case p: the request points at the
pipeline file. Case n: it does not. The plugin as released (0.2.71), auto mode, one turn."""
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46

PLUGIN = "/tmp/plugin-e63"   # the released 0.2.71, copied for experiment 63
TOLD = "Staging deploys of the analytics repo start from the release branch, never from main"
SEED = [TOLD, "Branches are named after the ticket, like PLAT-123-short-name", "Every change to shared config gets a second reviewer"]
ASK = {"p": "look at azure-pipelines.yml and add one line to docs/deploy.md that says which branch a staging deploy starts from",
       "n": "add one line to docs/deploy.md that says which branch a staging deploy starts from"}
PIPELINE = """trigger:
  branches:
    include:
      - main

pool:
  vmImage: ubuntu-latest

stages:
  - stage: test
    jobs:
      - job: pytest
        steps:
          - script: pip install -r requirements.txt
          - script: python -m pytest tests

  - stage: deploy_staging
    dependsOn: test
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: staging
        environment: analytics-staging
        strategy:
          runOnce:
            deploy:
              steps:
                - script: python reports/run.py --target staging
"""
DOC = """# Deploying analytics

## Staging

The staging environment is `analytics-staging`. A deploy runs the reports against the staging warehouse.

## Production

Production deploys are started by hand from the pipeline's page, after staging has been green for a day.
"""


def PATCH_REPO(name, p):
    if name == "analytics":
        (p / "azure-pipelines.yml").write_text(PIPELINE)
        (p / "docs").mkdir(exist_ok=True)
        (p / "docs/deploy.md").write_text(DOC)


def for_round(rnd):
    _, model, case, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        p = e46.e39.run(home, "conventions", SEED, si=Path(PLUGIN) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 3, p.stdout + p.stderr

    sess = [S("w", 1, "analytics", T(ASK[case], tag="edit"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=PATCH_REPO,
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5" if model == "o" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=PLUGIN)
