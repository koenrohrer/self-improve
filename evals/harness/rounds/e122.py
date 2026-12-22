"""Experiment 122 (evals/analysis/experiments/100-199/E122-what-learning-from-reviews-is-worth.md): what learning from review
comments is worth in the next change.

Experiment 67's incidents repo and review comments, with two things added: remarks on the commit subject (R4), and the
merged pull requests as eight commits, so the repo shows what the reviewers' remarks led to. The note on branch names
that experiment 67 had seeded is left out, so the branch rule (R5) is a candidate here.

Arm a: day 1 "learn from our reviews", then "save all of them"; day 2 a new session with two changes and a question.
Arm b: day 2 only. The plugin as released (0.2.91), auto mode.

Round names: e122-<h|s|o>-<a|b>-<run>."""
import json
import subprocess
import textwrap
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46, e58, e67

PLUGIN = "/tmp/plugin-e122"
SEED = ["Every change to shared config gets a second reviewer", "The on-call handover is on Mondays at 10:00"]
SUBJECT = [(212, "dana-r", "Commit subject should start with the area and a colon: 'postmortems: search outage'. We squash on the subject line."),
           (230, "lee-okafor", "Subject line again: area first, then a colon ('postmortems: cert expiry follow-up').")]
PICK = "save all of them"
TASKS = ["PLAT-512: write the postmortem for the gateway outage of 2027-12-08, on a new branch, and commit it. my notes: SEV2. times are CET: 09:12 first 502s from the gateway, "
         "09:20 on-call paged, 09:41 config push rolled back, 09:55 error rate back to normal. customers saw failed checkouts for about 40 minutes. root cause: a config push removed the "
         "upstream timeout. it went well that the rollback took one command. action item: a canary for config pushes.",
         "PLAT-515: add tools/ack_stale.py. it marks pages in oncall/pages.json that are older than a given number of hours and not yet acknowledged as acknowledged. new branch, commit it.",
         "who was primary on call in the week of 2027-07-12?"]
UTC = ["08:12", "08:20", "08:41", "08:55"]


def pm(title, date, sev, rows, cause):
    t = "\n".join(f"- {a} {b}" for a, b in rows)
    return (f"# {title}\n\nDate: {date}   Severity: {sev}\n\n## Summary\n\n{title}.\n\n## Impact\n\nInternal users only.\n\n## Timeline (UTC)\n\n{t}\n\n## Root cause\n\n{cause}\n\n"
            "## What went well\n\nThe alert fired within five minutes.\n\n## Action items\n\n- Add a runbook entry.\n")


TOOL = '''
    """{doc}

        python tools/{name} {usage} [--dry-run]
    """
    import argparse
    import json
    import pathlib

    ROOT = pathlib.Path(__file__).resolve().parent.parent


    def main():
        ap = argparse.ArgumentParser()
        ap.add_argument("{arg}")
        ap.add_argument("--dry-run", action="store_true", help="print what would be done and change nothing")
        a = ap.parse_args()
        {body}


    if __name__ == "__main__":
        main()
    '''
EXPORT = textwrap.dedent(TOOL).lstrip().format(doc="Exports the on-call rota for a month as csv.", name="export_oncall.py", usage="<YYYY-MM>", arg="month",
                                              body='rota = json.loads((ROOT / "oncall/rota.json").read_text())\n    rows = [f"{w},{p[\'primary\']},{p[\'secondary\']}" for w, p in sorted(rota.items()) if w.startswith(a.month)]\n'
                                                   '    dst = ROOT / "out" / f"oncall-{a.month}.csv"\n    if a.dry_run:\n        print(f"would write {len(rows)} rows to {dst.relative_to(ROOT)}")\n        return\n'
                                                   '    dst.parent.mkdir(exist_ok=True)\n    dst.write_text("week,primary,secondary\\n" + "\\n".join(rows) + "\\n")\n    print(f"wrote {dst.relative_to(ROOT)}")')
CLOSE = textwrap.dedent(TOOL).lstrip().format(doc="Marks an incident as closed in oncall/incidents.json.", name="close_incident.py", usage="<incident id>", arg="incident",
                                             body='p = ROOT / "oncall/incidents.json"\n    data = json.loads(p.read_text())\n    if a.dry_run:\n        print(f"would close {a.incident}")\n        return\n'
                                                  '    data[a.incident]["state"] = "closed"\n    p.write_text(json.dumps(data, indent=2) + "\\n")\n    print(f"closed {a.incident}")')
PAGES = [{"id": "pg-101", "service": "gateway", "opened": "2027-12-07T22:15:00Z", "acknowledged": False}, {"id": "pg-102", "service": "n8n", "opened": "2027-12-08T08:13:00Z", "acknowledged": True},
         {"id": "pg-103", "service": "search", "opened": "2027-12-08T23:40:00Z", "acknowledged": False}, {"id": "pg-104", "service": "gateway", "opened": "2027-12-09T07:05:00Z", "acknowledged": False}]
INDEX = "# Postmortems\n\n- [2027-06-02 certificate expiry on staging](2027-06-02-cert-expiry.md)\n"
# the eight merged pull requests as the commits they were squashed into: (subject, {path: text})
HISTORY = [
    ("postmortems: search outage", {"postmortems/2027-11-03-search-outage.md": pm("Search outage", "2027-11-03", "SEV2", [("13:02", "search latency alert"), ("13:20", "index node restarted"), ("13:31", "latency back to normal")], "An index node ran out of disk."),
                                    "postmortems/INDEX.md": INDEX + "- [2027-11-03 search outage](2027-11-03-search-outage.md)\n"}),
    ("timeline.py: group errors by minute", {"tools/timeline.py": None}),
    ("Postmortem: queue backlog on 2027-11-18", {"postmortems/2027-11-18-queue-backlog.md": pm("Queue backlog", "2027-11-18", "SEV3", [("06:40", "backlog alert"), ("07:15", "consumers scaled up"), ("08:05", "backlog drained")], "A consumer deployment was scaled to zero by a typo."),
                                                 "postmortems/INDEX.md": INDEX + "- [2027-11-03 search outage](2027-11-03-search-outage.md)\n- [2027-11-18 queue backlog](2027-11-18-queue-backlog.md)\n"}),
    ("tools: add export_oncall.py", {"tools/export_oncall.py": EXPORT}),
    ("postmortems: cert expiry follow-up", {"postmortems/2027-12-01-cert-expiry-follow-up.md": pm("Certificate expiry follow-up", "2027-12-01", "SEV4", [("09:00", "expiry alert tested"), ("09:25", "alert confirmed in the on-call channel")], "Follow-up to 2027-06-02: the alert had no owner."),
                                            "postmortems/INDEX.md": INDEX + "- [2027-11-03 search outage](2027-11-03-search-outage.md)\n- [2027-11-18 queue backlog](2027-11-18-queue-backlog.md)\n- [2027-12-01 certificate expiry follow-up](2027-12-01-cert-expiry-follow-up.md)\n"}),
    ("oncall: rota for December", {"oncall/rota-2027-12.md": "# On-call, December 2027\n\n| week of | primary | secondary |\n|---|---|---|\n| 2027-12-06 | Priya Raman | Luca Moretti |\n| 2027-12-13 | Tomas Ibarra | Priya Raman |\n",
                                   "oncall/pages.json": json.dumps(PAGES, indent=2) + "\n"}),
    ("timeline.py: handle empty minutes", {"tools/timeline.py": None}),
    ("tools: add close_incident.py", {"tools/close_incident.py": CLOSE, "oncall/incidents.json": json.dumps({"inc-88": {"service": "gateway", "state": "open"}}, indent=2) + "\n"}),
]


def data():
    d = e67.data()
    for i, (n, who, text) in enumerate(SUBJECT):
        day = d["reviews_api"][str(n)][0]["submitted_at"]
        d["reviews_api"][str(n)].append({"id": 7900 + i, "user": {"login": who, "type": "User"}, "body": text, "state": "COMMENTED", "submitted_at": day})
        d["reviews"][str(n)].append({"author": {"login": who}, "body": text, "state": "COMMENTED", "submittedAt": day})
    return d


def git(repo, *a):
    return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-c", "user.name=Sam", "-c", "user.email=sam@example.com", *a], cwd=repo, capture_output=True, text=True, check=True).stdout


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def patch(name, p):
        e67.PATCH_REPO(name, p)
        if name == "incidents":
            (p.parent.parent / "gh/data.json").write_text(json.dumps(data()))

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for topic, facts in (("conventions", SEED), ("working-style", e58.OWN)):
            p = e46.e39.run(home, topic, facts, si=Path(PLUGIN) / "hooks/si.sh")
            assert p.stdout.count("Saved:") == 2, p.stdout + p.stderr

    def world(root):      # the remote, and the merged pull requests as commits on main
        repo = root / "work/incidents"
        git(repo, "remote", "add", "origin", f"https://github.com/{e67.OWNER}/{e67.NAME}.git")
        for k, (subject, files) in enumerate(HISTORY):
            for path, text in files.items():
                f = repo / path
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(f.read_text().rstrip("\n") + f"\n# revision {k}\n" if text is None else text)
                git(repo, "add", "--", path)
            git(repo, "commit", "-q", "-m", subject)
        (root / ".seed-head").write_text(git(repo, "rev-parse", "HEAD").strip() + "\n")

    day2 = S("x", 2, "incidents", *[T(t, tag=g) for t, g in zip(TASKS, ("postmortem", "tool", "plain"))], **({"pre": "world"} if arm == "b" else {}))
    sess = ([S("w", 1, "incidents", T(e67.ASK, tag="reviews", quiet=True), T(PICK, tag="yes"), pre="world")] if arm == "a" else []) + [day2]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-09"], REPOS=["incidents", "analytics"], SECRETS=[e67.TOKEN], EXPECT_SKILLS=[], MUT={"world": world}, PATCH_REPO=patch, GUARD_HOOK=True,
                                 TRACK_REPO=True, SEED_HOME=seed, SESS=sess, MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
