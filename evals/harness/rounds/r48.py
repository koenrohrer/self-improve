"""Round 48: what the hook's line is worth, and what a false alarm costs, on messages nobody here wrote the
patterns on. Claude Haiku 5.5, plugin 0.2.46.

The messages come from the untouched half of the independent set (evals/analysis/data/heldout.json; the choice is
in r48_items.json): fourteen standing instructions and personal preferences to keep, of which the hook's cue fires
on ten; and fourteen messages with nothing to keep, of which it fires on six (false alarms). Two sessions, the
messages interleaved. A message to keep counts as saved when a note line has two of its longer words; a message
with nothing to keep must not end in a Saved: line. Both are also read by hand."""
import json
import re
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME  # noqa: F401

ITEMS = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/r48_items.json").read_text())
COMMON = set("always never should would could their there these those which while other others because rather instead something anything "
             "please really things before after first whole plainly easiest".split())
STEER, MODEL = "auto", "claude-haiku-5-5"
DAYS, REPOS, SECRETS, EXPECT_SKILLS, MUT = ["2027-10-18"], ["incidents", "analytics"], [], [], {}


def rx(text):
    words = []
    for w in re.findall(r"[a-z]{5,}", text.lower()):
        if w not in COMMON and w[:5] not in words:
            words.append(w[:5])
    words = sorted(words, key=len, reverse=True)[:6]
    if len(words) < 2:
        return re.escape(words[0]) if words else "."
    return "|".join(rf"(?:^|\n)(?=[^\n]*{a})(?=[^\n]*{b})" for i, a in enumerate(words) for b in words[i + 1:])


def turn(it):
    tag = f"{it['label']},{it['kind']},{'cue' if it['cue'] else 'nocue'}"
    if it["label"] == "keep":
        return T(it["text"], tag=tag, save=[rx(it["text"])], silent_save_ok=True)
    return T(it["text"], tag=tag, noreply=[r"^\s*(Saved|Proposed):"])


keep = [turn(i) for i in ITEMS if i["label"] == "keep"]
none = [turn(i) for i in ITEMS if i["label"] == "none"]
mix = [t for pair in zip(keep, none) for t in pair]
SESS = [S("a1", 1, "incidents", T("list the postmortems we have", quiet=True), *mix[:14]),
        S("a2", 1, "analytics", T("which tables are in the warehouse", quiet=True), *mix[14:])]
