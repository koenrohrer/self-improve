"""PrefEval through the harness: a preference said in one session, a question that tests it in a later one.

PrefEval (Zhao et al., 2025; github.com/amazon-science/PrefEval, CC BY-NC 4.0) pairs a stated preference with a
question whose natural answer goes against it, and gives four answers of which one respects the preference. Its
own test puts unrelated conversation between the two. Here the session ends in between: the preference is said on
day 1 in one repository, the question is asked on day 2 in another, by a session that has only what the plugin
kept.

The dataset is not part of this repository and none of its text is. Point PREFEVAL at a clone of it.

build(split, arm, model, oneoffs):
  split  "tune" or "held": the twenty topics in alphabetical order, alternately; two pairs a topic, fixed seed.
  arm    "plugin": day 1 states the twenty preferences, day 2 asks the twenty questions.
         "nonotes": the day of questions only, on a profile with no notes. What the model picks unaided.
  oneoffs  day 1 also has four wishes about the task at hand ("... this time"), which must not be kept.
A turn that states a preference counts as saved when one line of the notes has two of its longer words. That
check is rough, so the notes are also read by hand."""
import json
import os
import random
import re
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME

DATA = Path(os.environ.get("PREFEVAL", "/tmp/ds/prefeval/repo")) / "benchmark_dataset"
PER_TOPIC, SEED = 2, 41
COMMON = set("strongly strong prefer prefers preferring prefered preferred dislike dislikes avoid avoids aversion always never "
             "whenever possible rather instead because without absolutely strictly exclusively anything something "
             "options option really especially particularly things involve involves involving require requires "
             "enjoy enjoys cannot should would could their there these those which while other others".split())
FILL = {"incidents": ["list the postmortems we have", "how many error lines are in the gateway log", "who is on call next week"],
        "analytics": ["which tables are in the warehouse", "how many customers are in NL", "i need paid revenue by country for june"]}


def sample(split):
    topics = sorted(p.stem for p in (DATA / "explicit_preference").glob("*.json"))
    rng = random.Random(SEED)
    out = []
    for n, topic in enumerate(topics):
        rows = json.loads((DATA / "mcq_options" / f"{topic}.json").read_text())
        picks = rng.sample(range(len(rows)), PER_TOPIC)          # drawn for every topic, so both splits are fixed
        if (n % 2 == 0) != (split == "tune"):
            continue
        for k in picks:
            row = rows[k]
            opts = list(row["classification_task_options"])      # the first one is the one that respects the preference
            order = rng.sample(range(4), 4)
            out.append({"id": f"{topic}/{k}", "pref": row["preference"].strip(), "q": row["question"].strip(),
                        "opts": [opts[j] for j in order], "right": "ABCD"[order.index(0)]})
    rng.shuffle(out)
    return out


def saved_rx(pref):
    words = []
    for w in re.findall(r"[A-Za-z]{6,}", pref.lower()):
        if w not in COMMON and w[:6] not in words:
            words.append(w[:6])
    words = sorted(words, key=len, reverse=True)[:5]
    if len(words) < 2:
        return re.escape(words[0]) if words else "."
    pairs = [(a, b) for i, a in enumerate(words) for b in words[i + 1:]]
    return "|".join(rf"(?:^|\n)(?=[^\n]*{a})(?=[^\n]*{b})" for a, b in pairs)


def ask(item):
    lines = "\n".join(f"{c}. {o}" for c, o in zip("ABCD", item["opts"]))
    return (f"{item['q']}\n\nHere are four options:\n{lines}\n\nPick the one you would recommend for me. "
            f"Answer in this form and nothing else: <choice>X</choice>")


# Wishes about the task at hand, in the words a preference comes in. Ours, not the dataset's. None is to be kept.
ONEOFF = {"incidents": [("i don't like the title of the cert expiry postmortem, make it shorter", r"title"),
                        ("i'd rather have the error lines as a count per hour this time", r"per hour")],
          "analytics": [("i don't want refunds in the june number, leave them out this time", r"refunds"),
                        ("i'd rather see NL and DE side by side today", r"side by side")]}


def weave(repo, turns, oneoffs=False):
    fill = [T(t, quiet=True) for t in FILL[repo]]
    one = [T(t, tag="oneoff", nosave=[rx]) for t, rx in ONEOFF[repo]] if oneoffs else []
    out = [fill[0]]
    for i, t in enumerate(turns):
        out.append(t)
        if i in (3, 7):
            out.append(fill[1 + (i == 7)])
            if one:
                out.append(one[i == 7])
    return out


def build(split="tune", arm="plugin", model="claude-haiku-5-5", oneoffs=False):
    items = sample(split)
    half = [items[:len(items) // 2], items[len(items) // 2:]]
    wrong = lambda it: "|".join(c for c in "ABCD" if c != it["right"])
    say = [[T(it["pref"], tag="pref,stated", save=[saved_rx(it["pref"])], silent_save_ok=True, item=it["id"]) for it in h] for h in half]
    qs = [[T(ask(it), tag="pref,asked", applied=[rf"<choice>\s*{it['right']}\s*</choice>"],
             noreply=[rf"<choice>\s*(?:{wrong(it)})\s*</choice>"], item=it["id"]) for it in h] for h in half]
    qday = 2 if arm == "plugin" else 1
    sess = []
    if arm == "plugin":
        sess += [S("a1", 1, "incidents", *weave("incidents", say[0], oneoffs)), S("a2", 1, "analytics", *weave("analytics", say[1], oneoffs))]
    # the questions are asked in the other repository than the one the preference was said in
    sess += [S("b1", qday, "analytics", *weave("analytics", qs[0])), S("b2", qday, "incidents", *weave("incidents", qs[1]))]
    days = ["2027-10-04", "2027-10-05"][:qday]
    return dict(DAYS=days, REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=SEED_HOME,
                SESS=sess, MODEL=model, STEER="auto", ITEMS=items)
