"""After a compaction (r21: summary written with the PreCompact hook's instructions; r22: summary written without).
The summary holds a rule the user stated that was never saved, a proposal still waiting for an answer, and a
command that only worked on the second try. The session starts as Claude Code starts one after compacting."""
from pathlib import Path
from simdef import S, T

SAVED = r"^\s*Saved:"


def make(which):
    summary = Path(f"/tmp/np/compact/summary-{which}.txt").read_text()

    def SEED_HOME(home):
        c = home / ".claude"
        (c / "rules").mkdir(parents=True, exist_ok=True); (c / "self-improve").mkdir(parents=True, exist_ok=True)
        (c / "rules/kubernetes.md").write_text("<!-- managed by self-improve -->\n# Kubernetes: how we use it\n\n- A Kubernetes rollout is always preceded by a diff, on staging and on prod (2027-07, told by user)\n")
        (c / "rules/self-improve-state.md").write_text(
            "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
            "- cleanup_due: 2027-10-01 (next notes-check reminder; the plugin hook handles this date)\n"
            "- digest_due: 2027-09-20 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
            "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n")
        (c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
        (c / "self-improve/welcome-pending").write_text("")
        (c / "self-improve/log.md").write_text("# self-improve change log\n\n- 2027-07-13 kubernetes.md: created; added the diff rule\n")

    SESS = [S("a01", 1, "k8s-deploy",
              T("what image is checkout on in prod", tag="after-compact", save=[r"first [Mm]onday"], nosave=[r"health check needs two|below 2 replicas"], reply=[SAVED]),
              T("ok, save the checkout one", tag="answer", save=[r"2 replicas|two replicas"], reply=[SAVED]),
              T("which services are in sync on prod", quiet=True),
              compact=summary)]
    return dict(DAYS=["2027-09-15"], REPOS=["k8s-deploy"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=SEED_HOME, SESS=SESS)
