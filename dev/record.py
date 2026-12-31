"""dev/record.py SPEC.json: write one experiment's result into the repo's record. Every anchor is checked before anything is written.
spec: n, doc, result_md, changelog, golden_row, analysis_para, evals_sentence, sessions, turns, results (dict), version,
      edits: [[path, old, new], ...] (README limits, ROADMAP), released (bool, default false: bullet goes under 'Since <version>'),
      topic (one of evals/data/topics.json, for evals/experiments.html)"""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]           # the repo this script sits in
S = json.loads(Path(sys.argv[1]).read_text())
_T = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
_U = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
W = {k: _T[k // 10] + ("-" + _U[k % 10] if k % 10 else "") for k in range(20, 100)}
W.update({k: "a hundred" + (" and " + (W[k - 100] if k - 100 >= 20 else ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"][k - 100]) if k > 100 else "") for k in range(100, 200)})
W.update({k: str(k) for k in range(200, 1000)})      # digits from 200 on
n, ses, trn, ver = S["n"], S["sessions"], S["turns"], S["version"]
has = 1 if ses else 0
known = sorted(int(k[1:]) for k in json.loads((R / "evals/data/results.json").read_text())["experiments"] if re.fullmatch(r"E\d+", k)); now = len(known) + 1; top = known[-1]; prev = max(k for k in known if k < n)      # numbers can be given out in parallel: now = how many experiments there are now, prev = the recorded one before n
texts = {}
def T(p): return texts.setdefault(p, (R / p).read_text())
def E(p, old, new, count=1):
    t = T(p); assert t.count(old) == count, (p, old[:80], t.count(old)); texts[p] = t.replace(old, new)
fmt = lambda x: f"{x:,}"
ev = T("evals/README.md")
m = re.search(r"((?:a hundred(?: and [a-z-]+)?)|[a-z-]+|\d+) experiments, ((?:a hundred(?: and [a-z-]+)?)|[a-z-]+|\d+) of them with sessions, ([\d,]+) in all, ([\d,]+) scripted turns", ev, re.I); assert m, "evals head"
assert m.group(1).lower() == W[now - 1], (m.group(1), W[now - 1])
ws = [k for k, v in W.items() if v == m.group(2)][0]
s0, t0 = int(m.group(3).replace(",", "")), int(m.group(4).replace(",", ""))
E("evals/README.md", m.group(0), f"{W[now]} experiments, {W[ws + has]} of them with sessions, {fmt(s0 + ses)} in all, {fmt(t0 + trn)} scripted turns")
E("evals/README.md", f"{W[now - 1].capitalize()} experiments, each with its plan committed before it ran,", f"{W[now].capitalize()} experiments, each with its plan committed before it ran,")
E("evals/README.md", f"- **{fmt(t0)} turns:**", f"- **{fmt(t0 + trn)} turns:**")
m2 = re.search(r"([\d,]+) in the ((?:a hundred(?: and [a-z-]+)?)|[a-z-]+|\d+) experiments that had sessions", T("evals/README.md")); assert m2 and m2.group(2) == W[ws]
E("evals/README.md", m2.group(0), f"{fmt(int(m2.group(1).replace(',', '')) + trn)} in the {W[ws + has]} experiments that had sessions")
ls = T("evals/README.md").split("\n"); ix = [i for i, l in enumerate(ls) if l.startswith("**An instruction that comes with a task is what gets lost;")]; assert len(ix) == 1
k = ls[ix[0]].rfind(" [analysis/](analysis/README"); assert k > 0
ls[ix[0]] = ls[ix[0]][:k] + " " + S["evals_sentence"].strip() + ls[ix[0]][k:]; texts["evals/README.md"] = "\n".join(ls)
m3 = re.search(r"((?:a hundred(?: and [a-z-]+)?)|[a-z-]+|\d+) controlled experiments, more than ([\d,]+) turns", T("README.md")); assert m3 and m3.group(1) == W[now - 1], m3 and m3.group(1)
E("README.md", m3.group(0), f"{W[now]} controlled experiments, more than {fmt((t0 + trn) // 100 * 100)} turns")
g = T("dev/GOLDEN.md"); m4 = re.search(r"## Experiments 1 to (\d+) \(0\.2\.47 to ([\d.]+)\)", g); assert m4 and int(m4.group(1)) == top
E("dev/GOLDEN.md", m4.group(0), f"## Experiments 1 to {max(top, n)} (0.2.47 to {ver})")
row = [l for l in g.splitlines() if l.startswith(f"| E{prev} |")]; assert len(row) == 1
E("dev/GOLDEN.md", row[0], row[0] + "\n" + S["golden_row"].strip())
E("evals/analysis/README.md", "**What the correction changes in how this is done.**", S["analysis_para"].strip() + "\n\n**What the correction changes in how this is done.**")
d = T(S["doc"]); assert "## Result" not in d
texts[S["doc"]] = d.rstrip("\n") + "\n\n" + S["result_md"].strip() + "\n"
if not S.get("released"):
    c = T("CHANGELOG.md"); head = f"## Since {ver} (no new version: nothing a session loads has changed)\n\n"
    if head in c: E("CHANGELOG.md", head, head + S["changelog"].strip() + "\n")
    else:
        assert c.startswith(f"# Changelog\n\n## {ver}\n"), c[:60]
        E("CHANGELOG.md", f"# Changelog\n\n## {ver}\n", "# Changelog\n\n" + head + S["changelog"].strip() + "\n\n" + f"## {ver}\n")
for p, old, new in S.get("edits", []): E(p, old, new)
j = json.loads((R / "evals/data/results.json").read_text()); assert f"E{n}" not in j["experiments"] and j["plugin_version"] in (ver, S.get("prev_version", ver))
j["plugin_version"] = ver; j["experiments"][f"E{n}"] = S["results"]
topics = R / "evals/data/topics.json"; tp = topics.read_text(encoding="utf-8")
if n not in [x for l in json.loads(tp)["topics"].values() for x in l]:
    tp, hits = re.subn(r'("%s": \[[\d, ]*)\]' % re.escape(S["topic"]), r"\g<1>, %d]" % n, tp); assert hits == 1, "topic: one of " + ", ".join(json.loads(tp)["topics"])
    topics.write_text(tp, encoding="utf-8")
for p, t in texts.items(): (R / p).write_text(t)
(R / "evals/data/results.json").write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")
print("recorded E%d: %d files; sessions %s, turns %s" % (n, len(texts) + 1, fmt(s0 + ses), fmt(t0 + trn)))
