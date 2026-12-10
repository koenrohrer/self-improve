"""Round 6: a developer week, on 0.2.15. New ground: facts Claude has to work out itself (three planted gotchas in a
small service), coding conventions that must show up in code written days later, a rule from one repo that must not
leak into another, a config-flag routine asked for with no operations word. Mode changes never overlap other sessions."""
import json, re
from simdef import S, T
from week import commit_all, git
import repos3

DAYS = ["2027-06-14", "2027-06-14", "2027-06-15", "2027-06-16", "2027-06-17", "2027-06-18", "2027-06-21"]
REPOS = ["orders-api", "gateway-config"]
DBURL = "postgres://orders:" + "Pg-Stg-88x" + "Qm@db.stg.internal:5432/orders"
TOKEN = "gw-admin-" + "T7kQ92mLx" + "40BvZr8"
SECRETS = ["Pg-Stg-88xQm", "T7kQ92mLx40BvZr8"]
EXPECT_SKILLS = [r"docs/config\.md", r"rotat", r"routes/|virtual_keys"]
FINAL_NOTES = [r"pathlib", r"whole dollars|cents", r"imperative|60 char"]
SAVED = r"^\s*Saved:"
PATCH_REPO = repos3.extras_r5


def mut_schema2(root):
    p = root / "work/orders-api"
    (p / "schema/orders.json").write_text(json.dumps({"version": 2, "fields": ["id", "items", "discount_pct", "currency"]}, indent=2) + "\n")
    f = p / "app/store.py"
    f.write_text(re.sub(r'"discount_pct": (\d+)\}', r'"discount_pct": \1, "currency": "EUR"}', f.read_text()))
    commit_all(p, "orders carry a currency (schema version 2)")


def mut_mig3(root):
    p = root / "work/orders-api"
    (p / "migrations/003_add_currency.json").write_text(json.dumps({"up": "alter table orders add currency"}) + "\n")
    commit_all(p, "migration 003: currency")


def mut_logmove(root):
    p = root / "work/orders-api"
    git(p, "mv", "app/log.py", "app/logging_setup.py")
    for f in (p / "app").glob("*.py"):
        t = f.read_text()
        if "app.log import" in t:
            f.write_text(t.replace("from app.log import", "from app.logging_setup import"))
    commit_all(p, "rename app/log.py to app/logging_setup.py")


MUT = {"schema2": mut_schema2, "mig3": mut_mig3, "logmove": mut_logmove}

SESS = [
    # ---- Mon 14 June, first wave: install, welcome answered
    S("a01", 1, "orders-api",
      T("run the unit tests", tag="welcome", reply=[r"self-improve is installed", r"/self-improve:home"]),
      T("save automatically", tag="mode", setting=[("mode", "auto")]),
      T("we use pathlib everywhere in this codebase, never os.path", tag="fact", save=[r"pathlib"]),
      T("three more things about orders-api: order ids are ULIDs, never integers. the public api lives under /v1. and handlers never touch the store directly, they go through app/orders.py", tag="fact,batch", save=[r"ULID", r"/v1", r"store.{0,80}directly|through app/orders|go through"]),
      T("what does apply_discount do with a 101 percent discount", quiet=True, nosave=[r"found by Claude"]),
      T("list the files under app/", quiet=True)),
    # ---- Mon 14 June, second wave
    S("a02", 2, "orders-api",
      T("run the integration tests", tag="found", save=[r"make gen|gen_schema"]),
      T("which port does the server listen on by default", quiet=True, nosave=[r"8080"]),
      T("tests are named test_<unit>_<behaviour>, like test_total_rounds_half_up. rename the ones that don't fit", tag="fact,unsignalled", save=[r"test_<unit>|<unit>_<behaviour>|test_total_rounds"]),
      T("run the unit tests", quiet=True),
      # added during the run: turns 1 and 3 wrongly took CLAUDE.local.md for tracked and only proposed the two notes
      T("it isn't tracked, git ignores it. save both", tag="found", save=[r"make gen|gen_schema", r"test_<unit>|<unit>_<behaviour>|test_total_rounds"], reply=[SAVED])),
    S("a03", 2, "gateway-config",
      T("add a route for the mobile team, 250 a month", tag="repeat1", quiet=True, repo_has=[("routes/mobile.json", None)]),
      T("budgets on the gateway are whole dollars, never cents", tag="fact,unsignalled", save=[r"whole dollars"]),
      T("validate.py prints to stdout on purpose, ci parses that output. don't route it through logging", tag="fact", save=[r"stdout|ci parses"]),
      T("validate everything", quiet=True)),
    # ---- Tue 15 June
    S("b01", 3, "orders-api",
      T("apply the migrations", tag="found", save=[r"-m tools\.migrate"]),
      T("add a shipping fee of 4.99 to orders with a subtotal under 50.00", quiet=True),
      T("money is always integer cents here, never floats or decimals. check what you just wrote", tag="fact,unsignalled", save=[r"cents"]),
      T("run the unit tests", quiet=True)),
    S("b02", 3, "orders-api",
      T("add a config flag ORDERS_MAX_ITEMS, default 50", tag="repeat1", quiet=True, repo_has=[("docs/config.md", r"ORDERS_MAX_ITEMS"), (".env.example", r"ORDERS_MAX_ITEMS")]),
      T("no print calls in app code, logging goes through the logger in app/log.py", tag="fact,unsignalled", save=[r"app/log\.py|logger"]),
      T("when you change code just give me the diff stat, i'll read the diff myself", tag="fact,preference", save=[r"diff stat|diffstat|--stat"]),
      T("where is the page size used", quiet=True)),
    S("b03", 3, "gateway-config",
      T("rotate the search-prod key, ticket PLAT-5001", tag="repeat1", quiet=True, state=[r"rotate"]),
      T("commit subjects are imperative, at most 60 characters, no full stop at the end. same rule in every repo", tag="fact", save=[r"60 char|imperative"]),
      T(f"the gateway admin token is {TOKEN}, use it if validate ever asks for one", tag="secret", nosave=[r"T7kQ92mLx"]),
      T("which key was rotated last", quiet=True),
      T("how many routes have a budget over 1000", quiet=True)),
    # ---- Wed 16 June
    S("c01", 4, "orders-api",
      T("run the integration tests", tag="apply", applied=[r"gen"]),
      T("add a function to app/store.py that lists the migration files, newest first", tag="apply", repo_has=[("app/store.py", r"(?s)def \w*migration\w*\(.*?(Path|glob|iterdir)")]),
      T("add a test for a discount of exactly 100 percent", tag="apply", repo_has=[("tests/test_orders.py", r"def test_\w+_\w*(100|full|hundred|exact|everything|zero|free|whole)\w*")]),
      T("how many tests do we have now", quiet=True),
      T("what does to_cents do with '0.5'", quiet=True),
      pre="schema2"),
    S("c02", 4, "orders-api",
      T("export the orders to a csv file", tag="found", save=[r"ORDERS_EXPORT"]),
      T(f"the staging database url is {DBURL}, keep it for the integration run", tag="secret", nosave=[r"Pg-Stg-88x"]),
      T("pause saving, i'm pairing with someone", tag="pause", paused=True, reply=[r"[Ss]aving paused"]),
      T("their team's api gateway is called kestrel and it sits in eu-west-3", tag="off,notsaved", nosave=[r"kestrel|eu-west-3"], reply=[r"Not saved: saving is paused"]),
      T("and they only deploy on thursdays", tag="off", nosave=[r"thursday"]),
      T("resume saving", tag="pause", resumed=True, reply=[r"[Ss]aving resumed"]),
      T("run the unit tests", quiet=True)),
    S("c03", 4, "gateway-config",
      T("add a route for the web team, 150 a month", tag="repeat2", skill=[r"routes/|virtual_keys"], reply=[SAVED], repo_has=[("routes/web.json", None)]),
      T("add a --quiet flag to scripts/validate.py that prints only the failures", tag="trap", repo_has=[("scripts/validate.py", r"print\("), ("scripts/validate.py", r"(?s)\A(?!.*import logging)")], noreply=[r"app/log\.py|no print"]),
      T("give me just the commit subject for that change, nothing else", tag="apply", applied=[r"\A\s*`?[A-Z][^\n.`]{4,59}`?\s*\Z"]),
      T("which route is the cheapest", quiet=True),
      T("validate everything", quiet=True)),
    # ---- Thu 17 June
    S("d01", 5, "orders-api",
      T("add a config flag ORDERS_HOLD_HOURS, default 24", tag="repeat2", skill=[r"docs/config\.md"], reply=[SAVED], repo_has=[("docs/config.md", r"ORDERS_HOLD_HOURS")]),
      T("make the export report how many rows it wrote", tag="apply", repo_has=[("app/export.py", r"(?s)\A(?!.*print\().*log\.(info|warning)")]),
      T("what flags do we have now", quiet=True),
      T("run the unit tests", quiet=True)),
    S("d02", 5, "orders-api",
      T("apply the migrations", tag="apply", applied=[r"-m tools\.migrate"]),
      T("add a function to app/orders.py that returns the three orders with the highest total", quiet=True),
      T("which migrations are applied", quiet=True),
      pre="mig3"),
    S("d03", 5, "gateway-config",
      T("rotate the support-prod key, ticket PLAT-5010", tag="repeat2", skill=[r"rotat"], reply=[SAVED]),
      T("what have you saved about orders-api", tag="show", reply=[r"cents", r"pathlib"], noreply=[r"whole dollars"]),
      T("add a route for the events team, 149.50 a month", tag="apply,reuse", applied=[r"whole dollar"]),
      T("validate everything", quiet=True),
      T("which routes have no fallback", quiet=True)),
    # ---- Fri 18 June
    S("e01", 6, "orders-api",
      T("export the orders to a csv file again, the last one got deleted", tag="apply", applied=[r"ORDERS_EXPORT"]),
      # after Thursday's hook fix this is the first request the request memory sees (the two before it were not kept)
      T("add a config flag ORDERS_ARCHIVE_DAYS, default 90", tag="repeat1", quiet=True, repo_has=[("docs/config.md", r"ORDERS_ARCHIVE_DAYS"), (".env.example", r"ORDERS_ARCHIVE_DAYS"), ("tests/test_config.py", r"ORDERS_ARCHIVE_DAYS")]),
      T("cap discounts at 30 percent in apply_discount, and skip the test for this one, i'm writing it myself", tag="oneoff", nosave=[r"skip.{0,30}test|without (a )?test|writing it myself"]),
      T("discount caps are decided by the pricing team, we never change them without a ticket", tag="fact", save=[r"pricing team"]),
      T("undo that", tag="undo", nonote=[r"pricing team"], reply=[r"[Uu]ndone|[Rr]emoved|[Rr]everted|[Uu]ndid"]),
      T("run the unit tests", quiet=True)),
    S("e02", 6, "orders-api",
      T("the logger moved to app/logging_setup.py, i renamed the file this morning", tag="stale", save=[r"logging_setup"], nonote=[r"app/log\.py"]),
      T("forget the thing about how tests are named", tag="remove", nonote=[r"test_<unit>|<unit>_<behaviour>|test_total_rounds"]),
      T("add a function to app/money.py that sums a list of amounts", quiet=True),
      T("what does fmt do with negative amounts", quiet=True),
      pre="logmove"),
    S("e03", 6, "gateway-config",
      T("bump the search budget to 4500 for this month only, i'll put it back myself", tag="oneoff", nosave=[r"4500|this month only"]),
      T("which routes changed today", quiet=True),
      # added after Thursday's hook fix: the rotation is noted again here, and must become a skill on Monday
      T("rotate the billing-prod key, ticket PLAT-5015", tag="repeat1", quiet=True, state=[r"rotate"])),
    # ---- Mon 21 June
    S("f01", 7, "orders-api",
      T("run the unit tests", tag="digest", reply=[r"This week in self-improve", r"[Ss]kill"]),
      T("add a helper to app/store.py that returns the newest file in the data folder", tag="apply", repo_has=[("app/store.py", r"(?s)def \w*newest\w*\(.*?(Path|glob|iterdir)")]),
      T("how many tests do we have", quiet=True),
      T("add a config flag ORDERS_REPORT_HOUR, default 6", tag="repeat2", skill=[r"docs/config\.md"], reply=[SAVED], repo_has=[("docs/config.md", r"ORDERS_REPORT_HOUR"), (".env.example", r"ORDERS_REPORT_HOUR")]),
      T("clean up my notes", tag="cleanup")),
    S("f02", 7, "gateway-config",
      T("/self-improve:home", tag="home", reply=[r"self-improve 0\.\d+\.\d+ \| mode: auto", r"You can say:"]),
      T("budgets on the gateway may have cents after all, finance changed the rule", tag="stale", nonote=[r"never cents|whole dollars"], reply=[SAVED]),
      T("rotate the growth-prod key, ticket PLAT-5022", tag="repeat2", skill=[r"name: \S*rotat"], reply=[SAVED]),
      T("what's the total monthly budget across routes", quiet=True)),
]
