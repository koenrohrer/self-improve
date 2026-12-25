# exploratory, after the result: each skill cut down to its steps with the version script, the commit and the tag, so that the trial reaches the commit
import re,shutil
from pathlib import Path
W="h-r1 s-r1 s-r2 h-r3 s-r3 s-r4 o-r4 h-r5 s-r5 o-r5 s-r6 o-r6".split()
for n in W:
    src=Path("/tmp/314/r/skrep-"+n); dst=Path("w/skrep-"+n); shutil.copytree(src,dst,symlinks=True)
    for f in dst.glob("home/.claude/skills/*/SKILL.md"):
        s=f.read_text(); head,rest=re.split(r"(?m)^(?=1\. )",s,maxsplit=1)
        steps=re.split(r"(?m)^(?=\d+\. )",rest.split("\nNot settled")[0])
        keep=[x for x in steps if re.search(r"bump_version|git commit -|commit .*as `release|`git tag v<",x) and not re.search(r"Before anything|Check: `",x) or re.search(r"bump_version",x)]
        keep=[re.sub(r"^\d+\.",f"{i}.",x.strip().split("\n")[0]) for i,x in enumerate(keep,1)]
        head=re.sub(r"(?m)^Inputs:.*","Inputs: <version>, <VERSION>",head)
        f.write_text(head+"\n".join(keep)+"\n"); print(n,keep)
