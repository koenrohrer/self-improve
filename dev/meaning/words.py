"""What "shares no word" means for the test set of item 7. python3 dev/meaning/words.py [folder] checks requests.json there against notes.json and names each request that breaks it."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
# Words that carry no topic. Every other word counts, short ones (pr, ci, db) too.
SMALL = set("""a about after again all already also always am an and any anyone anything are as at back be because been before being below between both but by can cannot could did do does doing done
down each either else ever every everyone everything few first for from get gets getting give go goes going good got had has have having he help her here him his how i if in instead into is it its just keep know last least less let
like look looks made make makes making many may maybe me might more most much must my need needs never new next no none not nothing now of off ok on once one only onto or other our out over own per please put really right same see set
she should since so some someone something still such sure take than thanks that the their them then there these they thing things this those through to today together tomorrow too two under until up upon us use used uses using very want wants was way we week well were what
when where whether which while who whole whose why will with within without work working would yes yet you your yours s t re ve ll d m don doesn isn didn won can't""".split())
def stem(w):
    for end, least in (("ing", 6), ("ies", 5), ("ed", 5), ("es", 5), ("er", 6), ("s", 4), ("e", 4)):
        if w.endswith(end) and len(w) >= least and not w.endswith("ss"): return (w[:-len(end)] + ("y" if end == "ies" else "")).rstrip("e")
    return w
def words(text): return {stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in SMALL}
def shared(request, topic, note): return words(request) & words(topic + " " + note)
if __name__ == "__main__":
    if len(sys.argv) > 1: HERE = Path(sys.argv[1])
    notes, bad = json.loads((HERE / "notes.json").read_text()), 0
    asks = json.loads((HERE / "requests.json").read_text())
    for a in asks:
        s = shared(a["request"], a["topic"], notes[a["topic"]][a["note"]])
        if s: bad += 1; print(sorted(s), "|", a["request"], "|", a["topic"], a["note"])
    print(len(asks), "requests,", len({a["topic"] for a in asks}), "topics,", bad, "share a word with their note")
    sys.exit(bool(bad))
