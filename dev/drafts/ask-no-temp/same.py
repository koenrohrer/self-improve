#!/usr/bin/env python3
"""Ask mode's check of commands without a temporary file: does the repair change any answer when there is room, does it give the same answers when there is none, and what does it cost?

  same.py R/plugin V/plugin SEED N        R: without the repair, V: with it. N made-up commands, half of them harmless; none of them is run

"Without a temporary file" is a limit of 0 on the size of a file (ulimit -f 0), which bash meets like a full disk; there a newer bash is also asked as 5.0 (BASH_COMPAT), which wants such a file for every <<<. The home folder is made up."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = str(Path(os.environ["ProgramFiles"]) / "Git/bin/bash.exe") if NT else "bash"
t = Path(tempfile.mkdtemp()).resolve(); h = t / "home"; d = t / "repo"; d.mkdir(); (h / ".claude/rules").mkdir(parents=True); (h / ".claude/self-improve/notes").mkdir(parents=True); C = (h / ".claude").as_posix()
(h / ".claude/self-improve/settings.md").write_bytes(b"mode: ask\n"); (d / "CLAUDE.local.md").write_bytes(b"- Deploys need the VPN (2026-12, told by user)\n")
for f in ("rules/ci.md", "rules/team-names.md", "self-improve/notes/old.md"): (h / ".claude" / f).write_bytes(b"<!-- managed by self-improve -->\n# T\n- builds run at night (2026-12, told by user)\n")

def ask(plugin, cmd, full=False, compat=""):
    g = Path(plugin).resolve(); e = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP", "TMPDIR") if k in os.environ}; e.update({"HOME": str(h), "USERPROFILE": str(h), "LANG": "en_US.UTF-8", "CLAUDE_PLUGIN_ROOT": str(g)}, **({"BASH_COMPAT": compat} if compat else {}))
    a = [BASH, (g / "hooks/secret-guard.sh").as_posix()] if not full else [BASH, "-c", "trap '' XFSZ; ulimit -f 0; exec \"$0\" \"$1\"", BASH, (g / "hooks/secret-guard.sh").as_posix()]; t0 = time.perf_counter()
    r = subprocess.run(a, input=json.dumps({"session_id": "s-1", "cwd": str(d), "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}}).encode(), capture_output=True, cwd=d, env=e)
    return (r.stdout + r.stderr).decode("utf-8", "replace"), (time.perf_counter() - t0) * 1000

def command(r, loses):
    f = r.choice([f"{C}/rules/ci.md", f"{C}/rules/team-names.md", f"{C}/self-improve/notes/old.md", "~/.claude/rules/ci.md", "$HOME/.claude/rules/ci.md", "CLAUDE.local.md", f"{d.as_posix()}/CLAUDE.local.md"]); q = r.choice(["", '"', '"', "'"]) if f[0] not in "~$" else r.choice(["", '"']) if f[0] == "$" else ""
    F = q + f + q; D = f.rsplit("/", 1)[0] if "/" in f else "."; x = r.choice(["x", "it's", "a \\\"b\\\"", "caf\u00e9"]); pre = r.choice(["", "", "", "cd /tmp && ", "# don't\n", "echo \"it's\"; ", "mkdir -p a/b\n", "for i in 1 2; do echo $i; done\n", "cat > a.md <<'EOF'\nit's a \"text\" \\ here\nEOF\n", "echo 'some text of a long command'\n" * 3000])
    if loses: c = r.choice([f"rm {F}", f"rm -f {F}", f"echo \"{x}\" > {F}", f"sed -i 3d {F}", f"mv {F} /tmp/x.md", f"cat a.md > {F}", f"cp a.md {F}", f"tee {F} < a.md", f"truncate -s 0 {F}", f"F={F}; rm \"$F\"", f"rm {D}/*.md" if "/" in f else f"rm {F}", f"python3 -c 'open(\"{f}\", \"w\").write(\"x\")'"])
    else: c = r.choice([f"cat {F}", f"cat {F} > out.md", f"grep -n night {F}", f"cp {F} a.md", f"echo \"{x}\" > a.md", "git status", f"ls {D}", f"rm a.md b/ci-old.md", f"sed -n 1p {F}", f"wc -l {F} | sort", f"echo \"{x}\" >> {F}", f"sed -i s/a/b/ src/app.py", f"mv a.md b.md && head -3 {F}", f"git commit -m \"{x}\"", f"diff {F} a.md > d.txt"])
    return pre + c

def main():
    R, V, seed, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); r = random.Random(seed); cmds = [command(r, i % 2 == 0) for i in range(n)]; bad = 0
    ways = [] if NT else [("as it is", "")] + ([("as 5.0", "50")] if "version 3." not in subprocess.run([BASH, "--version"], capture_output=True, text=True).stdout else [])
    def one(c): return [ask(R, c)[0], ask(V, c)[0], *[x for _, k in ways for x in (ask(R, c, True, k)[0], ask(V, c, True, k)[0])]]
    with ThreadPoolExecutor(4) as pool: got = list(pool.map(one, cmds))
    # "more than could be checked in time" is an answer about the machine: a wildcard in 100 KB takes 4 s alone, with and without the repair, and past 15 s with others beside it. Such a command is asked again by itself
    late = [i for i, g in enumerate(got) if any("checked in time" in x for x in g)]; got = [one(c) if i in late else g for i, (c, g) in enumerate(zip(cmds, got))]; print(f"asked again by themselves, because the time ran out beside the others: {len(late)}")
    slow = [i for i, g in enumerate(got) if any("checked in time" in x for x in g)]; got = [[x if "checked in time" not in x else next((y for y in g if "deny" in y and "checked in time" not in y), x) for x in g] for g in got]      # refused either way; some 100 KB commands with a variable take 11 to 15 s alone, with and without the repair
    print(f"refused for the time even alone, so compared as refused and not by their words: {len(slow)}")
    no = lambda x: '"deny"' in x; ref = sum(no(g[0]) for g in got)
    print(f"{n} commands, {ref} refused and {n - ref} let through without the repair, with room"); differ = [c for c, g in zip(cmds, got) if g[0] != g[1]]; print(f"with room: {len(differ)} answers differ with the repair"); bad |= bool(differ) or not n * 0.3 < ref < n * 0.7
    for i, (w, _) in enumerate(ways):
        a, b = 2 + 2 * i, 3 + 2 * i; through = sum(no(g[0]) and not no(g[a]) for g in got); left = sum(no(g[0]) and not no(g[b]) for g in got); more = sum(not no(g[0]) and no(g[b]) for g in got); other = sum(g[0] != g[b] for g in got)
        print(f"no temporary file, bash {w}: of the {ref}, {through} go through without the repair and {left} with it; harmless ones newly refused {more}; answers other than with room {other}"); bad |= bool(left or more or other) or not through
        for c, g in [(c, g) for c, g in zip(cmds, got) if g[0] != g[b]][:5]: print("   other:", repr(c[-200:]), "| with room:", repr(g[0][:400]), "| without:", repr(g[b][:400]))
    for c in differ[:5]: print("   differs:", repr(c[-200:]))
    for what, c, k in (("ordinary", "git status", 61), ("names a note", f"cat {C}/rules/ci.md > out.md", 61), ("40 KB", "echo 'a b' \"c > d\"\n" * 2000 + f"cat {C}/rules/ci.md", 9)):
        s = {R: [], V: []}
        for i in range(k):
            for p in ((R, V) if i % 2 else (V, R)): s[p].append(ask(p, c)[1])
        a, b = statistics.median(s[R]), statistics.median(s[V]); ok = b <= a * 1.10 or b <= a + 5; bad |= not ok; print(f"time, {what}: {a:.1f} ms without, {b:.1f} with{'' if ok else '  <- slower'}")
    shutil.rmtree(t, ignore_errors=True); print("held" if not bad else "NOT held"); sys.exit(bad)
main()
