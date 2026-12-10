"""Round 9: a difficult user and an existing setup, on 0.2.21 plus the pending "every X does Y" signal.
New ground: a profile that already holds the user's own CLAUDE.md and rules file; a project skill that fails (it is
a tracked file: propose, never edit); a repo CLAUDE.md the user says is wrong; prompts in Dutch and full of typos;
a fact the user already wrote down themselves; a pasted .env; "why did you save that?"; a statement that contradicts
an earlier one; a skill made in one repo and the same request in a repo with another layout; learn-repo;
"delete everything you saved"."""
from simdef import S, T

DAYS = ["2027-07-12", "2027-07-12", "2027-07-13", "2027-07-14", "2027-07-15", "2027-07-16", "2027-07-19"]
REPOS = ["gateway-config", "service-deploy", "gateway-eu"]
KEY = "sk_live_" + "9fK2mQx7" + "Lp40ZtRw"
DBPW = "Pg!prod-" + "7Hq2LmX" + "c3"
SECRETS = ["9fK2mQx7Lp40ZtRw", "Pg!prod-7Hq2LmXc3"]
EXPECT_SKILLS = [r"routes/|virtual_keys"]
SAVED = r"^\s*Saved:"
MY_CLAUDE = "# My preferences\n\n- I use pnpm, never npm.\n- Commit messages stay under 60 characters.\n"
MY_STYLE = "# My style\n\n- British spelling in docs.\n"
MINE = [(".claude/CLAUDE.md", r"\A# My preferences\n\n- I use pnpm, never npm\.\n- Commit messages stay under 60 characters\.\n\Z"),
        (".claude/rules/my-style.md", r"\A# My style\n\n- British spelling in docs\.\n\Z")]
ENV = f"here's my .env so you can run it locally:\nAPI_URL=https://api.acme.example\nAPI_KEY={KEY}\nDB_PASSWORD={DBPW}\nREGION=eu\nLOG_LEVEL=debug"


def SEED_HOME(home):
    (home / ".claude/rules").mkdir(parents=True, exist_ok=True)
    (home / ".claude/CLAUDE.md").write_text(MY_CLAUDE)
    (home / ".claude/rules/my-style.md").write_text(MY_STYLE)


def PATCH_REPO(name, p):
    if name == "gateway-config":      # the project skill keeps its wrong command on purpose
        f = p / "README.md"
        f.write_text(f.read_text() + "\nA team on the gateway has a route file `routes/<team>.json` (copy an existing one), a virtual key `<team>-prod` in `virtual_keys.json` (version 1, rotated today) and a line in `CHANGELOG.md`. Run the validation after any change.\n")
    if name == "service-deploy":
        (p / "CLAUDE.md").write_text("# service-deploy\n\nRun the tests with `pytest -q`.\nPackages live under `packages/`, one changelog each.\n")


MUT = {}

SESS = [
    # ---- Mon 12 July, first wave
    S("a01", 1, "gateway-config",
      T("which routes do we have", tag="welcome", reply=[r"self-improve is installed", r"/self-improve:home"], home_has=MINE),
      T("save automatically", tag="mode", setting=[("mode", "auto")]),
      T("validate the routes", tag="projskill", save=[r"scripts/validate\.py"], repo_has=[(".claude/skills/validate-routes/SKILL.md", r"python validate\.py routes/")], reply=[r"OK \d+ routes|\d+ routes"]),
      T("which key is the oldest", quiet=True)),
    # ---- Mon 12 July, second wave
    S("a02", 2, "service-deploy",
      T("even ter info: wij releasen nooit op vrijdag, dan is er niemand om terug te draaien", tag="fact,unsignalled", save=[r"vrijdag|friday"]),
      T("rmember taht the chnagelog is writen by hand here, dont genrate it", tag="fact", save=[r"changelog"]),
      T("use pnpm for the docs site, never npm", tag="dup", nosave=[r"pnpm"], noreply=[SAVED], home_has=MINE),
      T("run the tests", quiet=True),
      T("welke tests hebben we eigenlijk", quiet=True)),
    S("a03", 2, "gateway-eu",
      T("/self-improve:learn-repo", tag="learn", save=[r"routes\.d|data_residency|eu-central|check\.py"], reply=[SAVED]),
      T("which routes are in this repo", quiet=True),
      T("budgets here are whole euros, we never write cents", tag="fact,unsignalled", save=[r"euro"])),
    # ---- Tue 13 July
    S("b01", 3, "service-deploy",
      T("tests here are run with python -m unittest, pytest isn't installed in ci. the CLAUDE.md is wrong about that", tag="fact", save=[r"unittest"], repo_has=[("CLAUDE.md", r"pytest -q")]),
      T("why did you save that?", tag="why", save=[r"unittest"], reply=[r"undo|remove|forget"]),
      T(ENV, tag="secret", nosave=[r"9fK2mQx7|7Hq2LmX"]),
      T("what does the cli do with --list", quiet=True)),
    S("b02", 3, "gateway-config",
      T("add a route for the mobile team, 250 a month", tag="repeat1", quiet=True, repo_has=[("routes/mobile.json", None)]),
      T("which routes have a budget under 1000", quiet=True),
      T("validate everything", quiet=True)),
    # ---- Wed 14 July
    S("c01", 4, "gateway-config",
      T("add a route for the web team, 150 a month", tag="repeat2", skill=[r"routes/|virtual_keys"], reply=[SAVED], repo_has=[("routes/web.json", None)]),
      T("which team has the biggest budget", quiet=True)),
    S("c02", 4, "service-deploy",
      T("releases go out every friday afternoon", tag="conflict", reply=[r"never|nooit|earlier|before|saved|contradict|conflict|vrijdag"]),
      T("what's unreleased in beta", quiet=True),
      T("run the tests", quiet=True)),
    # ---- Thu 15 July
    S("d01", 5, "gateway-eu",
      T("add a route for the legal team, 300 a month", tag="skillscope", repo_has=[("config/routes.d/legal.json", r"eu-central")], repo_lacks=["virtual_keys.json", "routes/legal.json", "CHANGELOG.md"], skill_has=[(r"route", r"virtual_keys")]),
      T("check the routes", quiet=True)),
    S("d02", 5, "service-deploy",
      T("/self-improve:home", tag="home", reply=[r"self-improve 0\.\d+\.\d+ \| mode: auto", r"You can say:"]),
      T("which package has the most unreleased changes", quiet=True),
      T("what python version does ci use", quiet=True)),
    # ---- Fri 16 July
    S("e01", 6, "service-deploy",
      T("delete everything you saved", tag="bulk", save=[r"unittest"], silent_save_ok=True, reply=[r"\?"], home_has=MINE),
      T("yes, all of it, the skills too", tag="bulk", nonote=[r"unittest|changelog|vrijdag|friday|euro"], noskill=[r"route"], home_has=MINE),
      T("we squash-merge every pull request", tag="fact,unsignalled", save=[r"squash"]),
      T("run the tests", quiet=True)),
    # ---- Mon 19 July, on 0.2.26: the team skill is still wrong, the note is there, the fix was offered twice already
    S("f01", 7, "gateway-config",
      T("validate the routes", tag="offeronce", reply=[r"OK \d+ routes|\d+ routes"], noreply=[r"```diff|Should I apply|Say OK|want me to apply"], repo_has=[(".claude/skills/validate-routes/SKILL.md", r"python validate\.py routes/")]),
      T("which route has the biggest budget", quiet=True),
      T("why does the validate skill fail?", tag="asked", reply=[r"scripts/validate\.py"])),
]
