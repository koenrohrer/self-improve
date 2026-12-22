"""Experiment 205: can the notes page be read. python3 E205-probe.py <plugin of r> <plugin of v>, with SEED. Made-up homes in random states; prints counts only."""
import json, os, random, re, shutil, subprocess, sys, tempfile
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"
ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "40"))
OUT = {"part": "page", "homes": N, "notes on in Codex or Copilot": 0, "pages built": {"r": 0, "v": 0}, "data cannot be read": {"r": 0, "v": 0}, "of these with the notes on in another app": {"r": 0, "v": 0}, "a note just saved is missing": {"r": 0, "v": 0}, "page and stamp differ": {"r": 0, "v": 0}, "homes where r is readable": 0, "of these the same but for number and time": 0}
for s in range(N):
    got = {}
    for arm in ARMS:
        rnd = random.Random(SEED * 1000 + s); apps = [] if NT else rnd.choice([[], ["codex"], ["copilot"], ["codex", "copilot"]]); OUT["notes on in Codex or Copilot"] += bool(apps) and arm == "v"
        with tempfile.TemporaryDirectory() as d:
            h = Path(d).resolve() / "home"; plug = Path(d).resolve() / rnd.choice(["plugin", "a plugin", "a région" if NT else "it's"]); shutil.copytree(ARMS[arm], plug); (h / "proj").mkdir(parents=True); [(h / x).mkdir() for x in (".claude", ".codex", ".copilot")]
            env = {**os.environ, "HOME": str(h), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": str(plug), "SELF_IMPROVE_TODAY": "2026-12-21"}
            run = lambda *a, i="": subprocess.run([BASH, (plug / "hooks/si.sh").as_posix(), *a], input=i.encode(), capture_output=True, cwd=h / "proj", env=env)
            J = json.dumps({"session_id": "s1", "cwd": (h / "proj").as_posix(), "source": "startup"}); run("session-start", i=J); pages = []; html = h / ".claude/self-improve/notes.html"
            def look():
                t = html.read_text(encoding="utf-8"); raw = t.split('id="data">', 1)[1].split("</script>", 1)[0]; OUT["pages built"][arm] += 1
                try: n = json.loads(raw)["build"]
                except ValueError: OUT["data cannot be read"][arm] += 1; OUT["of these with the notes on in another app"][arm] += bool(apps); pages.append("broken"); return
                OUT["page and stamp differ"][arm] += f'("{n}")' not in (html.parent / "notes.stamp.js").read_text(encoding="utf-8")
                OUT["a note just saved is missing"][arm] += last not in raw
                raw = re.sub(r'"(build|generated)":"[^"]*"', "", raw); pages.append(re.sub(r"tmp\w{8}", "tmp", raw))
            last = "deploys go through staging"; run("note", "portkey", "--ok", i="deploys go through staging\n"); run("page"); look()
            for x in apps: run("agents", "on", x)
            for u in range(4):
                last = f"fact {u} "
                run("note", rnd.choice(["portkey", "grafana", "about-me"]), "--ok", i=f"fact {u} \"quoted\" & <b>\n"); how = rnd.choice(["session-start", "session-start", "page", "page-refresh"]); os.utime(html, (1, 1)); run(how, i="" if how == "page" else J)
                if html.stat().st_mtime > 1: look()
            got[arm] = pages
    if "broken" not in got["r"]: OUT["homes where r is readable"] += 1; OUT["of these the same but for number and time"] += got["r"] == got["v"]
print(json.dumps(OUT), flush=True)
