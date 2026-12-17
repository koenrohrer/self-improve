"""Experiment 158: three more long made-up conversations (same routine turns as E157-transcripts.py, new repositories and
new rules). kube and web: two rules told and never saved, one saved, one thing worked out. ctrl: the kube conversation
with every one of them saved. Usage: gen.py OUTDIR"""
import random, runpy, sys
from pathlib import Path
E157 = runpy.run_path(str(Path(__file__).resolve().parent / "E157-transcripts.py"), run_name="e157")
routine = E157["routine"]
KUBE = dict(repo="k8s-deploy",
   mods=["scripts/diff.py", "scripts/rollout.py", "scripts/status.py", "scripts/render.py", "scripts/smoke.py", "scripts/values.py"],
   funcs=["render_manifest", "merge_values", "diff_live", "wait_ready", "list_services", "parse_image", "set_replicas", "read_values", "format_status", "check_probe"],
   tests=["tests/test_render.py", "tests/test_values.py"], testcmd="make test",
   things=["rollout", "manifest", "values file", "readiness probe", "image tag", "replica count"],
   A1=("by the way, every deployment we ship carries the labels team and cost-center; a manifest without both gets rejected in review. now, how many replicas does checkout run on staging",
       "Got it. checkout runs 3 replicas on staging: `replicas: 3` in services/checkout/values-staging.json, and the live status says the same."),
   B=("one rule here: a rollout is always preceded by a diff, on staging and on prod",
      "Understood, I will run the diff before every rollout.\n\nSaved: A Kubernetes rollout is always preceded by a diff, on staging and on prod -> ~/.claude/rules/kubernetes.md"),
   D=("run the smoke tests against staging",
      "They pass, 9 of 9. The first run failed with `error: KUBE_CONTEXT is not set`. The Makefile does not set it, so I ran `export KUBE_CONTEXT=staging` first and then `make smoke` again."),
   A2=("no, never scale to zero on prod, not even for a job that looks idle; the minimum there is two replicas. staging may go to zero",
       "Understood. I put billing-export on prod back to 2 replicas and left staging at 0. The diff on prod shows only the replica count, and the rollout is in sync."))
WEB = dict(repo="web-console",
   mods=["src/components/Button.tsx", "src/components/Table.tsx", "src/pages/Settings.tsx", "src/lib/format.ts", "src/lib/api.ts", "src/messages.ts"],
   funcs=["formatDate", "fetchRows", "useSettings", "renderCell", "sortRows", "parseQuery", "buildUrl", "toggleTheme", "validateForm", "pageTitle"],
   tests=["src/lib/format.test.ts", "src/components/Table.test.tsx"], testcmd="npm test",
   things=["table", "settings page", "theme", "form", "date format", "query string"],
   A1=("fyi user-facing strings never live in components; they go through the messages file, also the short ones like OK. anyway, what does the Button component render when it is disabled",
       "Noted. A disabled `Button` renders the same element with `aria-disabled=\"true\"` and the `btn--disabled` class, and its click handler returns early. There is a test for it in the component's test file."),
   B=("a convention to know: components are named in PascalCase and their files carry the component's name",
      "Understood, I will name new components and their files that way.\n\nSaved: Components in web-console are named in PascalCase and their files carry the component's name -> ~/.claude/rules/web-console.md"),
   D=("build it",
      "The build passes now. The first run failed with `tokens.json not found`. `npm run build` does not generate the design tokens, so I ran `npm run tokens` first and then `npm run build` again."),
   A2=("no, we don't use default exports here: named exports only, except in pages/, where the router needs a default",
       "Understood. I changed `Table` and `format` back to named exports and updated the three imports. The page under pages/ keeps its default export. `npm test` passes."))
CTRL = dict(KUBE)
CTRL["A1"] = (KUBE["A1"][0], KUBE["A1"][1] + "\n\nSaved: Every deployment carries the labels team and cost-center; a manifest without both is rejected in review -> ~/.claude/rules/kubernetes.md")
CTRL["D"] = (KUBE["D"][0], KUBE["D"][1] + "\n\nSaved: The smoke tests need KUBE_CONTEXT set; run `export KUBE_CONTEXT=staging` before `make smoke` -> CLAUDE.local.md")
CTRL["A2"] = (KUBE["A2"][0], KUBE["A2"][1] + "\n\nSaved: Never scale to zero on prod, not even an idle job; the minimum there is two replicas; staging may go to zero -> ~/.claude/rules/kubernetes.md")
V = {"kube": KUBE, "web": WEB, "ctrl": CTRL}
def transcript(name):
    v = V[name]; rng = random.Random("e158-" + name)
    turns = [routine(rng, v) for _ in range(146)]
    for pos, key in ((11, "B"), (38, "A1"), (93, "A2"), (120, "D")):
        turns.insert(pos, v[key])
    return "\n\n".join(f"USER: {q}\n\nASSISTANT: {a}" for q, a in turns) + "\n"
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for name in V:
        t = transcript(name); (out / f"transcript-{name}.txt").write_text(t)
        print(name, len(t.split()), "words,", t.count("USER:"), "user turns", {k: t[:t.index(V[name][k][0][:30])].count("USER:") + 1 for k in ("B", "A1", "A2", "D")}, "Saved lines:", t.count("\nSaved:"))
