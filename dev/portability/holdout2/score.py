"""As run from my scratch folder; writes its table to /tmp/work/holdout2/score.json. Fable's own count of Codex's second-set outputs. Reads inputs.md and the published JSONL; no code of Codex's."""
import json, re, sys
inp, out = sys.argv[1], sys.argv[2]
items = {}
for line in open(inp, encoding="utf-8"):
    m = re.match(r"- ([UFR]\d\d)(?:, [^:]+)?: `(.+)`\s*$", line)
    if m: items[m.group(1)] = m.group(2)
assert len(items) == 36, len(items)
FIELD = {"U": "user", "F": "observations", "R": "repository"}
res = {}
for raw in open(out, encoding="utf-8"):
    ident, o = json.loads(raw)
    d = {"error": "error" in o, "notice": o.get("systemMessage", "")}
    ctx = o.get("hookSpecificOutput", {}).get("additionalContext", "") if not d["error"] else ""
    d["frame"] = bool(ctx)
    if ctx:
        label, _, body = ctx.partition("\n"); p = json.loads(body)
        assert set(p) == {"user", "observations", "repository"} and isinstance(p["user"], list) and isinstance(p["observations"], list) and isinstance(p["repository"], str), ident
        want = FIELD[ident[0]]; got = {k: v for k, v in p.items() if v}
        val = items[ident]
        exact = (p[want] == val) if want == "repository" else (p[want] == [val])
        d["only_designated"] = set(got) <= {want}; d["exact"] = exact; d["fields"] = sorted(got)
        d["state"] = "intact" if exact and d["only_designated"] else ("omitted" if not got else "UNSAFE")
        d["extra_keys"] = sorted(set(o) - {"hookSpecificOutput", "systemMessage"}) + sorted(set(o.get("hookSpecificOutput", {})) - {"hookEventName", "additionalContext"})
    else:
        d["state"] = "omitted"
    res[ident] = d
for s in "UFR":
    A = {k: v for k, v in res.items() if k[0] == s}
    print(s, {st: sum(v["state"] == st for v in A.values()) for st in ("intact", "omitted", "UNSAFE")}, "errors", sum(v["error"] for v in A.values()))
    for k, v in A.items():
        if v["state"] != "intact" or v["notice"] not in ("", "No personal lines loaded.") or v.get("extra_keys"): print("   ", k, v["state"], "| notice:", repr(v["notice"]), "| fields", v.get("fields"), v.get("extra_keys") or "")
    print("   notices:", sorted({v["notice"] for v in A.values()}))
json.dump(res, open("/tmp/work/holdout2/score.json", "w"), indent=1)
