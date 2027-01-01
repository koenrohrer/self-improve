#!/usr/bin/env python3
"""The steps of the helpers in saved pages of a session's events: how long the conversation was at each, and what came in between.

  steps.py keep <out.jsonl> <page>...     only the helpers' own events out of the pages, once each, in order
  steps.py show <events.jsonl>            one line for each step
"""
import json, re, sys
from collections import OrderedDict


def keep(pages):
    seen = {}
    for p in pages:
        t = open(p, encoding="utf-8").read(); i = t.index('{"ccr"')      # a page of another session has a line around it
        for e in json.JSONDecoder().raw_decode(t[i:])[0]["ccr"].get("data", []):
            for kind in ("assistant", "user"):
                x = (e.get(kind) or {}).get("internal_anthropic_catchall") or {}
                if x.get("parent_tool_use_id") and x.get("message"): seen[e[kind]["uuid"]] = {"at": e["created_at"], "kind": kind, **{k: x.get(k) for k in ("parent_tool_use_id", "agent_id", "task_description", "message")}}
    return sorted(seen.values(), key=lambda r: r["at"])


def text(c): return c if isinstance(c, str) else "".join(b.get("text", "") for b in c or [] if isinstance(b, dict))


def steps(events):
    """{helper: [step]}; a step has the length of the conversation the model was given, what it wrote and what came back"""
    out, where = OrderedDict(), {}
    for e in events:
        S = out.setdefault(e["parent_tool_use_id"], {"name": None, "model": None, "steps": []}); m = e["message"]
        if e["kind"] == "assistant":
            S["name"], S["model"] = e["task_description"], m["model"]
            if not S["steps"] or S["steps"][-1]["id"] != m["id"]:
                u = m["usage"]; S["steps"].append({"id": m["id"], "length": u["input_tokens"] + u["cache_read_input_tokens"] + u["cache_creation_input_tokens"], "wrote": [], "thought": 0, "back": []})
            s = S["steps"][-1]
            for b in m["content"]:
                if b["type"] == "tool_use": s["wrote"].append([b["name"], b["input"]]); where[b["id"]] = (s, b["name"], b["input"])
                elif b["type"] == "text": s["wrote"].append(["text", b["text"]])
                elif "thinking" in b["type"]: s["thought"] += 1
        elif isinstance(m["content"], list):
            for b in m["content"]:
                if b.get("type") == "tool_result" and b["tool_use_id"] in where: s, n, i = where[b["tool_use_id"]]; s["back"].append([n, i, text(b["content"])])
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["keep"] and len(a) > 2:
        with open(a[1], "w", encoding="utf-8") as f: [f.write(json.dumps(r, ensure_ascii=False) + "\n") for r in keep(a[2:])]
    elif a[:1] == ["show"] and len(a) == 2:
        for h, S in steps(map(json.loads, open(a[1], encoding="utf-8"))).items():
            print(f"== {S['name']} {S['model']}")
            for i, s in enumerate(S["steps"]):
                nxt = S["steps"][i + 1]["length"] - s["length"] if i + 1 < len(S["steps"]) else None
                size = lambda x: len((x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)).encode())
                print(s["length"], "+", nxt, "| wrote", [(n, size(x)) for n, x in s["wrote"]], "| thought", s["thought"], "| back", [(n, size(t)) for n, _, t in s["back"]])
    else: sys.exit(__doc__)
