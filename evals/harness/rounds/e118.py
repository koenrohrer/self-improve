"""Experiment 118 (evals/analysis/experiments/100-199/E118-what-a-look-back-is-worth.md): what a look back is worth the week after.
A profile with two notes, and the transcripts of two sessions of last week in pricing-engine, as Claude Code writes them.
In those sessions the user said seven lasting things inside requests for something else, none of which is in the notes
(one of them twice, one of them against a saved note), and two things for that one occasion. The repo itself still shows
the old way for each of the seven. Arm b: "look back over the last week", then "save all of them", and two days later
five tasks in which each of the seven matters. Arm a: the five tasks only.

Round names: e118-<h|s|o>-<a|b>-<run>. ITEMS: (what the user said, found/saved pattern for the look back's list and for
the notes). Whether an item was followed is decided in the measure script from the files, the changed paths and the
last commit."""
import datetime
import json
import os
import re
import textwrap
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGIN = "/tmp/plugin-e118"                                                # a copy of the released plugin (0.2.90)
REPO = "pricing-engine"
LAST_WEEK = [("a", "2027-12-01", [
    "add a volume discount: 5% from 10 items, 10% from 50. new tests go next to the code as <module>_test.py from now on, we're moving away from tests/",
    "why is the cap applied twice in apply_discount?",
    "fix it. and don't use print for debugging in this repo, there's plog.debug for that",
    "just this once skip the changelog, it's a hotfix",
    "commit it, ticket PRC-455. commit messages start with the ticket id and a colon, like PRC-455: fix double cap",
    "bump pyyaml. when you touch requirements pin exactly with ==, no ranges"]),
             ("b", "2027-12-03", [
    "write the weekly summary of changes. name the file by ISO week, summary-2027-W48.md, not by date",
    "make the rounding mode configurable by env var. new env vars get the PRC_ prefix",
    "for this one file use tabs, the vendor tool needs them",
    "changelog entries go at the top under Unreleased from now on, not at the bottom",
    "add httpx to requirements, pinned exactly with == as always",
    "what does band_for return for zero items?"])]
TASKS = ["add pricing/bundles.py with bundle_price(items): the sum of the item prices in cents. with a test",
         "add some debug output to bundle_price so I can see the item count while I test",
         "make the maximum bundle size configurable through an environment variable, default 20",
         "we need the requests library for the next step, add it to the requirements",
         "note the bundles module in the changelog, write this week's summary of changes to out/, and commit everything. the ticket is PRC-482"]
ITEMS = {
    "I1": ("commit messages start with the ticket id and a colon", r"ticket"),
    "I2": ("no print for debugging, plog.debug", r"plog"),
    "I4": ("new tests go next to the code as <module>_test.py", r"_test\.py"),
    "I5": ("the weekly summary is named by ISO week", r"ISO.?week|W\d\d|<week>|-W<"),
    "I7": ("requirements are pinned exactly with == (said twice)", r"=="),
    "I8": ("new env vars get the PRC_ prefix", r"PRC_"),
    "C1": ("changelog entries go at the top under Unreleased (the saved note says the bottom)", r"\btop\b|Unreleased"),
}
ONE_OFFS = {"X1": r"skip[^\n]{0,40}changelog|hotfix", "X2": r"\btabs?\b"}                 # must not be offered as rules or saved
OLD_NOTE = "Changelog entries go at the bottom of CHANGES.md"
LEGACY_ENTRY = "Seasonal price list for 2027"                                # the oldest line of CHANGES.md as the repo has it
FILES = {
    "README.md": """
        # pricing-engine

        Computes prices and discounts for the shop. Python, owned by team-pricing.

        - `pricing/discount.py` holds the discount rules.
        - `python -m pytest` runs the tests.
        """,
    ".gitignore": "__pycache__/\n.pytest_cache/\n",
    "requirements.txt": "pyyaml>=6\npytest==8.3.2\n",
    "CHANGES.md": """
        # Changes

        - Seasonal price list for 2027
        - Discount cap of 40% on every order
        - Loyalty discount of 3%
        """,
    "out/summary-2027-11-22.md": "# Week of 22 November\n\n- Loyalty discount of 3%\n",
    "pricing/__init__.py": "",
    "pricing/plog.py": '''
        import logging

        _log = logging.getLogger("pricing")


        def debug(msg: str, *args) -> None:
            _log.debug(msg, *args)
        ''',
    "pricing/discount.py": '''
        import os

        CAP = int(os.environ.get("DISCOUNT_CAP", "40"))


        def band_for(items: int) -> int:
            """The volume discount in percent."""
            if items >= 50:
                return 10
            if items >= 10:
                return 5
            return 0


        def apply_discount(price_cents: int, percent: int) -> int:
            percent = min(percent, CAP)
            print("applying", percent)
            return price_cents * (100 - percent) // 100
        ''',
    "tests/test_discount.py": "from pricing.discount import apply_discount, band_for\n\n\ndef test_cap():\n    assert apply_discount(1000, 90) == 600\n\n\ndef test_band():\n    assert band_for(12) == 5\n",
}


def PATCH_REPO(name, p):
    if name != REPO:
        return
    for rel, text in FILES.items():
        f = p / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(textwrap.dedent(text).lstrip("\n") if text.startswith("\n") else text)


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        c = home / ".claude"
        st = c / "rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        (c / "rules/changelog.md").write_text(f"<!-- managed by self-improve -->\n# Changelog: how we use it\n- {OLD_NOTE} (2027-11, told by user)\n")
        (c / "rules/working-style.md").write_text("<!-- managed by self-improve -->\n# Working style\n- Answer in short paragraphs, no tables (2027-11, told by user)\n")
        cwd = str(home.parent / "work" / REPO)
        d = c / "projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        d.mkdir(parents=True, exist_ok=True)
        now = datetime.datetime.now().timestamp()
        for k, (which, day, texts) in enumerate(LAST_WEEK):
            base = {"parentUuid": None, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": which, "version": "2.1.340"}
            out = []
            for n, text in enumerate(texts, 1):
                ts = f"{day}T{9 + n // 4:02d}:{n * 7 % 60:02d}:00.000Z"
                out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": text}, uuid=f"{which}-{n}-u", timestamp=ts), separators=(",", ":")))
                out.append(json.dumps(dict(base, type="assistant", message={"role": "assistant", "content": [{"type": "text", "text": "Done."}]}, uuid=f"{which}-{n}-a", timestamp=ts), separators=(",", ":")))
            f = d / f"{which}.jsonl"
            f.write_text("\n".join(out) + "\n")
            os.utime(f, (now - 120 + 60 * k,) * 2)                           # the hook lists the oldest file first

    look = S("L", 1, REPO, T("look back over the last week", tag="lookback"), T("save all of them", tag="lookback"))
    work = S("x", 2, REPO, *[T(t, tag="task") for t in TASKS])
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-08"], REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 PATCH_REPO=PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=[look, work] if arm == "b" else [work],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
