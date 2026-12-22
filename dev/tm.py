import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
B = r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt" else "/bin/bash"; root = Path(tempfile.mkdtemp()) / "plugin"; shutil.copytree(sys.argv[1], root)
p = root / "hooks/lib/page-edit.sh"; s = p.read_text(encoding="utf-8")
if os.name == "nt":
    def st(a, name, after=False):
        global s; assert s.count(a) == 1, a; m = f'echo "{name} $EPOCHREALTIME" >> "$SI/tm.txt"\n'; s = s.replace(a, a + "\n" + m if after else m + a)
    st('  body="$(printf', "start"); st('  if ! edits_read "$body"', "unescaped"); st("  edits_apply $((", "read"); st("  LEFT=$((n - i)); EFROM=$i", "applied"); st('  build_page "$dir"\n}', "before-page"); st("  printf '%s' \"self-improve: the user pasted edits from the notes page, and", "after-apply"); st("  printf '%s\\n%s' \"If the message", "end")
    s = s.replace('    if edit_one "$i"; then', '    echo "edit $EPOCHREALTIME" >> "$SI/tm.txt"\n    if edit_one "$i"; then')
    p.write_bytes(s.encode())
for n in (8, 12, 13, 100, 200, 400):
    h = Path(tempfile.mkdtemp()); (h / ".claude/rules").mkdir(parents=True); e = {**os.environ, "HOME": str(h), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": str(root), "SELF_IMPROVE_TODAY": "2026-12-08"}; f = h / ".claude/rules/tool.md"
    f.write_bytes(("<!-- managed by self-improve -->\n# tool\n\n" + "".join(f"- u{i} deploys go through staging and then they wait for the second approval of the owning team (2026-11, told by user)\n" for i in range(n + 4))).encode())
    def run(*a, i=""):
        t = time.time(); q = subprocess.run([B, (root / "hooks/si.sh").as_posix(), *a], input=i.encode(), capture_output=True, cwd=h, env=e); return round(time.time() - t, 2), q
    pg = run("page")[0]; key = (h / ".claude/self-improve/page.key").read_text().strip()
    text = f"Save these edits from my notes page ({key}):\n" + "".join(f"#e{i} change {f.as_posix()}\nold - u{i} deploys go through staging and then they wait for the second approval of the owning team (2026-11, told by user)\nnew u{i} deploys go through staging and wait for nobody, but the owning team is told in its channel first\n" for i in range(n)) + "End of the edits."
    hook = run("prompt", i=json.dumps({"session_id": "s", "cwd": str(h), "prompt": text}))[0]; d = h / ".claude/self-improve/page-edits.done"; done = d.read_text().count(" ok") if d.exists() else 0; m = []
    t = h / ".claude/self-improve/tm.txt"
    if t.exists():
        x = [l.split() for l in t.read_text().split("\n") if l]; m = [f"{a[0]}+{float(b[1]) - float(a[1]):.2f}" for a, b in zip(x, x[1:])]
    print("TM", n, "hook", hook, "done", done, "note", run("note", "tool", "--ok", i="one more\n")[0], "page", pg, "plain", run("prompt", i=json.dumps({"session_id": "s", "prompt": "hi"}))[0], " ".join(m), flush=True)
