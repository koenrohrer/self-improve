"""Why two versions of the secret guard decide differently, line by line, on the held-out half of CredData.

  1. Both versions decide every labelled line. The lines they decide differently are the ones to explain.
  2. Every version of the guard in between decides those lines, oldest first: the release in which a verdict changed is named.
  3. The newer guard is run on them again with one of its rules at a time put back to what the older one did (SWITCHES).
     The rule whose switch brings the old verdict back is the cause. If none does alone, pairs are tried.

It prints and writes the file, the line number, the kind and the names of the rules. Never the text of a line: the values are other people's.

Usage: python3 -I explain.py <CredData folder> --old COMMIT --new COMMIT [--jobs 4] --out DIR        (in a full clone of this repo)
       python3 explain.py --switches            each switch still fits the guard of this commit"""
import argparse
import collections
import csv
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NEVER = "zz_no_text_holds_this_zz"
# name: (since, what the rule does, [(what stands in the guard, what is put there instead), ...])
SWITCHES = {
    "words-and-numbers": ("0.2.103", "a value of 16 characters or more that is made of words and numbers is a name",
        [('  if [ "${#v}" -lt 16 ]; then\n    # a short value', '  if :; then\n    # a short value')]),
    "capitals": ("0.2.103", "capitals and digits that keep taking turns are a value (base32)",
        [("    case $v in *_*) return 1 ;; esac\n", "    return 1\n")]),
    "words-before-password-value": ("0.2.103", "up to six words may stand between password and its value",
        [("$Q*([[:space:]]+[(]?[A-Za-z][A-Za-z0-9'-]{0,19}[)]?){0,6}[[:space:]]*([:=]", f"$Q*({NEVER})?[[:space:]]*([:=]")]),
    "words-before-value": ("0.2.103, 0.2.104", "up to twelve pieces may stand between the name of a secret and its value",
        [("[^[:space:]:=.;!?])){0,12}\"", f"[^[:space:]:=.;!?])){{0,0}}\"")]),
    "value-behind-name": ("0.2.104", "a value may follow the name directly, or a bracket",
        [('            "$NAMES$Q*([[:blank:]]+\\\\([^)]{1,60}\\\\))?[[:blank:]]+$Q*$VAL"; do', f'            "{NEVER}"; do')]),
    "dash-and-arrow": ("0.2.104, 0.2.105", "a dash, an arrow, equals, holds, set to ... may stand before the value",
        [("[[:blank:]](-|--|->|=>|equals|holds|set[[:blank:]]+to|stored[[:blank:]]+as|saved[[:blank:]]+as)[[:blank:]])\"\n", f"{NEVER})\"\n")]),
    "more-names": ("0.2.103, 0.2.104", "passphrase, key and pat name a secret in the general rule",
        [("passw(or)?d|passphrase|pwd|credentials?|[[:space:]](key|pat))\"", "passw(or)?d|pwd|credentials?)\"")]),
    "key-left-to-code-rules": ("0.2.103", "key: x with nothing between is left to the rules for code",
        [("if [[ $m =~ ^[[:space:]][Kk][Ee][Yy][[:space:]]*[:=] ]]; then", "if false; then")]),
    "about-the-password": ("0.2.104", "password manager, password policy, password hash ...: not the password",
        [("algorithm|provider|vault|store|expiry|rotation)([^A-Za-z]|\\$) ]]; hit=$?;", "algorithm|provider|vault|store|expiry|rotation)([^A-Za-z]|\\$) ]]; hit=1;")]),
    "password-id": ("0.2.105", "a password's version id is an id",
        [("[[:space:]]*$Q*[^[:space:]]*$ ]]; hit=$?;", "[[:space:]]*$Q*[^[:space:]]*$ ]]; hit=1;")]),
    "opens-with-an-id": ("0.2.105", "a line that opens with an id is about that id",
        [("  if [[ $line =~ ^(.*[^A-Za-z])?(ids?|uuid|guid)([^A-Za-z]|$) ]]; then", "  if false; then")]),
    "hangs-on-for-or-of": ("0.2.104, 0.2.105, 0.2.117", "the name of a secret behind for, of, about ... says what something else is for",
        [("  elif [[ $seg =~ ^(.*[A-Za-z][^[:space:]]*)[[:space:]]+(for|of|", f"  elif [[ $seg =~ {NEVER} && $seg =~ ^(.*[A-Za-z][^[:space:]]*)[[:space:]]+(for|of|")]),
    "about-the-secret": ("0.2.104, 0.2.105", "key id, token type, secret name, key vault, public key: not the secret",
        [("${rest%%\"$m\"*} =~ $PUBLIC ) ]]; hit=$?;", "${rest%%\"$m\"*} =~ $PUBLIC ) ]]; hit=1;")]),
    "fingerprint-or-id": ("0.2.104, 0.2.105", "a value behind SHA256:, md5:, ssh-rsa or a label that ends in id is not a secret",
        [("! $m =~ $SECRETID ) ]]; hit=$?;", "! $m =~ $SECRETID ) ]]; hit=1;")]),
    "open-bracket": ("0.2.105", "a name inside a bracket that is still open is a remark",
        [("      case $v in *\\(*) rest=${rest#*\"${m:0:5}\"}; continue ;; esac\n", "")]),
    "uuid": ("0.2.105", "a UUID is a value and not a name",
        [("-[0-9A-Fa-f]{12}([^0-9A-Fa-f]|$) ]] && return 1\n", "-[0-9A-Fa-f]{12}([^0-9A-Fa-f]|$) ]] && :\n")]),
    "key-block": ("0.2.103", "BEGIN PGP PRIVATE KEY BLOCK", [("PRIVATE KEY( BLOCK)?-----'", "PRIVATE KEY-----'")]),
    "fixed-openings": ("0.2.103", "tokens with a fixed opening (Vault, PyPI, Docker, SendGrid ...), Slack addresses, SAS, client-key-data",
        [("  case $t in *hvs.*|", f"  case $t in {NEVER}) ;; *hvs.*|"), ("[[ $t =~ $re ]] && { KIND=\"an access token\"; return; } ;; esac", ": ;; esac"),
         ("[[ $t =~ $re ]] && { KIND=\"a Slack webhook address\"; return; }", ":"), ("[[ $t =~ $re ]] && { KIND=\"a signed address (SAS)\"; return; }", ":"),
         ("re='client-key-data:[[:space:]]*[A-Za-z0-9+/=]{40,}';                   [[ $t =~ $re ]] && { KIND=\"a private key\"; return; }", ":")]),
    "names-a-secret-first": ("0.2.103", "the general rules run only on a text that names a secret", [("  local hasname=0\n", "  local hasname=1\n")]),
    "brackets": ("0.2.116", "a generated value in <...> or {...} is looked at without them", [("*[\\>\\}]*) unwrap \"$t\"; t=$OUT ;;", "*[\\>\\}]*) : ;;")]),
    "needs-a-sign": ("0.2.116", "the rules for code run only on a line with : = or (", [("case $piece in *[:=\\(]*) line_secret \"$piece\" ;; esac", "line_secret \"$piece\"")]),
    "in-parts": ("0.2.116", "a long text is looked at in parts of 6,000 characters", [("part=${t:at:6000}; next=$n\n    if [ $((at + 6000))", "part=${t:at:6000000}; next=$n\n    if [ $((at + 6000000))")]),
    "second-look": ("0.2.116", "a second look with < and > written as escapes", [("case $text in *\\\\u003[cCeE]*) LT=", f"case $text in {NEVER}) LT=")]),
    "no-dash-from-escapes": ("0.2.104", "a long dash or an arrow becomes - or ->",
        [("  case $t in *\\\\u20[12]*|*\\\\u21*) t=", f"  case $t in {NEVER}) t="), ("  case $t in *$'\\xe2\\x80'*|*$'\\xe2\\x86'*) t=", f"  case $t in {NEVER}) t=")]),
}


def switched(guard, names):
    for name in names:
        for old, new in SWITCHES[name][2]:
            if guard.count(old) != 1:
                sys.exit(f"the switch {name} does not fit: {guard.count(old)} times {old[:70]!r}")
            guard = guard.replace(old, new)
    return guard


def git(*a):
    return subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout


def guard_at(commit):
    for path in ("plugin/hooks/secret-guard.sh", "hooks/secret-guard.sh"):
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{path}"], capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
    sys.exit(f"no guard at {commit}")


def version_at(commit):
    for path in ("plugin/.claude-plugin/plugin.json", ".claude-plugin/plugin.json"):
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{path}"], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)["version"]


def labelled(root):
    """(file, first line, truth, kind, text) of each labelled line, merged as score_creddata.py does it."""
    sys.path.insert(0, str(HERE))
    import score_creddata as sc
    merged = {}
    for r in sc.rows(root, "held", 0):
        k = (r["FilePath"], r["LineStart"], r["LineEnd"])
        if k not in merged or (r["GroundTruth"] == "T" and merged[k]["GroundTruth"] != "T"):
            merged[k] = r
    rows = [(r["FilePath"], int(r["LineStart"]), r["GroundTruth"], r["Category"].split(":")[0], sc.text_of(root, r)) for r in merged.values()]
    return [r for r in rows if r[4] and r[4].strip()]


class Decide:
    """One copy of the guard on many texts. The answer is the kind of secret it names, or nothing."""
    def __init__(self, jobs):
        self.jobs, self.dir = jobs, Path(tempfile.mkdtemp())
        self.n = 0

    def __call__(self, guard, texts):
        self.n += 1
        f = self.dir / f"guard{self.n}.sh"; f.write_text(guard)
        env = {"HOME": str(self.dir), "PATH": os.environ["PATH"]}

        def one(text):
            payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/u/.claude/rules/dataset.md", "content": "- " + text}}, ensure_ascii=False)
            out = subprocess.run(["bash", str(f)], input=payload, capture_output=True, text=True, env=env).stdout
            m = re.search(r"looks like it contains ([^.]*)\.", out)
            return "" if '"deny"' not in out else m.group(1) if m else "refused"
        with ThreadPoolExecutor(self.jobs) as ex:
            return list(ex.map(one, texts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?"); ap.add_argument("--old"); ap.add_argument("--new", default="HEAD"); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out"); ap.add_argument("--switches", action="store_true")
    a = ap.parse_args()
    if a.switches:
        now = (ROOT / "plugin/hooks/secret-guard.sh").read_text()
        for name in SWITCHES:
            g = switched(now, [name])
            if subprocess.run(["bash", "-n"], input=g, text=True, capture_output=True).returncode:
                sys.exit(f"the switch {name} breaks the script")
        return print(f"{len(SWITCHES)} switches fit the guard")
    decide, rows = Decide(a.jobs), labelled(Path(a.root))
    texts = [r[4] for r in rows]
    old, new = decide(guard_at(a.old), texts), decide(guard_at(a.new), texts)
    for name, v in ((version_at(a.old), old), (version_at(a.new), new)):
        c = collections.Counter((r[2], bool(x)) for r, x in zip(rows, v))
        print(f"{name}: caught {c['T', True]} of {c['T', True] + c['T', False]}, false alarms {c['F', True]} of {c['F', True] + c['F', False]}")
    at = [i for i, (x, y) in enumerate(zip(old, new)) if bool(x) != bool(y)]
    todo = [texts[i] for i in at]
    print(f"decided differently: {len(at)} of {len(rows)} lines")

    # the releases in between, each on these lines only
    commits = git("log", "--reverse", "--first-parent", "--format=%h", f"{a.old}..{a.new}", "--", "plugin/hooks/secret-guard.sh", "hooks/secret-guard.sh").split()
    turned = {i: [] for i in at}; before = {i: bool(old[i]) for i in at}
    for c in commits:
        v = version_at(c)
        for i, x in zip(at, decide(guard_at(c), todo)):
            if bool(x) != before[i]:
                turned[i].append(v); before[i] = bool(x)

    # the rules
    now = guard_at(a.new); cause = {i: [] for i in at}
    for name in SWITCHES:
        for i, x in zip(at, decide(switched(now, [name]), todo)):
            if bool(x) == bool(old[i]):
                cause[i].append(name)
    left = [i for i in at if not cause[i]]
    print(f"brought back by one rule: {len(at) - len(left)}; trying pairs on {len(left)}")
    if left:
        for pair in itertools.combinations(SWITCHES, 2):
            for i, x in zip(left, decide(switched(now, pair), [texts[i] for i in left])):
                if bool(x) == bool(old[i]):
                    cause[i].append("+".join(pair))

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with open(out / "lines.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "line", "truth", "kind", "old", "new", "turned_in", "rules"])
        for i in at:
            w.writerow([rows[i][0], rows[i][1], rows[i][2], rows[i][3], old[i], new[i], " ".join(turned[i]), " ".join(cause[i])])
    for way, t in (("caught before, not now", True), ("caught now, not before", False)):
        for truth, what in (("T", "credentials"), ("F", "harmless lines")):
            c = collections.Counter((" ".join(turned[i]), " or ".join(cause[i][:4]) or "none found", rows[i][3]) for i in at if bool(old[i]) == t and rows[i][2] == truth)
            print(f"\n{way}: {sum(c.values())} {what}")
            for (v, r, kind), n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
                print(f"  {n:4d}  {v:24s} {kind:24s} {r}")


if __name__ == "__main__":
    main()
