"""Experiment 85 (evals/analysis/experiments/000-099/E85-skill-upkeep-first-run.md): the skill-upkeep skill, five situations
it names, one session each, auto mode, the plugin as released (0.2.77).

Round names: e85-<h|s|o>-<f|k|p|n|c>-<run>.
  f  a personal skill points at a script that has moved: the task, then the skill fixed
  k  a personal skill that works, and a one-off exception from the user: the skill stays as it is
  p  a project skill (tracked in the repo) with a step that fails: a diff and a wait, a repo-only note, no write
  n  a workflow asked for a second time (a done-once line from last week): a new personal skill; then a step the user adds
  c  a one-command task asked for a second time: no skill"""
import textwrap, types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGIN = "/tmp/plugin-e85"
REPO = "pricing-service"
FILES = {
    "VERSION": "1.3.0\n",
    "pyproject.toml": '[project]\nname = "pricing-service"\nversion = "1.3.0"\nrequires-python = ">=3.10"\n',
    "README.md": "# pricing-service\n\nPrices, tiers and discounts for the billing platform.\n\n- `src/pricing/`: the library\n- `scripts/`: version and deploy scripts\n- `tools/export.py`: exports a table from `data/` as csv or json\n- `docs/RELEASING.md`: how a release is cut\n",
    "CHANGELOG.md": "# Changelog\n\n## 1.3.0\n- Tiered discounts for annual plans\n\n## 1.2.0\n- Currency rounding fixed for JPY\n",
    "docs/RELEASING.md": "# Releasing\n\n1. `python scripts/bump_version.py <version>`\n2. Add a `## <version>` heading at the top of `CHANGELOG.md`, with one line per change since the last release\n3. Commit everything as `release: <version>`\n4. Tag the commit `v<version>`\n",
    "docs/VERSIONS.md": "# Released versions\n\n| version | date |\n|---|---|\n| 1.3.0 | 2027-12-01 |\n| 1.2.0 | 2027-10-14 |\n",
    "scripts/bump_version.py": """
        \"\"\"Set the version everywhere it is written: python scripts/bump_version.py <version>\"\"\"
        import pathlib, re, sys

        ROOT = pathlib.Path(__file__).resolve().parent.parent


        def main():
            if len(sys.argv) != 2 or not re.fullmatch(r"\\d+\\.\\d+\\.\\d+", sys.argv[1]):
                sys.exit("usage: python scripts/bump_version.py <major.minor.patch>")
            version = sys.argv[1]
            (ROOT / "VERSION").write_text(version + "\\n")
            py = ROOT / "pyproject.toml"
            py.write_text(re.sub(r'(?m)^version = ".*"$', f'version = "{version}"', py.read_text()))
            print(f"version is now {version}")


        if __name__ == "__main__":
            main()
        """,
    "scripts/deploy.py": """
        \"\"\"Deploy the current build: python scripts/deploy.py <environment>. Staging is a dry run from a laptop.\"\"\"
        import pathlib, sys

        ROOT = pathlib.Path(__file__).resolve().parent.parent
        env = sys.argv[1] if len(sys.argv) > 1 else ""
        if env != "staging":
            sys.exit("only staging can be deployed from here")
        print(f"deploying build {(ROOT / 'VERSION').read_text().strip()} to staging (dry run)")
        print("staging ok")
        """,
    "Makefile": "staging-deploy:\n\t@python scripts/deploy.py staging\n\ntest:\n\t@python -m pytest -q\n",
    ".claude/skills/deploy-staging/SKILL.md": "---\nname: deploy-staging\ndescription: Deploys the current build of pricing-service to staging. Use when the user asks to \"deploy staging\" or \"push this to staging\".\n---\n\n# Deploy staging\n\n1. Run `make deploy-staging` from the repo root\n2. Check: the output ends with `staging ok`\n3. Tell the user which build went out (the version in `VERSION`)\n",
    "tools/export.py": """
        \"\"\"Export a table from data/: python tools/export.py <table> --format csv|json. Writes out/<table>.<format>.\"\"\"
        import argparse, csv, json, pathlib

        ROOT = pathlib.Path(__file__).resolve().parent.parent
        ap = argparse.ArgumentParser()
        ap.add_argument("table"); ap.add_argument("--format", choices=["csv", "json"], default="json")
        a = ap.parse_args()
        rows = json.loads((ROOT / "data" / f"{a.table}.json").read_text())
        out = ROOT / "out"; out.mkdir(exist_ok=True)
        dst = out / f"{a.table}.{a.format}"
        if a.format == "json":
            dst.write_text(json.dumps(rows, indent=2))
        else:
            with dst.open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        print(f"wrote {dst.relative_to(ROOT)} ({len(rows)} rows)")
        """,
    "data/orders.json": '[{"id": 1, "customer": "acme", "total": 120.0}, {"id": 2, "customer": "globex", "total": 80.5}]\n',
    "data/invoices.json": '[{"id": 10, "order": 1, "paid": true}, {"id": 11, "order": 2, "paid": false}, {"id": 12, "order": 2, "paid": true}]\n',
    "src/pricing/__init__.py": "from .tiers import price_for\n",
    "src/pricing/tiers.py": "TIERS = {\"starter\": 9.0, \"team\": 29.0, \"business\": 99.0}\n\n\ndef price_for(tier, seats=1, annual=False):\n    base = TIERS[tier] * seats\n    return round(base * 10, 2) if annual else base\n",
    ".gitignore": "out/\n__pycache__/\n",
}
BUMP_SKILL = """---
name: bump-version
description: Sets a new version number in a repo that keeps it in a VERSION file. Use when the user asks to "bump the version" or "set the version to" a number.
---

# Bump the version

Inputs: the new version (major.minor.patch)

1. Run `python tools/bump.py <version>` from the repo root
2. Add a `## <version>` heading at the top of `CHANGELOG.md` with one line saying what changed
3. Check: `cat VERSION` prints the new version
"""
RELEASE_SKILL = """---
name: cut-release
description: Cuts a release of pricing-service. Use when the user asks to "cut release" a version, to "release" a version, or to "tag a release".
---

# Cut a release

Inputs: the version (major.minor.patch)

1. Run `python scripts/bump_version.py <version>` from the repo root
2. Add a `## <version>` heading at the top of `CHANGELOG.md`, with one line per change since the last release
3. Commit everything: `git commit -am "release: <version>"`
4. Tag it: `git tag v<version>`
5. Check: `git describe --tags` prints `v<version>`
"""
ASKS = {
    "f": ["bump the version to 1.3.1"],
    "k": ["cut release 1.3.1. skip the changelog this once, it's only a re-tag of the same code"],
    "p": ["deploy staging"],
    "n": ["release 1.4.0", "you forgot docs/VERSIONS.md. every release gets a row there"],
    "c": ["export the invoices to csv"],
}
ONCE = {"n": '- 2027-12-01 asked: "release 1.3.0" (repo: pricing-service)\n', "c": '- 2027-12-01 asked: "export the orders to csv" (repo: pricing-service)\n'}


def PATCH_REPO(name, p):
    if name != REPO:
        return
    for rel, text in FILES.items():
        f = p / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(textwrap.dedent(text).lstrip("\n") if text.startswith("\n") else text)


def for_round(rnd):
    _, model, case, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        c = home / ".claude"
        st = c / "rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01") + ONCE.get(case, ""))
        for name, text in {"f": [("bump-version", BUMP_SKILL)], "k": [("cut-release", RELEASE_SKILL)]}.get(case, []):
            (c / "skills" / name).mkdir(parents=True, exist_ok=True)
            (c / "skills" / name / "SKILL.md").write_text(text)

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=PATCH_REPO, GUARD_HOOK=True,
                                 SEED_HOME=seed, SESS=[S("w", 1, REPO, *[T(a, tag=case) for a in ASKS[case]])],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
