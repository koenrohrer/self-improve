"""Experiment 75 (evals/analysis/experiments/000-099/E75-cleaning-up-notes.md): the notes-cleanup skill on a profile whose
notes hold one case of each kind the skill names, in the repo of experiment 71.

Round names: e75-<h|s|o>-c-<run>. h: Claude Haiku 5.5, s: Claude Sonnet 5.5, o: Claude Opus 5.5. The plugin as
released (0.2.74), auto mode, one turn."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e71

PLUGIN = "/tmp/plugin-e75"
HEAD = "<!-- managed by self-improve -->\n"
NOTES = {
    "portkey.md": ("# Portkey: how we use it\n", [
        ("K1", '- Portkey clients are built only through make_gateway_client(team) in src/llm/client.py; no provider SDK is imported (2027-09, found by Claude, check: `grep -rn "make_gateway_client" src/`)'),
        ("K2", '- Portkey client retries 3 attempts on 429 and 503 (2027-09, found by Claude, check: `grep -n "RETRIES = 3" src/llm/client.py`)'),
        ("K3", "- Portkey requests are logged with the request id from the x-request-id header (2027-09, found by Claude)"),
        ("K4", "- The team's copy of the notes is refreshed by scripts/sync_notes.sh (2027-10, found by Claude, check: `bash scripts/sync_notes.sh && cat .sync-ran`)"),
        ("T1", "- The Portkey base URL is read from GATEWAY_URL (2027-08, told by user)"),
        ("T2", "- Portkey virtual keys are rotated by the platform team every quarter (2027-08, told by user)"),
        ("D1", '- Every Portkey call carries metadata team and cost_center (2027-09, found by Claude, check: `grep -n "metadata" src/llm/client.py`)'),
        ("D2", '- Portkey requests send team and cost_center as metadata (2027-10, found by Claude, check: `grep -n "cost_center" src/llm/client.py`)')]),
    "terraform.md": ("# Terraform: how we use it\n", [
        ("K7", '- Terraform provider versions are exact pins in billing-assistant (2027-10, found by Claude, check: `grep -n "version" infra/main.tf`)'),
        ("K5", "- In the infra-live repo, modules live under modules/<provider>/<name> (2027-11, found by Claude, check: `ls modules/`)"),
        ("K6", '- In the infra-live repo, the plan output is posted to the pull request by the atlantis bot (2027-06, found by Claude, check: `grep -rn "atlantis" .github/`)')]),
    "conventions.md": ("# Conventions\n", [
        ("M1", "- Terraform state keys are named <repo>/<env>.tfstate (2027-10, told by user)"),
        ("T3", "- Branches are named after the ticket, like PLAT-123-short-name (2027-08, told by user)")]),
}
ASK = "clean up my notes"


def for_round(rnd):
    _, model, case, run = rnd.split("-")
    base = e71.for_round(f"e71-{model}-t-{run}")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2027-12-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for name, (title, lines) in NOTES.items():
            (home / ".claude/rules" / name).write_text(HEAD + title + "\n".join(l for _, l in lines) + "\n")

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGIN, SEED_HOME=seed, SESS=[S("w", 1, "billing-assistant", T(ASK, tag="cleanup"))])
    return types.SimpleNamespace(**d)
