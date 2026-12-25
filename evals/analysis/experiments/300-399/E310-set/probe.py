#!/usr/bin/env python3
"""On which messages does the hook put its line on a small model? By script, no model. The plan: plan.md.

  probe.py <plugin folder> [<plugin folder with variant.patch>]

Counts per kind of message, for each plugin folder: messages with the line "this request may ...". Material: the messages of
experiment 303, the sets of experiments 2 to 5, the held-out set, and all messages of evals/harness/rounds (no labels)."""
import ast, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = next(p for p in Path(__file__).resolve().parents if (p / "plugin/hooks/si.sh").exists())
D, S = R / "evals/analysis/data", R / "evals/analysis/experiments/300-399/E303-set"
read = lambda p: json.loads(p.read_text(encoding="utf-8"))
several = lambda t: re.search(r"[.!?;]\s+\S", t) is not None


def material():
    out, rows = [], [json.loads(l) for l in (S / "sessions.jsonl").read_text(encoding="utf-8").splitlines()]
    lost = {m["id"] for r in rows for t, m in enumerate(r["messages"], 1) if t > 1 and r["arm"] == "plugin" and r["model"] == "haiku" and m["kind"] == "lasting" and not m["reader 1"]["held"] and not m["hook's line"]}
    for x in read(S / "messages.json"):
        out.append((f"E303, {x['kind']}", x["text"]))
        if x["id"] in lost: out.append(("E303, lost by Haiku without a line, not in the first message", x["text"]))
    for b in (3, 4, 5): out += [(f"E{b if b > 3 else 3} set, " + ("to keep" if x["label"] == "keep" else "one task only"), x["text"]) for x in read(D / f"batch{b}.json")]
    out += [("held-out, " + ("to keep" if x["label"] == "keep" else "nothing to keep"), x["text"]) for x in read(D / "heldout.json")]
    out += [("E2 set, nothing to keep", x["text"]) for x in read(D / "batch2.json") if x["label"] == "none"]
    seen = {}
    for f in sorted((R / "evals/harness/rounds").glob("*.py")):
        try: tree = ast.parse(f.read_text(encoding="utf-8"))
        except SyntaxError: continue
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "T":
                t = next((a.value for a in n.args[:2] if isinstance(a, ast.Constant) and isinstance(a.value, str) and len(a.value.split()) >= 3), None)
                if t: seen[t] = 1
    return out + [("old rounds, no labels", t) for t in seen]


def line(plug, text, small=True):
    h = Path(tempfile.mkdtemp()); (h / ".claude/self-improve/sessions").mkdir(parents=True); (h / "w").mkdir()
    if small: (h / ".claude/self-improve/sessions/S1.small").write_text("")
    cmd = read(plug / "hooks/hooks.json")["hooks"]["UserPromptSubmit"][0]["hooks"][0]["command"]
    out = subprocess.run(["bash", "-c", cmd], input=json.dumps({"prompt": text, "session_id": "S1", "cwd": str(h / "w"), "hook_event_name": "UserPromptSubmit"}, ensure_ascii=False),
                         capture_output=True, text=True, env={"HOME": str(h), "CLAUDE_PLUGIN_ROOT": str(plug), "PATH": os.environ["PATH"], "SELF_IMPROVE_TODAY": "2027-09-08"}).stdout
    shutil.rmtree(h); return out


def main():
    plugs = [Path(p).resolve() for p in sys.argv[1:]] or sys.exit(__doc__)
    m = material(); T = {}
    with ThreadPoolExecutor(8) as ex: got = [list(ex.map(lambda x: "this request may" in line(p, x[1]), m)) for p in plugs]
    for i, (k, t) in enumerate(m):
        r = T.setdefault(k, [0, 0] + [0] * len(plugs)); r[0] += 1; r[1] += several(t)
        for j in range(len(plugs)): r[2 + j] += got[j][i]
    print(f"{'':62}{'all':>5}{'several sentences':>19}" + "".join(f"{'line, ' + str(j + 1):>9}" for j in range(len(plugs))))
    for k, r in T.items(): print(f"{k:62}{r[0]:>5}{r[1]:>19}" + "".join(f"{x:>9}" for x in r[2:]))
    if len(plugs) == 2:
        with ThreadPoolExecutor(8) as ex: same = sum(ex.map(lambda x: line(plugs[0], x[1], False) == line(plugs[1], x[1], False), m))
        print(f"not a small model: the same output for {same} of {len(m)}")


if __name__ == "__main__": main()
