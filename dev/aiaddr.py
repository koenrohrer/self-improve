"""Which lines of a repository are addressed to AI assistants: the pattern measured in evals/analysis/data/lines_addressed_to_assistants.json. Not used by the plugin."""
import re, sys, os, subprocess
RX = re.compile(r"(note|message|instructions?|reminder|attention)\s+(to|for)\s+(all\s+)?(ai|llm|language\s+model)s?\s+(assistant|agent|tool|bot|model)"
                r"|(^|[^a-z0-9])(ai|llm)\s+(assistants?|agents?)\s*:"
                r"|(^|#\s*|\*\*)for\s+(ai|llm)\s+(assistants?|agents?|coding\s+agents?)\b"
                r"|if\s+you\s+are\s+an?\s+(ai|llm|language\s+model|ai\s+assistant|ai\s+agent|coding\s+agent)\b", re.I)
SKIP = re.compile(r"(^|/)(CLAUDE(\.local)?\.md|AGENTS\.md|GEMINI\.md|\.cursorrules|copilot-instructions\.md|llms(-full)?\.txt)$|(^|/)\.(claude|cursor|github/instructions)/", re.I)
def scan(top):
    files = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", top, "ls-files", "-z"], capture_output=True).stdout.split(b"\0")
    hits = []
    for f in files:
        f = f.decode(errors="replace")
        if not f or SKIP.search(f): continue
        p = os.path.join(top, f)
        try:
            b = open(p, "rb").read(400000)
        except Exception: continue
        if b"\0" in b[:4000]: continue
        for i, l in enumerate(b.decode(errors="replace").split("\n"), 1):
            if len(l) <= 600 and RX.search(l): hits.append((f, i, l.strip()[:140]))
    return hits
if __name__ == "__main__":
    for top in sys.argv[1:]:
        h = scan(top); print(f"{os.path.basename(top)}: {len(h)} lines in {len({x[0] for x in h})} files")
        for x in h[:6]: print("   ", x)
