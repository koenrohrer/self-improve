#!/usr/bin/env python3
"""Row 111: probe.py <plugin> [layout ...]. In which layouts does the first repo note make AGENTS.md load, where it was not loaded before? In the real Claude Code (EXE, or claude from PATH) with a stand-in for the model's server; made-up homes and repos, no account.
A line per layout: the rules a session is given, the first line of the new CLAUDE.local.md, the rules a session is given then, and whether the note came along. DIFF: not the same rules. Looks only, judges nothing. Run on Linux; not tried on a Mac, not made for Windows."""
import json,os,shutil,subprocess,sys,tempfile,threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
EXE=os.environ.get("EXE") or shutil.which("claude"); HEARD={}; top=Path(tempfile.mkdtemp(prefix="lay-")).resolve(); PL=Path(sys.argv[1]).resolve()
class S(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s): s.send_response(404); s.send_header("content-length","0"); s.end_headers()
    do_HEAD=do_GET
    def do_POST(s):
        b=json.loads(s.rfile.read(int(s.headers.get("content-length",0))) or b"{}"); t=json.dumps([b.get("system"),b.get("messages")])
        if "count_tokens" in s.path: return s.r('{"input_tokens":10}',"application/json")
        if b.get("tools"):
            for k in list(HEARD):
                if f"SESSION-{k}." in t: HEARD[k]+=t
        m={"id":"m","type":"message","role":"assistant","model":"m","content":[],"stop_reason":None,"stop_sequence":None,"usage":{"input_tokens":1,"output_tokens":1}}
        if not b.get("stream"): return s.r(json.dumps({**m,"content":[{"type":"text","text":"done"}],"stop_reason":"end_turn"}),"application/json")
        ev=[("message_start",{"message":m}),("content_block_start",{"index":0,"content_block":{"type":"text","text":""}}),("content_block_delta",{"index":0,"delta":{"type":"text_delta","text":"done"}}),("content_block_stop",{"index":0}),("message_delta",{"delta":{"stop_reason":"end_turn","stop_sequence":None},"usage":{"output_tokens":5}}),("message_stop",{})]
        s.r("".join(f"event: {k}\ndata: {json.dumps({**d,'type':k})}\n\n" for k,d in ev),"text/event-stream")
    def r(s,x,k): b=x.encode(); s.send_response(200); s.send_header("content-type",k); s.send_header("content-length",str(len(b))); s.end_headers(); s.wfile.write(b)
srv=ThreadingHTTPServer(("127.0.0.1",0),S); threading.Thread(target=srv.serve_forever,daemon=True).start()
def put(p,name): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(f"Rule RULE-{name}-END\n")
def ln(a,to): a.parent.mkdir(parents=True,exist_ok=True); a.symlink_to(to)
# layout(h) -> (repo, HOME, CONF or None); every repo has an AGENTS.md
def std(h,r="work/repo"): R=h/r; put(R/"AGENTS.md","AGENTS"); return R
L={}
def lay(f): L[f.__name__]=f; return f
@lay
def plain_user_file(h): put(h/".claude/CLAUDE.md","USER"); return std(h),h,None
@lay
def user_is_link_to_repo(h): R=std(h); put(R/"CLAUDE.md","BOTH"); ln(h/".claude/CLAUDE.md",R/"CLAUDE.md"); return R,h,None
@lay
def repo_is_link_to_user(h): R=std(h); put(h/".claude/CLAUDE.md","BOTH"); ln(R/"CLAUDE.md",h/".claude/CLAUDE.md"); return R,h,None
@lay
def hard_link(h): R=std(h); put(R/"CLAUDE.md","BOTH"); (h/".claude").mkdir(exist_ok=True); os.link(R/"CLAUDE.md",h/".claude/CLAUDE.md"); return R,h,None
@lay
def user_is_link_to_repo_dotclaude(h): R=std(h); put(R/".claude/CLAUDE.md","BOTH"); ln(h/".claude/CLAUDE.md",R/".claude/CLAUDE.md"); return R,h,None
@lay
def user_is_link_to_above(h): R=std(h); put(h/"work/CLAUDE.md","BOTH"); ln(h/".claude/CLAUDE.md",h/"work/CLAUDE.md"); return R,h,None
@lay
def user_is_link_elsewhere(h): put(h/"dots/CLAUDE.md","USER"); ln(h/".claude/CLAUDE.md",h/"dots/CLAUDE.md"); return std(h),h,None
@lay
def dotclaude_is_link(h): put(h/"dots/claude/CLAUDE.md","USER"); ln(h/".claude",h/"dots/claude"); return std(h),h,None
@lay
def dotclaude_is_link_into_repo(h): R=std(h); put(R/".claude/CLAUDE.md","BOTH"); ln(h/".claude",R/".claude"); return R,h,None
@lay
def conf_link_to_dotclaude(h): put(h/".claude/CLAUDE.md","USER"); ln(h/"conf",h/".claude"); return std(h),h,h/"conf"
@lay
def conf_link_no_user_file(h): (h/".claude").mkdir(exist_ok=True); ln(h/"conf",h/".claude"); return std(h),h,h/"conf"
@lay
def conf_same_as_dotclaude(h): put(h/".claude/CLAUDE.md","USER"); return std(h),h,h/".claude"
@lay
def conf_slash(h): put(h/".claude/CLAUDE.md","USER"); return std(h),h,str(h/".claude")+"/"
@lay
def conf_dots(h): put(h/".claude/CLAUDE.md","USER"); return std(h),h,str(h)+"/work/../.claude"
@lay
def conf_other(h): put(h/".claude/CLAUDE.md","OLD"); put(h/"c2/CLAUDE.md","USER"); return std(h),h,h/"c2"
@lay
def conf_other_user_link_to_repo(h): R=std(h); put(R/"CLAUDE.md","BOTH"); ln(h/"c2/CLAUDE.md",R/"CLAUDE.md"); return R,h,h/"c2"
@lay
def conf_other_old_link_to_repo(h): R=std(h); put(R/"CLAUDE.md","BOTH"); ln(h/".claude/CLAUDE.md",R/"CLAUDE.md"); (h/"c2").mkdir(); return R,h,h/"c2"
@lay
def conf_dotclaude_is_link_to_conf(h): put(h/"c2/CLAUDE.md","USER"); ln(h/".claude",h/"c2"); return std(h),h,h/"c2"
@lay
def conf_is_repo_dotclaude(h): R=std(h); put(R/".claude/CLAUDE.md","USER"); return R,h,R/".claude"
@lay
def home_is_link(h): put(h/".claude/CLAUDE.md","USER"); a=h.parent/"hl"; ln(a,h); return std(h),a,None
@lay
def home_is_link_cwd_too(h): put(h/".claude/CLAUDE.md","USER"); a=h.parent/"hl"; ln(a,h); std(h); return a/"work/repo",a,None
@lay
def cwd_by_link(h): put(h/".claude/CLAUDE.md","USER"); a=h.parent/"hl"; ln(a,h); std(h); return a/"work/repo",h,None
@lay
def repo_is_home(h): put(h/".claude/CLAUDE.md","USER"); put(h/"AGENTS.md","AGENTS"); return h,h,None
@lay
def repo_is_home_conf_link(h): put(h/".claude/CLAUDE.md","USER"); put(h/"AGENTS.md","AGENTS"); ln(h.parent/"conf",h/".claude"); return h,h,h.parent/"conf"
@lay
def repo_is_dotclaude(h): put(h/".claude/CLAUDE.md","USER"); put(h/".claude/AGENTS.md","AGENTS"); return h/".claude",h,None
@lay
def repo_is_dotclaude_conf_link(h): put(h/".claude/CLAUDE.md","USER"); put(h/".claude/AGENTS.md","AGENTS"); ln(h/"conf",h/".claude"); return h/".claude",h,h/"conf"
@lay
def other_home_repo_file(h): put(h/".claude/CLAUDE.md","USER"); R=std(h); put(R/"CLAUDE.md","REPO"); return R,h,None
def ses(name,n,R,e):
    k=f"{name}-{n}"; HEARD[k]=""
    q=subprocess.run([EXE,"-p",f"SESSION-{k}. hello","--model","claude-sonnet-5-6"],env={**e,"PWD":str(R),"ANTHROPIC_BASE_URL":f"http://127.0.0.1:{srv.server_port}","ANTHROPIC_API_KEY":"not-a-key","CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC":"1","DISABLE_AUTOUPDATER":"1"},cwd=R,capture_output=True,timeout=100,stdin=subprocess.DEVNULL)
    g=HEARD.pop(k); assert g,(k,q.stdout[-200:],q.stderr[-200:])
    import re; return {m:g.count(f"RULE-{m}-END") for m in sorted(set(re.findall(r"RULE-(\w+)-END",g)))},"NOTE-MARK" in g
def run(name):
    h=top/name/"home"; h.mkdir(parents=True); R,H,C=L[name](h)
    e={**{k:v for k,v in os.environ.items() if not k.startswith(("CLAUDE","ANTHROPIC","GIT_")) and k not in("HOME","PWD","OLDPWD")},"HOME":str(H),"SELF_IMPROVE_TODAY":"2026-12-26"}
    if C: e["CLAUDE_CONFIG_DIR"]=str(C)
    d=Path(str(C)) if C else H/".claude"; (d/"self-improve").mkdir(parents=True,exist_ok=True); (d/"self-improve/settings.md").write_text("mode: auto\nsecret_guard: on\n")
    subprocess.run("git init -q",shell=True,cwd=R,env=e,check=True)
    try:
        b,_=ses(name,1,R,e); o=subprocess.run(["bash",str(PL/"hooks/si.sh"),"note","repo"],input="NOTE-MARK deploys go out on Monday\n",text=True,capture_output=True,cwd=R,env={**e,"PWD":str(R),"CLAUDE_PLUGIN_ROOT":str(PL)}); f=R/"CLAUDE.local.md"; first=f.read_text().splitlines()[0][:14] if f.exists() else "NO FILE "+(o.stdout+o.stderr)[:200]; a,n=ses(name,2,R,e)
        return name,b,first,a,n
    except Exception as x: return name,"ERR",str(x)[:300],None,None
only=sys.argv[2:] or list(L)
with ThreadPoolExecutor(4) as ex:
    for name,b,first,a,n in ex.map(run,only): print("OK  " if a is not None and set(a)==set(b) and n else "DIFF",f"{name:34}",b,"|",first,"|",a,n,flush=True)
shutil.rmtree(top,ignore_errors=True)
