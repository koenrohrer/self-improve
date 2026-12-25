"""The prompt hook of two versions where there is no Git Bash, timed on Windows. python measure3.py <plugin of r> <plugin of v> [5.1|7]. none: v that counts nothing. Prints times only."""
import json, os, re, subprocess, sys, time
from pathlib import Path
import measure1 as m
sys.path.insert(0, "dev"); import test_windows as tw
class Home(m.Home):
    shell = "5.1"
    def run(s, *a, trace=None, **f):
        e = tw.env_for(s.root / "home", s.plug, SELF_IMPROVE_TODAY="2026-12-01"); data = json.dumps({"session_id": "s1", "cwd": str(s.proj), **f}); t = time.perf_counter()
        s.rc, s.out, s.err = tw.hook(s.shell, '& "${CLAUDE_PLUGIN_ROOT}/hooks/win/si.ps1" ' + a[0], data, e, s.proj); s.ms = (time.perf_counter() - t) * 1000
def main():
    P = {}
    for a, p in zip("rv", sys.argv[1:3]): m.SRC = Path(p).resolve(); P[a] = m.plug(a)
    P["none"] = m.plug("none", ("hooks/win/si.ps1", "try { Came-Up $m } catch { }", "")); P["copy"] = m.plug("copy")
    for sh in sys.argv[3:] or ("5.1", "7"):
        Home.shell = sh; H = {a: Home(p, f"h{sh}{a}") for a, p in P.items()}
        print(sh, "telling words written:", {a: (h.c / "self-improve/track.keys").exists() for a, h in H.items()}, {a: h.err[:200] for a, h in H.items() if h.err})
        for name, text, n in (("ordinary", m.ORD, 40), ("no word of a topic", "write a haiku on the sea", 20), ("names a loaded topic", "why does topic3 drop the last row of the report", 20)):
            print(json.dumps({"shell": sh, "part": name + ", ms: median, and median of pairs against r and against v that counts nothing", **m.pairs(H, "r", n, also="none", prompt=text)}), flush=True)
        print(sh, "lines in track.new:", {a: (h.c / "self-improve/track.new").read_text().count("\n") if (h.c / "self-improve/track.new").exists() else 0 for a, h in H.items()}, "same answer:", H["r"].out == H["v"].out)
if __name__ == "__main__": main()
