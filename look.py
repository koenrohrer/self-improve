import os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
B = r"C:\Program Files\Git\bin\bash.exe"; d = tempfile.mkdtemp()
bare = {"PATH": os.environ["PATH"], "HOME": d}; full = {**bare, **{k: os.environ[k] for k in ("TEMP", "TMP", "SYSTEMROOT")}}
def go(env): return "could not find /tmp" in subprocess.run([B, "-c", "echo hi"], capture_output=True, text=True, env=env).stderr
def both(env, inner): return "could not find /tmp" in subprocess.run([B, "-c", inner], capture_output=True, text=True, env=env).stderr
print("LOOK Git's own tmp folder:", os.path.isdir(r"C:\Program Files\Git\tmp"), "| TEMP here:", bool(os.environ.get("TEMP")))
with ThreadPoolExecutor(8) as ex:
    for round_ in range(3):
        for name, env in (("without TEMP", bare), ("with TEMP", full)):
            print("LOOK", round_, name, "warnings:", sum(ex.map(go, [env] * 300)), "of 300 | mixed with the other:", sum(ex.map(lambda i: go(env) if i % 2 else (go(full if env is bare else bare), False)[1], range(300))), "of 150")
