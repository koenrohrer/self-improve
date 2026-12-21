import subprocess,tempfile,os,json,re
from pathlib import Path
B=r"C:\Program Files\Git\bin\bash.exe"
print(subprocess.run([B,"dev/cr_tmp.sh"],capture_output=True,text=True))
d=Path(tempfile.mkdtemp()); (d/".claude/rules").mkdir(parents=True); f=d/".claude/rules/w.md"; f.write_bytes(b"\xef\xbb\xbf<!-- managed by self-improve -->\r\n# W\r\n- a fact (2026-12, told by user)\r\n")
p=subprocess.run([B,"plugin/hooks/si.sh","page"],capture_output=True,text=True,env=dict(os.environ,HOME=str(d),USERPROFILE=str(d),SELF_IMPROVE_TODAY="2026-12-08")); print(p.stdout,p.stderr)
s=(d/".claude/self-improve/notes.html").read_text(encoding="utf-8"); print(json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>',s,re.S)[1])["files"])
print(f.read_bytes()[:60]); print(subprocess.run(["git","ls-files","--eol","plugin/hooks"],capture_output=True,text=True).stdout)
