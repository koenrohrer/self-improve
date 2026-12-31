"""End-to-end tests for the notes page.

The real hook script (hooks/si.sh page) builds the page from generated profiles, and Chrome renders it
through Playwright. Every scenario is checked at desktop and phone width for script errors, network
requests, sideways overflow, text that turned into markup, and counts that differ from the hook's own.
Then come the interactions: filter, keys, copy buttons, theme, jumps.

Needs `pip install playwright` and a Chrome or Chromium. Without them the script says so and exits 0.
Run: python3 dev/test_page.py [-v] [-k word] [--shots DIR]
"""
import base64, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

# SI_PLUGIN_ROOT points the tests at a copy of the plugin (an experiment's variant next to the released one).
ROOT = Path(os.environ.get("SI_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent / "plugin").resolve()
SI = ROOT / "hooks/si.sh"
TEMPLATE = ROOT / "skills/notes-page/scripts/notes-page.template.html"
MARK = "<!-- managed by self-improve -->"
TODAY = "2026-12-08"
VERBOSE = "-v" in sys.argv
ONLY = sys.argv[sys.argv.index("-k") + 1] if "-k" in sys.argv else ""
SHOTS = Path(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else None

try:
    from playwright.sync_api import sync_playwright
except Exception:
    print("skipped: playwright is not installed (pip install playwright)")
    sys.exit(0)

results = []


def ok(name, cond, detail=""):
    results.append((name, bool(cond), str(detail)[:600]))
    if VERBOSE or not cond:
        print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else "\n         " + str(detail)[:600]))


def you(text, month="2026-11"):
    return f"- {text} ({month}, told by user)"


def claude(text, check=""):
    return f"- {text} (2026-12, found by Claude" + (f", check: `{check}`" if check else "") + ")"


class Profile:
    """A throwaway home folder plus repos, as the plugin would leave them."""

    def __init__(self, home_name="home"):
        self.tmp = Path(tempfile.mkdtemp(prefix="sipage-"))
        self.home = self.tmp / home_name
        self.c = self.home / ".claude"
        (self.c / "rules").mkdir(parents=True)
        (self.c / "self-improve").mkdir()
        self.repo = self.tmp / "work" / "proj"
        self.repo.mkdir(parents=True)

    def write(self, path, text, raw=False):
        path.parent.mkdir(parents=True, exist_ok=True)
        if raw:
            path.write_bytes(text)
        else:
            path.write_text(text, encoding="utf-8")
        return path

    def notes(self, name, lines, title=None, managed=True, bom=False, crlf=False):
        head = ([MARK] if managed else []) + [f"# {title or name}: how we use it", ""]
        text = "\n".join(head + list(lines)) + "\n"
        if crlf:
            text = text.replace("\n", "\r\n")
        data = text.encode("utf-8")
        if bom:
            data = b"\xef\xbb\xbf" + data
        return self.write(self.c / "rules" / f"{name}.md", data, raw=True)

    def repo_notes(self, lines, repo=None):
        return self.write((repo or self.repo) / "CLAUDE.local.md", "\n".join(lines) + "\n")

    def other_repo(self, name, lines):
        p = self.tmp / "work" / name
        p.mkdir(parents=True, exist_ok=True)
        self.repo_notes(lines, p)
        f = self.c / "self-improve/repos.list"
        f.write_text((f.read_text() if f.exists() else "") + str(p) + "\n")
        return p

    def skill(self, name, text):
        return self.write(self.c / "skills" / name / "SKILL.md", text)

    def log(self, lines):
        return self.write(self.c / "self-improve/log.md", "# self-improve change log\n\n" + "\n".join(lines) + "\n")

    def settings(self, **kv):
        base = {"mode": "auto", "cap": 30, "page_refresh": "on", "secret_guard": "on"}
        base.update(kv)
        return self.write(self.c / "self-improve/settings.md", "".join(f"{k}: {v}\n" for k, v in base.items()))

    def state(self, cleanup="2027-01-05", digest="2026-12-12", once=()):
        text = ("<!-- self-improve state: bookkeeping, not notes -->\n# self-improve state\n"
                f"- cleanup_due: {cleanup} (next notes-check reminder; the plugin hook handles this date)\n"
                f"- digest_due: {digest} (next weekly digest; the plugin hook handles this date)\n\n## Done once\n"
                "Workflows done once with no skill yet. If the user asks for one again, do it, then make it a skill and remove its line.\n"
                + "".join(l + "\n" for l in once))
        return self.write(self.c / "rules/self-improve-state.md", text)

    def env(self, **extra):
        e = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), CLAUDE_PLUGIN_ROOT=str(ROOT), SELF_IMPROVE_TODAY=TODAY)
        e.pop("CLAUDE_PROJECT_DIR", None)
        e.update(extra)
        return e

    def run(self, *args, cwd=None, stdin="", **env):
        r = subprocess.run(["bash", str(SI), *args], cwd=str(cwd or self.repo), env=self.env(**env), input=stdin, capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout, r.stderr

    def build(self, cwd=None, **env):
        t = time.time()
        rc, out, err = self.run("page", str(cwd or self.repo), cwd=cwd, **env)
        self.build_ms = int((time.time() - t) * 1000)
        self.out = out
        return self.page

    @property
    def page(self):
        return self.c / "self-improve/notes.html"

    def status(self, cwd=None):
        rc, out, err = self.run("status", "sess-1", cwd=cwd)
        m = re.search(r"Notes: (\d+) in (\d+) files?", out) or re.search(r"Notes: (none) yet()", out)
        k = re.search(r"this repo only: (\d+)", out)
        s = re.search(r"personal skills: (\d+)", out)
        return {"notes": (0 if m.group(1) == "none" else int(m.group(1))) if m else None, "files": int(m.group(2) or 0) if m else None,
                "repo": int(k.group(1)) if k else 0, "skills": int(s.group(1)) if s else None, "raw": out}

    def raw_page(self, data_text):
        """What the skill's by-hand path produces: the template with the data pasted in."""
        t = TEMPLATE.read_text(encoding="utf-8")
        p = self.tmp / "raw.html"
        p.write_text(t.replace("__DATA__", data_text.replace("<", "\\u003c")), encoding="utf-8")
        return p

    def close(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


INIT = """
window.__copied = [];
if (window.__mode === 'api') Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function (t) { window.__copied.push(t); return Promise.resolve(); } } });
if (window.__mode === 'reject') Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function (t) { return Promise.reject(new Error('no')); } } });
if (window.__mode === 'none') Object.defineProperty(navigator, 'clipboard', { configurable: true, value: undefined });
document.execCommand = function (c) { var ta = document.querySelector('textarea'); window.__copied.push(ta ? ta.value : null); return true; };
"""

SNAP = """() => {
  const q = (s) => Array.from(document.querySelectorAll(s));
  const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const rope = document.querySelector('.rope'), swipes = getComputedStyle(rope).overflowX === 'auto' && rope.getBoundingClientRect().right <= window.innerWidth + 1;      // a phone's row of rings scrolls by itself; the page must not
  const wide = q('.files *, .rail *, .head *, .bar *, .tools *, .rope *, .foot *').filter(vis).filter(e => !e.closest('svg') && !(swipes && e.closest('.rope')) && e.getBoundingClientRect().right > window.innerWidth + 1)
    .slice(0, 3).map(e => e.className + ': ' + (e.textContent || '').slice(0, 40));
  return {
    sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
    rows: q('.row:not(.row-sk)').length, skills: q('.row-sk').length, wins: q('.file').length,
    wires: q('.deck .all > .wire').length, scripts: q('script:not([data-stamp])').length,
    odd: q('img, iframe, object, embed, form, link, base, meta[http-equiv], video, audio, a[href^="http"], a[href^="javascript"]').length,
    pwned: typeof window.pwned, lede: (document.getElementById('lede') || {}).textContent || '',
    facts: q('.row:not(.row-sk) .row-fact').map(e => e.getAttribute('data-fact') || e.textContent), wide: wide,
    text: document.body.innerText,
  };
}"""


def no_key(path):
    """The same page as it is where no hook runs (built by PowerShell or by hand): it has no key, and its buttons copy a request for Claude. With a key a note is changed on the page itself: test_page_edit.py."""
    path.write_text(re.sub(r'"key":"\w*"', '"key":""', path.read_text(encoding="utf-8"), count=1), encoding="utf-8")
    return path


class Browser:
    def __init__(self):
        self.pw = sync_playwright().start()
        try:
            self.b = self.pw.chromium.launch(channel="chrome", args=["--no-sandbox"])
        except Exception:
            self.b = self.pw.chromium.launch(args=["--no-sandbox"])

    def open(self, path, width=1280, height=900, scheme="light", mode="api", reduced=False, js=True, today=None):
        ctx = self.b.new_context(viewport={"width": width, "height": height}, color_scheme=scheme, java_script_enabled=js,
                                 reduced_motion="reduce" if reduced else "no-preference")
        ctx.add_init_script(f"window.__mode = '{mode}';" + INIT)
        pg = ctx.new_page()
        if today: pg.clock.set_fixed_time(f"{today}T12:00")      # the page compares dates with the browser's own
        pg.errors, pg.requests = [], []
        pg.on("console", lambda m: pg.errors.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        pg.on("request", lambda r: pg.requests.append(r.url) if not r.url.startswith(("file:", "data:")) else None)
        pg.goto(Path(path).as_uri())
        pg.wait_for_timeout(120)
        return pg

    def close(self):
        self.b.close(); self.pw.stop()


B = Browser()
SCEN = []


def scenario(name):
    def deco(fn):
        SCEN.append((name, fn)); return fn
    return deco


ON_WIRE = """(() => { const at = (w) => { const p = w.querySelector('.run:not(.halo)'), n = p.getTotalLength(), o = []; for (let u = .02; u < .98; u += .01) { const q = p.getPointAtLength(n * u); o.push([q.x, q.y]); } return o; };
  const w = document.querySelector('%s'), b = w.ownerSVGElement.getBoundingClientRect(), off = w.classList.contains('off');
  const lit = off ? Array.from(w.ownerSVGElement.querySelectorAll('.all > .wire:not(.off)')).flatMap(at) : [];
  const q = at(w).find(q => q[0] > 8 && q[0] < b.width - 8 && lit.every(l => Math.abs(l[0] - q[0]) > 6 || Math.abs(l[1] - q[1]) > 13)); return [b.left + q[0], b.top + q[1]]; })()"""


def click_wire(pg, sel):
    """Clicks a wire of the rope where it runs."""
    x, y = pg.evaluate(ON_WIRE % sel)
    pg.mouse.click(x, y)


def generic(name, path, notes=None, skills=None, shot=False, widths=((1280, 900), (390, 844))):
    """The checks every page has to pass, at both widths. Returns the desktop snapshot."""
    first = None
    for w, h in widths:
        pg = B.open(path, w, h)
        s = pg.evaluate(SNAP)
        tag = f"{name} @{w}"
        ok(f"{tag}: no script errors", not pg.errors, pg.errors[:2])
        ok(f"{tag}: no network requests", not pg.requests, pg.requests[:2])
        ok(f"{tag}: no sideways scroll", s["sw"] <= s["cw"] + 1 and not s["wide"], f"scrollWidth {s['sw']} vs {s['cw']}; {s['wide']}")
        ok(f"{tag}: data stayed text", s["scripts"] == 2 and s["odd"] == 0 and s["pwned"] == "undefined", f"scripts {s['scripts']}, odd elements {s['odd']}, pwned {s['pwned']}")
        if notes is not None:
            ok(f"{tag}: {notes} notes listed", s["rows"] == notes, f"rows {s['rows']}")
            ok(f"{tag}: one wire per note", s["wires"] == notes, f"wires {s['wires']}")
        if skills is not None:
            ok(f"{tag}: {skills} skills listed", s["skills"] == skills, f"skill rows {s['skills']}")
        if SHOTS and (shot or VERBOSE):
            SHOTS.mkdir(parents=True, exist_ok=True)
            pg.screenshot(path=str(SHOTS / f"{name}-{w}.png"))
        first = first or s
        pg.context.close()
    return first


def same_counts(name, p, s, cwd=None):
    st = p.status(cwd)
    repo_rows = st["repo"]
    ok(f"{name}: note count equals the home screen's", st["notes"] is not None and s["rows"] == st["notes"] + repo_rows, f"page {s['rows']}, home screen {st['raw'].splitlines()[1:2]}")
    ok(f"{name}: skill count equals the home screen's", s["skills"] == (st["skills"] or 0), f"page {s['skills']}, home screen {st['skills']}")


SKILL_A = "---\nname: release-package\ndescription: Release one package. Use when asked to \"release <package>\".\n---\n\n# Release\n\n1. Bump the version.\n2. Tag.\n"
SKILL_B = "---\nname: changelog\ndescription: >\n  Updates CHANGELOG.md from the commits since the last tag. Use when the user asks to\n  \"update the changelog\" or before a release.\n---\n\n# Changelog\n"


def typical():
    p = Profile()
    p.settings()
    p.notes("portkey", [you("All LLM calls go through the Portkey gateway; never call providers directly"),
                        you("Gateway base URL comes from PORTKEY_BASE_URL"),
                        claude("Client is always built via make_gateway_client()", 'grep -rn "make_gateway_client" src/'),
                        you("Virtual keys are named <team>-<env>; the value lives in the PORTKEY_API_KEY secret", "2026-12"),
                        claude("Requests need the x-portkey-trace-id header or they are dropped from cost reports", 'grep -rn "trace-id" src/llm/'),
                        you("Fallback order is set in the gateway config, not in code"),
                        "- A line someone typed by hand",
                        claude("Budget alerts fire at 80 percent")], title="Portkey")
    p.notes("n8n", [you("Workflows are exported to automation/workflows/*.json and reviewed like code"),
                    you("Webhook base URL comes from N8N_WEBHOOK_BASE"),
                    claude("Webhooks return 401 without the X-Team header", 'grep -rn "X-Team" automation/'),
                    you("Production workflows are tagged prod- and only the platform team edits them", "2026-12"),
                    claude("Retries are set per node, never globally", 'grep -rn "maxTries" automation/workflows/')])
    p.notes("conventions", [you("Commit messages are imperative and under 60 characters"), you("Never force-push to main"), you("-V means verbose in our CLIs")])
    p.repo_notes(["# This repo only", "", you("Never change the fixtures in tests/test_uploader.py without asking", "2026-12"),
                  claude("Tests need UPL_ENV=test or the uploader talks to staging", 'grep -n "UPL_ENV" tests/conftest.py')])
    p.skill("release-package", SKILL_A)
    p.skill("changelog", SKILL_B)
    p.log(["- 2026-12-01 portkey.md: added the gateway rule", "- 2026-12-03 n8n.md: added the X-Team header note",
           "- 2026-12-05 changelog skill: fixed step 2, the script had moved", "- 2026-12-07 new skill release-package, from the alpha and beta releases",
           "- 2026-12-08 portkey.md: added the key naming rule"])
    p.state(once=['- 2026-12-06 asked: "rotate the staging certs" (repo: certs)'])
    return p


# ------------------------------------------------------------------ scenarios: what is in the profile

@scenario("empty")
def _():
    p = Profile(); path = p.build()
    ok("empty: the script reports the page", p.out.startswith("Notes page: "), p.out)
    s = generic("empty", path, notes=0, skills=0)
    ok("empty: says nothing is saved yet", "Nothing saved yet" in s["lede"], s["lede"])
    p.close()


@scenario("first-note")
def _():
    p = Profile(); p.settings(); p.notes("portkey", [you("All LLM calls go through the gateway")])
    s = generic("first-note", p.build(), notes=1)
    ok("first-note: singular wording", "1 note in 1 file" in s["lede"], s["lede"])
    same_counts("first-note", p, s); p.close()


@scenario("typical")
def _():
    p = typical(); path = p.build()
    s = generic("typical", path, notes=18, skills=2, shot=True)
    ok("typical: lede counts notes, files and skills", "18 notes in 4 files and 2 skills" in s["lede"], s["lede"])
    same_counts("typical", p, s)
    ok("typical: built quickly", p.build_ms < 1500, f"{p.build_ms} ms")
    ok("typical: page is one file under 300 KB", path.stat().st_size < 300_000, path.stat().st_size)
    ok("typical: the state file is not shown as notes", "cleanup_due" not in s["text"], "")
    p.close()


@scenario("only-skills")
def _():
    p = Profile(); p.skill("release-package", SKILL_A); p.skill("changelog", SKILL_B)
    s = generic("only-skills", p.build(), notes=0, skills=2)
    ok("only-skills: lede names the skills", "2 skills" in s["lede"], s["lede"]); p.close()


@scenario("only-repo")
def _():
    p = Profile(); p.settings()
    p.repo_notes(["# My own notes for this repo", "", "Remember to ask Dana about the fixtures.", "", you("Tests need UPL_ENV=test"), claude("The uploader retries three times", "grep -n retries src/up.py")])
    s = generic("only-repo", p.build(), notes=2)
    ok("only-repo: the user's own prose is not listed as a note", not any("Dana" in f for f in s["facts"]), s["facts"])
    same_counts("only-repo", p, s); p.close()


@scenario("no-repo-notes-elsewhere")
def _():
    p = typical(); other = p.tmp / "work" / "elsewhere"; other.mkdir(parents=True)
    s = generic("built-elsewhere", p.build(cwd=other), notes=16, skills=2)
    ok("built-elsewhere: this repo's notes are left out when built from another folder", not any("fixtures" in f for f in s["facts"]), ""); p.close()


@scenario("full-and-over")
def _():
    p = Profile(); p.settings()
    p.notes("full", [you(f"Rule number {i} about the gateway") for i in range(30)])
    p.notes("over", [you(f"Rule number {i} about the cluster") for i in range(34)])
    p.notes("one-left", [you(f"Rule number {i} about the queue") for i in range(29)])
    s = generic("full-and-over", p.build(), notes=93, shot=True)
    ok("full: a file at the cap says full", re.search(r"30/30\s+full", s["text"], re.I), "")
    ok("over: a file over the cap says so", re.search(r"34/30\s+over", s["text"], re.I), [l for l in s["text"].splitlines() if "34/30" in l][:2])
    same_counts("full-and-over", p, s); p.close()


@scenario("caps")
def _():
    for cap, n in ((5, 5), (12, 7), (100, 80), (1000, 10), (9999, 3)):
        p = Profile(); p.settings(cap=cap); p.notes("gateway", [you(f"Rule {i} for cap {cap}") for i in range(n)])
        path = p.build()
        s = generic(f"cap-{cap}", path, notes=n, shot=cap in (100, 1000))
        ok(f"cap-{cap}: the cap is shown", f"/{cap}" in s["text"].replace(" ", "") or f"{cap} per file" in s["text"].lower(), "")
        pg = B.open(path)
        box = pg.evaluate("(() => { const r = document.querySelector('.deck svg').getBoundingClientRect(); return [r.width, r.height]; })()")
        ok(f"cap-{cap}: the rope keeps a sane shape", 60 <= box[1] <= 520 and box[0] <= 1280, box)
        pg.context.close(); p.close()
    for bad in ("abc", "0", "3", "-5", "99999", "30 # per file", ""):
        p = Profile(); p.settings(cap=bad); p.notes("gateway", [you("One rule")])
        s = generic(f"cap-bad-{bad[:5] or 'blank'}", p.build(), notes=1, widths=((1280, 900),))
        ok(f"cap '{bad}': falls back to 30", "30 per file" in s["text"].lower(), [l for l in s["text"].splitlines() if "per file" in l.lower()])
        p.close()


@scenario("many-files")
def _():
    p = Profile(); p.settings()
    for i in range(24):
        p.notes(f"tool-{i:02d}", [you(f"Tool {i} rule {j}") for j in range(10)])
    s = generic("many-files", p.build(), notes=240, shot=True)
    same_counts("many-files", p, s); p.close()


@scenario("huge")
def _():
    p = Profile(); p.settings()
    for i in range(30):
        p.notes(f"tool-{i:02d}", [(you if j % 3 else claude)(f"Tool {i} rule {j}: " + "word " * 12) for j in range(30)])
    for i in range(40):
        p.skill(f"skill-{i:02d}", f"---\nname: skill-{i:02d}\ndescription: Does thing {i} in several steps. Use when asked for thing {i}.\n---\n\n# Thing\n" + "step\n" * 40)
    p.log([f"- 2026-{1 + i % 12:02d}-{1 + i % 28:02d} tool-{i % 30:02d}.md: added line \"Tool rule {i}\"" for i in range(300)])
    path = p.build()
    ok("huge: 900 notes, 40 skills and 300 log lines build in under 5 s", p.build_ms < 5000, f"{p.build_ms} ms")
    t = time.time(); s = generic("huge", path, notes=900, skills=40, widths=((1280, 900),)); ms = int((time.time() - t) * 1000)
    ok("huge: renders in under 6 s", ms < 6000, f"{ms} ms")
    ok("huge: page under 1 MB", path.stat().st_size < 1_000_000, path.stat().st_size)
    same_counts("huge", p, s); p.close()


LONG = "x" * 1500
URL = "https://gateway.internal.example.com/" + "segment/" * 40 + "?q=" + "a" * 200


def long_text():
    p = Profile(); p.settings()
    p.notes("a-file-name-that-is-really-quite-long-for-a-tool-called-something", [you(LONG), you("See " + URL), claude("Short", "grep -rn '" + "y" * 400 + "' src/"),
            you("word " * 300)])
    p.skill("a-skill-name-that-goes-on-and-on-and-on-well-past-any-sensible-length", "---\nname: x\ndescription: " + "long " * 200 + "\n---\n")
    p.log(["- 2026-12-01 " + "z" * 500, "- 2026-12-02 portkey.md: " + "added " * 120])
    return p


@scenario("long-text")
def _():
    p = long_text()
    s = generic("long-text", p.build(), notes=4, skills=1, shot=True)
    ok("long-text: the long note is intact", LONG in s["facts"], ""); p.close()


UNI = ["Emoji in a rule 🚀🔥 and a flag 🇳🇱", "中文规则：所有请求都通过网关", "قاعدة: كل الطلبات تمر عبر البوابة", "Zero\u200bwidth and combining e\u0301 and nbsp\u00a0here",
       "Dutch: wij releasen nooit op vrijdag; ß, ø, ñ, ü", "Math ≤ ≥ ≠ and arrows → ←", "Line separator \u2028 inside", "Surrogate pair 𝒳 and astral 𝔘"]


@scenario("unicode")
def _():
    p = Profile(home_name="Jörg Müller"); p.settings()
    p.notes("gateway", [you(t) for t in UNI])
    p.notes("mijn notities é", [you("A file whose name has spaces and an accent")])
    p.skill("vrijgave", "---\nname: vrijgave\ndescription: Geeft een pakket vrij – met ‘slimme’ quotes en 日本語.\n---\n")
    p.log(["- 2026-12-01 gateway.md: added line \"中文规则\" 🚀"])
    path = p.build()
    ok("unicode: a home folder with spaces and accents works", p.out.startswith("Notes page: ") and path.exists(), p.out)
    s = generic("unicode", path, notes=9, skills=1, shot=True)
    missing = [t for t in UNI if not any(t.replace("\u2028", " ") in f.replace("\u2028", " ") for f in s["facts"])]
    ok("unicode: every character survives", not missing, missing)
    ok("unicode: the folder name is shown intact", "Jörg Müller" in s["text"], "")
    same_counts("unicode", p, s); p.close()


EVIL = ["</script><script>window.pwned=1</script>", "<img src=x onerror=window.pwned=1>", "\"><svg onload=window.pwned=1>", "<!-- comment --> and --> and <!--",
        "&lt;b&gt; stays as typed &amp; so does &#x41;", "${window.pwned=1} and `backticks` and {{mustache}}", "<a href=\"javascript:window.pwned=1\">x</a>",
        "</style><style>*{display:none}</style>", "<base href=\"https://evil.example/\">", "]]> <![CDATA[ x", "\\u003cscript\\u003ewindow.pwned=1\\u003c/script\\u003e",
        "__DATA__ and $& and $1 and $` in the text", "</SCRIPT ><SCRIPT>window.pwned=1</SCRIPT>", "<script src=https://evil.example/x.js></script>", "<iframe srcdoc='<script>parent.pwned=1</script>'>"]


@scenario("injection")
def _():
    p = Profile(); p.settings()
    p.notes("gateway", [you(t) for t in EVIL] + [claude("Check carries markup", "echo '</script><script>window.pwned=1</script>'")])
    p.notes("<img src=x onerror=window.pwned=1>", [you("A file whose name is markup")])
    evil_repo = p.tmp / "work" / "<img src=x onerror=window.pwned=1>"
    evil_repo.mkdir(parents=True)
    p.repo_notes([you("A repo whose folder name is markup")], evil_repo)
    p.skill("evil", "---\nname: evil\ndescription: </script><script>window.pwned=1</script> <img src=x onerror=window.pwned=1>\n---\n")
    p.log(["- 2026-12-01 gateway.md: added \"</script><script>window.pwned=1</script>\"", "- 2026-12-02 evil skill: fixed <img src=x onerror=window.pwned=1>"])
    path = p.build(cwd=evil_repo)
    s = generic("injection", path, notes=18, skills=1)
    missing = [t for t in EVIL if t not in s["facts"]]
    ok("injection: every hostile string is shown exactly as typed", not missing, missing[:3])
    raw = path.read_text(encoding="utf-8")
    data_line = [l for l in raw.splitlines() if 'id="data"' in l][0]
    ok("injection: the data block holds no raw angle bracket", "<" not in data_line.split('id="data">', 1)[1].rsplit("</script>", 1)[0], "")
    pg = B.open(path)
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)"); pg.wait_for_timeout(100)
    ok("injection: still inert with every row open", pg.evaluate("typeof window.pwned") == "undefined" and not pg.errors and not pg.requests, pg.errors[:2] + pg.requests[:2])
    pg.context.close(); p.close()


WIN = [r"Logs live in C:\Users\me\AppData\Local\acme\logs", r"The share is \\fileserver\team$\exports", r"A literal \n and \t and \u0041 and \x41 stay as typed",
       'Quotes "double" and \'single\' and a trailing backslash \\', "Tab\there and two  spaces", r"Regex \d+\.\d+ and path sep / and \\ doubled", "Percent %USERPROFILE% and %d %s %%"]


@scenario("windows-text")
def _():
    p = Profile(); p.settings()
    p.notes("windows", [you(t) for t in WIN] + [claude(r"The CLI lives in C:\tools\acme.exe", r'dir "C:\tools\acme.exe"')])
    path = p.build()
    s = generic("windows-text", path, notes=8)
    norm = lambda t: re.sub(r"\s+", " ", t)
    missing = [t for t in WIN if norm(t) not in [norm(f) for f in s["facts"]]]
    ok("windows-text: backslashes, quotes and percent signs survive", not missing, missing)
    pg = B.open(no_key(path))
    pg.click("#r0-7 > summary"); pg.click("#r0-7 .acts button:nth-child(2)"); pg.wait_for_timeout(50)
    got = pg.evaluate("window.__copied")[-1]
    want = f'Remove this note from {p.c}/rules/windows.md: "The CLI lives in C:\\tools\\acme.exe (2026-12, found by Claude, check: `dir "C:\\tools\\acme.exe"`)"'
    ok("windows-text: the removal request carries the line byte for byte", got == want, f"{got!r}\n         {want!r}")
    pg.context.close(); p.close()


@scenario("crlf-bom")
def _():
    p = Profile(); p.settings()
    p.notes("crlf", [you("A rule in a file with Windows line endings"), claude("And one found", "ls src")], crlf=True)
    p.notes("bom", [you("A rule in a file that starts with a byte order mark")], bom=True)
    p.notes("both", [you("Both at once")], bom=True, crlf=True)
    p.write(p.repo / "CLAUDE.local.md", ("\ufeff# Mine\r\n\r\n" + you("Repo rule with CRLF") + "\r\n").encode("utf-8"), raw=True)
    p.write(p.c / "skills/crlf-skill/SKILL.md", ("\ufeff---\r\nname: crlf-skill\r\ndescription: A skill saved by a Windows editor.\r\n---\r\n").encode("utf-8"), raw=True)
    p.write(p.c / "self-improve/log.md", b"# log\r\n- 2026-12-01 crlf.md: added a rule\r\n- 2026-12-02 new skill crlf-skill\r\n", raw=True)
    path = p.build()
    s = generic("crlf-bom", path, notes=5, skills=1)
    pg = B.open(path)
    info = pg.evaluate("Array.from(document.querySelectorAll('.row:not(.row-sk)')).map(d => [d.querySelector('.row-src').textContent, d.querySelector('.row-date').textContent])")
    ok("crlf-bom: source and month are still read", all(a in ("You", "Your Agent") and b for a, b in info), info)
    ok("crlf-bom: the skill's description is read", "saved by a Windows editor" in s["text"], "")
    ok("crlf-bom: no stray carriage returns in the text", "\r" not in "".join(s["facts"]), "")
    pg.context.close(); same_counts("crlf-bom", p, s); p.close()


@scenario("not-managed")
def _():
    p = Profile(); p.settings()
    p.notes("gateway", [you("A managed rule")])
    p.notes("my-style", ["- British spelling in docs", "- I use pnpm, never npm"], managed=False)
    p.write(p.c / "rules/empty.md", "")
    p.write(p.c / "rules/only-mark.md", MARK + "\n")
    p.write(p.c / "rules/notes.txt", MARK + "\n- not a markdown file\n")
    (p.c / "rules/folder.md").mkdir()
    p.state(once=['- 2026-12-01 asked: "deploy the thing" (repo: x)'])
    s = generic("not-managed", p.build(), notes=1)
    ok("not-managed: the user's own rules file is left out", "pnpm" not in s["text"] and "British" not in s["text"], "")
    ok("not-managed: a managed file with no notes still shows as a file", "only-mark" in s["text"], "")
    same_counts("not-managed", p, s); p.close()


@scenario("line-shapes")
def _():
    p = Profile(); p.settings()
    p.notes("shapes", ["## A heading inside the file", you("A normal rule"), "", "  - an indented sub-bullet", "* a star bullet", "1. a numbered line", "plain prose line",
                       "-no space after the dash", "- ", "-", "- [ ] a checkbox line", "> a quote", you("Another normal rule")])
    s = generic("line-shapes", p.build(), widths=((1280, 900),))
    same_counts("line-shapes", p, s)
    ok("line-shapes: prose, headings and quotes are not notes", not any(t in " ".join(s["facts"]) for t in ("plain prose", "A heading", "a quote")), s["facts"]); p.close()


VARIANTS = [("- Since form (since 2027-08, told by user)", "You", "Aug 2027"), ("- Full date (2027-08-16, told by user)", "You", "Aug 2027"),
            ("- Upper case source (2027-08, Told By User)", "You", "Aug 2027"), ("- Claude without a check (2027-08, found by Claude)", "Your Agent", "Aug 2027"),
            ("- Check with brackets (2027-08, found by Claude, check: `grep -n \"foo(bar)\" src/x.py`)", "Your Agent", "Aug 2027"),
            ("- Check without backticks (2027-08, found by Claude, check: ls scripts)", "Your Agent", "Aug 2027"),
            ("- Semicolon before check (2027-08, found by Claude; check: `ls`)", "Your Agent", "Aug 2027"),
            ("- Brackets in the text (acme-staging) too (2027-08, told by user)", "You", "Aug 2027"),
            ("- Trailing spaces (2027-08, told by user)   ", "You", "Aug 2027"), ("- Extra remark (2027-08, told by user, replaces the March rule)", "You", "Aug 2027"),
            ("- Month 13 is not a month (2027-13, told by user)", "You", ""), ("- No source at all", "No source", ""),
            ("- Only a month (2027-08)", "No source", ""), ("- Source in the middle (told by user) of a line", "No source", "")]


@scenario("fact-variants")
def _():
    p = Profile(); p.settings(); p.notes("variants", [v[0] for v in VARIANTS])
    path = p.build(); generic("fact-variants", path, notes=len(VARIANTS), widths=((1280, 900),))
    pg = B.open(path)
    info = pg.evaluate("Array.from(document.querySelectorAll('.row:not(.row-sk)')).map(d => [d.querySelector('.row-src').textContent, d.querySelector('.row-date').textContent, d.querySelector('.row-fact').getAttribute('data-fact')])")
    for (line, src, mon), got in zip(VARIANTS, info):
        ok(f"fact-variants: '{line[2:34]}' reads as {src} {mon}".rstrip(), got[0] == src and got[1] == mon, got)
    pg.click("#r0-4 > summary")
    ok("fact-variants: a check with brackets is shown whole", 'grep -n "foo(bar)" src/x.py' in pg.inner_text("#r0-4 .row-more"), pg.inner_text("#r0-4 .row-more"))
    pg.context.close(); p.close()


@scenario("log-shapes")
def _():
    for name, lines in (("log-missing", None), ("log-empty", []), ("log-headings", ["## December", "", "## November"]),
                        ("log-odd", ["not a dated line", "- no date here either", "* 2026-12-01 star bullet", "- 2026-13-45 impossible date", "2026-12-02 no bullet", "- 2026-12-03", "-", ""])):
        p = Profile(); p.settings(); p.notes("gateway", [you("One rule")])
        if lines is not None:
            p.log(lines)
        s = generic(name, p.build(), notes=1, widths=((1280, 900),))
        if name in ("log-missing", "log-empty", "log-headings"):
            ok(f"{name}: says nothing has changed yet", "Nothing has changed yet" in s["text"], "")
        ok(f"{name}: no 'undefined' or 'NaN' on the page", not re.search(r"\b(undefined|NaN|null)\b", s["text"]), re.findall(r".{20}(?:undefined|NaN|null).{20}", s["text"])[:2])
        p.close()
    p = Profile(); p.settings(); p.notes("gateway", [you("One rule")]); p.skill("add-gateway-route", "---\nname: add-gateway-route\ndescription: Adds a route.\n---\n")
    p.log(["- 2026-11-01 gateway.md: added line \"One rule\"",
           "- 2026-12-01 add-gateway-route skill: proposed \"replace step 2 with a pull request\" (not applied)",
           "- 2026-12-01 gateway.md: asked about \"One rule\" (unanswered; the repo says otherwise)",
           "- 2026-12-02 gateway.md: notes check, nothing removed; 5 checks passed"])
    path = p.build(); s = generic("log-proposals", path, notes=1, skills=1, widths=((1280, 900),))
    pg = B.open(path); recent = pg.inner_text("#log")
    ok("log-proposals: proposals and open questions are not listed as changes", "not applied" not in recent and "unanswered" not in recent, recent)
    ok("log-proposals: a real change is still listed", "added line" in recent, recent)
    ok("log-proposals: a proposal does not mark the skill as fixed", "Fixed by plugin" not in pg.inner_text("#wskills"), pg.inner_text("#wskills"))
    pg.context.close(); p.close()


@scenario("skill-shapes")
def _():
    p = Profile()
    p.skill("no-frontmatter", "# Just a heading\n\nSome steps.\n")
    p.write(p.c / "skills/empty-file/SKILL.md", "")
    p.skill("folded", "---\nname: folded\ndescription: >-\n  First line of a folded description\n  that continues here.\nmetadata:\n  version: 1\n---\n")
    p.skill("literal", "---\nname: literal\ndescription: |\n  Line one.\n  Line two.\n---\n")
    p.skill("quoted", "---\nname: quoted\ndescription: \"Says \\\"hello\\\" and uses a colon: fine\"\n---\n")
    p.skill("single", "---\nname: single\ndescription: 'It''s quoted with single quotes'\n---\n")
    p.skill("no-desc", "---\nname: no-desc\n---\n")
    p.skill("desc-last", "---\nname: desc-last\nallowed-tools: Read\ndescription: The description comes last.\n---\n")
    p.skill("a-plugin", "---\nname: a-plugin\ndescription: Should not be listed.\n---\n")
    (p.c / "skills/a-plugin/.claude-plugin").mkdir()
    (p.c / "skills/no-skill-file").mkdir()
    p.write(p.c / "skills/loose-file.md", "not a skill")
    s = generic("skill-shapes", p.build(), notes=0, skills=8)
    t = s["text"]
    for want in ("First line of a folded description that continues here.", "Line one. Line two.", 'Says "hello" and uses a colon: fine', "It's quoted with single quotes", "The description comes last."):
        ok(f"skill-shapes: reads '{want[:30]}'", want in t, "")
    ok("skill-shapes: a missing description is said plainly", t.count("No description found") == 3, t.count("No description found"))
    ok("skill-shapes: a plugin's skill is not listed", "Should not be listed" not in t, "")
    same_counts("skill-shapes", p, s); p.close()


@scenario("skill-marks")
def _():
    p = Profile(); p.settings(); p.notes("portkey", [you("A rule")])
    for n in ("portkey", "release-package", "changelog", "handmade", "deploy", "deploy-staging"):
        p.skill(n, f"---\nname: {n}\ndescription: Skill {n}.\n---\n")
    p.log(["- 2026-12-01 portkey.md: fixed the gateway rule", "- 2026-12-02 new skill release-package, from the alpha and beta releases",
           "- 2026-12-03 changelog skill: fixed step 2, the script had moved", "- 2026-12-04 deploy-staging skill: fixed the window step"])
    path = p.build(); generic("skill-marks", path, skills=6, widths=((1280, 900),))
    pg = B.open(path)
    marks = dict(pg.evaluate("Array.from(document.querySelectorAll('.row-sk')).map(d => [d.querySelector('.sk-name').textContent, (d.querySelector('.row-src') || {}).textContent || ''])"))
    ok("skill-marks: created and fixed are read from the log", marks.get("release-package") == "Created by plugin" and marks.get("changelog") == "Fixed by plugin", marks)
    ok("skill-marks: a notes file with the skill's name does not count", marks.get("portkey") == "", marks)
    ok("skill-marks: a longer skill name does not mark the shorter one", marks.get("deploy") == "" and marks.get("deploy-staging") == "Fixed by plugin", marks)
    ok("skill-marks: a skill the log never mentions has no mark", marks.get("handmade") == "", marks)
    pg.context.close(); p.close()


BAD = {"null": "null", "array": "[]", "string": "\"hello\"", "number": "42", "empty-object": "{}", "not-json": "{oops", "empty": "",
       "files-string": '{"files":"x","log":"y","skills":"z","repo":"r"}', "files-junk": '{"files":[null,5,"s",{"lines":"str"},{"name":7,"path":null,"lines":[1,null,{}, "- ok (2026-12, told by user)"]}]}',
       "cap-string": '{"cap":"abc","files":[{"name":"a","path":"p","lines":["- x (2026-12, told by user)"]}]}', "cap-negative": '{"cap":-4,"files":[{"name":"a","path":"p","lines":["- x"]}]}',
       "cap-zero": '{"cap":0,"files":[{"name":"a","path":"p","lines":["- x"]}]}', "cap-float": '{"cap":7.5,"files":[{"name":"a","path":"p","lines":["- x"]}]}',
       "cap-huge": '{"cap":1e9,"files":[{"name":"a","path":"p","lines":["- x"]}]}', "log-object": '{"log":{"a":1},"files":[]}', "repo-string": '{"repo":"x","files":[]}',
       "skills-junk": '{"files":[],"skills":[null,3,{"name":null,"path":5,"lines":"x"},{"name":"ok","path":"/p/ok/SKILL.md","lines":["---","description: fine","---"]}]}',
       "generated-object": '{"generated":{"x":1},"files":[]}', "nested-deep": '{"files":[{"name":"a","path":"p","lines":[["- x"]]}]}'}


@scenario("bad-data")
def _():
    p = Profile()
    for name, text in BAD.items():
        path = p.raw_page(text)
        pg = B.open(path)
        s = pg.evaluate(SNAP)
        ok(f"bad-data {name}: no script errors", not pg.errors, pg.errors[:2])
        ok(f"bad-data {name}: the page still has its frame and a lede", len(s["lede"]) > 10 and "What Your Agent has learned" in s["text"], s["lede"])
        ok(f"bad-data {name}: no 'undefined' or 'NaN' shown", not re.search(r"\b(undefined|NaN)\b|\[object", s["text"]), re.findall(r".{15}(?:undefined|NaN|\[object).{15}", s["text"])[:2])
        pg.context.close()
    p.close()


@scenario("old-data")
def _():
    p = Profile()
    path = p.raw_page(json.dumps({"generated": "2026-12-01 10:00", "cap": 30, "files": [{"name": "portkey", "path": "C:\\Users\\you\\.claude\\rules\\portkey.md", "lines": [MARK, you("A rule")]}], "repo": None, "log": [], "logPath": "x"}))
    s = generic("old-data", path, notes=1, skills=0)
    ok("old-data: without a skills key the page says nothing about skills", "skill" not in s["lede"].lower() and s["wins"] == 1, s["lede"]); p.close()


@scenario("build-failures")
def _():
    p = typical(); path = p.build(); before = path.read_bytes()
    t = p.tmp / "plugin"; shutil.copytree(ROOT / "hooks", t / "hooks"); (t / "skills/notes-page/scripts").mkdir(parents=True)
    r = subprocess.run(["bash", str(t / "hooks/si.sh"), "page", str(p.repo)], env=p.env(CLAUDE_PLUGIN_ROOT=str(t)), capture_output=True, text=True)
    ok("build-failures: a missing template is reported in words", "Notes page could not be built: the page template is missing" in r.stdout, r.stdout + r.stderr)
    ok("build-failures: ... and the old page is untouched", path.read_bytes() == before, "")
    (t / "skills/notes-page/scripts/notes-page.template.html").write_text("<html>no placeholder</html>\n")
    r = subprocess.run(["bash", str(t / "hooks/si.sh"), "page", str(p.repo)], env=p.env(CLAUDE_PLUGIN_ROOT=str(t)), capture_output=True, text=True)
    ok("build-failures: a template without a place for the data is reported", "no place for the data" in r.stdout and path.read_bytes() == before, r.stdout)
    ok("build-failures: no temporary file is left behind", not list((p.c / "self-improve").glob("page.tmp.*")), list((p.c / "self-improve").glob("page.tmp.*")))
    p.close()


@scenario("auto-reload")
def _():
    p = typical(); path = p.build()
    stamp = p.c / "self-improve/notes.stamp.js"
    ok("auto-reload: the build writes a stamp file with the page's own id", stamp.exists() and re.search(r'siStamp\("(\d+-\d+)"\)', stamp.read_text()) and re.search(r'siStamp\("(\d+-\d+)"\)', stamp.read_text()).group(1) in path.read_text(), stamp.read_text() if stamp.exists() else "missing")
    pg = B.open(path)
    pg.fill("#q", "gateway"); pg.click(".chip[data-src=you]"); pg.click("#r2-0 > summary"); pg.evaluate("window.scrollTo(0, 300)"); pg.evaluate("window.__marker = 1")
    pg.wait_for_timeout(4600)
    ok("auto-reload: an unchanged page is left alone", pg.evaluate("window.__marker") == 1 and not pg.errors and not pg.requests, pg.errors)
    f = p.c / "rules/portkey.md"; f.write_text(f.read_text() + you("The gateway rule that was added while the page was open") + "\n")
    p.run("page-refresh", stdin=json.dumps({"session_id": "s1", "cwd": str(p.repo), "hook_event_name": "Stop"}))
    try:
        pg.wait_for_function("!window.__marker && document.querySelectorAll('.row').length > 0", timeout=9000); reloaded = True
    except Exception:
        reloaded = False
    pg.wait_for_timeout(300)
    ok("auto-reload: a rebuilt page reloads by itself within seconds", reloaded and "added while the page was open" in pg.inner_text("body"), "")
    ok("auto-reload: the filter text and the source button come back", pg.input_value("#q") == "gateway" and pg.get_attribute(".chip[data-src=you]", "aria-pressed") == "true", pg.input_value("#q"))
    ok("auto-reload: the note that was open is open again", pg.evaluate("Array.from(document.querySelectorAll('.row[open] .row-fact')).map(e => e.getAttribute('data-fact'))") == ["All LLM calls go through the Portkey gateway; never call providers directly"], pg.evaluate("Array.from(document.querySelectorAll('.row[open]')).map(e => e.id)"))
    ok("auto-reload: the scroll position comes back", abs(pg.evaluate("window.scrollY") - 300) < 40, pg.evaluate("window.scrollY"))
    ok("auto-reload: a message says the page was updated", "updated" in pg.inner_text("#toast").lower(), pg.inner_text("#toast"))
    ok("auto-reload: no errors and nothing fetched from the network", not pg.errors and not pg.requests, pg.errors + pg.requests)
    # a stamp that names a build this file is not (the page could not be replaced): one reload, then quiet
    stamp.write_text('window.siStamp&&window.siStamp("999-1");\n'); pg.evaluate("window.__marker = 2")
    try:
        pg.wait_for_function("!window.__marker", timeout=9000); once = True
    except Exception:
        once = False
    pg.wait_for_timeout(300); pg.evaluate("window.__marker = 3"); pg.wait_for_timeout(9000)
    ok("auto-reload: a stamp for a build that never arrived causes one reload, not a loop", once and pg.evaluate("window.__marker") == 3, pg.evaluate("window.__marker"))
    for bad in ("", "garbage(", "window.siStamp&&window.siStamp(42);", "window.siStamp&&window.siStamp('');", "throw new Error('x')"):
        stamp.write_text(bad); pg.evaluate("window.__marker = 4"); pg.wait_for_timeout(4500)
        ok(f"auto-reload: a broken stamp file ({bad[:12] or 'empty'}) is ignored", pg.evaluate("window.__marker") == 4, "")
    stamp.unlink(); pg.wait_for_timeout(4500)
    ok("auto-reload: a missing stamp file is ignored", pg.evaluate("window.__marker") == 4, "")
    pg.context.close()
    old = Profile(); pg = B.open(old.raw_page(json.dumps({"generated": "2026-12-01 10:00", "cap": 30, "files": [], "repo": None, "log": [], "skills": []})))
    pg.wait_for_timeout(4500)
    ok("auto-reload: a page built by hand does not ask for a stamp", pg.evaluate("typeof window.siStamp") == "undefined" and not pg.errors, pg.errors); pg.context.close(); old.close()
    p.close()


@scenario("build-edge")
def _():
    p = typical(); path = p.build()
    # two builds at the same moment: each writes its own temporary file, the page is whole afterwards
    procs = [subprocess.Popen(["bash", str(SI), "page", str(p.repo)], env=p.env(), stdout=subprocess.PIPE, text=True) for _ in range(6)]
    outs = [x.communicate()[0] for x in procs]
    ok("build-edge: six builds at once all report the page", all(o.startswith("Notes page: ") for o in outs), outs)
    s = generic("build-edge-parallel", path, notes=18, skills=2, widths=((1280, 900),))
    ok("build-edge: no temporary files are left", not list((p.c / "self-improve").glob("page.tmp.*")), "")
    # a page that cannot be replaced
    if os.geteuid() != 0:
        os.chmod(p.c / "self-improve", 0o555)
        rc, out, err = p.run("page", str(p.repo)); os.chmod(p.c / "self-improve", 0o755)
        ok("build-edge: a folder that cannot be written is reported in words", "Notes page could not be built" in out, out + err)
    # opening it
    fake = p.tmp / "bin"; fake.mkdir()
    for tool, body in (("open", 'echo "$1" > "%s"' % (p.tmp / "opened")), ("xdg-open", 'echo "$1" > "%s"' % (p.tmp / "opened")), ("explorer.exe", 'echo "$1" > "%s"' % (p.tmp / "explored")), ("cygpath", "printf '%s\\n' 'C:\\Users\\me\\page.html'")):
        (fake / tool).write_text("#!/bin/sh\n" + body + "\n"); (fake / tool).chmod(0o755)
    rc, out, err = p.run("page", "--open", str(p.repo), PATH=f"{fake}:{os.environ['PATH']}")
    ok("build-edge: --open hands the page to the system's opener", (p.tmp / "opened").exists() and (p.tmp / "opened").read_text().strip() == str(path), out + err)
    rc, out, err = p.run("page", "--open", str(p.repo), PATH=f"{fake}:{os.environ['PATH']}", SELF_IMPROVE_OS="msys")
    ok("build-edge: on Windows it goes to Explorer with a Windows path", (p.tmp / "explored").exists() and (p.tmp / "explored").read_text().strip() == "C:\\Users\\me\\page.html", (p.tmp / "explored").read_text() if (p.tmp / "explored").exists() else out + err)
    rc, out, err = p.run("page", str(p.repo) + "/", PATH=os.environ["PATH"])
    ok("build-edge: a folder given with a trailing slash still finds the repo's notes", "fixtures" in path.read_text(), "")
    rc, out, err = p.run("page", str(p.repo).replace("/", "\\"))
    ok("build-edge: a folder given with backslashes still finds the repo's notes", "fixtures" in path.read_text(), out)
    t = TEMPLATE.read_text()
    ok("template: one place for the data, plain ASCII", t.count("__DATA__") == 1 and t.isascii(), t.count("__DATA__"))
    ok("template: nothing is loaded from the network", not re.search(r"(src|href)\s*=\s*[\"']?https?:|@import|url\(\s*[\"']?https?:|<link\b", t, re.I), re.findall(r".{20}(?:src|href)\s*=\s*[\"']?https?:.{20}", t)[:2])
    p.close()
    q = Profile(); q.settings(); q.other_repo("billing-jobs", [you("Job modules never read the clock")]); elsewhere = q.tmp / "work" / "nowhere"; elsewhere.mkdir()
    s = generic("only-other-repos", q.build(cwd=elsewhere), notes=1)
    ok("only-other-repos: notes that live only in another repo are still shown", "Job modules never read the clock" in s["text"] and "1 note in 1 file" in s["lede"], s["lede"]); q.close()
    d = Profile(home_name="h" + "/deep-folder-name" * 12); d.settings(); d.notes("gateway", [you("A rule in a very deep home folder")])
    s = generic("deep-path", d.build(), notes=1); d.close()


@scenario("refresh")
def _():
    p = typical(); path = p.build()
    hook = json.dumps({"session_id": "s1", "cwd": str(p.repo), "hook_event_name": "Stop"})
    old = time.time() - 120; os.utime(path, (old, old))
    f = p.c / "rules/portkey.md"; f.write_text(f.read_text() + you("A rule added after the page was built") + "\n")
    p.run("page-refresh", stdin=hook)
    pg = B.open(path); ok("refresh: a new note is on the page after the turn", "A rule added after the page was built" in pg.inner_text("body"), ""); pg.context.close()
    os.utime(path, (old, old)); p.settings(page_refresh="off"); f.write_text(f.read_text() + you("A rule added while refresh is off") + "\n")
    p.run("page-refresh", stdin=hook)
    pg = B.open(path); ok("refresh: with page_refresh off the page stays as it was", "while refresh is off" not in pg.inner_text("body"), ""); pg.context.close()
    pg = B.open(p.build()); t = pg.text_content("body"); ok("refresh: the page says when it is not rebuilt by itself", "keeps itself current" not in t and "Not with page_refresh: off" in t, ""); pg.context.close()
    p.settings(); other = p.tmp / "work" / "second"; other.mkdir(parents=True); p.repo_notes([you("A rule of the second repo")], other)
    p.run("page-refresh", stdin=json.dumps({"session_id": "s2", "cwd": str(other), "hook_event_name": "Stop"}))
    pg = B.open(path); t = pg.inner_text("body")
    ok("refresh: a session in another repo shows that repo's notes", "A rule of the second repo" in t, ""); pg.context.close()
    q = Profile(); q.settings(); q.notes("gateway", [you("A rule")]); q.run("page-refresh", stdin=hook)
    ok("refresh: no page is made for someone who never asked for one", not q.page.exists(), ""); q.close(); p.close()


# ------------------------------------------------------------------ scenarios: what the user does on the page

@scenario("filter")
def _():
    p = typical(); path = p.build(); pg = B.open(path)
    vis = "Array.from(document.querySelectorAll('.row')).filter(d => d.offsetParent !== null).length"
    pg.fill("#q", "gateway"); pg.wait_for_timeout(50)
    n = pg.evaluate(vis)
    ok("filter: narrows to the matching notes", 0 < n < 20 and n == pg.evaluate("Array.from(document.querySelectorAll('.row')).filter(d => d.getAttribute('data-text').includes('gateway')).length"), n)
    ok("filter: files without a match are hidden", pg.evaluate("Array.from(document.querySelectorAll('.file')).filter(w => w.offsetParent !== null).length") < 5, "")
    ok("filter: wires of hidden notes are dimmed", pg.evaluate("document.querySelectorAll('.wire.off').length") > 0, "")
    pg.fill("#q", "GATEWAY"); pg.wait_for_timeout(50); ok("filter: ignores case", pg.evaluate(vis) == n, pg.evaluate(vis))
    pg.fill("#q", "make_gateway_client"); pg.wait_for_timeout(50); ok("filter: finds text inside a proof command", pg.evaluate(vis) == 1, pg.evaluate(vis))
    pg.fill("#q", "release-package"); pg.wait_for_timeout(50); ok("filter: finds skills", pg.evaluate(vis) == 1, pg.evaluate(vis))
    shown = "Array.from(document.querySelectorAll('.row')).filter(d => d.offsetParent).map(d => d.innerText).join('|')"
    pg.fill("#q", "retry node"); pg.wait_for_timeout(50); ok("filter: words in any order and form find the note", pg.evaluate(vis) == 1 and "Retries are set per node" in pg.evaluate(shown), pg.evaluate(shown))
    pg.fill("#q", "retry zebra"); pg.wait_for_timeout(50); ok("filter: when no note has every word, the nearest are shown and the page says so", 0 < pg.evaluate(vis) <= 5 and "Retries are set per node" in pg.evaluate(shown) and "Nothing has all of these words" in pg.inner_text("#nomatch") and pg.is_visible("#nomatch"), pg.evaluate(shown))
    for words in ("zebra trombone", "zebra the", "how do i zebra", "gateway zebra"):
        pg.fill("#q", words); pg.wait_for_timeout(50); ok(f"filter: '{words}' has no near note: only words that are nowhere, small or in many notes", pg.evaluate(vis) == 0 and pg.is_visible("#nomatch") and "These have some" not in pg.inner_text("#nomatch"), pg.evaluate(shown))
    pg.fill("#q", "zebra budget percent the"); pg.focus("#q"); pg.wait_for_timeout(50); top = pg.evaluate("Array.from(document.querySelectorAll('.row')).filter(d => d.offsetParent).sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top)[0]?.closest('.file').id")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(50); got = pg.evaluate("(() => { const d = document.querySelector('.row[open]'); return d ? [d.innerText, d.closest('.file').id] : ['', '']; })()"); ok("filter: Enter opens the nearest note, and its file stands first", "Budget alerts" in got[0] and got[1] == top, [top, got])
    pg.evaluate("document.querySelectorAll('.row[open]').forEach(d => d.open = false)")
    pg.fill("#q", "ode per"); pg.wait_for_timeout(50); ok("filter: a short word is not found inside a longer one", pg.evaluate(vis) == 0, pg.evaluate(shown))
    pg.fill("#q", "tests upl"); pg.wait_for_timeout(50); ok("filter: a short word is found at the start of a longer one", pg.evaluate(vis) >= 1 and "UPL_ENV" in pg.evaluate(shown), pg.evaluate(shown))
    pg.fill("#q", "ode"); pg.wait_for_timeout(50); ok("filter: a short word alone is found as before", "Retries are set per node" in pg.evaluate(shown), pg.evaluate(shown))
    pg.fill("#q", "base url"); pg.wait_for_timeout(50); ok("filter: words that stand side by side in a note show only such notes", pg.evaluate(vis) == 2 and "Gateway base URL" in pg.evaluate(shown), pg.evaluate(shown))
    pg.fill("#q", "zzz-nothing"); pg.wait_for_timeout(50)
    ok("filter: no match says so", pg.evaluate(vis) == 0 and pg.is_visible("#nomatch"), "")
    pg.fill("#q", "  "); pg.wait_for_timeout(50); ok("filter: blanks only means no filter", pg.evaluate(vis) == 20, pg.evaluate(vis))
    pg.fill("#q", ".*[("); pg.wait_for_timeout(50); ok("filter: regex characters are plain text", not pg.errors, pg.errors)
    pg.fill("#q", ""); pg.wait_for_timeout(50)
    ok("filter: clearing restores everything", pg.evaluate(vis) == 20 and pg.evaluate("document.querySelectorAll('.wire.off').length") == 0 and not pg.is_visible("#nomatch"), "")
    pg.keyboard.press("Tab"); pg.evaluate("document.activeElement.blur()"); pg.keyboard.press("/")
    ok("filter: the slash key jumps to the filter", pg.evaluate("document.activeElement.id") == "q" and pg.input_value("#q") == "", pg.input_value("#q"))
    pg.keyboard.type("a/b"); ok("filter: a slash typed inside the filter is kept", pg.input_value("#q") == "a/b", pg.input_value("#q"))
    pg.fill("#q", "gateway"); pg.focus("#q"); pg.keyboard.press("Enter"); pg.wait_for_timeout(50)
    ok("filter: Enter opens the first match and moves there", pg.evaluate("(() => { const d = document.querySelector('.row[open]'); return !!d && d === document.querySelector('.row:not(.hidden)') && document.activeElement === d.firstChild; })()"), pg.evaluate("document.activeElement.className"))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
    ok("filter: Escape clears it", pg.input_value("#q") == "" and pg.evaluate(vis) == 20, pg.input_value("#q"))
    pg.context.close(); p.close()


@scenario("copy")
def _():
    p = typical(); path = no_key(p.build())
    for mode in ("api", "reject", "none"):
        pg = B.open(path, mode=mode)
        pg.click("#r2-2 > summary"); pg.click("#r2-2 .acts button:nth-child(2)"); pg.wait_for_timeout(80)
        got = pg.evaluate("window.__copied")
        want = f'Remove this note from {p.c}/rules/portkey.md: "Client is always built via make_gateway_client() (2026-12, found by Claude, check: `grep -rn "make_gateway_client" src/`)"'
        ok(f"copy ({mode}): the removal request names the file and the whole line", got and got[-1] == want, f"{got}\n         {want}")
        ok(f"copy ({mode}): a message confirms it", "copied" in pg.inner_text("#toast").lower(), pg.inner_text("#toast"))
        ok(f"copy ({mode}): no helper textarea is left in the page", pg.evaluate("document.querySelectorAll('textarea').length") == 0, "")
        pg.context.close()
    pg = B.open(path)
    pg.click("#r2-0 > summary"); pg.click("#r2-0 .acts button:first-child"); pg.wait_for_timeout(50)
    want = f'Change this note in {p.c}/rules/portkey.md: "All LLM calls go through the Portkey gateway; never call providers directly (2026-11, told by user)" to: '
    ok("copy: the change request names the file and the line and ends ready for the new wording", pg.evaluate("window.__copied")[-1] == want, pg.evaluate("window.__copied")[-1])
    ok("copy: ... and the message says what to do with it", "new wording" in pg.inner_text("#toast").lower(), pg.inner_text("#toast"))
    pg.click("#r2-0 .acts button:nth-child(3)"); pg.wait_for_timeout(50)
    ok("copy: 'copy note' gives the rule without its source", pg.evaluate("window.__copied")[-1] == "All LLM calls go through the Portkey gateway; never call providers directly", pg.evaluate("window.__copied"))
    pg.click("#w2 .link"); pg.wait_for_timeout(50)
    ok("copy: 'copy path' gives the file path", pg.evaluate("window.__copied")[-1] == f"{p.c}/rules/portkey.md", pg.evaluate("window.__copied"))
    repo_row = pg.evaluate("Array.from(document.querySelectorAll('.file')).findIndex(w => /this repo/i.test(w.querySelector('.file-name').textContent))")
    pg.click(f"#r{repo_row}-0 > summary"); pg.click(f"#r{repo_row}-0 .acts button:nth-child(2)"); pg.wait_for_timeout(50)
    ok("copy: a repo note's request names that repo's CLAUDE.local.md", pg.evaluate("window.__copied")[-1].startswith(f"Remove this note from {p.repo}/CLAUDE.local.md: \"Never change the fixtures"), pg.evaluate("window.__copied")[-1])
    pg.click("#sk0 > summary"); pg.click("#sk0 .acts button"); pg.wait_for_timeout(50)
    ok("copy: a skill's path is its SKILL.md", pg.evaluate("window.__copied")[-1].endswith("/SKILL.md"), pg.evaluate("window.__copied")[-1])
    pg.context.close(); p.close()


@scenario("jumps")
def _():
    p = typical(); path = p.build(); pg = B.open(path)
    click_wire(pg, ".deck .all > .wire"); pg.wait_for_timeout(700)
    st = pg.evaluate("(() => { const d = document.querySelector('.row[open]'); if (!d) return null; const r = d.getBoundingClientRect(); return [d.id, r.top >= 0 && r.bottom <= innerHeight + 200]; })()")
    ok("jumps: a click on a wire opens a note and brings it into view", st and st[1], st)
    pg.evaluate("window.scrollTo(0, 0)"); pg.click(".ring:nth-child(3) .map-name"); pg.wait_for_timeout(700)
    ok("jumps: a file name scrolls to its window", pg.evaluate("document.querySelector('#w2').getBoundingClientRect().top") < 300, pg.evaluate("document.querySelector('#w2').getBoundingClientRect().top"))
    pg.context.close()
    pg = B.open(path); pg.goto(path.as_uri() + "#r2-4"); pg.reload(); pg.wait_for_timeout(700)
    ok("jumps: a link to one note opens it", pg.evaluate("(document.querySelector('.row[open]') || {}).id") == "r2-4", pg.evaluate("(document.querySelector('.row[open]') || {}).id"))
    pg.goto(path.as_uri() + "#r99-99"); pg.reload(); pg.wait_for_timeout(200)
    ok("jumps: a link to a note that is gone does nothing", not pg.errors and pg.evaluate("!document.querySelector('.row[open]')"), pg.errors)
    pg.context.close()
    pg = B.open(path); n = 0
    for _ in range(6):
        pg.keyboard.press("Tab"); n += 1
        if pg.evaluate("document.activeElement.id") == "q":
            break
    ok("jumps: the filter is within a few Tab presses of the top", pg.evaluate("document.activeElement.id") == "q", f"after {n} tabs: {pg.evaluate('document.activeElement.className')}")
    pg.keyboard.press("Tab"); pg.keyboard.press("Tab")
    for _ in range(12):
        if pg.evaluate("document.activeElement.tagName") == "SUMMARY":
            break
        pg.keyboard.press("Tab")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(50)
    ok("jumps: a note opens from the keyboard", pg.evaluate("!!document.querySelector('.row[open]')"), pg.evaluate("document.activeElement.tagName"))
    ok("jumps: the focused row shows a focus ring", pg.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none", pg.evaluate("getComputedStyle(document.activeElement).outlineStyle"))
    pg.context.close(); p.close()


@scenario("theme")
def _():
    p = typical(); path = p.build()
    bg = "getComputedStyle(document.documentElement).getPropertyValue('--paper').trim()"
    pg = B.open(path, scheme="light"); light = pg.evaluate(bg); ok("theme: follows a light system", pg.inner_text("#theme").lower() == "dark", pg.inner_text("#theme")); pg.context.close()
    pg = B.open(path, scheme="dark"); dark = pg.evaluate(bg)
    ok("theme: follows a dark system", dark != light and pg.inner_text("#theme").lower() == "light", [light, dark])
    pg.click("#theme"); ok("theme: the button switches it", pg.evaluate(bg) == light and pg.inner_text("#theme").lower() == "dark", pg.evaluate(bg))
    pg.reload(); pg.wait_for_timeout(100); ok("theme: the choice survives a reload", pg.evaluate(bg) == light, pg.evaluate(bg))
    pg.click("#theme"); pg.reload(); pg.wait_for_timeout(100); ok("theme: and can be switched back", pg.evaluate(bg) == dark, pg.evaluate(bg))
    if SHOTS:
        pg.screenshot(path=str(SHOTS / "typical-dark-1280.png"))
    pg.context.close()

    def lum(c):
        v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]

    def ratio(a, b):
        la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
    for scheme in ("light", "dark"):
        pg = B.open(path, scheme=scheme)
        v = pg.evaluate("""(() => { const o = {}, s = getComputedStyle(document.documentElement), c = getComputedStyle(document.querySelector('.case'));
          ['paper', 'raise', 'text', 'ink', 'mute', 'you', 'claude', 'bare'].forEach(k => o[k] = s.getPropertyValue('--' + k).trim());
          ['deep', 'text', 'mute', 'you', 'claude', 'bare', 'core'].forEach(k => o['case ' + k] = c.getPropertyValue('--' + k).trim()); return o; })()""")
        for fg, bgk, least in (("text", "paper", 7), ("text", "raise", 7), ("mute", "paper", 4.5), ("mute", "raise", 4.5), ("ink", "paper", 4.5), ("paper", "ink", 4.5), ("case text", "case deep", 7), ("case mute", "case deep", 4.5),
                               ("you", "paper", 3), ("claude", "paper", 3), ("bare", "paper", 3), ("case you", "case deep", 3), ("case claude", "case deep", 3), ("case bare", "case deep", 3), ("case core", "case deep", 3)):
            r = ratio(v[fg], v[bgk]); ok(f"theme ({scheme}): {fg} on {bgk} has contrast {least}:1 or better", r >= least, f"{r:.2f} ({v[fg]} on {v[bgk]})")
        pg.context.close()
    pg = B.open(path, reduced=True)
    names = pg.evaluate("Array.from(new Set(Array.from(document.querySelectorAll('.deck .wire, .deck .run')).map(c => getComputedStyle(c).animationName)))")
    ok("theme: reduced motion stops the wires being drawn in", names == ["none"], names)
    pg.context.close()
    pg = B.open(path, js=False)
    ok("theme: without scripts the page says what to do", "JavaScript" in pg.inner_text("body") or "script" in pg.inner_text("body").lower(), pg.inner_text("body")[:200])
    pg.context.close(); p.close()


@scenario("source-chips")
def _():
    p = typical(); path = p.build(); pg = B.open(path)
    vis = "Array.from(document.querySelectorAll('.row')).filter(d => d.offsetParent !== null).length"
    labels = pg.evaluate("Array.from(document.querySelectorAll('.chip')).map(c => c.textContent.trim())")
    ok("source-chips: one button per source, with counts", labels == ["All 18", "You 11", "Your Agent 6", "No source 1"], labels)
    pg.click(".chip[data-src=claude]"); pg.wait_for_timeout(50)
    ok("source-chips: 'Your Agent' shows only what the agent found", pg.evaluate(vis) == 6 and pg.evaluate("Array.from(document.querySelectorAll('.row')).filter(d => d.offsetParent).every(d => d.dataset.kind === 'claude')"), pg.evaluate(vis))
    ok("source-chips: the pressed button says so to a screen reader", pg.get_attribute(".chip[data-src=claude]", "aria-pressed") == "true" and pg.get_attribute(".chip[data-src=all]", "aria-pressed") == "false", "")
    pg.fill("#q", "header"); pg.wait_for_timeout(50)
    ok("source-chips: text and source narrow together", pg.evaluate(vis) == 2, pg.evaluate(vis))
    pg.click(".chip[data-src=none]"); pg.wait_for_timeout(50)
    ok("source-chips: a combination with no match says so", pg.evaluate(vis) == 0 and pg.is_visible("#nomatch"), pg.evaluate(vis))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
    pg.focus(".chip[data-src=you]"); pg.keyboard.press("Enter"); pg.wait_for_timeout(50)
    ok("source-chips: a button works from the keyboard", pg.evaluate(vis) == 11, pg.evaluate(vis))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
    ok("source-chips: Escape clears both", pg.evaluate(vis) == 20 and pg.get_attribute(".chip[data-src=all]", "aria-pressed") == "true" and pg.input_value("#q") == "", pg.evaluate(vis))
    pg.fill("#q", "trace-id"); pg.wait_for_timeout(300)
    click_wire(pg, ".wire.off"); pg.wait_for_timeout(500)
    ok("source-chips: clicking a dimmed wire, away from any lit one, clears the filter and opens that note", pg.evaluate(vis) == 20 and pg.evaluate("!!document.querySelector('.row[open]')"), pg.evaluate(vis))
    pg.context.close(); p.close()
    q = Profile(); q.settings(); q.notes("gateway", [you("Only yours"), you("And another")]); pg = B.open(q.build())
    ok("source-chips: hidden when every note has the same source", not pg.is_visible("#chips"), ""); pg.context.close(); q.close()


@scenario("status")
def _():
    p = typical(); p.state(cleanup="2027-01-05", digest="2026-12-12", once=['- 2026-12-06 asked: "rotate the staging certs" (repo: certs)', '- 2026-12-07 asked: "set up the legal team on the gateway" (repo: gateway-config)'])
    path = p.build(); s = generic("status", path, notes=18, skills=2, shot=True)
    pg = B.open(path, today=TODAY); st = pg.inner_text("#statblock"); once = pg.inner_text("#onceblock")
    ok("status: shows the mode in words", "auto: your agent saves and tells you" in st, st)
    ok("status: shows when the next notes check is", "05 Jan 2027" in st, st)
    ok("status: shows when the next weekly look back is", re.search(r"WEEKLY LOOK BACK\s+12 Dec 2026", st, re.I) and "digest" not in st.lower(), st)
    ok("status: lists the workflows seen once, with their repo", "rotate the staging certs (certs)" in once and "set up the legal team on the gateway (gateway-config)" in once and "06 DEC" in once.upper(), once)
    pg.context.close()
    p.settings(mode="ask", digest="off"); p.state(cleanup="2020-01-01", digest="2020-01-01"); path = p.build(); pg = B.open(path); st = pg.inner_text("#statblock")
    ok("status: ask mode is described", "ask: your agent proposes, you confirm" in st, st)
    told = "Array.from(document.querySelectorAll('#loom .row, .row[data-kind]')).filter(d => d.dataset.kind !== 'skill').map(d => d.dataset.kind + ' ' + /ask once more/.test(d.textContent))"
    ok("status: a page with a key does not speak of a second question", "once more" not in pg.inner_text("#how") and not any("true" in x for x in pg.evaluate(told)), pg.evaluate(told)); nk = B.open(no_key(path)); got = set(nk.evaluate(told))
    ok("status: ... and one without says it, beside what the user told alone", "ask once more" in nk.inner_text("#how") and "you true" in got and not got & {"you false", "claude true"}, got); nk.context.close()
    ok("status: a notes check that is due says what to say", 'due: say "clean up my notes"' in st, st)
    ok("status: a weekly look back that is switched off says off", re.search(r"WEEKLY LOOK BACK\s+off", st, re.I), st)
    ok("status: no 'seen once' block when nothing is waiting", not pg.is_visible("#onceblock"), "")
    pg.context.close(); p.close()
    q = Profile(); q.notes("gateway", [you("A rule")]); pg = B.open(q.build())
    ok("status: a profile with no state file still shows the mode", "auto" in pg.inner_text("#statblock"), pg.inner_text("#statblock")); pg.context.close(); q.close()
    old = Profile(); path = old.raw_page(json.dumps({"generated": "2026-12-01 10:00", "cap": 30, "files": [], "repo": None, "log": [], "skills": []}))
    pg = B.open(path); ok("status: a page built by hand shows no status block", not pg.is_visible("#statblock") and not pg.errors, pg.errors); pg.context.close(); old.close()


@scenario("other-repos")
def _():
    p = typical()
    p.other_repo("billing-jobs", ["# billing-jobs", "", "My own reminder: ask finance.", "- my own bullet, not a note", you("Job modules never read the clock"), claude("Dunning needs a snapshot for the run date", "ls tools/snapshot.py")])
    p.other_repo("gateway-eu", [you("Budgets are whole euros")])
    gone = p.other_repo("deleted-repo", [you("This repo is gone")]); shutil.rmtree(gone)
    empty = p.other_repo("no-facts", ["# nothing but my own text", "- a bullet of mine"])
    f = p.c / "self-improve/repos.list"; f.write_text(f.read_text() + str(p.repo) + "\n")       # the current repo is in the list too
    path = p.build(); s = generic("other-repos", path, notes=21, skills=2, shot=True)
    ok("other-repos: each other repo with notes has its own section", s["wins"] == 7 and "billing-jobs" in s["text"] and "gateway-eu" in s["text"], s["wins"])
    ok("other-repos: a repo that is gone or has no notes is left out", "This repo is gone" not in s["text"] and "no-facts" not in s["text"], "")
    ok("other-repos: the user's own lines in those files are not listed", "ask finance" not in s["text"] and "my own bullet" not in s["text"], "")
    ok("other-repos: the current repo is not listed twice", s["text"].count("Never change the fixtures") == 1, s["text"].count("Never change the fixtures"))
    pg = B.open(no_key(path))
    idx = pg.evaluate("Array.from(document.querySelectorAll('.file')).findIndex(w => w.querySelector('.file-name').textContent === 'billing-jobs')")
    pg.click(f"#r{idx}-0 > summary"); pg.click(f"#r{idx}-0 .acts button:nth-child(2)"); pg.wait_for_timeout(50)
    ok("other-repos: a removal request names that repo's file", pg.evaluate("window.__copied")[-1] == f'Remove this note from {p.tmp}/work/billing-jobs/CLAUDE.local.md: "Job modules never read the clock (2026-11, told by user)"', pg.evaluate("window.__copied")[-1])
    pg.context.close()
    st = p.status()
    ok("other-repos: counts match the home screen's line for other repos", "billing-jobs (2)" in st["raw"] and "gateway-eu (1)" in st["raw"], st["raw"])
    old = time.time() - 120; os.utime(path, (old, old))
    g = p.tmp / "work/gateway-eu/CLAUDE.local.md"; g.write_text(g.read_text() + you("Added in the other repo later") + "\n")
    p.run("page-refresh", stdin=json.dumps({"session_id": "s1", "cwd": str(p.repo), "hook_event_name": "Stop"}))
    pg = B.open(path); ok("other-repos: a change in another repo's notes rebuilds the page", "Added in the other repo later" in pg.inner_text("body"), ""); pg.context.close()
    os.utime(path, (old, old)); p.state(once=['- 2026-12-08 asked: "drain the old node pool" (repo: k8s)'])
    p.run("page-refresh", stdin=json.dumps({"session_id": "s1", "cwd": str(p.repo), "hook_event_name": "Stop"}))
    pg = B.open(path); ok("other-repos: a new workflow seen once rebuilds the page", "drain the old node pool" in pg.inner_text("body"), ""); pg.context.close()
    for i in range(30):
        p.other_repo(f"svc-{i:02d}", [you(f"Rule of service {i}")])
    path = p.build(); pg = B.open(path)
    ok("other-repos: every other repo is shown, however many", pg.evaluate("Array.from(document.querySelectorAll('.file-tag')).filter(e => /another repo/i.test(e.textContent)).length") == 32, pg.evaluate("Array.from(document.querySelectorAll('.file-tag')).filter(e => /another repo/i.test(e.textContent)).length"))
    pg.context.close(); p.close()


@scenario("snapshot-age")
def _():
    import datetime
    p = Profile()
    base = {"cap": 30, "files": [{"name": "gateway", "path": "/h/.claude/rules/gateway.md", "lines": [MARK, you("A rule")]}], "repo": None, "log": [], "skills": []}
    for days, shown in ((0, False), (3, False), (7, True), (45, True)):
        gen = (datetime.datetime.fromisoformat(TODAY + "T12:00") - datetime.timedelta(days=days, minutes=5)).strftime("%Y-%m-%d %H:%M")
        pg = B.open(p.raw_page(json.dumps(dict(base, generated=gen))), today=TODAY)
        ok(f"snapshot-age: a page {days} days old {'says so' if shown else 'says nothing about its age'}", pg.is_visible("#stale") == shown and (not shown or f"{days} days old" in pg.inner_text("#stale")), pg.inner_text("#stale") if shown else "")
        pg.context.close()
    for gen in ("", "yesterday", "2026-13-45 99:99", "9999-01-01 00:00", "0001-01-01 00:00"):
        pg = B.open(p.raw_page(json.dumps(dict(base, generated=gen))), today=TODAY)
        ok(f"snapshot-age: an odd build time ('{gen}') causes no error and no banner", not pg.errors and not pg.is_visible("#stale"), pg.errors[:1] + [pg.inner_text("#stale")])
        pg.context.close()
    p.close()


@scenario("code-spans")
def _():
    p = Profile(); p.settings()
    p.notes("gateway", [you("Validate with `python tools/validate.py` from the repo root"), you("Two spans `one` and `two` here"), you("An odd ` backtick alone"),
                        you("Markup in code `<b>x</b>` stays text"), you("Empty `` pair and ``` fence")])
    p.log(["- 2026-12-01 gateway.md: added `python tools/validate.py`"])
    path = p.build(); s = generic("code-spans", path, notes=5)
    pg = B.open(path)
    codes = pg.evaluate("Array.from(document.querySelectorAll('.row-fact code')).map(c => c.textContent)")
    ok("code-spans: text between backticks is shown as code", codes == ["python tools/validate.py", "one", "two", "<b>x</b>"], codes)
    ok("code-spans: a lone backtick is left as typed", "An odd ` backtick alone" in pg.inner_text("#r0-2"), pg.inner_text("#r0-2"))
    pg.click("#r0-0 > summary"); pg.click("#r0-0 .acts button:nth-child(3)"); pg.wait_for_timeout(50)
    ok("code-spans: copying the note keeps its backticks", pg.evaluate("window.__copied")[-1] == "Validate with `python tools/validate.py` from the repo root", pg.evaluate("window.__copied")[-1])
    ok("code-spans: the log shows code too", pg.evaluate("document.querySelectorAll('#log code').length") == 1, "")
    pg.context.close(); p.close()


@scenario("phone")
def _():
    p = Profile(); p.settings()
    for i in range(6):
        p.notes(f"tool-{i}", [(you if j % 4 else claude)(f"Tool {i} rule {j} with enough words to wrap on a narrow screen") for j in range(12 + i * 3)])
    p.skill("release-package", SKILL_A); p.log(["- 2026-12-01 tool-1.md: added a rule"])
    path = p.build(); generic("phone-6-files", path, shot=True, widths=((390, 844), (320, 640), (768, 1024)))
    pg = B.open(path, 390, 844)
    y = pg.evaluate("document.querySelector('#q').getBoundingClientRect().top + scrollY")
    first = pg.evaluate("document.querySelector('.row').getBoundingClientRect().top + scrollY")
    ok("phone: the filter comes before the notes, not after them", y < first, f"filter at {int(y)}, first note at {int(first)}")
    ok("phone: the first note is within three screens of the top", first < 844 * 3, int(first))
    small = pg.evaluate("Array.from(document.querySelectorAll('.key, .link, summary, #q')).filter(e => e.offsetParent).map(e => e.getBoundingClientRect()).filter(r => r.height < 24).length")
    ok("phone: nothing tappable is under 24 px tall", small == 0, small)
    pg.click(".row > summary"); pg.wait_for_timeout(50)
    r = pg.evaluate("(() => { const b = document.querySelector('.row[open] .acts').getBoundingClientRect(); return [b.left, b.right, innerWidth]; })()")
    ok("phone: an open note's buttons fit the screen", r[0] >= 0 and r[1] <= r[2], r)
    pg.context.close(); p.close()


# ------------------------------------------------------------------ the page in the README's look (experiment 109)

RELEASED_TEMPLATE_BYTES = 124_734      # 0.2.86, the page before experiment 109


@scenario("readme-look")
def _():
    p = typical(); path = p.build()
    # N1: a capture of the whole page keeps its ground all the way down
    pg = B.open(path, scheme="dark")
    pg.wait_for_timeout(300)
    hgt = pg.evaluate("document.documentElement.scrollHeight")
    shot = base64.b64encode(pg.screenshot(full_page=True, clip={"x": 0, "y": hgt - 8, "width": 8, "height": 8})).decode()
    px = pg.evaluate("""async (b) => { const i = new Image(), c = document.createElement('canvas').getContext('2d'); i.src = 'data:image/png;base64,' + b; await i.decode();
      c.drawImage(i, 0, 0); return Array.from(c.getImageData(3, 4, 1, 1).data).slice(0, 3); }""", shot)
    ok("look: a capture of the whole page is dark to the bottom in the dark theme", hgt > 1500 and sum(px) < 200, f"page {hgt} px high, pixel {px}")
    pg.context.close()
    # N4: wires are drawn in once
    pg = B.open(path); pg.wait_for_timeout(1500)
    rest = pg.evaluate("""(() => { const c = Array.from(document.querySelectorAll('.deck .all > .wire'));
      return [c.length, c.filter(e => getComputedStyle(e).opacity !== '1' || getComputedStyle(e).transform !== 'none').length,
              c.filter(e => e.getAnimations({ subtree: true }).some(a => a.playState === 'running')).length]; })()""")
    ok("look: 1.5 s after load every wire is at rest and opaque", rest[0] == 18 and rest[1] == 0 and rest[2] == 0, rest)
    click_wire(pg, ".deck .all > .wire"); pg.wait_for_timeout(400)
    ok("look: a click on a wire still opens a note", pg.evaluate("document.querySelectorAll('.row[open]').length") == 1, "")
    # N6: long sentences are not set in the strand face (a row is open; now a message shows too)
    pg.click(".row[open] .acts .link"); pg.wait_for_timeout(100)
    longpix = pg.evaluate("""(() => Array.from(document.querySelectorAll('body *')).filter(e => {
      const own = Array.from(e.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
      if (own.length <= 40) return false;
      const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
      return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && /^"?Strand/.test(cs.fontFamily);
    }).map(e => (e.className.baseVal || e.className || e.tagName) + ': ' + e.textContent.trim().slice(0, 50)))()""")
    ok("look: no text over 40 characters is set in the strand face", longpix == [], longpix[:3])
    ok("look: the message that was just shown is among the text checked", "copied" in pg.inner_text("#toast").lower() and pg.evaluate("getComputedStyle(document.getElementById('toast')).opacity") != "0", pg.inner_text("#toast"))
    pg.context.close()
    # N5: the narrowest phones
    generic("look typical", path, notes=18, skills=2, widths=((320, 640),))
    p.close()
    q = long_text(); generic("look long-text", q.build(), notes=4, skills=1, widths=((320, 640),)); q.close()

    # N2, N3: the empty page
    e = Profile(); epath = e.build()
    generic("look empty", epath, notes=0, skills=0, widths=((320, 640),))
    for w, h in ((1280, 900), (390, 844)):
        pg = B.open(epath, w, h)
        t = pg.inner_text("body")
        ok(f"look empty @{w}: names the three ways a note gets here", all(k in t for k in ("You tell it", "It works it out", "You ask twice")), [k for k in ("You tell it", "It works it out", "You ask twice") if k not in t])
        n = pg.evaluate("[document.querySelectorAll('.ring').length, document.querySelectorAll('.deck svg').length, document.querySelectorAll('.deck .all > .wire').length]")
        ok(f"look empty @{w}: one empty ring and no note's wire", n == [1, 1, 0], n)
        btn = pg.evaluate("Array.from(document.querySelectorAll('button')).filter(b => /learn this repo/i.test(b.textContent)).length")
        if btn == 1:
            pg.evaluate("Array.from(document.querySelectorAll('button')).filter(b => /learn this repo/i.test(b.textContent))[0].click()"); pg.wait_for_timeout(100)
        ok(f"look empty @{w}: its button copies the words to say", btn == 1 and pg.evaluate("window.__copied") == ["learn this repo"], [btn, pg.evaluate("window.__copied")])
        if w == 1280:
            box = pg.evaluate("(() => { const li = document.querySelector('#log li'); return [li.getBoundingClientRect().height, parseFloat(getComputedStyle(li).lineHeight), li.textContent]; })()")
            ok("look empty: 'Nothing has changed yet.' is not broken into a column", box[2] == "Nothing has changed yet." and box[0] <= 2 * box[1] + 10, box)
        pg.context.close()
    e.close()
    one = Profile(); one.settings(); one.notes("portkey", [you("All LLM calls go through the gateway")])
    pg = B.open(one.build())
    ok("look: a page with one note does not show the three ways", "You tell it" not in pg.inner_text("body") and pg.evaluate("document.querySelectorAll('#wstart').length") == 0, "")
    pg.context.close(); one.close()
    # N7: the page did not grow much
    size = TEMPLATE.stat().st_size
    ok("look: the template is at most 6,000 bytes larger than the one before", size <= RELEASED_TEMPLATE_BYTES + 6000, f"{size} bytes, {size - RELEASED_TEMPLATE_BYTES:+d}")


# ------------------------------------------------------------------ run

t0 = time.time()
for name, fn in SCEN:
    if ONLY and ONLY not in name:
        continue
    before = len(results)
    try:
        fn()
    except Exception as e:  # a crash in one scenario is a failure of that scenario, not of the run
        ok(f"{name}: ran to the end", False, f"{type(e).__name__}: {e}")
    bad = sum(1 for r in results[before:] if not r[1])
    print(f"{name}: {len(results) - before - bad}/{len(results) - before}")
B.close()
failed = [r for r in results if not r[1]]
print(f"\n{len(results) - len(failed)}/{len(results)} passed in {len(SCEN) if not ONLY else 'selected'} scenarios, {time.time() - t0:.0f} s")
sys.exit(1 if failed else 0)
