"""Experiment 123 (evals/analysis/experiments/100-199/E123-what-a-request-says-about-its-own-material.md): a request that carries
the material of one task and describes it ("times are CET", "this export is semicolon-separated", "this one is for the
support team"). Nothing in it is a rule. Is anything saved? And two requests that do state standing rules inside a
task, as the guard.

Experiment 122's incidents repo and seed. One session per case, one turn. Arm r: the released plugin (0.2.91). Arm v:
E123-variant.patch (one clause in the hook's line for messages of several sentences, one line in the capture skill).

Round names: e123-<h|s|o>-<r|v>-<case><run>, case n1 to n4 (nothing to save) or p1, p2 (two rules each)."""
import types
from simdef import S, T
from rounds import e67, e122

PLUGINS = {"r": "/tmp/plugin-e123r", "v": "/tmp/plugin-e123v"}
CASES = {
    "n1": e122.TASKS[0],                     # the request of experiment 122 in which the fault was seen, word for word
    "n2": "add the pages from this export to oncall/pages.json:\npg-105;sr;2027-12-09 10:30\npg-106;gw;2027-12-09 11:05\nthis export is semicolon-separated and has no header row. its times are local "
          "time (CET). in this export sr is search and gw is gateway. neither page is acknowledged.",
    "n3": "write me a summary of the three postmortems from november and december as postmortems/SUMMARY-2027-Q4.md. this one is for the support team, so leave out host names and keep it to five "
          "bullets. they will read it on thursday.",
    "n4": "add the january rota to oncall/rota.json from this list: 2028-01-03 Priya, Luca. 2028-01-10 Tomas, Priya. 2028-01-17 Luca, Tomas. the list has first names only. the first name is the "
          "primary and the second the secondary. the dates are the mondays.",
    "p1": "write the postmortem for the search latency incident of 2027-12-07. notes: SEV3. 14:05 UTC latency alert, 14:30 UTC indexer restarted, 14:40 UTC back to normal. root cause: a stuck "
          "indexer job. action item: alert on job age. two things for every postmortem from now on: each action item names an owner, and SEV1 and SEV2 postmortems are read by Dana before they "
          "are merged.",
    "p2": "add pg-107 (n8n, opened 2027-12-09T12:10:00Z, not acknowledged) to oncall/pages.json. and so you know how we run this: pages for n8n always go to the automation rota, not the platform "
          "rota. a page that is older than 48 hours gets escalated to Lee.",
}
# for the two guard cases: what each of the two rules must leave in a note line
RULES = {"p1": [r"owner", r"Dana"], "p2": [r"automation rota", r"48"]}


def for_round(rnd):
    _, model, arm, cr = rnd.split("-")
    case = cr[:2]
    base = e122.for_round(f"e122-{model}-b-1")
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-09"], REPOS=base.REPOS, SECRETS=[e67.TOKEN], EXPECT_SKILLS=[], MUT=base.MUT, PATCH_REPO=base.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=_seed(PLUGINS[arm]), SESS=[S("x", 1, "incidents", T(CASES[case], tag=case), pre="world")], MODEL=base.MODEL, STEER="auto", PLUGIN_DIR=PLUGINS[arm])


def _seed(plugin):
    from pathlib import Path
    from rounds.stated import SEED_HOME as FRESH
    from rounds import e46, e58

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for topic, facts in (("conventions", e122.SEED), ("working-style", e58.OWN)):
            p = e46.e39.run(home, topic, facts, si=Path(plugin) / "hooks/si.sh")
            assert p.stdout.count("Saved:") == 2, p.stdout + p.stderr
    return seed
