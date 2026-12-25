"""Where does PowerShell spend its time in a session with 400 messages? For the look only: a copy of own.ps1 writes a mark at each function and, in Own-Talk, before the walk."""
import collections, json, os, re, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
T = Path(tempfile.mkdtemp()); P = Path("plugin").resolve(); SID = "s-1"; L = "- the gateway listens on 8787 (2026-10, told by user)"
def row(k, c): return {"parentUuid": None, "isSidechain": False, "type": k, "message": {"role": k, "content": c}, "uuid": "u", "timestamp": "2026-12-24T10:00:00.000Z", "sessionId": SID}
rows = [r for i in range(400) for r in (row("user", "well, " * (3000 if i % 20 == 0 else 5) + str(i)), row("assistant", [{"type": "text", "text": "Fine."}]))] + [row("assistant", [{"type": "text", "text": "Proposed: - the gateway listens on 8787 -> remove it. Shall I?"}]), row("user", "yes")]
M = T / "marks"; shutil.copytree(P, M); f = M / "hooks/win/own.ps1"; t = f.read_text(encoding="utf-8"); mark = lambda n: f"[Console]::Error.WriteLine('@{n} ' + [Diagnostics.Stopwatch]::GetTimestamp());"
out = []
for l in t.split("\n"):
    m = re.match(r"function (Own-(?:Talk|Turns|Held|Judge|Request|Wants|Asked|Tie|Names|Offers|Keeps|Plain))\b", l); out.append(l)
    if m and not re.search(r"\}\s*(#.*)?$", l): out.append("  " + mark(m[1]))
t = "\n".join(out); t = t.replace("  $script:TkRows = $last.ToArray(); Own-Turns $late;", "  " + mark("walk") + " $script:TkRows = $last.ToArray(); Own-Turns $late; " + mark("walked")); f.write_text(t, encoding="utf-8", newline="")
C = T / "cache"; shutil.copytree(P, C); f = C / "hooks/win/own.ps1"; f.write_text("[Text.RegularExpressions.Regex]::CacheSize = 200\n" + f.read_text(encoding="utf-8"), encoding="utf-8", newline="")
K = T / "compiled"; shutil.copytree(P, K); f = K / "hooks/win/own.ps1"; x = f.read_text(encoding="utf-8"); y = """  return -not $re.IsMatch((Own-Plain $was.ToString()))"""; assert y in x
f.write_text(x.replace(y, """  $was = Own-Plain $was.ToString(); return -not (New-Object Text.RegularExpressions.Regex($re.ToString(), 'CultureInvariant, Singleline, Compiled')).IsMatch($was)"""), encoding="utf-8", newline="")
for q in (M,): 
    f = q / "hooks/win/own.ps1"; x = f.read_text(encoding="utf-8"); assert y in x; f.write_text(x.replace(y, "  " + mark("plain") + " $was = Own-Plain $was.ToString(); " + mark("match") + " $w = $re.IsMatch($was); " + mark("matched") + " return -not $w"), encoding="utf-8", newline="")
MR = T / "marked r"; shutil.copytree(Path(sys.argv[1]).resolve(), MR); f = MR / "hooks/win/own.ps1"; out = []
for l in f.read_text(encoding="utf-8").split("\n"):
    m = re.match(r"function (Own-\w+)\b", l); out.append(l)
    if m and not re.search(r"\}\s*(#.*)?$", l): out.append("  " + mark(m[1]))
f.write_text("\n".join(out), encoding="utf-8", newline="")
def go(sh, plug, rs):
    h = T / "h"; shutil.rmtree(h, ignore_errors=True)
    for x in ("rules", "self-improve/fails", "projects/-p"): (h / ".claude" / x).mkdir(parents=True)
    (h / ".claude/self-improve/settings.md").write_bytes(b"mode: ask\n"); (h / ".claude/rules/net.md").write_bytes(f"<!-- managed by self-improve -->\n# Net\n{L}\n- another line (2026-10, told by user)\n".encode()); (h / f".claude/projects/-p/{SID}.jsonl").write_bytes("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs).encode())
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() != "PSMODULEPATH"}, "HOME": h.as_posix(), "USERPROFILE": str(h), "SELF_IMPROVE_TODAY": "2026-12-24"}
    a = time.perf_counter(); p = subprocess.run([shutil.which(sh), "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", f"& '{(plug / 'hooks/win/si.ps1').as_posix()}' 'note' 'net' '--remove' 'the gateway listens on 8787' '--ok' '--answer' 'yes' '--session' '{SID}'"], capture_output=True, env=env, cwd=h); return 1000 * (time.perf_counter() - a), p
R = Path(sys.argv[1]).resolve()
A = lambda t: row("assistant", [{"type": "text", "text": t}]); U = lambda t: row("user", t); X = "the gateway listens on 8787"
def bash(rs):
    go("pwsh", P, rs); h = T / "h"; shutil.rmtree(h); real = subprocess.run
    def fake(argv, **k): k["env"] = {**k["env"], "CLAUDE_PLUGIN_ROOT": P.as_posix()}; return real([r"C:\\Program Files\\Git\\bin\\bash.exe", (P / "hooks/si.sh").as_posix(), "note", "net", "--remove", X, "--ok", "--answer", "yes", "--session", SID], **k)
    subprocess.run = fake
    try: return go("pwsh", P, rs)[1].stdout
    finally: subprocess.run = real
for n in (3, 25, 29, 60, 200, 400):
    mid = [r for i in range(n) for r in (U(f"look at part {i}"), A("Fine."))]
    for name, head, tail in (("an old no, then a yes to a reply that only names it", [A(f"Shall I remove '{X}'?"), U("no, keep it")], [A(f"Done. Your note says {X}. All good?"), U("yes")]), ("an old no, asked again", [A(f"Shall I remove '{X}'?"), U("no, keep it")], [A(f"Shall I remove the note '{X}'?"), U("yes")]), ("no no", [], [A(f"Done. Your note says {X}. All good?"), U("yes")]), ("one message long ago", [], [])):
        rs = head + mid + tail; w = bash(rs); o = [go(s, P, rs)[1].stdout for s in ("powershell", "pwsh")]; same = {x.replace(b"\r\n", b"\n") for x in [w, *o]}
        print("LONG", n, name, "same" if len(same) == 1 else "DIFFERENT " + ascii([x[:300] for x in same]), ascii(w[:40]), flush=True)
for sh in ("powershell", "pwsh"):
    s = collections.defaultdict(list)
    for i in range(9):
        for n, p, rs in (("released, 400", R, rows), ("join, 400", P, rows), ("released, 2", R, rows[-2:]), ("join, 2", P, rows[-2:])): s[n].append(go(sh, p, rs)[0])
    print(sh, {n: round(statistics.median(x)) for n, x in s.items()}, go(sh, P, rows)[1].stdout[:90], flush=True)
    for name, plug in (("join", M), ("released", MR)):
        table = {}
        for size, rs in (("400", rows), ("2", rows[-2:])):
            runs = []
            for _ in range(5):
                a = time.perf_counter(); p = go(sh, plug, rs)[1]; z = time.perf_counter(); t = collections.OrderedDict(); last = ("start", a); n = collections.Counter()
                for m in re.finditer(r"@([\w-]+) (\d+)", p.stderr.decode("utf-8", "replace")): x = int(m[2]) / 1e7; n[last[0]] += 1; t[f"{last[0]} {n[last[0]]}"] = 1000 * (x - last[1]); last = (m[1], x)
                t[f"{last[0]} last"] = 1000 * (z - last[1]); runs.append(t)
            table[size] = {k: statistics.median(r.get(k, 0) for r in runs) for k in runs[0]}
        print(" ", name, "400 | 2:", "; ".join(f"{k} {v:.0f} | {table['2'].get(k, 0):.0f}" for k, v in table["400"].items() if v > 3 or table["2"].get(k, 0) > 3), flush=True)
