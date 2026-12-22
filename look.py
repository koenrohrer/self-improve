import os, shutil, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
B = r"C:\Program Files\Git\bin\bash.exe"
def env(home, temp): return {"PATH": os.environ["PATH"], "HOME": home, "USERPROFILE": home, "SYSTEMROOT": os.environ["SYSTEMROOT"], **({k: os.environ[k] for k in ("TEMP", "TMP")} if temp else {})}
def go(e, inner="echo hi"): return "could not find /tmp" in subprocess.run([B, "-c", inner], capture_output=True, text=True, env=e).stderr
for round_ in range(3):
    for temp in (False, True):
        time.sleep(2)                                             # every bash gone: the shared record is made anew
        first, other = tempfile.mkdtemp(), tempfile.mkdtemp()
        holder = subprocess.Popen([B, "-c", "sleep 12; true"], env=env(first, temp)); time.sleep(1.5)
        where = subprocess.run([B, "-c", "cygpath -w /tmp"], capture_output=True, text=True, env=env(other, temp)).stdout.strip()
        with ThreadPoolExecutor(4) as ex:
            before = sum(ex.map(go, [env(other, temp)] * 40)); shutil.rmtree(first, ignore_errors=True)
            after = sum(ex.map(go, [env(other, temp)] * 40))
        holder.wait()
        print("LOOK", round_, "with TEMP" if temp else "without TEMP", "| /tmp is in the first one's home:", os.path.basename(first).lower() in where.lower(), "| warnings before that home is deleted:", before, "of 40, after:", after, "of 40", flush=True)
