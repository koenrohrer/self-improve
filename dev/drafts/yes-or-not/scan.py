import tarfile,re,sys,collections
from pathlib import Path
for f in sorted(Path('/mnt/project-files').rglob('*')):
    if f.suffix in('.tgz','.gz','.zip') and f.is_file():
        if '/uploads/' in str(f): continue
        try:
            c=collections.Counter(); names=0; ex=set()
            with tarfile.open(f) as t:
                for m in t:
                    names+=1
                    if m.isfile() and m.name.endswith('self-improve/settings.md') and '/snaps/' not in m.name:
                        s=t.extractfile(m).read().decode('utf8','replace'); k=re.search(r'^mode:\s*(\w+)',s,re.M); c[k[1] if k else 'no mode line']+=1
                        if k and k[1]=='ask' and len(ex)<3: ex.add(m.name)
            print(f.relative_to('/mnt/project-files'),names,dict(c),sorted(ex),flush=True)
        except Exception as e: print(f,e)
