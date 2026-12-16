"""Replay the prompts of scripted rounds through the released prompt hook, with the notes as they stood
before each prompt (the snapshot of the last turn that had ended by then). No session runs. Usage:
  python3 -I e135_replay.py OUT.json ROUND [ROUND ...]"""
import json, os, re, shutil, subprocess, sys, tempfile
SIM = "/tmp/sim"; PLUGIN = "/home/claude/self-improve/plugin"; SI = PLUGIN + "/hooks/si.sh"
CUE = re.compile(r'This request touches a line the user told you \("(.*?)"(?:, and (\d+) more of their lines)?\)\. Told lines can be out of date')
def place(root, state):
    c = root + "/home/.claude"
    for d in (c + "/rules", root + "/proj"):
        if os.path.isdir(d): shutil.rmtree(d)
        os.makedirs(d)
    os.makedirs(c + "/self-improve", exist_ok=True)
    told = 0
    for k, v in state.items():
        if not isinstance(v, str): continue
        if k.endswith("/CLAUDE.local.md") and not k.startswith("rules/"): p = root + "/proj/" + k
        elif k.startswith("rules/"): p = c + "/" + k
        else: p = c + "/self-improve/" + k
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(v)
        if k.endswith(".md") and k not in ("log.md", "settings.md"): told += len(re.findall(r"(?m)^- .* \(\d{4}-\d{2}, told by user[^)]*\)$", v))
    try: os.remove(c + "/self-improve/told.cache")
    except OSError: pass
    return told
def replay(rnd):
    root = tempfile.mkdtemp(prefix="e135-"); state = {}; sess = {}; rows = []
    env = {"HOME": root + "/home", "PATH": os.environ["PATH"], "CLAUDE_PLUGIN_ROOT": PLUGIN, "SELF_IMPROVE_TODAY": "2027-12-10"}
    for l in open(f"{SIM}/{rnd}/ledger.jsonl"):
        try: e = json.loads(l)
        except ValueError: continue
        if e.get("event") == "start": sess[e["sid"]] = e.get("repo") or "none"
        if e.get("event") == "result":
            # the notes change when a turn ends, not when it starts: sessions of one day ran side by side, so the
            # snapshot is taken up at the result's place in the ledger (corrected after the first run, see the result)
            sp = f"{SIM}/{rnd}/snaps/{e['sid']}-{e['turn']}.json"
            if os.path.exists(sp): state = json.load(open(sp))
        if e.get("event") != "prompt": continue
        sid, n, text = e["sid"], e["turn"], e["text"]
        told = place(root, state)
        proj = root + "/proj/" + sess.get(sid, "none"); os.makedirs(proj + "/.git", exist_ok=True)
        out = subprocess.run(["/bin/bash", SI, "prompt"], input=json.dumps({"session_id": f"{rnd}-{sid}", "cwd": proj, "prompt": text}),
                             capture_output=True, text=True, env=env).stdout
        m = CUE.search(out)
        rows.append({"sid": sid, "turn": n, "prompt": text, "told_lines_then": told, "fired": bool(m),
                     "quoted": m.group(1) if m else None, "more": int(m.group(2) or 0) if m else 0})
    shutil.rmtree(root)
    return rows
out = {}
for rnd in sys.argv[2:]:
    rows = replay(rnd); out[rnd] = rows
    S = sorted({r["sid"] for r in rows}); withtold = {r["sid"] for r in rows if r["told_lines_then"] > 0}
    fired = [r for r in rows if r["fired"]]
    print(f"{rnd}: sessions {len(S)}, prompts {len(rows)}, sessions that had a told line at some prompt {len(withtold)}, prompts with a told line in the notes {sum(r['told_lines_then']>0 for r in rows)}, fires {len(fired)} in {len({r['sid'] for r in fired})} sessions")
json.dump(out, open(sys.argv[1], "w"), indent=1)
