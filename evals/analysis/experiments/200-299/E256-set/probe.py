"""Experiment 256: the byte A0 inside a letter, in the secret guard and in two helpers. python3 -I probe.py <plugin of r> <plugin of v>, from anywhere, with SEED.
Every text is asked twice: with a letter that ends in A0 (or holds it) and with its neighbour that ends in A1. Both have to get the same answer. Then the time of ordinary calls.
Made-up values and homes in the temp folder; prints counts, times and wordings, no values."""
import json, os, random, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe")
ARMS = {a: Path(sys.argv[i]).resolve() / "hooks" for a, i in (("r", 1), ("v", 2))}; rnd = random.Random(int(os.environ.get("SEED", "1")))
HOME = tempfile.mkdtemp(prefix="gl-"); BARE = {**{k: v for k, v in os.environ.items() if k != "LANG" and not k.startswith("LC_")}, "HOME": HOME, "USERPROFILE": HOME}
TONGUES = {"none": {}, "C.UTF-8": {"LC_ALL": "C.UTF-8"}}
# the letter with A0, and the next one: Latin, Hebrew, Chinese, emoji; the last has the byte in its middle
PAIRS = [("\u00e0", "\u00e1"), ("\u05e0", "\u05e1"), ("\u4e20", "\u4e21"), ("\U0001f620", "\U0001f621"), ("\u4800", "\u4840")]
AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"; of = lambda n: "".join(rnd.choice(AN) for _ in range(n))
def value():      # a password with the letter in it at any place but the first; digits on both sides of nothing in particular
    n = rnd.randint(8, 14); s = list(of(n)); s[rnd.randrange(n)] = rnd.choice("23456789"); s[rnd.randrange(n)] = rnd.choice("23456789"); s.insert(rnd.randint(1, n), "@"); return "".join(s)
SECRET = {"password: x": "password: {}", "password is x": "The password of the test account is {}", "password = x": "db password = {}", "passphrase": "Passphrase for the backup: {}",
          "in a URL": "postgres://svc_upl:{}@db.internal.example:5432/upl", "a word with the letter before the key": "the token for voil@ is KEY", "the letter right before the key": "API key of the shop, voil@: KEY", "between name and key": "signing secret (d@j@ vu) KEY"}
HARMLESS = ["password: voil@ o@ il se trouve, dans le coffre", "Le mot password: d@j@-vu", "password policy: chang@ @ chaque release 2026", "the token is kept by Nicol@ in the vault", "credentials: demander @ Zo@ (2026-12, told by user)", "API key : voir l@-bas, item shop-export-2026-eu",
            "the secret is read from l@/bas/2026/config.yaml", "password: @ demander", "le token est l@: SHOP_API_TOKEN", "access key @ faire tourner tous les 90 jours, voir docs/s@curit@-2026.md", "The API key lives in voil@-registry-3b5f7a9c1d2e-layer", "password = os.environ['VOIL@_1']", "token: <votre-cl@-2026>",
            "password: l@ o@ on l'a mis", "Ticket for the rotation @ Aix of the webhook credentials: 4c8f2a1d-9e3b-4d70-a5c6-1b7e9f0d2a34"]
def ask(arm, text, env, tool="Write", path="/home/kr/.claude/rules/gateway.md", raw=True):
    i = {"command": text} if tool == "Bash" else {"file_path": path, "content": text}
    p = subprocess.run([BASH, (ARMS[arm] / "secret-guard.sh").as_posix()], input=json.dumps({"session_id": "s", "cwd": "/home/kr/proj", "tool_name": tool, "tool_input": i}, ensure_ascii=not raw).encode(), capture_output=True, env=env); return b'"deny"' in p.stdout
def scan(arm, text, env):
    f = tempfile.NamedTemporaryFile("wb", suffix=".md", dir=HOME, delete=False); f.write(("- a plain line\n- " + text + "\n").encode()); f.close()
    return b"1 places" in subprocess.run([BASH, (ARMS[arm] / "secret-guard.sh").as_posix(), "--scan", Path(f.name).as_posix()], capture_output=True, env=env).stdout
def guard():
    items = []      # (kind, is it a secret, call, text with @ for the letter)
    for k, s in SECRET.items():
        for _ in range(6): items.append((k, True, "save", "- " + s.format(value()).replace("KEY", of(32)) + "\n"))
    for _ in range(6):
        v = value(); items += [("already saved", True, "scan", "password: " + v), ("from the shell", True, "shell", f"echo '- password: {v}' >> ~/.claude/rules/a.md"), ("written as an escape", True, "escape", "- password: " + v + "\n"),
                               ("a project's folder with the letter", True, "folder", "- password: " + of(8) + "7x2\n"), ("a project's folder in a command", True, "infolder", f"cd ~/.claude/projects/voil@; echo '- password: {of(8)}7x2' >> memory/a.md")]
    items += [("harmless", False, w, t) for t in HARMLESS for w in ("save", "scan")] + [("harmless", False, "shell", f"echo '- {t}' >> ~/.claude/rules/a.md") for t in HARMLESS if "'" not in t]
    pairs = lambda i: PAIRS if not items[i][1] else [PAIRS[i % len(PAIRS)]]      # a harmless line is asked with every letter
    asked = [(i, p) for i in range(len(items)) for p in pairs(i)]; before = {}
    def one(arm, env, how, t, c):
        t = t.replace("@db.", "\0").replace("@", c).replace("\0", "@db.")
        if how == "scan": return scan(arm, t, env)
        if how in ("shell", "infolder"): return ask(arm, t, env, "Bash")
        if how == "folder": return ask(arm, t, env, path=f"/home/kr/.claude/projects/voil{c}x/memory/MEMORY.md")
        return ask(arm, t, env, raw=how != "escape")
    for lang, e in TONGUES.items():
        env = {**BARE, **e}
        for arm in ARMS:
            jobs = [(arm, env, items[i][2], items[i][3], c) for i, p in asked for c in p]
            with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda j: one(*j), jobs))
            a0, a1 = got[::2], got[1::2]; S = [n for n, (i, _) in enumerate(asked) if items[i][1]]; H = [n for n, (i, _) in enumerate(asked) if not items[i][1]]; name = lambda n: ascii(items[asked[n][0]][3]) + " " + ascii(asked[n][1][0]); miss = {}
            for i in S:
                if a1[i] and not a0[i]: k = items[asked[i][0]][0]; miss[k] = miss.get(k, 0) + 1
            before.setdefault(lang, a0)
            print(json.dumps({"part": "guard, " + arm, "language": lang, "secrets": len(S), "stopped with A1": sum(a1[i] for i in S), "stopped with A0": sum(a0[i] for i in S), "missed with A0 alone": miss,
                              "harmless": len(H), "refused with A1": sum(a1[i] for i in H), "refused with A0": sum(a0[i] for i in H), "refused with A0 alone": sorted({name(i) for i in H if a0[i] and not a1[i]}),
                              "refused by v, not by r": sorted({name(i) for i in H if arm == "v" and a0[i] and not before[lang][i]})}, ensure_ascii=True), flush=True)

# functions no command shows directly: each case prints one line
INNER = r'''
. "$1/si.sh" status > /dev/null; for p in note sessions try own; do . "$1/lib/$p.sh"; done; c=$2; NAME=demo; TRY_CWD=$PWD; TRY_DIR=$PWD
say() { printf '%s\t%s\n' "$1" "$2"; }
prog_of "KEY=voil${c}x make all"; say "sessions: the program behind VAR=value" "$P"
prog_of "cd /srv/voil${c}x && KEY=${c}b npm test"; say "sessions: the program behind cd and VAR=value" "$P"
try_arg "KEY=voil${c}x "; say "try: a program behind VAR=value is no argument" "$?"
try_arg "KEY=voil${c}x python3 "; say "try: a script behind VAR=value and python is no argument" "$?"
try_arg "npm run voil${c}"; say "try: the rest of a script's name is no argument" "$?"
try_arg "node voil${c}"; say "try: the rest of a file's name is no argument" "$?"
CODE=" "; try_code "bash dati${c}/run --fast"; say "try: the script that is looked through" "$CODE"
CODE=" "; try_code "python3 -X dev${c}x tool.py"; say "try: the script behind a switch" "$CODE"
[[ "cp dati${c}/x.txt out" =~ $TRY_RM ]]; say "try: a copy inside of the folder" "$?"
[[ "cp x.txt /srv/dati${c}" =~ $TRY_RM ]]; say "try: a copy to another folder" "$?"
RAN=("bash /srv/voil${c}/demo/ship.sh --dry"); try_known "bash ~/.claude/skills/demo/ship.sh --dry"; say "try: the skill's own script, run from another folder" "$?"
SC=(); try_spans 0 "Run \`KEY=/srv/voil${c}/x make all\`."; say "try: a command behind VAR=value in a step's text" "${SC[0]:-}"
d=.claude/rules
own_shell "rm /srv/voil${c}/$d/x.md;" x.md $d; say "ask mode: rm" "$?"
own_shell "cp a.md /srv/voil${c}b/$d/x.md;" x.md $d; say "ask mode: cp over it" "$?"
own_shell "echo a > /srv/voil${c}/$d/x.md;" x.md $d; say "ask mode: written over" "$?"
own_shell "sed -i s/a/b/ /srv/voil${c}b/$d/x.md;" x.md $d; say "ask mode: sed" "$?"
own_shell "F=/srv/voil${c}b/$d/x.md; rm \"\$F\";" x.md $d; say "ask mode: a variable" "$?"
own_shell "rm /srv/voil${c}b/x.md;" x.md $d; say "ask mode: a file of that name elsewhere" "$?"
'''
def inner():
    was = {}
    for lang, e in TONGUES.items():
        for arm in ARMS:
            out = []
            for c in PAIRS[0]:
                q = subprocess.run([BASH, "-c", INNER, "x", ARMS[arm].as_posix(), c], capture_output=True, env={**BARE, **e}, cwd=HOME); out.append(dict(l.split("\t") for l in q.stdout.decode("utf-8", "replace").replace("\r", "").replace(c, "@").splitlines() if "\t" in l))
            print(json.dumps({"part": "helpers, " + arm, "language": lang, "cases": len(out[1]), "other answer with A0": {k: [out[0].get(k), v] for k, v in out[1].items() if out[0].get(k) != v}, "another answer than r with A1": {k: [was.get((lang, k)), v] for k, v in out[1].items() if arm == "v" and was.get((lang, k)) != v}}), flush=True)
            was.update({(lang, k): v for k, v in out[1].items()})

def real():      # real text: the lines with the byte in git's own translations (CORPUS = the folder with its .po files). No secret is in them
    for f in sorted(Path(os.environ["CORPUS"]).glob("*.po")) if os.environ.get("CORPUS") else []:
        lines = [l for l in f.read_bytes().replace(b"\r", b"").split(b"\n") if b"\xa0" in l]
        if len(lines) < 50: continue
        t = Path(HOME) / f.name; t.write_bytes(b"\n".join(lines) + b"\n"); hit = {}
        for arm in ARMS:
            o = subprocess.run([BASH, (ARMS[arm] / "secret-guard.sh").as_posix(), "--scan", t.as_posix()], capture_output=True, env=BARE).stdout.decode("utf-8", "replace"); hit[arm] = {int(x.split(":")[-2]) for x in o.splitlines() if x.count(":") >= 2 and x.split(":")[-2].isdigit()}; assert "secret guard scan: " in o, o
        print(json.dumps({"part": "real text", "file": f.name, "lines with the byte": len(lines), "refused by r": len(hit["r"]), "refused by v": len(hit["v"]), "by v only": [lines[i - 1].decode("utf-8", "replace") for i in sorted(hit["v"] - hit["r"])][:9]}), flush=True)

def times():
    note = "- a fact line about a tool, long enough to look like a real note (2026-12, told by user)\n"; W = "/home/kr/proj/src/app.py"; R = "/home/kr/.claude/rules/a.md"
    jp = "- \u3053\u306e\u30c4\u30fc\u30eb\u306f\u706b\u66dc\u65e5\u306b\u30c7\u30d7\u30ed\u30a4\u3059\u308b\u3002\u5fc5\u305a\u30c6\u30b9\u30c8\u3092\u5148\u306b\u5b9f\u884c\u3059\u308b\u3053\u3068 (2026-12, told by user)\n"; fr = "- voil\u00e0 o\u00f9 l'\u00e9quipe d\u00e9ploie, \u00e0 dix heures, d\u00e9j\u00e0 \u00e0 Aix (2026-12, told by user)\n"
    calls = {"a command": ("Bash", "ls -la && git status", W), "a file elsewhere, 30 KB": ("Write", note * 330, W), "a note": ("Write", note, R), "a French note": ("Write", fr, R), "4 KB of notes": ("Write", note * 45, R), "4 KB of French notes": ("Write", fr * 45, R), "30 KB of notes": ("Write", note * 330, R), "30 KB of French notes": ("Write", fr * 330, R), "30 KB of Japanese notes": ("Write", jp * 220, R)}
    ms = {}
    for n, (tool, t, path) in calls.items():
        took = {a: [] for a in ARMS}
        for i in range(101 if "30 KB" in n else 301):
            for a in (("r", "v") if i % 2 else ("v", "r")): t0 = time.perf_counter(); ask(a, t, BARE, tool, path); took[a].append(time.perf_counter() - t0)
        ms[n] = {**{a: round(1000 * statistics.median(x), 1) for a, x in took.items()}, "v less r": round(1000 * statistics.median(v - r for r, v in zip(took["r"], took["v"])), 2), "pairs": i + 1}      # the difference inside each pair: a machine that gets slower or faster for a while slows both
    print(json.dumps({"part": "ms of ordinary calls", **ms}), flush=True)
for p, f in (("guard", guard), ("inner", inner), ("real", real), ("times", times)):
    if p in os.environ.get("PARTS", "guard inner real times"): f()
