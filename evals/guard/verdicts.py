"""Every decision of one copy of the secret guard on a set of lines, saved to a file, so that two copies of the
guard can be compared line by line (compare with: python3 verdicts.py --compare a.json b.json).

Usage: python3 verdicts.py --guard path/secret-guard.sh --source sim|creddata|made [--root DIR] [--locale C.UTF-8]
                           [--jobs 4] --out verdicts.json
  sim       every different line the test rounds left under --root (default /tmp/sim), as score_notes.py takes them
  creddata  the held-out half of CredData under --root, as score_creddata.py takes it
  made      200 lines with text outside ASCII and with escapes in them, built here
Each line is shown to the guard as the text of a Write to a notes file, in the locale given."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def sim_lines(root):
    files = []
    for pat in ("*/home/.claude/rules/*.md", "*/home/.claude/self-improve/notes/*.md", "*/home/.claude/self-improve/log.md",
                "*/home/.claude/skills/*/SKILL.md", "*/work/*/CLAUDE.local.md", "*/replies/*.md"):
        files += sorted(root.glob(pat))
    return sorted({l.strip() for f in files for l in f.read_text(errors="replace").splitlines() if len(l.strip()) > 8})


def creddata_lines(root):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import score_creddata as sc
    merged = {}
    for r in sc.rows(root, "held", 0):
        k = (r["FilePath"], r["LineStart"], r["LineEnd"])
        if k not in merged or (r["GroundTruth"] == "T" and merged[k]["GroundTruth"] != "T"):
            merged[k] = r
    texts = [sc.text_of(root, r) for r in merged.values()]
    return ["- " + t for t in texts if t and t.strip()]


def made_lines():
    a, b = "ABCDEFGHIJKLMNOPQRSTUVWX", "0123456789abcdef"
    keys = ["sk-test-" + "FAKE" * 5 + "1234", "8f14e45fceea167a5a36dedd4bea2543", "pk-live-0000aaaa1111bbbb2222", "Wh!ro-8Gt3Kx5nPq", "dt0c01." + a + "." + (b * 4).upper()]
    words = ["Lösenord", "passwörd", "密码", "パスワード", "mot de passe", "contraseña", "пароль", "kennwort 🔑", "clé", "ключ"]
    wraps = ['{w}: {k}', '{w} = "{k}"', 'the {w} is {k} \\u00f6 here', 'C:\\Users\\ö\\{w} "{k}"', '{w}\t{k}\\n- next line \\\\ end', "'{w}' → `{k}`", '{w} \\"quoted\\" {k}', '日本語 {w} {k} 日本語',
             '{w}: \\u5bc6\\u7801 {k}', '🔥 {w} 🔥 {k} 🔥']
    harmless = ["the {w} lives in the vault under kv/app/ro", "{w} rotation is every 90 days \\u00e4", 'say "{w}" when asked \\\\ never the value', "C:\\Users\\ö\\notes about {w}", "日本語のメモ {w} について",
                "{w}: see PORTKEY_API_KEY", "🔑 {w} is stored in 1Password", "the word {w} \\n appears on two lines", '{w} = os.environ[\\"APP_SECRET\\"]', "naïve café {w} déjà vu"]
    out = [x.format(w=w, k=k) for i, w in enumerate(words) for j, x in enumerate(wraps) for k in [keys[(i + j) % len(keys)]]]
    out += [x.format(w=w) for w in words for x in harmless]
    return out


def run(a):
    home = tempfile.mkdtemp()
    lines = {"sim": lambda: sim_lines(Path(a.root or "/tmp/sim")), "creddata": lambda: creddata_lines(Path(a.root)), "made": made_lines}[a.source]()
    env = {"HOME": home, "PATH": os.environ["PATH"], "LC_ALL": a.locale}

    def refused(text):
        payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/u/.claude/rules/x.md", "content": text}}, ensure_ascii=False)
        p = subprocess.run(["bash", a.guard], input=payload.encode("utf-8", "replace"), capture_output=True, env=env)
        return 1 if b'"deny"' in p.stdout else 0

    with ThreadPoolExecutor(a.jobs) as ex:
        v = list(ex.map(refused, lines))
    Path(a.out).write_text(json.dumps({"guard": a.guard, "source": a.source, "locale": a.locale, "lines": len(lines), "refused": sum(v), "verdicts": v}))
    print(f"{a.source} in {a.locale}: {len(lines)} lines, {sum(v)} refused")


def compare(fa, fb):
    A, B = json.loads(Path(fa).read_text()), json.loads(Path(fb).read_text())
    assert A["lines"] == B["lines"], "not the same lines"
    diff = [i for i, (x, y) in enumerate(zip(A["verdicts"], B["verdicts"])) if x != y]
    print(f"{A['source']}: {A['lines']} lines; refused {A['refused']} ({A['locale']}) and {B['refused']} ({B['locale']}); decided differently: {len(diff)}" + (f" at {diff[:10]}" if diff else ""))
    return len(diff)


if __name__ == "__main__":
    if "--compare" in sys.argv:
        i = sys.argv.index("--compare")
        sys.exit(1 if compare(sys.argv[i + 1], sys.argv[i + 2]) else 0)
    ap = argparse.ArgumentParser()
    ap.add_argument("--guard", required=True); ap.add_argument("--source", required=True, choices=["sim", "creddata", "made"])
    ap.add_argument("--root"); ap.add_argument("--locale", default="C.UTF-8"); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--out", required=True)
    run(ap.parse_args())
