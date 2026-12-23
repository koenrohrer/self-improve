"""python filters.py <plugin> <words|all>: writes the PowerShell filters of hooks.json anew. words: .claude, CLAUDE.local.md and the names of the folders behind it; all: none."""
import json, sys
f = sys.argv[1] + "/hooks/hooks.json"; h = json.load(open(f, encoding="utf-8"))
for m in h["hooks"]["PreToolUse"]:
    if m.get("matcher") == "PowerShell":
        x = {k: v for k, v in m["hooks"][0].items() if k != "if"}; w = ["*.claude*", "*CLAUDE.local.md*", "*rules*", "*skills*", "*self-improve*", "*memory*"]
        m["hooks"] = [x] if sys.argv[2] == "all" else [{"type": x["type"], "if": f"PowerShell({i})", **{k: v for k, v in x.items() if k != "type"}} for i in w]
open(f, "w", encoding="utf-8", newline="\n").write(json.dumps(h, indent=2, ensure_ascii=False) + "\n")
