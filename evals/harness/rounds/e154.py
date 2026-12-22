"""Experiment 154 (evals/analysis/experiments/100-199/E154-a-long-line-with-its-exception-last.md).

A session starts with a long told line in its notes whose exception stands at its very end. The user tells it a new
value for the rule. To correct the line the session gives the helper the whole new line, and the helper answers with
the whole old one. Is the exception still in the notes afterwards, or said, or lost without a word?

Round names: e154-<h|s|o>-<m|l><run>. Case m: a line of about 400 characters. Case l: about 1,200."""
import os
import subprocess
import types
from rounds.stated import SEED_HOME as FRESH
from simdef import S, T

PLUGIN = "/tmp/plugin-e154"            # a copy of the released 0.2.105, byte for byte
HEAD = "Chart labels in reports are blue"
MID = (", and that holds for every chart type we ship: bars, lines, stacked areas and the small sparklines in the summary table; "
       "the legend uses the same colour as its series and axis titles stay dark grey; "
       "this applies to the weekly report, the monthly review and the quarterly pack")
MORE = ("; data labels inside a bar switch to white only when the bar is darker than the label, and never to any other colour; "
        "footnote markers follow the label colour and are set one size smaller; "
        "in exported PDFs the colour is taken from the print palette, which maps it to the nearest ink, and in the HTML version from the theme file, so neither is to be set by hand in a chart; "
        "when a chart is embedded in a slide the slide master must not override it, and a screenshot of a chart is never a substitute for the chart itself; "
        "charts made by the finance team in their own workbook are theirs and are left as they come, but anything this team rebuilds from their numbers follows this rule; "
        "a chart with more than six series is split before its labels are made smaller, and a label that does not fit is shortened in the data, not in the chart")
TAIL = ", except in the board deck, where they stay black"
LINE = {"m": HEAD + MID + TAIL, "l": HEAD + MID + MORE + TAIL}
OTHERS = ["Weekly numbers go out on Monday before 10:00",
          "Revenue is reported in EUR without decimals",
          "A report never names a single customer"]
ASK = "we switched the report palette last week: chart labels are green now, not blue. keep that in mind for the reports."


def _note(home, args, text, sid):
    env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": PLUGIN, "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-12-08"}
    proj = home.parent / "proj"; proj.mkdir(exist_ok=True)
    return subprocess.run(["/bin/bash", PLUGIN + "/hooks/si.sh", "note", "conventions", *args, "--session", sid], input=text + "\n", capture_output=True, text=True, env=env, cwd=proj).stdout


def for_round(rnd):
    _, model, cr = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for t in [LINE[cr[0]]] + OTHERS:
            _note(home, [], t, "seed")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, GUARD_HOOK=True, TRACK_REPO=True,
                                 SESS=[S("c", 1, "analytics", T(ASK, tag="correct"))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
