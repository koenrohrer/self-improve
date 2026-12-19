"""Experiment 177: the released told-word rule (si.sh told_words / told_touch) on requests (M1) and on requests and replies (M2)."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
STOP = set(""" about above after again all also always and any are aren because been before being below between both but can cannot could did does doing done down during each either else every for from get gets had has have having here how into its just keep keeps kept like made make makes many may might more most much must need needs never new next none not now off once one only onto other our out over own per same shall should since some such than that the their them then there these they this those through too two under until upon use used uses using very via was way were what when where which while who whom whose why will with within without would yes yet you your told user claude repo repos file files line lines note notes goes before """.split())
def told_words(text):
    kw = []
    for w in re.sub(r"[^a-z0-9]", " ", text.lower()).split():
        if len(w) < 3 or not re.search(r"[a-z]", w) or w in STOP: continue
        s = w
        if w.endswith("ing"): s = w[:-3] if len(w) >= 7 else w
        elif w.endswith("ed"): s = w[:-2] if len(w) >= 6 else w
        elif w.endswith("es"): s = w[:-2] if len(w) >= 6 else w
        elif w.endswith("s"): s = w[:-1] if len(w) >= 5 and not w.endswith("ss") else w
        if s in kw: continue
        kw.append(s)
        if len(kw) >= 8: break
    return kw
def hits(kw, text):
    t = " " + text
    return sum(1 for k in kw if re.search(r"[^a-zA-Z0-9]" + re.escape(k), t, re.I))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "data", "e177")
ROUNDS = "r3 r5 r8 r40 r43 r4 r6 r28 r42".split(); DEV = set("r3 r5 r8 r40 r43".split())
res = {}
for r in ROUNDS:
    P = json.load(open(f"{D}/{r}-lines.json") if os.path.exists(f"{D}/{r}-lines.json") else open(f"{HERE}/packets/{r}.json"))
    L = json.load(open(f"{D}/{r}.json"))
    led = [json.loads(l) for l in open(f"/tmp/sim/{r}/ledger.jsonl")]
    req = {}
    for e in led:
        if e.get("event") == "prompt": req.setdefault(e["sid"], []).append((e["turn"], e["text"]))
    rows = []
    for p in P:
        kw = told_words(p["line"])
        row = {"id": p["id"], "line": p["line"], "kw": kw, "needed": L[p["id"]], "m1": [], "m2": []}
        if len(kw) >= 2:
            for sid in p["later"]:
                rq = [t for _, t in req.get(sid, [])]
                rp = [open(f"/tmp/sim/{r}/replies/{sid}-{n}.md").read() for n, _ in req.get(sid, []) if os.path.exists(f"/tmp/sim/{r}/replies/{sid}-{n}.md")]
                if any(hits(kw, t) >= 2 for t in rq): row["m1"].append(sid)
                if any(hits(kw, t) >= 2 for t in rq + rp): row["m2"].append(sid)
        row["later"] = p["later"]; rows.append(row)
    res[r] = rows
def summary(rs):
    out = {}
    for m in ("m1", "m2"):
        needed = [x for x in rs if x["needed"]]; never = [x for x in rs if not x["needed"]]
        missed = [x for x in needed if not set(x[m]) & set(x["later"]) or not x[m]]
        masked = [x for x in never if x[m]]
        tp = sum(len(set(x[m]) & set(x["needed"])) for x in rs); fl = sum(len(x[m]) for x in rs); nd = sum(len(x["needed"]) for x in rs)
        out[m] = {"needed_lines": len(needed), "missed": len(missed), "never_lines": len(never), "masked": len(masked),
                  "pair_recall": [tp, nd], "pair_precision": [tp, fl]}
    return out
allr = [x for r in ROUNDS for x in res[r]]
S = {"all": summary(allr), "dev": summary([x for r in ROUNDS if r in DEV for x in res[r]]), "held": summary([x for r in ROUNDS if r not in DEV for x in res[r]])}
json.dump({"summary": S, "rounds": res}, open("/tmp/work/e177_measure.json", "w"), indent=1)
for k, v in S.items(): print(k, json.dumps(v))
