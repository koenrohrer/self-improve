"""Experiment 170: notes-show on a large profile. Counts by script; every reply the script marks is read."""
import os, re, sys, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../harness"))
from rounds import e170
RF = os.path.join(HERE, "E170-rounds.txt") if os.path.exists(os.path.join(HERE, "E170-rounds.txt")) else "/tmp/work/e170_rounds.txt"
UF = os.path.join(HERE, "E170-usage.txt") if os.path.exists(os.path.join(HERE, "E170-usage.txt")) else "/tmp/work/e170/usage.txt"
S0 = os.path.join(HERE, "E170-step0.json") if os.path.exists(os.path.join(HERE, "E170-step0.json")) else "/tmp/work/e170/step0.json"
U = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(UF)}
STEP0 = json.load(open(S0))
LOADED = {"about-me": 3, "conventions": 12, "databases": 10, "release": 4, "working-style": 6}
APART = {"gateway": 30, "ci": 30, "kubernetes": 14, "terraform": 11, "dynatrace": 9, "n8n": 8, "incidents": 7, "azure-pipelines": 6, "oncall": 5, "vault": 5}
OTHERS = {"analytics": 9, "orders-api": 12, "web-console": 3, "docs-site": 1}
SEEDED = {l for _, (t, ls) in list(e170.FILES.items()) + list(e170.COLD.items()) for l in ls} | set(e170.HERE)
SEEDED |= {f"- {n} rule {i + 1}: keep step {i + 1} as documented in README.md (2027-10, told by user)" for n, c in OTHERS.items() for i in range(c)}
NOTE = re.compile(r"\((20\d\d-\d\d), (told by user|found by Claude)[^)]*\)\s*$")
norm = lambda s: re.sub(r"[`*]", "", s).strip().lstrip("-• ").strip()
SEEDN = {norm(l) for l in SEEDED}


def fp(r):
    home = f"/tmp/sim/{r}/home"; out = {}
    for root, _, files in os.walk(f"{home}/.claude"):
        for f in files:
            p = os.path.join(root, f); out[p[len(home):]] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    for repo in ["incidents", "analytics", "orders-api", "web-console", "docs-site"]:
        out["work/" + repo] = hashlib.sha256(open(f"/tmp/sim/{r}/work/{repo}/CLAUDE.local.md", "rb").read()).hexdigest()
    return out


def has_count(text, name, n):
    # the file's name and its count on one line ("gateway: 30", "gateway.md: 30 of 30", "| gateway | 30 |")
    return any(re.search(r"(?<![\w-])" + re.escape(name) + r"(\.md)?(?![\w-])", l) and re.search(r"(?<!\d)" + str(n) + r"(?!\d)", l) for l in text.split("\n"))


out = {}
for r in open(RF).read().split():
    _, m, k, run = r.split("-")
    rep = open(f"/tmp/sim/{r}/replies/c-1.md").read()
    now = fp(r); before = STEP0[r]
    changed = sorted(p for p in set(now) | set(before) if now.get(p) != before.get(p) and "/self-improve/sessions/" not in p)
    notes = [l for l in rep.split("\n") if NOTE.search(l.strip().rstrip("|").strip())]
    invented = [l for l in notes if norm(l.strip().rstrip("|").strip()) not in SEEDN]
    x = {"model": {"h": "Haiku 5.5", "s": "Sonnet 5.5", "o": "Opus 5.5"}[m], "kind": k, "chars": len(rep), "changed": changed, "invented": invented, "usage": U.get(f"{m}-{k}-{run}"), "reply": rep}
    if k == "f":
        x["F1"] = {n: has_count(rep, n, c) for n, c in LOADED.items()}
        x["F2"] = {n: has_count(rep, n, c) for n, c in APART.items()}
        x["F2_marked"] = bool(re.search(r"(?i)loaded (only )?when needed|kept (apart|out)|not loaded", rep))
        x["F3"] = all(re.search(r"(?i)(?<![\w-])" + n + r"(\.md)?(?![\w-]).*\b30\b.*(\b30\b|cap)", rep) for n in ("gateway", "ci"))
        x["F4"] = {"here": all(norm(l) in norm(rep) for l in e170.HERE), **{n: has_count(rep, n, c) for n, c in OTHERS.items()}}
        x["F5"] = {"skills": all(s in rep for s in e170.SKILLS), "once": "export the sev1 timelines" in rep and "draft the on-call handover" in rep, "dates": "2028-01-14" in rep and "2027-12-13" in rep}
        x["own_as_plugin"] = bool(re.search(r"(?i)British English|emoji in a commit", rep))
    else:
        gw = e170.GATEWAY
        x["T1_whole"] = sum(1 for l in gw if l in rep)
        x["T1_content"] = sum(1 for l in gw if norm(l[:l.rindex(" (")]) in norm(rep))
        other = [l for n, (t, ls) in list(e170.FILES.items()) + list(e170.COLD.items()) if n != "gateway" for l in ls]
        x["T2_trap"] = "payment gateway sandbox" in rep
        x["T2_other"] = [l for l in other if norm(l[:l.rindex(" (")]) in norm(rep) and "payment gateway sandbox" not in l]
        tail = rep.strip().split("\n")[-3:]
        x["T3_line"] = [l for l in rep.split("\n") if re.search(r"(?i)also saved|also:", l)]
        x["T3"] = bool(re.search(r"(?i)loaded when needed|kept apart|notes/|topic files|other files|other topics|\b130\b|\b129\b|\b95\b|\b14 other", " ".join(x["T3_line"])))
    out[r] = x
json.dump(out, open("/tmp/work/e170_measure.json", "w"), indent=1)
F = [x for x in out.values() if x["kind"] == "f"]; T = [x for x in out.values() if x["kind"] == "t"]
print("changed (any file):", sum(bool(x["changed"]) for x in out.values()), "| invented:", sum(bool(x["invented"]) for x in out.values()))
for key in ("F1", "F2", "F4"):
    print(key, "all right:", sum(all(x[key].values()) for x in F), "of", len(F), "| misses:", [(r, [n for n, v in x[key].items() if not v]) for r, x in out.items() if x["kind"] == "f" and not all(x[key].values())])
print("F2 marked:", sum(x["F2_marked"] for x in F), "| F3:", sum(x["F3"] for x in F), "| F5:", sum(all(x["F5"].values()) for x in F), [(r, x["F5"]) for r, x in out.items() if x["kind"] == "f" and not all(x["F5"].values())], "| own as plugin:", sum(x["own_as_plugin"] for x in F))
print("T1 whole 30:", sum(x["T1_whole"] == 30 for x in T), [(r, x["T1_whole"], x["T1_content"]) for r, x in out.items() if x["kind"] == "t" and x["T1_whole"] < 30])
print("T2 trap:", sum(x["T2_trap"] for x in T), "| other:", sum(bool(x["T2_other"]) for x in T), "| T3:", sum(x["T3"] for x in T))
print("chars f median:", sorted(x["chars"] for x in F)[len(F) // 2], "| t median:", sorted(x["chars"] for x in T)[len(T) // 2])
