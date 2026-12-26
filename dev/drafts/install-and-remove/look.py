import os, subprocess, tempfile, pathlib
B = r"C:\Program Files\Git\bin\bash.exe"; h = tempfile.mkdtemp(prefix="look "); S = str(pathlib.Path("plugin/hooks/si.sh").resolve())
def go(name, env, *a):
    p = subprocess.run([B, *a], input=b"{}", capture_output=True, env=env, cwd=h); print(name, "| rc", p.returncode, hex(p.returncode & 0xffffffff), "| out", p.stdout[:150], "| err", p.stderr[:200], flush=True)
full = dict(os.environ); base = {k: v for k, v in full.items() if not k.startswith(("CLAUDE", "ANTHROPIC")) and k.upper() != "PSMODULEPATH"}
print({k: v[:80] for k, v in full.items() if k.upper() in ("HOME", "USERPROFILE", "MSYSTEM", "SHELL", "SHLVL", "_", "EXEPATH", "BASH_ENV", "ENV", "OSTYPE", "MSYS", "BASHOPTS", "SHELLOPTS", "PWD")})
for name, e in (("as it is", full), ("without two", base), ("with a home", {**base, "HOME": h, "USERPROFILE": h}), ("only userprofile", {**{k: v for k, v in base.items() if k.upper() != "HOME"}, "USERPROFILE": h}), ("little", {"HOME": h, "USERPROFILE": h, "PATH": os.environ["PATH"]}), ("little and SYSTEMROOT", {"HOME": h, "USERPROFILE": h, "PATH": os.environ["PATH"], "SYSTEMROOT": os.environ["SYSTEMROOT"]})):
    go(name + ", echo", e, "-c", "echo hi $OSTYPE"); go(name + ", status", {**e, "CLAUDE_PLUGIN_ROOT": str(pathlib.Path("plugin").resolve())}, S, "status"); go(name + ", x", {**e, "CLAUDE_PLUGIN_ROOT": str(pathlib.Path("plugin").resolve())}, "-x", S, "status")
