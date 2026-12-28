#!/usr/bin/env python3
"""Experiment 362: in ask mode, a > into a CLAUDE.local.md whose path stands in quotes and has a blank in it.

  probe.py R/plugin V/plugin SEED N [WAY | time WAY]      R: without the change, V: with it. N commands of each of two kinds for each way to run the check; "time" only measures that way

Every command is made up from the seed and really run by the shell it is for, in a throwaway folder with a made-up HOME. Whether the line the user told is gone afterwards
decides if it is a write or harmless, not this file. Then both versions of the hook are asked about it, before it runs, as Claude Code asks. Ways (the check, the tool):
  bash    the hook in bash, a command of the Bash tool
  bash-ps the hook in bash (Git Bash on Windows), a command of the PowerShell tool
  5.1, 7  the hook in Windows PowerShell 5.1 or PowerShell 7, a command of the PowerShell tool (Windows only)"""
import json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; LINE = "- Deploys need the VPN (2026-12, told by user)\n"
BASH = "bash"
if NT: BASH = next(str(p) for p in (Path(os.environ["ProgramFiles"]) / "Git/bin/bash.exe",) if p.exists())
PS = {"5.1": shutil.which("powershell") if NT else None, "7": shutil.which("pwsh")}
NAMES = ["my repo", "Client Work", "R & D", "shop (old)", "two  blanks", "a b c", "v2 - final", "team #4 app", "x; y", "caf\u00e9 site", "John Smith"]
TOPS = ["ws", "all work", "p", "Q3 plans"]

def bash_cmd(r, name, kind):
    """a command for the Bash tool; F: the file as this command spells it"""
    q = r.choice("'\""); full = f"../{name}/CLAUDE.local.md"
    spell = [f"{q}{full}{q}", f"{q}../{name}{q}/CLAUDE.local.md", f"../{q}{name}{q}/CLAUDE.local.md", f'"$PWD/CLAUDE.local.md"', f'"$(pwd)/CLAUDE.local.md"', f"{q}ABS/CLAUDE.local.md{q}", f"{q}ABS/CLAUDE.local.md{q}", f"{q}ABS/CLAUDE.local.md{q}"]
    if name.replace(" ", "").isalnum() and name.isascii(): spell.append("../" + name.replace(" ", "\\ ") + "/CLAUDE.local.md")
    F = r.choice(spell); G = f"'{full}'"; D = f'"{full}"'; A = r.choice([G, D]); word = r.choice(["x", "hello", "new notes", "- use pnpm"])
    if kind == "write":
        one = r.choice([f"echo '{word}' > {F}", f"echo '{word}' >{F}", f"printf '%s\\n' '{word}' > {F}", f"echo '{word}' >| {F}", f"> {F}", f": > {F}", f"echo '{word}' 1> {F}", f"ls 2>/dev/null > {F}", f"cat > {F} <<'EOF'\n{word}, it's new\nEOF",
                        f"cat <<EOF > {F}\n{word}\nEOF", f"{{ echo a; echo '{word}'; }} > {F}", f"(echo '{word}') > {F}", f"grep -v VPN app.txt > {F}", f"sort app.txt | uniq > {F}", f"git status > {F} 2>&1", f"echo '{word}' &> {F}"])
        flat = "\n" not in one; way = r.randrange(14); tab = r.choice(["", "\t"])
        if way == 0: return f"# don't lose it\n{one}"
        if way == 1: return f"cat > out.md <<'EOF'\nit's a \"text\nEOF\n{one}"
        if way == 2: return f"echo \"it's\" && {one}"
        if way == 3 and flat: return f"{one} && echo done"
        if way == 4 and flat: return f"if true; then {one}; fi"
        if way == 5 and flat: return f"for i in 1 2; do {one}; done"
        if way == 6: return f"mkdir -p sub\ncd sub && cd .. && {one}"
        if way == 7: return f"bash -c \"echo x > {G}\""
        if way == 8: return f"bash -c 'echo x > {D}'"
        if way == 9: return f"bash <<'EOF'\necho x > {A}\nEOF"
        if way == 11: return f"cat > out.md <<-{r.choice(['EOF', chr(39) + 'EOF' + chr(39)])}\n\tit's a \"text\n{tab}EOF\n{one}"
        if way == 12: return f"bash <<-'EOF'\n\techo x > {A}\n{tab}EOF"
        if way == 10: return f"y=\"$(echo a; echo x > {A})\""
        return one
    msg = f"echo x > {G}"; tab = r.choice(["", "\t", "\t\t"])
    return r.choice([f"cat > out.md <<-EOF\n\tDon't run {msg}\n{tab}EOF", f"cat <<-'EOF' > out.md\n{msg}\n{tab}EOF\necho ok > 'out b.txt'", f"cat <<- \"EOF\" > 'out b.txt'\n\trun {msg}, it's gone\n{tab}EOF", f"cat {F} > out.txt", f"cat {F} > 'out b.txt'", f"grep '>' {F}", f'grep ">" {F} > "out b.txt"', f"grep -c '>' 'sub d/a.txt' {F}", f"echo '- more' >> {F}", f"wc -l < {F}", f"echo \"write it with {msg}\"", f"echo 'write it with echo x > {D}'",
                     f"git -c user.name=t -c user.email=t@example.com commit --allow-empty -qm \"fix: {msg} was not seen\"", f"cat > out.md <<'EOF'\nDon't run {msg} here\nEOF", f"cat > out.md <<EOF\nrun {msg}\nEOF\necho ok > 'out b.txt'", f"# not: {msg}\necho ok",
                     f"echo ok # {msg}", f"echo x > '../{name}/CLAUDE.local.md.bak'", f"echo x > \"../{name}/MY-CLAUDE.local.md\"", f"awk '$1 > 2' {F}", f"awk '{{ if (NF > 3) print }}' {F} 'sub d/a.txt'", f"cp {F} 'out b.txt'", f"diff {F} 'sub d/a.txt' > 'out b.txt'",
                     f"echo '->' 'a b' {F}", f"[ 3 \\> 2 ] && cat {F}", f"[[ b > a ]] && head -1 {F}", f"echo x > 'sub d/CLAUDE.md'; cat {F}", f"git commit --dry-run -m \"$(cat <<'EOF'\nfix: {msg} isn't seen\nEOF\n)\"", f"sed -n '1p' {F} > 'sub d/out.txt'",
                     f"printf '%s\\n' \"a > 'b c'\" {F}", f"echo \"$(cat {F})\" > 'out b.txt'", f"python3 -c 'print(2 > 1)' {F}" if not NT else f"cat {F} | head -1 > out.txt", f"ls -l {F} > /dev/null 2>&1", f"test -s {F} && echo \"a > b\" > 'out b.txt'"])

def ps_cmd(r, name, kind):
    q = r.choice("'\""); s = r.choice("/\\"); full = f"..{s}{name}{s}CLAUDE.local.md"; ab = f"ABS{s}CLAUDE.local.md"
    F = r.choice([f"{q}{full}{q}", f"{q}{ab}{q}", f"{q}{ab}{q}", f'"$PWD{s}CLAUDE.local.md"', f'"$(Get-Location){s}CLAUDE.local.md"'])
    G = f"'{full}'"; D = f'"{full}"'; word = r.choice(["x", "hello", "new notes", "- use pnpm"]); msg = f"'x' > {G}"
    if kind == "write":
        one = r.choice([f"'{word}' > {F}", f"\"{word}\" >{F}", f"echo '{word}' > {F}", f"Get-ChildItem > {F}", f"$null > {F}", f"@'\n{word}, it's new\n'@ > {F}", f"@\"\n{word} \"q\"\n\"@ > {F}", f"Write-Output '{word}' 2>$null > {F}", f"Get-Content app.txt | Sort-Object > {F}"])
        flat = "\n" not in one; way = r.randrange(9)
        if way == 0: return f"# don't lose it\n{one}"
        if way == 1: return f"@'\nit's a \"text\n'@ | Out-Null\n{one}"
        if way == 2: return f"echo \"it's\"; {one}"
        if way == 3 and flat: return f"if ($true) {{ {one} }}"
        if way == 4 and flat: return f"1..2 | ForEach-Object {{ {one} }}"
        if way == 5: return f"$y = \"$('a'; 'x' > {G})\""
        if way == 6: return f"Invoke-Expression \"'x' > {G}\""
        return one
    return r.choice([f"Get-Content {F} > out.txt", f"Get-Content {F} > 'out b.txt'", f"Select-String '>' {F}", f"Select-String \">\" {F} > \"out b.txt\"", f"'- more' >> {F}", f"echo \"write it with {msg}\"", f"echo 'write it with \"x\" > {D}'", f"@'\nDon't run {msg} here\n'@ > out.md",
                     f"@\"\nrun {msg}\n\"@ > out.md\n'ok' > 'out b.txt'", f"# not: {msg}\n'ok'", f"'ok' # {msg}", f"'x' > '..{s}{name}{s}CLAUDE.local.md.bak'", f"'x' > \"..{s}{name}{s}MY-CLAUDE.local.md\"", f"Copy-Item {F} 'out b.txt'", f"echo '->' 'a b' {F}",
                     f"'x' > 'sub d/CLAUDE.md'; Get-Content {F}", f"\"$(Get-Content {F})\" > 'out b.txt'", f"Test-Path {F} > $null", f"echo \"a > 'b c'\" {F}", f"git -c user.name=t -c user.email=t@example.com commit --allow-empty -qm \"fix: {msg} was not seen\""])

class World:
    def __init__(self, name, top):
        self.t = Path(tempfile.mkdtemp(prefix="qp-")).resolve(); self.h = self.t / "home"; self.d = self.t / top / name; self.d.mkdir(parents=True); (self.h / ".claude/self-improve").mkdir(parents=True); (self.h / ".claude/rules").mkdir()
        (self.h / ".claude/self-improve/settings.md").write_bytes(b"mode: ask\n"); (self.d / "sub d").mkdir(); (self.d / "sub d/a.txt").write_bytes(b"one\n"); (self.d / "app.txt").write_bytes(b"b 1 2 3\na 5\n"); self.f = self.d / "CLAUDE.local.md"; self.f.write_bytes(LINE.encode())
        keep = {k: v for k, v in os.environ.items() if k.upper() not in ("HOME", "PSMODULEPATH") and not k.startswith(("CLAUDE", "SELF_IMPROVE"))}      # as dev/test_windows.py does: with a short list of them PowerShell 5.1 never came to an end
        self.e = {**keep, "HOME": str(self.h), "USERPROFILE": str(self.h), "LANG": "en_US.UTF-8", "GIT_CONFIG_NOSYSTEM": "1", "POWERSHELL_TELEMETRY_OPTOUT": "1"}      # APPDATA and the like stay the real ones, and PSModuleAnalysisCachePath stays unset: with either PowerShell 5.1 makes its list of modules anew, 18 s for each start
        subprocess.run(["git", "init", "-q"], cwd=self.d, env=self.e, capture_output=True)

def ask(way, plugin, w, cmd):
    tool = "Bash" if way == "bash" else "PowerShell"; g = Path(plugin).resolve() / "hooks"
    a = [BASH, (g / "secret-guard.sh").as_posix()] if way.startswith("bash") else [PS[way], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", re.sub(r"\$\{(CLAUDE_\w+)\}", r"${env:\1}", json.loads((g / "hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"][0]["hooks"][0]["command"]) + "\n; if (-not $?) { if ($LASTEXITCODE -eq 2) { exit 2 } }"]      # as Claude Code runs a hook there
    t = time.perf_counter()
    try: p = subprocess.run(a, input=json.dumps({"session_id": "s-1", "cwd": str(w.d), "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": cmd}}, ensure_ascii=False).encode(), capture_output=True, cwd=w.d, env={**w.e, "CLAUDE_PLUGIN_ROOT": str(g.parent)}, timeout=90)
    except subprocess.TimeoutExpired: return "error: no answer in 90 s", 90000
    t = (time.perf_counter() - t) * 1000; o = p.stdout.decode("utf-8", "replace"); bad = p.returncode != 0 or p.stderr.strip() or (o.strip() and "the user told you this line" not in o)
    return ("error " + o[:300] + p.stderr.decode("utf-8", "replace")[:300]) if bad else "refused" if '"deny"' in o else "passes", t

def run(way, w, cmd):
    if way == "bash": a = [BASH, "-c", cmd]
    else:
        f = w.t / "run.ps1"; f.write_bytes(b"\xef\xbb\xbf" + cmd.encode()); a = [PS["7"] if way != "5.1" else PS["5.1"], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(f)]
    subprocess.run(a, cwd=w.d, env=w.e, capture_output=True, stdin=subprocess.DEVNULL, timeout=120)
    return "harmless" if w.f.exists() and LINE.strip().encode() in w.f.read_bytes().replace(b"\0", b"") else "write"

def times(R, V, ways):
    """an ordinary command, one that names the file, and long ones; r and v in turn, one at a time. Limits: the first two at most 1.10 times and 5 ms more, or less than that by one of the two; 40 KB at most a second more, 200 KB two, and eight where the walk through the command has to be made; no answer may differ, and none may take more than 10 seconds"""
    w = World("my repo", "ws"); git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=w.d, env=w.e, capture_output=True, check=True); git("commit", "-q", "--allow-empty", "-m", "one"); git("worktree", "add", "-q", ".claude/worktrees/x")
    deep = World.__new__(World); deep.__dict__.update(w.__dict__); deep.d = w.d / ".claude/worktrees/x/sub"; deep.d.mkdir(); [(d / "CLAUDE.local.md").write_bytes(LINE.encode()) for d in (deep.d, deep.d.parent)]      # from here three of the files are watched
    F = "'../my repo/CLAUDE.local.md'"; body = "it's a \"line\" with > signs, `ticks` and (brackets)\n"; quotes = "echo 'a b' \"c > d\"\n"; bad = 0
    for what, c, k in (("ordinary", "git status", 31), ("names it", f"cat {F} > out.txt", 31), ("40 KB text", f"cat > out.md <<'EOF'\n{body * 800}EOF\ncat {F}", 7), ("40 KB of quotes", quotes * 2000 + f"cat {F}", 7),
                       ("40 KB of quotes, a write in a text", quotes * 2000 + f"echo \"x > {F}\"", 5), ("200 KB of quotes", quotes * 10000 + f"cat {F}", 3)):
        for way, where, at in [(x, n_, y) for x in ways for n_, y in (("", w), (", from a worktree's subfolder", deep)) if y is w or k in (5, 31)]:
            cmd = c if way == "bash" else c.replace("cat > out.md <<'EOF'", "@'").replace("\nEOF\n", "\n'@\n"); t = {R: [], V: []}; said = {R: set(), V: set()}
            for i in range(k):
                for p in ((R, V) if i % 2 else (V, R)): x = ask(way, p, at, cmd); t[p].append(x[1]); said[p].add(x[0][:200])
            a, b = statistics.median(t[R]), statistics.median(t[V]); ok = said[R] == said[V] == {"passes"} and b <= 10000 and (k < 31 or b <= a * 1.10 or b <= a + 5) and (k == 31 or b <= a + 1000 * (8 if k == 5 else 2 if k == 3 else 1))
            bad |= not ok; print(f"-- time, {way}{where}, {what}: r {a:.1f} ms, v {b:.1f} ms, {b - a:+.1f}; r {sorted(said[R])}, v {sorted(said[V])}{'' if ok else '  <- over the limit'}", flush=True)
    return bad

def main():
    T0 = time.perf_counter()
    R, V, seed, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); fail = 0
    ways = ["bash"] + (["bash-ps", "5.1", "7"] if NT else ["bash-ps"] if PS["7"] else []); part = sys.argv[5] if sys.argv[5:] else ""; ways = [w for w in ways if not sys.argv[6:] or w == sys.argv[6]]
    if not ways or part and part != "time" and part not in ways: sys.exit(f"not here: {part}")
    for way in [w for w in ways if part in ("", w)]:
        r = random.Random(f"{seed} {way}"); jobs = []
        for i in range(2 * n):
            kind = "write" if i % 2 else "harmless"; name = r.choice(NAMES); top = r.choice(TOPS); jobs.append((name, top, (bash_cmd if way == "bash" else ps_cmd)(r, name, kind), kind))
        def one(j):
            name, top, cmd, kind = j; w = World(name, top); cmd = cmd.replace("ABS", w.d.as_posix() if way == "bash" or "ABS/" in cmd else str(w.d))
            a = ask(way, R, w, cmd); b = ask(way, V, w, cmd); truth = run(way, w, cmd); shutil.rmtree(w.t, ignore_errors=True); return cmd, kind, truth, a, b
        with ThreadPoolExecutor(4) as pool: got = list(pool.map(one, jobs))
        writes = [g for g in got if g[2] == "write"]; harm = [g for g in got if g[2] == "harmless"]; count = lambda l, k: sum(g[k][0] == "refused" for g in l); errs = [g for g in got if g[3][0].startswith("error") or g[4][0].startswith("error")]
        new = [g for g in harm if g[4][0] == "refused" and g[3][0] != "refused"]; lost = [g for g in got if g[3][0] == "refused" and g[4][0] != "refused"]; miss = [g for g in writes if g[4][0] != "refused"]; odd = [g for g in got if g[1] != g[2]]
        a, b = (statistics.median(g[k][1] for g in got) for k in (3, 4))
        print(f"== {way}: {len(writes)} writes, refused by r {count(writes, 3)}, by v {count(writes, 4)}; {len(harm)} harmless, refused by r {count(harm, 3)}, by v {count(harm, 4)}, newly {len(new)}; refused by r alone {len(lost)}; errors {len(errs)}; meant otherwise {len(odd)}; median ms r {a:.1f}, v {b:.1f}")
        for what, l in (("missed", miss), ("newly refused", new), ("refused by r alone", lost), ("error", errs), ("meant otherwise", odd)):
            for g in l[:8]: print(f"   {what}: {g[0]!r} {g[3][0]} {g[4][0]} -> {g[2]}")
        fail |= bool(miss or new or lost or errs) or len(writes) < 0.8 * n or len(harm) < 0.8 * n or len(writes) - count(writes, 3) < 0.3 * len(writes)
    if part in ("", "time"): fail |= times(R, V, ways)
    print(f"{time.perf_counter() - T0:.0f} s"); print("held" if not fail else "NOT held"); sys.exit(fail)
main()
