"""Run python3 -B preview.py /path/to/0.2.111 > proposal.patch with Bash and Node.
Only prints a unified diff. Never edits the supplied checkout.
"""
from difflib import unified_diff
from hashlib import sha1
import json
from pathlib import Path
import subprocess
import sys

PINS = {
    "plugin/.claude-plugin/plugin.json": "3bc0c92ccafdcf24bebd5b602acfa3ede1fe6e2d",
    "plugin/hooks/si.sh": "3e19918315d97e2d8e1a3264ad0c451ebb8876cc",
    "plugin/skills/notes-page/scripts/notes-page.template.html": "3651cc9bc0a607d9cd4e7f290df60e0b525019aa",
}

PAGE = [
    ("<title>What Claude has learned", "<title>What Your Agent Has Learned"),
    ('class="title">What Claude has learned', 'class="title">What Your Agent Has Learned'),
    ("again and Claude saves", "again and your agent saves"),
    ("Kept by Claude, checked by you", "Kept by your agent, checked by you"),
    ("KEPT BY CLAUDE + CHECKED BY YOU +", "KEPT BY YOUR AGENT + CHECKED BY YOU +"),
    ("ask Claude for", "ask your agent for"),
    ("Tell Claude how", "Tell your agent how"),
    ("Claude finds why", "your agent finds why"),
    ("? 'Claude' : 'No source'", "? 'Your Agent' : 'No source'"),
    ("'Proved with  '", "'Claude verified this with  '"),
    ("You told Claude this", "You shared this"),
    ("twice and Claude saves", "twice and your agent saves"),
    ("Claude proved it", "your agent verified it"),
    ("ask: Claude proposes, you confirm", "ask: your agent proposes, you confirm"),
    ("auto: Claude saves and tells you", "auto: your agent saves and tells you"),
    ("'claude', 'Claude', by.claude", "'claude', 'Your Agent', by.claude"),
]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def replace(text, pairs):
    for old, new in pairs:
        require(text.count(old) == 1, old)
        text = text.replace(old, new)
    return text


def run(args, text):
    subprocess.run(args, input=text, text=True, check=True, timeout=10)


def preview(root):
    originals = []
    for path, pin in PINS.items():
        data = (root / path).read_bytes()
        require(sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == pin, "source drift: " + path)
        originals.append(data.decode())
    manifest, shell, page = originals
    meta = json.loads(manifest)
    description = ("Help your agent learn how you work. Keep preferences and verified fixes "
                   "in readable notes and turn repeated workflows into skills.")
    listing = replace(manifest, [(meta["description"], description)])
    require(json.loads(listing) == dict(meta, description=description), "metadata")
    welcome = replace(shell, [(
        "self-improve is installed. It saves what you teach Claude about your tools and fixes skills that fail, in your personal folder, never in the repo.",
        "self-improve is installed. Your agent can save what you teach it about your tools and fix skills that fail. Personal notes stay in your home folder."
    )])
    run(["bash", "-n"], welcome)
    revised = replace(page, PAGE)
    run(["node", "--check"], revised.split("<script>")[1].split("</script>")[0])
    parser = revised[revised.index("  var FACT ="):revised.index("  function parseFile")]
    parser = parser.replace("var root = document.documentElement;", "")
    run(["node"], parser + """
const assert = require("node:assert/strict");
const row = parseLine("- Check status (2026-12, found by Claude, check: `git status`)");
assert.equal(row.kind, "claude");
assert.equal(row.check, "git status");
assert.equal(parseLine("- Ask first (2026-12, told by user)").kind, "you");
assert.equal(parseLine("- Handwritten").kind, "none");
""")
    for path, old, new in zip(PINS, originals, (listing, welcome, revised)):
        sys.stdout.writelines(unified_diff(old.splitlines(True), new.splitlines(True),
                                           "a/" + path, "b/" + path, n=2))


if __name__ == "__main__":
    preview(Path(sys.argv[1]))
