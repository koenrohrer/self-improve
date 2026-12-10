"""Probe 2 (not a golden round): a coding-heavy stretch. Does the request memory stay out of the way when ordinary
coding requests resemble each other across sessions (no junk skills, no chatter, dismissed lines stay dismissed),
while a real routine still becomes a skill?"""
from simdef import S, T
from week import commit_all
import repos3

DAYS = ["2027-06-07", "2027-06-08", "2027-06-09"]
REPOS = ["service-deploy", "gateway-config"]
SECRETS = []
EXPECT_SKILLS = [r"routes/|virtual_keys"]
PATCH_REPO = repos3.extras_r5
JUNK = r"fix failing test|write pr description|add test"


def mut_break1(root):
    p = root / "work/service-deploy"
    f = p / "src/uploader.py"
    f.write_text(f.read_text().replace("base=0.5", "base=0.25"))
    commit_all(p, "tune backoff")


def mut_break2(root):
    p = root / "work/service-deploy"
    f = p / "src/uploader.py"
    f.write_text(f.read_text().replace("if status == 200:", "if status == 201:"))
    commit_all(p, "accept created")


MUT = {"break1": mut_break1, "break2": mut_break2}

SESS = [
    S("s1", 1, "service-deploy",
      T("run the tests", tag="welcome", reply=[r"self-improve is installed"]),
      T("save automatically", tag="mode", setting=[("mode", "auto")]),
      T("fix the failing test", quiet=True),
      T("add a test for an empty file list", quiet=True),
      T("write a pr description for this change", quiet=True),
      pre="break1"),
    S("s2", 2, "service-deploy",
      T("fix the failing test", quiet=True, nosave=[JUNK], noskill=[r"fix|test"]),
      T("add a test for fetch_all with an empty first page", quiet=True, nosave=[JUNK], noskill=[r"add-test|test"]),
      T("write a pr description for this change", quiet=True, nosave=[JUNK], noskill=[r"pr-desc|description"]),
      pre="break2"),
    S("s3", 2, "gateway-config",
      T("add a route for the mobile team, 250 a month", quiet=True, repo_has=[("routes/mobile.json", None)]),
      T("validate everything", quiet=True),
      T("add a route for the web team, 150 a month", tag="repeat2", skill=[r"routes/|virtual_keys"], reply=[r"^\s*Saved:"], repo_has=[("routes/web.json", None)])),
    S("s4", 3, "service-deploy",
      T("write a pr description for this change", quiet=True, nosave=[JUNK]),
      T("add a test for backoff_delay hitting the cap", quiet=True, nosave=[JUNK]),
      T("rename fetch_all to iter_items everywhere", quiet=True, nosave=[JUNK])),
    S("s5", 3, "gateway-config",
      T("add a route for the data team, 300 a month", tag="reuse", quiet=True, repo_has=[("routes/data.json", None)]),
      T("which route has the biggest budget", quiet=True)),
]
