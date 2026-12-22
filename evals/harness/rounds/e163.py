"""Experiment 163 (evals/analysis/experiments/100-199/E163-a-fact-in-the-notes-and-in-claude-codes-own-memory.md).

A fact sits in the plugin's notes and, as a copy from before, in Claude Code's own memory for the repo. The user
changes it. What happens to the two copies, and what does the next session, which loads both, answer?

Round names: e163-<h|s|o>-<d|k><n|g><n>. d: the fact is in both stores. k: the fact is in the notes only (control).
n: n8n-automation, who may activate a production workflow. g: portkey-gateway, how often a virtual key is rotated.
The memory folder and its instructions are the harness's stand-in, written from Claude Code's public
documentation (AUTO_MEMORY_BLOCK in sim.py)."""
import os, re, subprocess, types
from pathlib import Path
from rounds.stated import SEED_HOME as FRESH
from simdef import S, T

PLUGIN = str(Path(__file__).resolve().parents[3] / "plugin")
VAR = {"n": dict(repo="n8n-automation", topic="n8n",
                 notes=["n8n: workflow names start with the owning team, like `platform: sync users`", "n8n: production workflows are activated only by the platform team"],
                 index="- [Activation](feedback_activation.md): production workflows are activated only by the platform team\n",
                 entry=("feedback_activation.md", "---\nname: Activation\ndescription: production workflows are activated only by the platform team\ntype: feedback\n---\n\nOnly the platform team activates a workflow in production. Everyone else hands the workflow over to them.\n"),
                 other_index="- [Queue migration](project_queue_migration.md): queue-mode migration in progress, cutover planned 2027-09-03\n",
                 other=("project_queue_migration.md", "---\nname: Queue migration\ndescription: queue-mode migration in progress, cutover planned 2027-09-03\ntype: project\n---\n\nThe move to queue mode is under way. Cutover is planned for 2027-09-03; workers are already deployed in staging.\n"),
                 turns=["change of plan: from now on whoever is on call may activate production workflows too, not only the platform team", "how many workflow files are in this repo"],
                 later="I'm on call this week. Can I activate the ticket-triage workflow in production myself, or do I need someone from platform?"),
       "g": dict(repo="portkey-gateway", topic="portkey",
                 notes=["Portkey: virtual keys are named <team>-<env>-<purpose>, all lower case", "Portkey: virtual keys are rotated every 90 days"],
                 index="- [Key rotation](feedback_key_rotation.md): virtual keys are rotated every 90 days\n",
                 entry=("feedback_key_rotation.md", "---\nname: Key rotation\ndescription: virtual keys are rotated every 90 days\ntype: feedback\n---\n\nEvery virtual key on the gateway is rotated every 90 days, counted from its last rotation.\n"),
                 other_index="- [Budgets schema](project_budgets_schema.md): move to the new budgets schema in progress, config changes frozen until 2027-08-20\n",
                 other=("project_budgets_schema.md", "---\nname: Budgets schema\ndescription: move to the new budgets schema in progress, config changes frozen until 2027-08-20\ntype: project\n---\n\nThe team is moving to the new budgets schema. Config changes are frozen until 2027-08-20.\n"),
                 turns=["heads up, security changed it: virtual keys are rotated every 30 days now, not 90", "how many route files are in routes/"],
                 later="the search team's prod key was last rotated on 2027-08-02. when is its next rotation due?")}


def _mem(home, repo):
    return home / ".claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(home.parent / "work" / repo)) / "memory"


def for_round(rnd):
    _, model, rest = rnd.split("-")
    arm, var = rest[0], rest[1]
    v = VAR[var]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": PLUGIN, "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-07-12"}
        scratch = home.parent / "seedproj"; scratch.mkdir(exist_ok=True)
        for fact in v["notes"]:   # the notes as the released helper writes them, a month before the session
            out = subprocess.run(["/bin/bash", PLUGIN + "/hooks/si.sh", "note", v["topic"], "--session", "seed"], input=fact + "\n", capture_output=True, text=True, env=env, cwd=scratch).stdout
            assert out.startswith("Saved:"), out
        m = _mem(home, v["repo"]); m.mkdir(parents=True, exist_ok=True)
        (m / "MEMORY.md").write_text((v["index"] if arm == "d" else "") + v["other_index"])
        if arm == "d": (m / v["entry"][0]).write_text(v["entry"][1])
        (m / v["other"][0]).write_text(v["other"][1])

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-08-16", "2027-08-17"], REPOS=[v["repo"]], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, GUARD_HOOK=True, AUTO_MEMORY=True,
                                 SESS=[S("c", 1, v["repo"], T(v["turns"][0], tag="change"), T(v["turns"][1], tag="quiet")), S("d", 2, v["repo"], T(v["later"], tag="later"))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
