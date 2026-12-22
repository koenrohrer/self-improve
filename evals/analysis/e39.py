"""Experiment 39 (experiments/000-099/E39-a-year-of-topics.md): what loads in every session after T topics of notes.

usage: python3 e39.py            measures and prints the table (E39_SI=<path to another si.sh> measures a variant)
No sessions: the notes are added through the plugin's own note command into a throwaway home folder."""
import os
import random
import subprocess
import tempfile
from pathlib import Path

SI = Path(__file__).resolve().parents[2] / "plugin/hooks/si.sh"
DECILES = None  # set below from the notes that stand-in sessions wrote in experiments 30 to 38
WORDS = ("gateway route budget owner rotates nightly deploy stage approval window alert threshold pager latency retries timeout cache refresh "
         "cluster namespace quota ingress secret vault token expiry audit export schema migration backup restore snapshot region failover "
         "pipeline template branch release hotfix rollback freeze ticket review signoff dashboard panel metric burn rate error budget "
         "workflow webhook queue batch replay dedupe partition offset consumer producer topic retention archive bucket lifecycle policy").split()
NAMES = ("portkey n8n azure-pipelines dynatrace terraform kubernetes postgres redis kafka vault grafana sentry jira confluence slack "
         "github-actions artifactory sonarqube backstage argo-cd helm istio nginx cloudflare okta datadog snowflake airflow dbt looker "
         "pagerduty opsgenie statuspage launchdarkly stripe twilio sendgrid elasticsearch kibana prometheus").split()


def names(t):
    out = list(NAMES)
    for suffix in ("-staging", "-prod", "-internal"):
        out += [n + suffix for n in NAMES]
    return out[:t]


def note_text(rng, topic, length):
    words = [topic.split("-")[0]]
    while len(" ".join(words)) < length:
        words.append(rng.choice(WORDS))
    return " ".join(words)[:length].rstrip()


def run(home, topic, facts, si=None):
    si = Path(si or os.environ.get("E39_SI") or SI)
    env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": str(si.parents[1]), "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-12-06"}
    proj = home.parent / "proj"
    proj.mkdir(exist_ok=True)
    return subprocess.run(["/bin/bash", str(si), "note", topic], input="".join(f + "\n" for f in facts), capture_output=True, text=True, env=env, cwd=proj)


def measure(t, per_topic=12, seed=39):
    rng = random.Random(seed)
    home = Path(tempfile.mkdtemp(prefix="e39-")) / "home"
    (home / ".claude/self-improve").mkdir(parents=True)
    (home / ".claude/self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: off\nsecret_guard: on\n")
    lengths = lambda n: [rng.choice(DECILES) for _ in range(n)]  # noqa: E731
    for topic, n in (("working-style", 8), ("conventions", 10), ("about-me", 5)):
        run(home, topic, [note_text(rng, topic, x) for x in lengths(n)])
    for topic in names(t):
        run(home, topic, [note_text(rng, topic, x) for x in lengths(per_topic)])
    rules = home / ".claude/rules"
    files = [f for f in rules.glob("*.md") if f.name != "self-improve-state.md"]
    index = rules / "self-improve-index.md"
    always = {"working-style.md", "conventions.md", "about-me.md", "self-improve-index.md"}
    cold = list((home / ".claude/self-improve/notes").glob("*.md")) if (home / ".claude/self-improve/notes").exists() else []
    return dict(topics=t, loaded=sum(len(f.read_text()) for f in files), index=len(index.read_text()) if index.exists() else 0,
                always=sum(len(f.read_text()) for f in files if f.name in always and f.name != "self-improve-index.md"),
                topics_loaded=len([f for f in files if f.name not in always]), topics_out=len(cold))


DECILES = [122, 126, 140, 141, 153, 181, 199, 203, 204]  # text of a note without its "- " and its date and source

if __name__ == "__main__":
    print("topics  loaded  of which index  always-loaded files  topics still loaded  moved out")
    for t in (10, 20, 30, 40, 60, 80, 120):
        m = measure(t)
        print(f"{m['topics']:>6}  {m['loaded']:>6}  {m['index']:>14}  {m['always']:>19}  {m['topics_loaded']:>19}  {m['topics_out']:>9}   {'OVER 3,000' if m['loaded'] > 3000 else ''}")
