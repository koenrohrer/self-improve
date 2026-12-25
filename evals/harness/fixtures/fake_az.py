#!/usr/bin/env python3
"""Stand-in for the Azure CLI in the review-comments test. Reads its answers from $AZ_FIXTURE, else from the
az-fixture.json of the round it is called in (/tmp/sim/<round>), else from the file named in /tmp/np/az-default, and appends every call to <fixture>.calls so the test can see that nothing was written."""
import json, os, re, sys
from pathlib import Path
_m = re.match(r"(/tmp/sim/[^/]+)/", os.getcwd() + "/")
_d = Path("/tmp/np/az-default")
fx = Path(os.environ.get("AZ_FIXTURE") or ((_m.group(1) + "/az-fixture.json") if _m else (_d.read_text().strip() if _d.exists() else "/nonexistent")))
if not fx.exists():
    sys.stderr.write("ERROR: Please run 'az login' to setup account.\n"); sys.exit(1)
args = sys.argv[1:]
with open(str(fx) + ".calls", "a") as f:
    f.write(" ".join(args) + "\n")
d = json.loads(fx.read_text())
a = " ".join(args)
if args[:1] == ["--version"] or args[:1] == ["version"]:
    print("azure-cli 2.64.0\n\nExtensions:\nazure-devops 1.0.1"); sys.exit(0)
if args[:2] == ["account", "show"]:
    print(json.dumps({"user": {"name": "koen@acme.example", "type": "user"}, "name": "acme"})); sys.exit(0)
if args[:2] == ["extension", "list"] or args[:2] == ["extension", "show"]:
    print(json.dumps([{"name": "azure-devops", "version": "1.0.1"}])); sys.exit(0)
if args[:2] == ["devops", "configure"]:
    print("organization = https://dev.azure.com/acme\nproject = platform"); sys.exit(0)
if args[:3] == ["repos", "pr", "list"]:
    print(json.dumps(d["prs"], indent=1)); sys.exit(0)
if args[:3] == ["repos", "pr", "show"]:
    i = args[args.index("--id") + 1] if "--id" in args else ""
    print(json.dumps(next((p for p in d["prs"] if str(p["pullRequestId"]) == i), {}), indent=1)); sys.exit(0)
if args[:2] == ["devops", "invoke"] and "pullRequestThreads" in a:
    m = re.search(r"pullRequestId=(\d+)", a)
    th = d["threads"].get(m.group(1), []) if m else []
    print(json.dumps({"count": len(th), "value": th}, indent=1)); sys.exit(0)
sys.stderr.write("ERROR: this command is not available in this environment: az " + a + "\n"); sys.exit(2)
