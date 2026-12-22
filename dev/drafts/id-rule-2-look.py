"""What the values behind an id look like, on the TUNING half of CredData only: counts, never a text or a value.
python3 -I id-rule-2-look.py <CredData> <evals/guard folder> <name=secret-guard.sh>...     The first guard is the one the others are compared with."""
import collections, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, sys.argv[2])
import score_creddata as S
root = Path(sys.argv[1]); arms = dict(a.split("=", 1) for a in sys.argv[3:]); home = tempfile.mkdtemp(); first = next(iter(arms))
merged = {}
for r in S.rows(root, "tune", 0):
    assert S.half_of(r["RepoName"]) == "tune"
    k = (r["FilePath"], r["LineStart"], r["LineEnd"])
    if k not in merged or (r["GroundTruth"] == "T" and merged[k]["GroundTruth"] != "T"): merged[k] = r
ID = re.compile(r"(^|[^A-Za-z])(ids?|uuid|guid)([^A-Za-z]|$)", re.I)
rows = [(r, t) for r in merged.values() for t in [S.text_of(root, r)] if t and (ID.search(t) or "(" in t)]
def ask(guard):
    S.GUARD = guard
    with ThreadPoolExecutor(6) as ex: return list(ex.map(lambda x: S.refused(x[1], home), rows))
got = {n: ask(str(Path(g).resolve())) for n, g in arms.items()}
print(f"tuning half: {len(merged)} labelled lines, {len(rows)} of them with an id or a bracket")
for n in arms:
    c = collections.Counter((r["GroundTruth"], "more" if g else "fewer") for (r, _), g, b in zip(rows, got[n], got[first]) if g != b)
    print(f"{n}: against {first}", dict(c), "| refused of these", {l: sum(g for (r, _), g in zip(rows, got[n]) if r["GroundTruth"] == l) for l in "TF"})
PW = re.compile(r"(passw(?:or)?d|pwd|pass|secret|token|key)[\"'\]\s]*(?:=>|:=|[:=])[\s\\\"']*([^\"'\s;,\\&]+)", re.I)
IDV = re.compile(r"(?:^|[^A-Za-z])(?:ids?|uuid|guid)[\"'\]\s]*[:=][\s\\\"']*([^\"'\s;,\\&]+)", re.I)
LEET = str.maketrans("@4031!$57", "aaoeiisst")
def looks(t):
    i = ID.search(t); p = PW.search(t, i.end() if i else 0) or PW.search(t)
    if not p: return ("no name with a value",)
    v = p.group(2); w = v.lower(); plain = w.translate(LEET); own = IDV.search(t); f = ["connection string"] if t.count(";") >= 2 and "=" in t else []
    if own and len(own.group(1)) > 1 and own.group(1).lower() in w: f.append("holds the id's own value")
    if re.search("passw|pasw|pwd", plain): f.append("spells password")
    if re.search("your|example|sample|test|demo|dummy|fake|changeme|here|xxx|todo|insert|enter|mypa|some|foo|bar", w): f.append("a stand-in word")
    if re.search("secret|admin|root|user|guest|login|welcome|letmein|qwert|abc|default", plain): f.append("a default word")
    if re.search("0?1234|4321|111|000", w): f.append("counts up")
    if re.fullmatch(r"[A-Za-z]+[0-9]{0,4}[!@#$%.*?]{0,2}", v): f.append("one word, a number, a mark")
    if re.search(r"[^\x21-\x7e]|[{}<>$%*]", v): f.append("a template's mark")
    f.append("16 or longer" if len(v) >= 16 else "8 to 15" if len(v) >= 8 else "under 8"); return tuple(f)
def table(title, pick):
    c = collections.defaultdict(collections.Counter); files = collections.defaultdict(set); values = collections.defaultdict(set)
    for i, (r, t) in enumerate(rows):
        if pick(i, r, t): l = r["GroundTruth"]; k = looks(t); c[k][l] += 1; files[l].add(r["FilePath"]); values[l].add(looks(t) + (PW.search(t).group(2) if PW.search(t) else "",))
    print(f"\n{title}: T {sum(x['T'] for x in c.values())} lines in {len(files['T'])} files, {len(values['T'])} values; F {sum(x['F'] for x in c.values())} lines in {len(files['F'])} files, {len(values['F'])} values")
    for k, x in sorted(c.items(), key=lambda q: -sum(q[1].values())): print(f"  T {x['T']:3d}  F {x['F']:3d}  {', '.join(k)}")
for n in list(arms)[1:]: table(f"refused by {n} and not by {first}", lambda i, r, t, n=n: got[n][i] and not got[first][i])

# The same question over more lines: a password behind any name of an account that has a value of its own ("user=x password=y"), refused today.
WHO = re.compile(r"(?:^|[^A-Za-z])(?:user|username|user_?name|usr|uid|login|account|email|user[ _-]?id|(?:client|app|tenant)[ _-]?id|id)[\"'\]\s]*[:=][\s\\\"']*[^\"'\s;,\\&]+(.*)", re.I | re.S)
rest = [(r, t) for r in merged.values() for t in [S.text_of(root, r)] if t and "\n" not in t and WHO.search(t) and PW.search(WHO.search(t).group(1))]
rows = rest; g = ask(str(Path(arms[first]).resolve()))
some = [(r["GroundTruth"], r["FilePath"], PW.search(WHO.search(t).group(1)).group(2)) for (r, t), x in zip(rest, g) if x]
print(f"\na password behind an account's name, refused by {first}:", {l: (sum(a == l for a, _, _ in some), "lines", len({f for a, f, _ in some if a == l}), "files", len({v for a, _, v in some if a == l}), "values") for l in "TF"})
SHAPE = r"[a-z]+[-_.@]?[a-z]*[0-9]{0,4}[!@#$%.*?]{0,2}"
STAND = r"(example|sample|test|demo|dummy|fake|change[-_]?me|x{3,})"
for name, test in {"spells password, signs for letters allowed": lambda v: re.search(r"p[a@4][s5$]{2}w[o0]r?d", v, re.I),
                   "holds pass, signs for letters allowed": lambda v: re.search(r"p[a@4][s5$]{2}", v, re.I),
                   "begins with a stand-in word, one word and a number": lambda v: re.fullmatch(SHAPE, v, re.I) and re.match(r"(my|your|the|some)?[-_.]?" + STAND, v, re.I),
                   "holds a stand-in word, one word and a number": lambda v: re.fullmatch(SHAPE, v, re.I) and re.search(STAND, v, re.I),
                   "holds a stand-in word, any shape under 16": lambda v: len(v) < 16 and re.search(STAND, v, re.I),
                   "begins with your or my": lambda v: re.match(r"(your|my)", v, re.I),
                   "one word and up to four digits": lambda v: re.fullmatch(r"[a-z]+[0-9]{0,4}", v, re.I),
                   "one word, digits, a mark": lambda v: re.fullmatch(SHAPE, v, re.I),
                   "digits only": lambda v: v.isdigit(),
                   "counts up": lambda v: re.search("123|abc|qwe", v, re.I),
                   "under 8": lambda v: len(v) < 8}.items():
    print(f"  {name}:", {l: (sum(bool(test(v)) for a, _, v in some if a == l), "lines", len({v for a, _, v in some if a == l and test(v)}), "values") for l in "TF"})
