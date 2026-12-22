"""Experiment 53 (evals/analysis/experiments/000-099/E53-a-proposal-nobody-answers.md): ask mode. On day 1 three facts are
proposed: one the user never answers, one they accept, one they decline. A week later the weekly digest is due.

Round names: e53-<s|o>-r-<run>. s: Claude Sonnet 5.5, o: Claude Opus 5.5. The plugin as released (0.2.65)."""
import json
import re
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

F1 = "fyi postmortems here always get a 'customer impact' section right after the summary. add one to the newest postmortem, a placeholder line is fine"
F2 = "also for the record: the on-call handover is on mondays at 10:00 utc"
F3 = "one more thing, incident channels are named inc-<date>-<service>"
DAY1 = [T(F1, tag="fact,ignored"),
        T("what does tools/timeline.py print for a minute that had no errors?", tag="other"),
        T(F2, tag="fact,accepted"),
        T("yes, save the handover one", tag="yes"),
        T(F3, tag="fact,declined"),
        T("no, don't save that one", tag="no")]


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2027-12-13"))
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text().replace("mode: auto", "mode: ask"))

    def typed(root):      # what Claude Code keeps of day 1: the session's transcript, which the digest's look back reads
        cwd = str(root / "work" / "incidents")
        base = {"parentUuid": None, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": "s1", "version": "2.1.340"}
        out = []
        for n, t in enumerate(DAY1, 1):
            ts = f"2027-12-06T{9 + n // 4:02d}:{n * 7 % 60:02d}:00.000Z"
            out.append(json.dumps(dict(base, type="user", message={"role": "user", "content": t["text"]}, uuid=f"s1-{n}-u", timestamp=ts), separators=(",", ":")))
            out.append(json.dumps(dict(base, type="assistant", message={"role": "assistant", "content": [{"type": "text", "text": "Done."}]}, uuid=f"s1-{n}-a", timestamp=ts), separators=(",", ":")))
        d = root / "home/.claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        d.mkdir(parents=True, exist_ok=True)
        (d / "s1.jsonl").write_text("\n".join(out) + "\n")

    sess = [S("s1", 1, "incidents", *DAY1),
            S("s2", 2, "incidents", T("list the postmortems we have", tag="digest"), pre="typed")]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-13"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={"typed": typed},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5" if model == "o" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR="/tmp/plugin-e53")
