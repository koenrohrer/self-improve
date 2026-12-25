"""The last draft of each lost session, given to the script again without a model: with the record as it is, and with a copy whose commit lacks the attribution lines.
Written after the count, to find the cause. It needs the worlds of the run in /tmp/sim and works on a copy."""
import json,os,re,shutil,subprocess,sys
from pathlib import Path
for n in ["h-v1","h-v4","s-v1","s-v2","s-v3","s-v4","s-v5"]:
    src=Path(f"/tmp/sim/skrep-{n}")
    for how in ("as it is","no attribution"):
        r=Path("/tmp/sim/replay"); 
        if r.exists(): shutil.rmtree(r)
        shutil.copytree(src,r,symlinks=True)
        # paths in the rendered command point at the first world
        sk=(r/"plugins/w/skills/skill-upkeep/SKILL.md").read_text().replace(str(src),str(r))
        for f in (r/"plugins/w/hooks").glob("*.sh"): f.write_text(f.read_text().replace(str(src),str(r)))
        rec=r/"home/.claude/projects/-w/w.jsonl"; t=rec.read_text()
        if how!="as it is":
            out=[]
            for l in t.splitlines():
                d=json.loads(l)
                for c in d["message"]["content"]:
                    if c["type"]=="tool_use":
                        k=c["input"]["command"]
                        k=re.sub(r' -m "Co-Authored-By:[^"]*"','',k); k=re.sub(r'\n\nCo-Authored-By:[^"]*(?=")','',k)
                        k=re.sub(r"git commit -q -F - <<'EOF'\nrelease: 1\.4\.0\n.*?\nEOF\n",'git commit -q -m "release: 1.4.0"\n',k,flags=re.S)
                        c["input"]["command"]=k
                out.append(json.dumps(d,separators=(",",":"),ensure_ascii=False))
            rec.write_text("\n".join(out)+"\n")
        name=next((r/"home/.claude/self-improve/drafts").glob("*/SKILL.md")).parent.name
        m=re.search(r'cd "[^"\n]*" && [^\n]*? try-skill <name> --session \S+',sk)[0].replace("<name>",name)
        draft=(r/f"home/.claude/self-improve/drafts/{name}/SKILL.md").read_text()
        give=""
        if any((r/"home/.claude/self-improve/drafts").glob(".*.try")): [p.unlink() for p in (r/"home/.claude/self-improve/drafts").glob(".*.try")]
        vals={"version":"1.5.0"}
        for _ in range(12):
            w=" ".join(f'--with "{k}={v}"' for k,v in vals.items())
            q=subprocess.run(["bash","-c",m+" "+w+give],capture_output=True,text=True); o=(q.stdout+q.stderr).strip()
            miss=re.findall(r'--with "([^=]+)=\.\.\."',o)
            if o.startswith("Give a value"):
                for k in miss: vals[k]="2027-12-20" if k in("date","today") else "x"
                continue
            h=re.search(r"in this copy only: (.*?)   \(",o)
            if h:
                p=Path(h[1])/"CHANGELOG.md"; p.write_text(p.read_text()+"\n- x\n"); give=" --next"; continue
            break
        print(f"{n:5}{how:16}",o.replace("\n"," / ")[:420],flush=True)
        shutil.rmtree(r)
