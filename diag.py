import ctypes,os,subprocess,tempfile
from pathlib import Path
t=Path(tempfile.mkdtemp()); f=t/"projects/-p/s.jsonl"; f.parent.mkdir(parents=True); f.write_bytes(b"one\ntwo\n"); B=r"C:\Program Files\Git\bin\bash.exe"
S=r'''echo "$BASH_VERSION"; for x in projects/*/s.jsonl; do echo "glob $x"; done; for x in projects/*/s.json[l]; do echo "glob2 $x"; done; f=projects/-p/s.jsonl; [ -f "$f" ]; echo "f $?"; [ -e "$f" ]; echo "e $?"; [ -r "$f" ]; echo "r $?"; wc -c < "$f"; echo "wc $?"; grep -a o "$f"; echo "grep $?"; ls -la "$f"; echo "ls $?"; echo "$PATH" | cut -c1-200; command -v grep'''
def sh(n,env=None): p=subprocess.run([B,"-c",S],cwd=t,capture_output=True,text=True,env=env); print("==",n); print(p.stdout,p.stderr)
sh("free"); k=ctypes.WinDLL("kernel32",use_last_error=True); k.CreateFileW.restype=ctypes.c_void_p
h=k.CreateFileW(str(f),0x80000000,0,None,3,0,None); print("handle",h,ctypes.get_last_error()); sh("held")
try: print("python reads",f.read_bytes())
except OSError as e: print("python",e)
k.CloseHandle(ctypes.c_void_p(h)); d=t/"front"; d.mkdir(); (d/"grep").write_bytes(b"#!/bin/bash\necho FAKE\n"); sh("front",{**os.environ,"PATH":str(d)+";"+os.environ["PATH"]})
p=subprocess.run([B,"-c",'export PATH="$(cygpath -u "$0"):$PATH"; exec bash "$@"',str(d),"-c","command -v grep; grep x; echo $BASH"],capture_output=True,text=True); print("inner",p.stdout,p.stderr)
