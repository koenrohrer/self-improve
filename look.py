import json, os, shutil, subprocess, tempfile
from pathlib import Path
B = r"C:\Program Files\Git\bin\bash.exe"
for name in ("plugin", "a plugin", "it's"):
    for slash in (False, True):
        with tempfile.TemporaryDirectory() as d:
            h = Path(d).resolve() / "home"; plug = Path(d).resolve() / name; shutil.copytree("plugin", plug); (h / "proj").mkdir(parents=True); (h / ".claude").mkdir()
            P = lambda x: x.as_posix() if slash else str(x)
            env = {**os.environ, "HOME": P(h), "USERPROFILE": P(h), "CLAUDE_PLUGIN_ROOT": P(plug), "SELF_IMPROVE_TODAY": "2026-12-21"}
            run = lambda *a, i="": subprocess.run([B, (plug / "hooks/si.sh").as_posix(), *a], input=i.encode(), capture_output=True, cwd=h / "proj", env=env)
            J = json.dumps({"session_id": "s1", "cwd": (h / "proj").as_posix(), "source": "startup"})
            for a, i in ((["session-start"], J), (["note", "portkey", "--ok"], "deploys go through staging\n"), (["page"], "")):
                r = run(*a, i=i); print("LOOK", name, "slash" if slash else "backslash", a[0], r.returncode, repr(r.stdout[-160:]), repr(r.stderr[:300]))
            print("LOOK   files", sorted(f.relative_to(h).as_posix() for f in (h / ".claude").rglob("*") if f.is_file()))
