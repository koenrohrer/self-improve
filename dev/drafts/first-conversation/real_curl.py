"""The real curl of this machine with sync_hidden (row 148): GitHub itself about a public repo, and a small server's answers in the place of GitHub's. A trial, by script only."""
import http.server, os, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
R = Path(__file__).resolve().parents[3]; LIB = R / "plugin/hooks/lib/sync-git.sh"; sys.path.insert(0, str(R / "dev"))
from test_sync import BASH
ANSWER = {"now": ""}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        b = ANSWER["now"].encode()
        if ANSWER["now"] == "slow": time.sleep(14)
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
sy = tempfile.mkdtemp(); bad = 0
def ask(code, url):
    t = time.time(); r = subprocess.run([BASH, "-c", f'SY="$1"; . "$2"; {code}; sync_hidden "$3"; echo "$?"', "x", Path(sy).as_posix(), LIB.as_posix(), url], capture_output=True, text=True)
    return r.stdout.strip().splitlines()[-1:] or [r.stderr], time.time() - t
def ok(n, c, d):
    global bad; bad += not c; print("ok  " if c else "FAIL", n, "" if c else d, flush=True)
print(subprocess.run([BASH, "-c", "command -v curl; curl --version | head -1"], capture_output=True, text=True).stdout)
r = subprocess.run([BASH, "-c", 'HOME="$1" curl -q -s --max-time 10 --max-filesize 1000000 --proto =https https://api.github.com/repos/koenrohrer/self-improve; echo " code $?"', "x", Path(sy).as_posix()], capture_output=True, text=True).stdout
ok("GitHub answers the plugin's own call", '"private": false' in r and r.rstrip().endswith("code 0"), r[:400] + r[-60:])
a = ask(":", "https://github.com/koenrohrer/self-improve"); ok("a public repo stays public", a[0] == ["1"], a)
# the plugin's words to curl stay as they are; only the address and the protocol are turned to the small server
turn = f'curl() {{ local a=(); while [ $# -gt 1 ]; do [ "$1" != "=https" ] || set -- "=http" "${{@:2}}"; a+=("$1"); shift; done; command curl "${{a[@]}}" "http://127.0.0.1:{srv.server_address[1]}/"; }}'
def says(p, n="o/r"): return '{\n  "id": 1,\n  "name": "r",\n  "full_name": "' + n + '",\n  "private": ' + p + ',\n  "owner": {}\n}\n'
for n, body, want in (("private", says("true"), "0"), ("private, with line ends of Windows", says("true").replace("\n", "\r\n"), "0"), ("public", says("false"), "1"), ("another repo", says("true", "o/other"), "1"), ("too large", says("true") + " " * 1100000, "1")):
    ANSWER["now"] = body; a = ask(turn, "https://github.com/o/r"); ok(f"the real curl, answer '{n}'", a[0] == [want], a)
ANSWER["now"] = "slow"; a = ask(turn, "https://github.com/o/r"); ok("no answer: refused after some 10 seconds", a[0] == ["1"] and 8 < a[1] < 13.5, a)
shutil.rmtree(sy, ignore_errors=True); sys.exit(bool(bad))
