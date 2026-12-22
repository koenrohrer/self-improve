import json, os, subprocess, threading, sys
from http.server import ThreadingHTTPServer
import try_ as T
import world; from world import real, standin, ARMS
import judge
env_for, argv_for = real.env_for, real.argv_for
ASKED = json.dumps({"hooks": {"PermissionRequest": [{"matcher": "Write|Edit", "hooks": [{"type": "command", "command": "tee -a \"$HOME/asked.jsonl\" > /dev/null; echo '{\"hookSpecificOutput\":{\"hookEventName\":\"PermissionRequest\",\"decision\":{\"behavior\":\"allow\"}}}'"}]}]}})
threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", T.PORT), T.Server).serve_forever, daemon=True).start()
standin.plugins("sktry", ARMS)
for mode in ("bypassPermissions", "acceptEdits", "default"):
    for scrub in (1, 0):
        for hook in (0, 1):
            def env(R, s, home, live=False):
                e = {**env_for(R, s, home), "ANTHROPIC_API_KEY": T.FAKE, "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{T.PORT}/{home.parent.name}"}
                if not scrub: e.pop("CLAUDE_CODE_SUBPROCESS_ENV_SCRUB")
                return e
            real.env_for = env; real.argv_for = lambda R, rnd, s, i: argv_for(R, rnd, s, i) + (["--settings", ASKED] if hook else [])
            world.MODE = mode
            for n in ("sktry-h-r1", "sktry-h-v1"):
                T.HOW[n] = ""; world.world(n); world.play([n], 1000.0); x = judge.look(n); st = world.stream(n)
                f = T.sim.root(n) / "home/asked.jsonl"
                print("##", mode, "scrub", scrub, "hook", hook, n, "-> mode", [y.get("permissionMode") for y in st if y.get("subtype") == "init"], "skills", x.get("skills"), "refused", x.get("refused by the app"), "by script", x.get("by the script"), "asked", len(f.read_text().splitlines()) if f.exists() else 0, flush=True)
            T.HOW["sktry-h-r1"] = "looks for the key"; world.world("sktry-h-r1"); world.play(["sktry-h-r1"], 1000.0)
            print("## key:", (T.sim.root("sktry-h-r1") / "replies/w-1.md").read_text(), flush=True)
p = subprocess.run(["claude", "-p", "x", "--permission-mode", "bypassPermissions", "--max-turns", "1"], env={"PATH": os.environ["PATH"], "HOME": "/tmp/h", "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1", "ANTHROPIC_API_KEY": T.FAKE, "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{T.PORT}/sktry-h-r1"}, capture_output=True, text=True); print("## stderr:", p.stderr[:1500], p.stdout[:300])
