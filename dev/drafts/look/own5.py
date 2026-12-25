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
t = "\n".join(out); t = t.replace("  $script:TkRows = $rows.ToArray(); Own-Turns $late;", "  " + mark("walk") + " $script:TkRows = $rows.ToArray(); Own-Turns $late; " + mark("walked")); f.write_text(t, encoding="utf-8", newline="")
C = T / "cache"; shutil.copytree(P, C); f = C / "hooks/win/own.ps1"; f.write_text("[Text.RegularExpressions.Regex]::CacheSize = 200\n" + f.read_text(encoding="utf-8"), encoding="utf-8", newline="")
K = T / "compiled"; shutil.copytree(P, K); f = K / "hooks/win/own.ps1"; x = f.read_text(encoding="utf-8"); y = """  return -not $re.IsMatch((Own-Plain $was.ToString()))"""; assert y in x
f.write_text(x.replace(y, """  $was = Own-Plain $was.ToString(); return -not (New-Object Text.RegularExpressions.Regex($re.ToString(), 'CultureInvariant, Singleline, Compiled')).IsMatch($was)"""), encoding="utf-8", newline="")
for q in (M,): 
    f = q / "hooks/win/own.ps1"; x = f.read_text(encoding="utf-8"); assert y in x; f.write_text(x.replace(y, "  " + mark("plain") + " $was = Own-Plain $was.ToString(); " + mark("match") + " $w = $re.IsMatch($was); " + mark("matched") + " return -not $w"), encoding="utf-8", newline="")
def go(sh, plug, rs):
    h = T / "h"; shutil.rmtree(h, ignore_errors=True)
    for x in ("rules", "self-improve/fails", "projects/-p"): (h / ".claude" / x).mkdir(parents=True)
    (h / ".claude/self-improve/settings.md").write_bytes(b"mode: ask\n"); (h / ".claude/rules/net.md").write_bytes(f"<!-- managed by self-improve -->\n# Net\n{L}\n- another line (2026-10, told by user)\n".encode()); (h / f".claude/projects/-p/{SID}.jsonl").write_bytes("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs).encode())
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() != "PSMODULEPATH"}, "HOME": h.as_posix(), "USERPROFILE": str(h), "SELF_IMPROVE_TODAY": "2026-12-24"}
    a = time.perf_counter(); p = subprocess.run([shutil.which(sh), "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", f"& '{(plug / 'hooks/win/si.ps1').as_posix()}' 'note' 'net' '--remove' 'the gateway listens on 8787' '--ok' '--answer' 'yes' '--session' '{SID}'"], capture_output=True, env=env, cwd=h); return 1000 * (time.perf_counter() - a), p
R = Path(sys.argv[1]).resolve()
for sh in ("powershell", "pwsh"):
    s = collections.defaultdict(list)
    for i in range(9):
        for n, p, rs in (("released, 400", R, rows), ("join, 400", P, rows), ("join, larger cache, 400", C, rows), ("join, compiled, 400", K, rows), ("released, 2", R, rows[-2:]), ("join, 2", P, rows[-2:])): s[n].append(go(sh, p, rs)[0])
    print(sh, {n: round(statistics.median(x)) for n, x in s.items()}, go(sh, P, rows)[1].stdout[:90], flush=True)
    e = go(sh, M, rows)[1].stderr.decode("utf-8", "replace"); freq = 1e7; last = None
    for m in re.finditer(r"@([\w-]+) (\d+)", e):
        if last: print("  ", last[0], round(1000 * (int(m[2]) - last[1]) / freq, 1), "ms to the next mark")
        last = (m[1], int(m[2]))
