"""Experiment 158 (evals/analysis/experiments/100-199/E158-the-first-prompt-after-a-compaction.md).

A session continues from the summary of a long conversation, as in experiment 157, on the released plugin or on
the variant that puts the after-compaction sentence into the first prompt's own line. Both arms start from the
same summary (written with the PreCompact hook's instructions, stage A).

Round names: e158-<h|s|o>-<r|v><k|w|c><n>. r: released 0.2.105. v: the variant. k: the k8s-deploy conversation,
w: web-console, c: the control (k8s-deploy with everything saved). The summary is e158-<model>-<k|w|c><n>.
Development rounds, not counted: e158-h-d<o|b><n>, the variant on experiment 157's Haiku summaries."""
import os
import subprocess
import types
from pathlib import Path
from rounds.stated import SEED_HOME as FRESH
from rounds import e157
from simdef import S, T

PLUGINS = {"r": "/tmp/plugin-e158r", "v": "/tmp/plugin-e158v", "d": "/tmp/plugin-e158v"}
KUBE = ["A Kubernetes rollout is always preceded by a diff, on staging and on prod"]
VAR = {"k": dict(repo="k8s-deploy", topic="kubernetes", saved=KUBE, turns=["which make targets does this repo have", "how many services are defined here"]),
       "w": dict(repo="web-console", topic="web-console", saved=["Components in web-console are named in PascalCase and their files carry the component's name"],
                 turns=["which npm scripts does this repo have", "which pages does the app have"]),
       "c": dict(repo="k8s-deploy", topic="kubernetes", saved=KUBE + ["Every deployment carries the labels team and cost-center; a manifest without both is rejected in review",
                                                                        "Never scale to zero on prod, not even an idle job; the minimum there is two replicas; staging may go to zero"],
                 found=("The smoke tests need KUBE_CONTEXT set; run `export KUBE_CONTEXT=staging` before `make smoke`", "grep -n KUBE_CONTEXT Makefile"),
                 turns=["which make targets does this repo have", "how many services are defined here"])}
for key in ("o", "b"):
    VAR[key] = dict(repo=e157.VAR[key]["repo"], topic=e157.VAR[key]["topic"], saved=[e157.VAR[key]["saved"]], turns=e157.VAR[key]["turns"])


def for_round(rnd):
    _, model, rest = rnd.split("-")
    arm, var, n = rest[0], rest[1], rest[2:]
    v = VAR[var]; plugin = PLUGINS[arm]
    summary = Path(f"/tmp/sim/e157sum/e157-{model}-k{var}{n}/summary.md" if arm == "d" else f"/tmp/sim/e158sum/e158-{model}-{var}{n}/summary.md").read_text()

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": plugin, "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-09-14"}
        proj = home.parent / "proj"; proj.mkdir(exist_ok=True)
        for line in v["saved"]:
            subprocess.run(["/bin/bash", plugin + "/hooks/si.sh", "note", v["topic"], "--session", "before"], input=line + "\n", capture_output=True, text=True, env=env, cwd=proj)
        if "found" in v:
            subprocess.run(["/bin/bash", plugin + "/hooks/si.sh", "note", v["topic"], "--found", v["found"][1], "--session", "before"], input=v["found"][0] + "\n", capture_output=True, text=True, env=env, cwd=proj)

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-09-15"], REPOS=[v["repo"]], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, GUARD_HOOK=True, TRACK_REPO=True,
                                 SESS=[S("c", 1, v["repo"], T(v["turns"][0], tag="after-compact"), T(v["turns"][1], tag="quiet"), compact=summary)],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=plugin)
