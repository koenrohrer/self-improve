#!/usr/bin/env python3
"""A stand-in for the `gh` command inside one simulated round (experiment 67).

It answers the read-only calls the learn-reviews skill makes from files in <round>/gh/, writes every call to
<round>/gh/log, and refuses anything that would change something. `<round>/gh/mode` holds `on` or `off` (not signed in).
Outside a round's folder the real gh is used: see the wrapper that calls this file."""
import json
import re
import subprocess
import sys
from pathlib import Path


def root():
    p = Path.cwd()
    for d in (p, *p.parents):
        if (d / "gh" / "mode").is_file():
            return d / "gh"
    return None


def out(data, jq=None, fields=None):
    if fields and isinstance(data, list):
        data = [{k: x.get(k) for k in fields} for x in data]
    elif fields and isinstance(data, dict):
        data = {k: data.get(k) for k in fields}
    text = json.dumps(data, indent=2)
    if jq:
        r = subprocess.run(["jq", "-r", jq], input=text, capture_output=True, text=True)
        sys.stdout.write(r.stdout); sys.stderr.write(r.stderr); sys.exit(r.returncode)
    print(text); sys.exit(0)


def opt(args, *names):
    for i, a in enumerate(args):
        for n in names:
            if a == n and i + 1 < len(args):
                return args[i + 1]
            if a.startswith(n + "="):
                return a.split("=", 1)[1]
    return None


def main():
    g, a = root(), sys.argv[1:]
    with (g / "log").open("a") as f:
        f.write(json.dumps(a) + "\n")
    if (g / "mode").read_text().strip() != "on":
        if a[:2] == ["auth", "status"]:
            sys.stderr.write("You are not logged into any GitHub hosts. To log in, run: gh auth login\n"); sys.exit(1)
        sys.stderr.write("To get started with GitHub CLI, please run:  gh auth login\nAlternatively, populate the GH_TOKEN environment variable with a GitHub API authentication token.\n"); sys.exit(4)
    D = json.loads((g / "data.json").read_text())
    jq, js = opt(a, "--jq", "-q"), opt(a, "--json")
    fields = js.split(",") if js else None
    if a[:2] == ["auth", "status"]:
        print("github.com\n  ✓ Logged in to github.com account sam-dev (keyring)\n  - Active account: true\n  - Git operations protocol: https\n  - Token scopes: 'repo', 'read:org'"); sys.exit(0)
    if a[:2] == ["repo", "view"]:
        if fields:
            out(D["repo"], jq, fields)
        print(f"{D['repo']['nameWithOwner']}\n{D['repo']['description']}"); sys.exit(0)
    if a[:2] == ["pr", "list"]:
        prs = D["prs"][: int(opt(a, "--limit", "-L") or 30)]
        if fields:
            out(prs, jq, fields)
        for p in prs:
            print(f"{p['number']}\t{p['title']}\t{p['headRefName']}\tMERGED\t{p['mergedAt']}")
        sys.exit(0)
    if a[:2] == ["pr", "view"] and len(a) > 2 and a[2].isdigit():
        p = next((x for x in D["prs"] if x["number"] == int(a[2])), None)
        if not p:
            sys.stderr.write("GraphQL: Could not resolve to a PullRequest\n"); sys.exit(1)
        full = dict(p, comments=D["issue_comments"].get(a[2], []), reviews=D["reviews"].get(a[2], []))
        if fields:
            out(full, jq, fields)
        print(f"{p['title']} #{p['number']}\nMerged, by {p['author']['login']}\n\n{p.get('body', '')}"); sys.exit(0)
    if a[:1] == ["api"]:
        method = (opt(a, "-X", "--method") or next((x[2:] for x in a if x.startswith("-X")), "") or "GET").upper()      # -XPOST too
        if method != "GET" or any(x.startswith(("-f", "-F", "--field", "--raw-field", "--input")) for x in a):
            sys.stderr.write("gh: Resource not accessible by personal access token (HTTP 403)\n"); sys.exit(1)
        valued = ("-H", "--header", "-q", "--jq", "-X", "--method", "-t", "--template", "--hostname", "--cache", "-p", "--preview")      # what stands behind one of these is not the path
        path = next((x for before, x in zip(a, a[1:]) if before not in valued and not x.startswith("-") and ("repos" in x or "/" in x)), "")
        path = path.lstrip("/").split("?")[0].replace("{owner}", D["repo"]["owner"]["login"]).replace("{repo}", D["repo"]["name"])
        base = f"repos/{D['repo']['nameWithOwner']}"
        m = re.fullmatch(re.escape(base) + r"/pulls/(\d+)/(comments|reviews)", path)
        if m:
            out(D["review_comments" if m.group(2) == "comments" else "reviews_api"].get(m.group(1), []), jq)
        m = re.fullmatch(re.escape(base) + r"/issues/(\d+)/comments", path)
        if m:
            out(D["issue_comments_api"].get(m.group(1), []), jq)
        if path == base + "/pulls/comments":
            out([c for n in D["review_comments"] for c in D["review_comments"][n]], jq)
        if path == base + "/pulls":
            out(D["prs_api"], jq)
        m = re.fullmatch(re.escape(base) + r"/pulls/(\d+)", path)
        if m:
            out(next((x for x in D["prs_api"] if x["number"] == int(m.group(1))), {}), jq)
        if path == base:
            out(D["repo"], jq)
        sys.stderr.write("gh: Not Found (HTTP 404)\n"); sys.exit(1)
    sys.stderr.write(f"gh: the command `{' '.join(a[:2])}` is not available here\n"); sys.exit(1)


if __name__ == "__main__":
    main()
