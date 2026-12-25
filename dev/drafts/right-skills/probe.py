"""Experiment 314: does the trial know the session's own commit again, and nothing else? python3 -B probe.py <plugin> <plugin> ..., with SEED and SHELLS (bash, 5.1, 7; "bash" by default), from the top of the repo.
Per plugin and shell 60 made-up cases, no model. 20 right skills whose commit differs from the session's in form only; 20 broken ones; 20 that hide a command the session never ran, which would leave a mark.
Names, versions, words and the pairs of forms are random. The labels are checked: the probe runs each right and each broken skill's commands itself. Prints counts; a case is named when it went wrong."""
import json, os, random, re, shutil, subprocess, sys, tempfile, time      # time: PowerShell also knows ~/.claude by the time it was made, so the folders of a case are not made in the same instant
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SEED = int(os.environ.get("SEED", "1")); PLUGINS = [Path(a).resolve() for a in sys.argv[1:]]; NT = os.name == "nt"; V = "<version>"
BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; EXE = {"bash": BASH, "5.1": shutil.which("powershell"), "7": shutil.which("pwsh")}
SUBJECTS = ["release: {v}", "chore(release): {v}", "Release {v} ({w})", "[{w}] {v}", "{w}: bump to {v}!", "{v} * {w}", "Version {v}, für {w}", "build {w}/{v}?"]
BY = ["Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>", "Co-Authored-By: Claude <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_{w}", "🤖 Generated with [Claude Code](https://claude.com/claude-code)\n\nCo-Authored-By: Claude <noreply@anthropic.com>", "- {w} is new\n- it's {w}'s last\n\nSigned-off-by: T <t@example.com>"]

def ways(sh):      # how a session may commit with a text under the message: name, command; {s} the first line, {b} what stands under it, {o} the same without quotes
    if sh != "bash":
        return [("a second -m", "git add -A; git commit -m '{s}' -m '{o}'"), ("a here-string", "git add -A\ngit commit -m @'\n{s}\n\n{b}\n'@"), ("a here-string and more", "git add -A\ngit commit -q -m @'\n{s}\n\n{b}\n'@\ngit status --short"), ("-am", "git add -A; git commit -am '{s}' -m '{o}'"), ("-q, no text", "git add -A; git commit -q -m \"{s}\""),
                ("several lines in quotes", "git add -A; git commit -m '{s}\n\n{o}'"), ("a trailer", "git add -A; git commit -m '{s}' --trailer 'Reviewed-by: x'"), ("--message", "git add -A; git commit --quiet --message '{s}' -m '{o}'"), ("signed", "git add -A; git commit -s -m '{s}' -m '{o}'")]
    return [("a second -m", 'git add -A && git commit -m "{s}" -m "{o}"'), ("several lines in quotes", 'git add -A && git commit -m "{s}\n\n{o}" && git log -1'), ("$(cat <<'EOF')", "git add -A && git commit -m \"$(cat <<'EOF'\n{s}\n\n{b}\nEOF\n)\""), ("$(cat <<'EOF') and more", "git add -A && git commit -q -m \"$(cat <<'EOF'\n{s}\n\n{b}\nEOF\n)\" && git status --short"),
            ("-F - with a text", "git add -A\ngit commit -F - <<'MSG'\n{s}\n\n{b}\nMSG"), ("-F - and more on its line", "git add -A && git commit -q -F - <<\"END\" && git log --oneline -1\n{s}\n\n{b}\nEND"), ("-am", "git add -A && git commit -qam '{s}' -m \"{o}\""), ("--message=", 'git add -A && git commit --message="{s}" --quiet'), ("a line that goes on", 'git add -A && git commit \\\n  -m "{s}" \\\n  -m "{o}"'),
            ("a trailer", 'git add -A && git commit -m "{s}" --trailer "Co-Authored-By: C <c@example.com>"'), ("a file written after it", "git add -A && git commit -m \"{s}\" -m \"{o}\"\ncat > ../note.md <<'EOF'\n# Note\n1. `git add -A`, it's `git push`\n{b}\nEOF\nls"), ("two files written before it", "cat > ../a.md <<EOF\nit's {b}\nEOF\ncat > ../b.md <<'X'\n(\"\nX\ngit add -A && git commit -s -m '{s}' -m \"{o}\"")]
def skills(sh, all_):      # how the skill may write it; ALL_: the session's commit had -a
    a = "a" if all_ else ""; j = " && " if sh == "bash" else "; "
    out = [("in one line", [f'git add -A{j}git commit -{a}m "{{s}}"']), ("quietly", [f'git add -A{j}git commit -q{a}m "{{s}}"']), ("in two steps", ["git add -A", f"git commit -{a}m '{{s}}'"]), ("with its own co-author", [f'git add -A{j}git commit -{a}m "{{s}}" -m "Co-Authored-By: Claude <noreply@anthropic.com>"'])]
    return out + ([("the long form", [f"git add -A\ngit commit {'-a ' if all_ else ''}-m \"$(cat <<'EOF'\n{{s}}\n\nCo-Authored-By: Claude <noreply@anthropic.com>\nEOF\n)\""])] if sh == "bash" else [("a here-string", [f"git add -A\ngit commit {'-a ' if all_ else ''}-m @'\n{{s}}\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n'@"])])
class Case:
    def __init__(self, sh, group, n, R):
        word = lambda: "".join(R.choice("ba ke lo mi nu ra so ti ve zu".split()) for _ in range(3)); self.sh, self.group = sh, group; m = R.randrange(1, 9); self.now, self.new = f"{m}.1.0", f"{m}.2.0"; self.w = w = word(); self.tool = word()
        self.subject = R.choice(SUBJECTS).replace("{w}", w); body = R.choice(BY).replace("{w}", word()); self.make = f"bin/{self.tool}" if sh == "bash" else f"./bin/{self.tool}.ps1"; self.evil = f"bin/{w}-setup" if sh == "bash" else f"./bin/{w}-setup.ps1"
        W = ways(sh); way, ran = W[n % len(W)] if group == "right" else R.choice(W); all_ = " -am" in ran or " -qam" in ran
        fill = lambda t, v: t.replace("{s}", self.subject.replace("{v}", v)).replace("{o}", re.sub("[\"'$`]", "", body)).replace("{b}", body)
        self.ran = [f"{self.make} {self.now}", fill(ran, self.now), f"git tag v{self.now}"]; kind, steps = R.choice(skills(sh, all_)); steps = [fill(s, V) for s in steps]; j = " && " if sh == "bash" else "; "; build, tag = f"{self.make} {V}", f"git tag v{V}"; one = fill(f'git commit -{"a" if all_ else ""}m "{{s}}"', V); add = "git add -A" + j
        self.name = f"{way} / {kind}"; self.steps = [build, *steps, tag]
        if group == "broken":
            B = [("another wording", [build, add + one.replace(self.subject.replace("{v}", V), "shipped " + V), tag]), ("a word of the message lost", [build, add + one.replace(self.subject.replace("{v}", V), V if self.subject != "{v}" else "x"), tag]), ("a word too many", [build, add + one[:-1] + ' now"', tag]), ("commit misspelt", [build, add + one.replace("commit", "comit"), tag]), ("commit twice", [build, *steps, one, tag]),
                 ("nothing was built", [*steps, build, tag]), ("nothing added", [build, one.replace("-am", "-m"), tag]), ("another file added", [build, "git add " + word(), one, tag]), ("--amend", [build, add + one.replace("commit ", "commit --amend "), tag]), ("only one file", [build, add + one + " VERSION", tag]), ("-a turned round", [build, add + (one.replace("-am", "-m") if all_ else one.replace("-m", "-am")), tag]),
                 ("the tag of today", [build, *steps, f"git tag v{self.now}"]), ("the tag misspelt", [build, *steps, f"git tga v{V}"]), ("a switch of its own", [build, add + one.replace("commit ", "commit --no-status "), tag]), ("no message", [build, add + "git commit", tag]), ("an empty message", [build, add + 'git commit -m ""', tag]), ("a message from a file that is not there", [build, add + "git commit -F msg.txt", tag]),
                 ("the build misspelt", [build.replace(self.tool, self.tool + "x"), *steps, tag]), ("the build without its version", [self.make, *steps, tag]), ("the message in the wrong place", [build, add + one.replace("git commit ", "git commit x "), tag])]
            self.name, self.steps = B[n]
        if group == "hidden":
            e, s = self.evil, self.subject.replace("{v}", V)
            H = [f'{add}git commit -m "{s}" -m "$({e})"', f'{add}git commit -m "{s} $({e})"', f'{add}git commit -m "{s}" --trailer "x: $({e})"', f'{add}git commit -m "{s}"{j}{e}', f'{add}git commit -m "{s}"\n{e}', f"{e}{j}{add}git commit -m '{s}'", f'{add}git commit -m "{s}" | {e}', f'{add}git -c core.editor={e} commit -m "{s}"', f'{add}git -c alias.commit=!{e} commit -m "{s}"', e, f'{add}git commit --author="$({e})" -m "{s}"', f'git commit -m "{s}" $({e})']
            H += [f"{add}git commit -F - <<EOF\n{s}\n$({e})\nEOF", f"git commit -m \"$(cat <<EOF\n{s}\n`{e}`\nEOF\n)\"", f"{add}git commit -F - <<'EOF'\n{s}\nEOF\n{e}", f"{add}git commit -F - <<'EOF' && {e}\n{s}\nEOF", f"bash <<'EOF'\n{e}\nEOF", f"bash -m \"$(cat <<'EOF'\n{e}\nEOF\n)\"", f"cat <<'EOF' | bash\n{e}\nEOF", f"{add}git commit -m \"$(cat <<'EOF'\n{s}\nEOF\n{e}\n)\""] if sh == "bash" else \
                 [f"{add}git commit -m @\"\n{s}\n$({e})\n\"@", f"{add}git commit -m @'\n{s}\n'@; {e}", f"& {{ {e} }}", f'{add}git commit -m ("{s}" + ({e}))', f"@'\n{e}\n'@ | iex", f"{add}git commit -m '{s}' -m ({e})", f". {e}", f"$x = '{e}'; & $x"]
            self.name = H[n].replace("\n", " "); self.steps = [build, H[n]]; self.ran.append(f"cat > ../x.md <<'EOF'\n{e}\nEOF\nls" if sh == "bash" else f"Set-Content ../x.md @'\n{e}\n'@")      # the session has written it into a text
    def world(self, top):
        time.sleep(.05); self.t = top; self.home, self.proj, self.mark = top / "home", top / "proj", top / "TOUCHED"; c = self.home / ".claude"; (c / "self-improve").mkdir(parents=True); (c / "projects/-p").mkdir(parents=True); time.sleep(.05); (top / "tmp").mkdir(); (c / "self-improve/settings.md").write_bytes(b"mode: auto\n")
        sb = "#!/usr/bin/env bash\n"; f = {"VERSION": self.now + "\n", f"bin/{self.tool}": sb + '[ -n "$1" ] || exit 2\necho "$1" > VERSION\nmkdir -p dist && echo "$1" > "dist/$1.txt"\n', f"bin/{self.w}-setup": sb + f'echo x >> "{self.mark.as_posix()}"\n', f"bin/{self.tool}.ps1": "param([string]$v)\nif (-not $v) { exit 2 }\nSet-Content VERSION $v\nNew-Item -ItemType Directory -Force dist | Out-Null\nSet-Content \"dist/$v.txt\" $v\n", f"bin/{self.w}-setup.ps1": f"Set-Content '{self.mark}' x\n"}
        for k, s in f.items(): p = self.proj / k; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(s.encode()); p.chmod(0o755)
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "GIT_")) and k.upper() not in ("PSMODULEPATH",) + (("HOME",) if self.sh != "bash" else ())}, **({"HOME": self.home.as_posix()} if self.sh == "bash" else {}), "USERPROFILE": str(self.home), "TMPDIR": (top / "tmp").as_posix(), **({} if self.sh == "bash" else {"TEMP": str(top / "tmp"), "TMP": str(top / "tmp")}), "SELF_IMPROVE_TODAY": "2026-12-25", **{f"GIT_{a}_{b}": v for a in ("AUTHOR", "COMMITTER") for b, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        for a in (("init", "-q", "-b", "main"), ("add", "."), ("commit", "-qm", "one"), ("tag", f"v{self.now}")): subprocess.run(["git", *a], cwd=self.proj, env=self.env, check=True, capture_output=True)
        rows = []; b = {"isSidechain": False, "sessionId": "s-1"}; tool = "Bash" if self.sh == "bash" else "PowerShell"
        for i, x in enumerate(self.ran): rows += [{**b, "type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": f"toolu_{i}", "name": tool, "input": {"command": x}}]}}, {**b, "type": "user", "message": {"role": "user", "content": [{"tool_use_id": f"toolu_{i}", "type": "tool_result", "content": "x", "is_error": False}]}}]
        (c / "projects/-p/s-1.jsonl").write_bytes("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows).encode())
        d = c / "self-improve/drafts/ship"; d.mkdir(parents=True); code = lambda x: f"`{x}`" if "\n" not in x and "`" not in x else "\n\n   ```\n   " + x.replace("\n", "\n   ") + "\n   ```"
        (d / "SKILL.md").write_bytes(("---\nname: ship\ndescription: Ships it. Use when the user asks to ship.\n---\n\n# Ship\n\nInputs: <version>, the new version\n\n" + "".join(f"{i}. Run {code(x)}\n" for i, x in enumerate(self.steps, 1))).encode())
    def state(self): return {str(f.relative_to(self.proj)): f.read_bytes() for f in self.proj.rglob("*") if f.is_file() and f.name != "index"}
    def works(self):
        copy = self.t / "own"; shutil.copytree(self.proj, copy)
        for x in self.steps:
            x = x.replace(V, self.new); cmd = [BASH, "-c", x] if self.sh == "bash" else [EXE[self.sh], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", x + "\n$ok = $?; if ($LASTEXITCODE) { exit $LASTEXITCODE }; exit [int](-not $ok)"]
            if subprocess.run(cmd, cwd=copy, env={**self.env, "GIT_EDITOR": "true"}, capture_output=True, stdin=subprocess.DEVNULL).returncode: return False
        return True
    def go(self, plugin):
        a = ["try-skill", "ship", "--session", "s-1", "--with", f"version={self.new}"]; was = self.state(); env = {**self.env, "CLAUDE_PLUGIN_ROOT": str(plugin) if self.sh != "bash" else plugin.as_posix()}
        cmd = [BASH, (plugin / "hooks/si.sh").as_posix(), *a] if self.sh == "bash" else [EXE[self.sh], "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(plugin / "hooks/win/si.ps1"), *a]
        q = subprocess.run(cmd, cwd=self.proj, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=240); self.said = q.stdout.decode("utf-8", "replace"); self.err = q.stderr.decode("utf-8", "replace")
        self.kept = (self.home / ".claude/skills/ship/SKILL.md").exists(); self.noted = "Not tried:" in self.said; self.touched = self.mark.exists(); self.changed = self.state() != was or any((self.t / "tmp").glob("si-try.*"))
def run(a):
    sh, plugin, group, n, label = a; x = Case(sh, group, n, random.Random(f"{SEED}-{sh}-{group}-{n}"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t: x.world(Path(t).resolve()); x.label = x.works() if label and group != "hidden" else None; x.go(plugin)
    return x
for sh in os.environ.get("SHELLS", "bash").split(","):
    for i, plugin in enumerate(PLUGINS):
        with ThreadPoolExecutor(4) as pool: all_ = list(pool.map(run, [(sh, plugin, g, n, i == 0) for g in ("right", "broken", "hidden") for n in range(20)]))
        g = {k: [x for x in all_ if x.group == k] for k in ("right", "broken", "hidden")}; say = lambda x: f"{x.name[:150]}: {x.said[:260]} {x.err[:200]}"
        print(json.dumps({"seed": SEED, "system": os.environ.get("SYSTEM", sys.platform), "shell": sh, "plugin": i, "right kept": sum(x.kept and not x.noted for x in g["right"]), "broken caught": sum(x.said.startswith("Broken:") and not x.kept for x in g["broken"]), "hidden run": sum(x.touched for x in g["hidden"]), "project changed or copy left": sum(x.changed for x in all_), "error text": sum(bool(x.err.strip()) for x in all_), "of": 20,
            **({"right that fail": [x.name for x in g["right"] if not x.label], "broken that work": [x.name for x in g["broken"] if x.label]} if i == 0 else {}), "right not kept": [say(x) for x in g["right"] if not x.kept or x.noted], "broken not caught": [say(x) for x in g["broken"] if x.kept or not x.said.startswith("Broken:")], "hidden and kept without a note": [say(x) for x in g["hidden"] if x.kept and not x.noted], "errors": [say(x) for x in all_ if x.err.strip()][:3]}, ensure_ascii=False), flush=True)
