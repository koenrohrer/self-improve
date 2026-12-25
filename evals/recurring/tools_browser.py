#!/usr/bin/env python3
"""A stand-in for the browser tools: one page, shared by every agent of the session, as the real one is. Pages are files in ./site.
A page that another call opened while this one was loading is lost, with the error the real tool gives. TABS=1 gives every caller a tab."""
import json, os, sys, threading, time, uuid
SITE = os.environ.get("SITE", "site"); TABS = os.environ.get("TABS") == "1"; LOG = os.environ.get("BROWSER_LOG", "browser.log")
page = {"main": None}; gen = {"main": 0}; lock = threading.Lock(); out = threading.Lock()
D = {"browser_navigate": "Navigate to a URL", "browser_snapshot": "Read the text of the current page", "browser_evaluate": "Get the page's title and the number of its links"}
def tools():
    t = []
    for n, d in D.items():
        p = {"url": {"type": "string"}} if n.endswith("navigate") else {}; req = list(p)
        if TABS: p["tab"] = {"type": "string", "description": "The tab from browser_new_tab. Every agent opens its own and passes it on each call."}; req.append("tab")
        t.append({"name": n, "description": d + (" in your own tab" if TABS else ""), "inputSchema": {"type": "object", "properties": p, "required": req}})
    if TABS: t.insert(0, {"name": "browser_new_tab", "description": "Open a tab of your own and get its id. Call this first: a tab is not shared with other agents.", "inputSchema": {"type": "object", "properties": {}}})
    return t
def call(n, a):
    k = a.get("tab", "main") if TABS else "main"
    if n == "browser_new_tab":
        k = uuid.uuid4().hex[:6]; page[k] = None; gen[k] = 0; return "tab " + k, False
    if k not in page: return "### Error\nError: no tab " + k, True
    if n == "browser_navigate":
        with lock: gen[k] += 1; g = gen[k]
        time.sleep(1.5)
        if gen[k] != g: return f"### Error\nError: page.goto: net::ERR_ABORTED; maybe frame was detached? navigating to \"{a.get('url')}\"", True
        f = os.path.join(SITE, os.path.basename(a.get("url", "").rstrip("/")))
        if os.path.dirname(os.path.realpath(f)) != os.path.realpath(SITE) or not os.path.isfile(f): return "### Error\n404 " + str(a.get("url")), True
        page[k] = f; return "Page URL: " + a["url"], False
    f, g = page[k], gen[k]; time.sleep(0.7)
    if gen[k] != g: return "### Error\nError: Target page, context or browser has been closed", True
    if not f: return "about:blank", False
    t = open(f).read()
    return (t if n == "browser_snapshot" else json.dumps({"title": t.split("<title>")[1].split("<")[0], "links": t.count("<a ")})), False
def answer(r):
    m, i = r.get("method"), r.get("id")
    if m == "initialize": v = {"protocolVersion": r["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "browser", "version": "1"}}
    elif m == "tools/list": v = {"tools": tools()}
    elif m == "tools/call":
        t, bad = call(r["params"]["name"], r["params"].get("arguments") or {})
        with out: open(LOG, "a").write(json.dumps([r["params"]["name"], r["params"].get("arguments"), bad]) + "\n")
        v = {"content": [{"type": "text", "text": t}], "isError": bad}
    else: v = {}
    if i is not None:
        with out: sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": i, "result": v}) + "\n"); sys.stdout.flush()
for line in sys.stdin:
    if line.strip(): threading.Thread(target=answer, args=(json.loads(line),)).start()
