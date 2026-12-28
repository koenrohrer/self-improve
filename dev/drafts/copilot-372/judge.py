#!/usr/bin/env python3
"""Experiment 372, the hooks: runs the plugin's own checks for VS Code's Copilot on Windows and judges them by plan.md.
judge.py TREE 5.1|7 new|old      judge.py TREE app new: the 14 checks in VS Code, which lies in C:\\vscode
TREE: the repo as joined, with the joined plugin (new) or the released one (old). Exit 0 when the condition holds."""
import json, re, subprocess, sys
tree, sh, which = sys.argv[1:]
NAMED = {"a notes file that another program holds: the rules and the other notes arrive, and that one is named",      # row 126
         "guard, a patch with a blank before the file's line: wanted 2",      # row 127
         "guard, the short name of .claude: wanted 2", "guard, the short name of CLAUDE.local.md: wanted 2", "guard, a patch with the short name: wanted 2",      # row 128 a
         "guard, a file with a key moved into the notes: wanted 2", "guard, the same, into the repo's notes: wanted 2", "guard, moved in, and the key goes out of another file only: wanted 2",      # row 128 b
         "guard, moved in, and one of two equal keys goes out: wanted 2", "guard, a file with a key moved into the notes while another program writes to it: wanted 2"}
TOTAL = 512
r = subprocess.run([sys.executable, "dev/test_copilot_windows.py", *(["app", r"C:\vscode"] if sh == "app" else ["hooks", sh])], cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); out = r.stdout.decode("utf-8", "replace").replace("\r\n", "\n"); print(out, flush=True)
if sh == "app":
    got = [json.loads(l) for l in out.split("\n") if l.startswith('{"part":"app"')]; seen = [(x.get("failed"), x.get("of")) for x in got]; good = seen == [(0, 14)] and r.returncode == 0
    print(f"CONDITION {'ok' if good else 'NOT MET'} | the plugin's own checks in VS Code: failed and of {seen}, wanted [(0, 14)]"); sys.exit(not good)
fails = [l[5:].split(" | ")[0].strip().removeprefix(f"PowerShell {sh}: ") for l in out.split("\n") if l.startswith("FAIL ")]; m = re.findall(r"(?m)^(\d+)/(\d+) passed$", out)
passed, total = map(int, m[-1]) if m else (0, 0); want = set() if which == "new" else NAMED
good = total == TOTAL and passed == total - len(want) and len(fails) == len(want) and set(fails) == want and r.returncode == (1 if want else 0)
print(f"CONDITION {'ok' if good else 'NOT MET'} | hooks, PowerShell {sh}, {which}: {passed} of {total}, failed {len(fails)}, wanted {len(want)}", "| not named:", sorted(set(fails) - want), "| named, but passed:", sorted(want - set(fails)))
sys.exit(not good)
