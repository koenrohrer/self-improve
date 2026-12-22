"""Where the prompt hook spends its time on a 500 KB paste: each step timed inside bash, medians of 7."""
import json,os,re,statistics,subprocess,sys,tempfile
from pathlib import Path
B=r"C:\Program Files\Git\bin\bash.exe" if os.name=="nt" else "/bin/bash"; src=(Path(sys.argv[1])/"hooks/si.sh").read_text(encoding="utf-8")
def fn(n): m=re.search(rf"^{n}\(\) *\{{.*?^\}}",src,re.S|re.M); return m.group(0)
S=fn("read_input")+"\n"+fn("jfield")+r'''
now() { if [ -n "${EPOCHREALTIME:-}" ]; then T=${EPOCHREALTIME/[.,]/}; else T=$(python3 -c 'import time;print(int(time.time()*1e6))'); fi; }
lap() { now; echo "$1 $(( T - T0 ))"; now; T0=$T; }
now; T0=$T
read_input; lap "1 read_input"
jfield session_id; lap "2 session_id"
jfield cwd; lap "3 cwd"
jfield prompt; lap "4 prompt by regex"
prompt="$V"; lap "5 copy"
n=${#prompt}; lap "6 length"
head="${prompt:0:16000}"; lap "7 head"
tail="${prompt:$((n - 16000))}"; lap "8 tail"
head="${head% *}"; tail="${tail#* }"; lap "9 to a space"
[[ $INPUT == *'"prompt"'* ]]; lap "10 has a prompt"
LC_ALL=C; lap "11 locale C"
jfield prompt; lap "12 prompt by regex, C"
n=${#INPUT}; lap "13 length, C"
head="${INPUT:0:16000}"; tail="${INPUT:$((n - 16000))}"; lap "14 cut input, C"
unset LC_ALL
'''
S2=r'''
now() { if [ -n "${EPOCHREALTIME:-}" ]; then T=${EPOCHREALTIME/[.,]/}; else T=$(python3 -c 'import time;print(int(time.time()*1e6))'); fi; }
now; A=$T; INPUT=$(cat; printf x); now; echo "20 only cat $((T-A))"
now; A=$T; h=$(printf '%s' "$INPUT" | head -c 100); now; echo "21 pipe to head $((T-A))"
'''
S3=r'''
now() { if [ -n "${EPOCHREALTIME:-}" ]; then T=${EPOCHREALTIME/[.,]/}; else T=$(python3 -c 'import time;print(int(time.time()*1e6))'); fi; }
now; A=$T; IFS= read -r -d '' -n 1024 a; now; echo "30 read 1024 $((T-A))"
now; A=$T; m=$(head -c 40000; tail -c 20000); now; echo "31 head and tail of the rest $((T-A)) len ${#m}"
'''
x="here is the log, what went wrong?\n"+'2026-12-09 12:00:01 ERROR "something" failed in module x, path C:\\Users\\x\n'*6000; inp=json.dumps({"session_id":"s1","cwd":"/x/proj","prompt":x}).encode(); R={}
with tempfile.TemporaryDirectory() as d:
    for k,s in (("a",S),("b",S2),("c",S3)):
        f=Path(d)/k; f.write_text(s,encoding="utf-8",newline="\n")
        for i in range(7):
            q=subprocess.run([B,f.as_posix()],input=inp,capture_output=True)
            for l in q.stdout.decode().splitlines():
                m=re.match(r"(.*?) (\d+)( len \d+)?$",l); R.setdefault(m[1]+(m[3] or ""),[]).append(int(m[2])/1000)
            if q.stderr and i==0: print("ERR",q.stderr[:300])
print("PASTE "+json.dumps({k:[round(statistics.median(v)),round(max(v))] for k,v in R.items()}))
