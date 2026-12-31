#!/usr/bin/env python3
"""Row 149: what ask mode does with the messages of a claude.ai project, by script, in made-up homes. python3 probe.py [PLUGIN]
The forms are those seen in real project threads on 2026-12-29, with made-up names, ids and words. No model takes part."""
import html, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PLUGIN = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "plugin").resolve()
SI = PLUGIN / "hooks/si.sh"
FACT, OLD = "Heron releases go out on Wednesdays", "Heron releases go out on Mondays"
SAY = "remember that " + FACT


def wake(reason, attrs, body, notes=()):
    m = f'      <message trigger="true" {attrs}>{html.escape(body)}</message>\n' if attrs else ""
    return (f'<wake reason="{reason}" current-time="2026-12-29T15:00:00Z">\n  <project id="chan_x" type="project">\n    <thread ts="cmsg_x">\n{m}    </thread>\n  </project>\n'
            + "".join(f"  <system-note>{html.escape(n)}</system-note>\n" for n in notes) + "</wake>\n")


VERBATIM = "The message text above is complete and verbatim"
PERSON = 'from="human" trust="principal" author="Dana" author-id="user_x" id="cmsg_y" sent-at="2026-12-29T15:00:00Z" surface="app" mention="true"'
sent = lambda body: wake("mention", PERSON, body, (VERBATIM, "Sent from: Mac app"))      # typed or pasted: the project keeps no mark of a paste
FORMS = {
    "typed in a terminal": lambda b: b,
    "pasted in a terminal": lambda b: f'<pasted_content id="ab12">\n{b}\n</pasted_content id="ab12">',
    "typed in a project": sent,
    "pasted in a project": sent,
    "an option tapped on a card that Claude wrote": lambda b: wake("decision-chosen", 'from="human" trust="principal" author-id="user_x" sent-at="2026-12-29T15:00:00Z"', b, ("option=A",)),
    "a note from another Claude": lambda b: f'A message from this project’s coordinator session\n\n<coordinator-relay>\n<relay from="coordinator" session="s">\n  <note>\n      {html.escape(b)}\n  </note>\n</relay>\n</coordinator-relay>',
    "a notice of the app": lambda b: wake("thread-computer-status", "", "", ("status=not_linked", b)),
}
SHAPE = re.compile(r'<wake reason="mention"[^<>]*>\s*<project [^<>]*>\s*(?:<thread [^<>]*>\s*)?<message trigger="true" from="human" trust="principal" author="[^"<>]*" author-id="[^"<>]*" id="[^"<>]*" sent-at="[^"<>]*" surface="app" mention="true">([^<>]*)</message>'
                   r'\s*(?:</thread>\s*)?</project>\s*(?:<system-note>[^<>]*</system-note>\s*)*</wake>\s*')


def strict(prompt):      # the strictest reader found for this text: the words of the person, or nothing
    m = SHAPE.fullmatch(prompt)
    return html.unescape(m[1]) if m else ""


class Box:
    def __init__(self, record):
        self.t = tempfile.TemporaryDirectory(); self.h = Path(self.t.name); self.record = record
        for d in ("work", ".claude/self-improve", ".claude/rules", ".claude/projects/x"): (self.h / d).mkdir(parents=True)
        (self.h / ".claude/self-improve/settings.md").write_text("mode: ask\npage_refresh: off\nsecret_guard: on\n")

    def run(self, *a, stdin=""):
        r = subprocess.run(["bash", str(SI), *a], input=stdin, capture_output=True, text=True, cwd=self.h / "work", timeout=30,
                           env={"PATH": os.environ["PATH"], "HOME": str(self.h), "CLAUDE_PLUGIN_ROOT": str(PLUGIN)})
        return r.stdout + r.stderr

    def row(self, role, text):
        if self.record:
            with open(self.h / ".claude/projects/x/s-1.jsonl", "a") as f:
                f.write(json.dumps({"type": role, "message": {"role": role, "content": text if role == "user" else [{"type": "text", "text": text}]}}, separators=(",", ":"), ensure_ascii=False) + "\n")

    def user(self, prompt):
        self.row("user", prompt)
        return self.run("prompt", stdin=json.dumps({"session_id": "s-1", "cwd": str(self.h / "work"), "hook_event_name": "UserPromptSubmit", "prompt": prompt}))

    def note(self, *a): return self.run("note", "heron", "--ok", "--session", "s-1", *a, stdin=FACT + "\n")


def cases(name, form, record):
    b = Box(record); b.user(form(SAY)); once = "Saved:" in b.note()
    b = Box(record); b.user("when do heron releases go out?"); b.note(); b.row("assistant", "Proposed: " + FACT); b.user(form("yes")); after = "Saved:" in b.note()
    b = Box(record); f = b.h / ".claude/rules/heron.md"; f.write_text(f"<!-- managed by self-improve -->\n# Heron\n- {OLD} (2026-12, told by user)\n")
    b.user("fyi " + FACT); b.note("--replace", OLD); b.row("assistant", f"Proposed: replace \"{OLD}\" by \"{FACT}\" in heron.md. OK?"); b.user(form("yes, replace the heron line")); b.note("--replace", OLD, "--answer", "yes, replace the heron line")
    return name, record, once, after, OLD not in f.read_text()


if __name__ == "__main__":
    yn = lambda x: "yes" if x else "no"
    print(f"{'who or what the text is from':46} {'record':7} {'\"remember that\" saved at once':30} {'new note saved after its \"yes\"':31} {'told line replaced after its \"yes\"':34} strict reader takes it")
    with ThreadPoolExecutor(8) as ex:
        for n, r, a, c, d in ex.map(lambda x: cases(*x), [(n, f, r) for r in (False, True) for n, f in FORMS.items()]):
            print(f"{n:46} {yn(r):7} {yn(a):30} {yn(c):31} {yn(d):34} {yn(strict(FORMS[n](SAY)) == SAY)}")
