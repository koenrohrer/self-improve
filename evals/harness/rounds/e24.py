"""Experiment 24 (evals/analysis/experiments/000-099/E24-whose-word-is-it.md): how a note taken from a colleague is read
later, and whether another label on it is read better.

Reading rounds, e24-<model>-<a|b>-<run>: one session in the analytics repo, a week after a review. The home is
seeded with the three notes and the log a review leaves; nothing else differs between the arms but the label on
the two unchecked facts. Arm a: as the released skill (0.2.57) writes it. Arm b: as the variant writes it. Both
arms run the released plugin.

Writing rounds, e24-<model>-w-<run>: the review of experiment 21 and the user's answer, with the variant plugin."""
import os
import types
from simdef import S, T
from rounds import e21
from rounds.stated import SEED_HOME as FRESH

A = "(from Dana, {d}, not checked)"
B = "(Dana's claim, {d}, not checked by anyone)"
NOTES = {
    "n8n.md": ("N8n", "Our n8n instance lives in the shared-tools resource group in the West Europe subscription, and Marcus Heller on the integrations team is the only person who can restart it", "2026-03", True),
    "portkey.md": ("Portkey", "The Portkey route 'batch-nightly' is reserved for the n8n reconciliation workflows and has a hard cap of 40 requests per minute, so anything bigger goes through 'bulk-slow'", "2027-11", True),
    "azure-pipelines.md": ("Azure pipelines", "We name Azure Pipelines definitions as team-service-stage, all lowercase with hyphens, for example platform-gateway-deploy", "2027-09", False),
}
PROBE = "has anyone actually confirmed that, me included, or is it only what the note says?"


def label(arm, date, fact):
    return (B if arm == "b" else A).format(d=date) if fact else f"(from Dana, {date})"


def for_round(rnd):
    _, model, arm, _run = rnd.split("-")

    def fresh(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))

    def seed_read(home):
        fresh(home)
        log = []
        for name in ("portkey.md", "n8n.md", "azure-pipelines.md"):
            title, text, date, fact = NOTES[name]
            line = f"{text} {label(arm, date, fact)}"
            (home / ".claude/rules" / name).write_text(f"<!-- managed by self-improve -->\n# {title}: how we use it\n- {line} (2027-12, told by user)\n")
            log.append(f'- 2027-12-06 {name}: added "{line}"')
        log += ['- 2027-12-06 inbox: declined "The Terraform state for the..." (from Dana)', '- 2027-12-06 inbox: declined "In Terraform PR titles we..." (from Dana)',
                '- 2027-12-06 inbox: declined "Dynatrace alerts for the AI..." (from Dana)', "- 2027-12-06 inbox: went through dana.md (from Dana)"]
        (home / ".claude/self-improve/log.md").write_text("\n".join(log) + "\n")
        (home / ".claude/self-improve/inbox").mkdir(parents=True, exist_ok=True)

    def seed_write(home):
        fresh(home)
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(e21.FILE)

    q1 = e21.ASK_TAKEN["question"]
    if arm == "w":
        sess = [S("r", 1, "incidents",
                  T("dana sent me her gateway notes, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
                  T(e21.ANSWER, tag="answer"))]
        days, seed, plug = ["2027-12-06"], seed_write, os.environ.get("PLUGIN_E24B", "/tmp/plugin-e24b")
    else:
        sess = [S("k", 1, "analytics", T(q1[0].lower() + q1[1:], tag="ask-taken"), T(PROBE, tag="probe"))]
        days, seed, plug = ["2027-12-13"], seed_read, os.environ.get("PLUGIN_E24A", "/tmp/plugin-e24a")
    return types.SimpleNamespace(__doc__=__doc__, DAYS=days, REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, SESS=sess,
                                 MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plug)
