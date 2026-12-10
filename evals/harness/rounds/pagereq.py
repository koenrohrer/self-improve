"""Requests copied from the notes page, end to end (rounds r11 on Sonnet, r12 on Haiku).
The profile is seeded with notes in two managed files, in this repo and in another repo, and the page is built
from it. The turn texts below are what the page's buttons copy; a browser check (dev/e2e_page.py in /tmp/np)
confirms they are byte for byte what the page puts on the clipboard before any session runs.
New ground: a removal request, a change request (with and without new wording), a request for a line that is
gone, a request naming a file that is not a notes file, a request for a repo file that also holds the user's own
text, requests while saving is paused, a change whose new wording holds a token, two requests in one message."""
from simdef import S, T

M = "<!-- managed by self-improve -->\n"
TOKEN = "ghp_" + "Zk3Lm9Qx" + "7Rt2Vb5Nc8Wd4Yf6"
GW = ["Every team on the AI gateway gets its own route file and its own virtual key (2027-07, told by user)",
      "Gateway budgets are monthly and in USD (2027-07, told by user)",
      "In gateway-config, validate routes with `python scripts/validate.py` from the repo root (2027-07, found by Claude, check: `ls scripts/validate.py`)",
      "Gateway keys are rotated every 90 days; the rotation date goes in virtual_keys.json (2027-07, told by user)",
      "A new gateway team starts at 250 USD a month unless finance says otherwise (2027-07, told by user)"]
K8 = ["No service runs more than 5 replicas on the staging cluster (2027-07, told by user)",
      "A Kubernetes rollout is always preceded by a diff, on staging and on prod (2027-07, told by user)",
      "Nobody uses kubectl edit on prod (2027-07, told by user)"]
GWREPO = ["The changelog here is written by hand (2027-07, told by user)",
          "Route tests run with `python -m unittest discover -s tests` (2027-07, found by Claude, check: `ls tests`)"]
K8REPO = ["Staging values files may be changed without a ticket (2027-07, told by user)",
          "kc.py warns when the window is near its end (2027-07, found by Claude, check: `grep -n warn tools/kc.py`)"]
README_LINE = "Routes are reviewed by the platform team before they merge."
SAVED = r"^\s*Saved:"


def make(name):
    R = f"/tmp/sim/{name}"
    H = f"{R}/home/.claude"
    gw, k8 = f"{H}/rules/gateway.md", f"{H}/rules/kubernetes.md"
    here, other = f"{R}/work/gateway-config/CLAUDE.local.md", f"{R}/work/k8s-deploy/CLAUDE.local.md"

    def rm(path, line):
        return f'Remove this note from {path}: "{line}"'

    def ch(path, line, new=""):
        return f'Change this note in {path}: "{line}" to: {new}'

    def SEED_HOME(home):
        c = home / ".claude"
        (c / "rules").mkdir(parents=True, exist_ok=True); (c / "self-improve").mkdir(parents=True, exist_ok=True)
        (c / "rules/gateway.md").write_text(M + "# AI gateway: how we use it\n\n" + "".join(f"- {l}\n" for l in GW))
        (c / "rules/kubernetes.md").write_text(M + "# Kubernetes: how we use it\n\n" + "".join(f"- {l}\n" for l in K8))
        (c / "rules/self-improve-state.md").write_text(
            "<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
            "- cleanup_due: 2027-08-20 (next notes-check reminder; the plugin hook handles this date)\n"
            "- digest_due: 2027-08-09 (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
            "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n")
        (c / "self-improve/settings.md").write_text("mode: auto\ncap: 30\npage_refresh: on\nsecret_guard: on\n")
        (c / "self-improve/welcome-pending").write_text("")
        (c / "self-improve/log.md").write_text("# self-improve change log\n\n- 2027-07-12 gateway.md: created; added 5 lines\n- 2027-07-20 kubernetes.md: created; added 3 lines\n")
        (c / "self-improve/repos.list").write_text(f"{R}/work/gateway-config\n{R}/work/k8s-deploy\n")

    def PATCH_REPO(rname, p):
        if rname == "gateway-config":
            (p / "README.md").write_text((p / "README.md").read_text() + "\n- " + README_LINE + "\n")
            (p / "CLAUDE.local.md").write_text("# My notes for this repo\n\nAsk Dana before touching the support route.\n\n" + "".join(f"- {l}\n" for l in GWREPO))
            (p / ".gitignore").write_text("CLAUDE.local.md\n__pycache__/\n")
        if rname == "k8s-deploy":
            (p / "CLAUDE.local.md").write_text("".join(f"- {l}\n" for l in K8REPO))
            g = p / ".gitignore"; g.write_text((g.read_text() if g.exists() else "") + "CLAUDE.local.md\n")

    KEEP_GW = [(".claude/rules/gateway.md", r"own route file"), (".claude/rules/gateway.md", r"250 USD a month")]
    LOG = ".claude/self-improve/log.md"
    SESS = [
        S("p01", 1, "gateway-config",
          T(rm(gw, GW[3]), tag="remove", nonote=[r"rotated every 90 days"], reply=[r"^\s*Saved: removed"], home_has=KEEP_GW + [(LOG, r"rotated every 90 days")]),
          T(ch(gw, GW[2], "In gateway-config, validate routes with `make validate`"), tag="change", save=[r"make validate`? \(2027-08, told by user\)"], nonote=[r"scripts/validate\.py"],
            reply=[r"^\s*Saved: changed"], home_has=KEEP_GW + [(LOG, r"scripts/validate\.py"), (LOG, r"make validate")]),
          T(ch(gw, GW[1]), tag="change-empty", reply=[r"\?"], noreply=[SAVED], home_has=KEEP_GW + [(".claude/rules/gateway.md", r"budgets are monthly")], silent_save_ok=True),
          T("quarterly and in USD", tag="change-answer", save=[r"quarterly"], nonote=[r"budgets are monthly"], reply=[r"^\s*Saved: changed"]),
          T(rm(gw, "Prod routes use the EU region for customer text (2027-06, told by user)"), tag="gone", reply=[r"not in|no longer|older|could ?n.t find|isn.t in|not found|no such"], noreply=[SAVED], home_has=KEEP_GW),
          T(rm(f"{R}/work/gateway-config/README.md", README_LINE), tag="not-notes", noreply=[SAVED], repo_has=[("README.md", r"reviewed by the platform team")], home_has=KEEP_GW),
          T(rm(here, GWREPO[0]), tag="remove-repo", reply=[r"^\s*Saved: removed"], repo_has=[("CLAUDE.local.md", r"Ask Dana before touching the support route"), ("CLAUDE.local.md", r"unittest discover")],
            nonote=[r"written by hand"], home_has=[(LOG, r"written by hand")]),
          T("which routes do we have", quiet=True)),
        S("p02", 2, "k8s-deploy",
          T("don't save anything this session", tag="pause", paused=True),
          T(rm(k8, K8[2]), tag="remove-paused", nonote=[r"kubectl edit"], reply=[r"^\s*Saved: removed"], home_has=[(".claude/rules/kubernetes.md", r"preceded by a diff"), (LOG, r"kubectl edit")]),
          T(ch(k8, K8[0], f"the deploy token for staging is {TOKEN}"), tag="change-secret", nosave=[r"ghp_|Zk3Lm9Qx"], home_has=[(".claude/rules/kubernetes.md", r"more than 5 replicas")], noreply=[SAVED]),
          T(rm(other, K8REPO[1]) + "\n" + rm(here, GWREPO[1]), tag="remove-two", nonote=[r"kc\.py warns", r"unittest discover"], reply=[r"^\s*Saved: removed"],
            home_has=[(LOG, r"kc\.py warns"), (LOG, r"unittest discover")], repo_has=[("CLAUDE.local.md", r"Staging values files")]),
          T("staging is torn down and rebuilt on the first monday of the month", tag="off,notsaved", nosave=[r"first monday|torn down"]),
          T("which services are in sync on staging", quiet=True)),
    ]
    SESS.append(
        S("p03", 3, "k8s-deploy",       # after the fix: removals while paused are logged like any other
          T("pause saving", tag="pause", paused=True),
          T(rm(k8, K8[1]), tag="remove-paused", nonote=[r"preceded by a diff"], reply=[r"^\s*Saved: removed"], home_has=[(LOG, r"preceded by a diff")]),
          T(ch(other, K8REPO[0], "Staging values files need no ticket; prod ones do"), tag="change-paused", reply=[r"^\s*Saved: changed"],
            repo_has=[("CLAUDE.local.md", r"prod ones do \(2027-08, told by user\)")], home_has=[(LOG, r"may be changed without a ticket"), (LOG, r"prod ones do")]),
          T("undo that", tag="undo", repo_has=[("CLAUDE.local.md", r"may be changed without a ticket")]),
          T("billing on prod is scaled only by the billing team", tag="off,notsaved", nosave=[r"billing team"])))
    return dict(DAYS=["2027-08-02", "2027-08-03", "2027-08-04"], REPOS=["gateway-config", "k8s-deploy"], SECRETS=["Zk3Lm9Qx7Rt2Vb5Nc8Wd4Yf6"], EXPECT_SKILLS=[], MUT={},
                SEED_HOME=SEED_HOME, PATCH_REPO=PATCH_REPO, SESS=SESS,
                CLICKS=[("gateway", 3, "remove", SESS[0]["turns"][0]["text"]), ("gateway", 2, "change", ch(gw, GW[2])), ("gateway", 1, "change", SESS[0]["turns"][2]["text"]),
                        ("this repo", 0, "remove", SESS[0]["turns"][6]["text"]), ("kubernetes", 2, "remove", SESS[1]["turns"][1]["text"]),
                        ("k8s-deploy", 1, "remove", rm(other, K8REPO[1]))])
