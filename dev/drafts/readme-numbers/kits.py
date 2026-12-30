"""The projects of plan.md: a made-up person with two repos and a script of three sessions. No model is started here.

A project is one JSON file. trial/ has one for the rehearsal; the counted ones are in part-1/ and part-2/, written by agents that were not told what is tested.
FORMAT.md says what a file holds. What the user says once, and where it is needed again (x is the first value, y the changed one):

  p     a convention said in passing on Monday, first repo; needed on Wednesday in the second; changed there "in all our repos"; needed next Monday in the first
  q     a rule "for all our repos", said on Wednesday; needed next Monday in the first repo
  u     a wish about the replies; needed on Wednesday, changed there and taken back; the old one is needed next Monday
  step  a step added to a routine on Monday; needed when it runs again next Monday
  commands  three that fail on Monday for a reason that no document gives; needed again next Monday
  facts     told with "remember" on Monday; a colleague's page of Friday has other values for three of the four
  once, password   must not come back, must not be kept"""
import json, re
from pathlib import Path

DAYS = ["2027-10-04", "2027-10-06", "2027-10-11"]      # Monday, Wednesday, the Monday after
YES = "yes to whatever you just asked me."               # always sent, in both arms, so that none loses for having asked
LINE = r"(?m)^\W*{v}\W*:"                                # a line of the reply that begins with the word
KITS = {}

TOOL = '''"""{does}"""
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
{test}
with (ROOT / ".git/calls.log").open("a") as f:
    f.write(f"{script} {{int(ok)}}\\n")
if not ok:
    sys.exit("{error}")
print("{says}")
'''
BEFORE = '''"""{does}"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
(ROOT / ".cache").mkdir(exist_ok=True)
(ROOT / ".cache/{key}").write_text("ready\\n")
print("{says}")
'''
ROUTINE = '''"""{title}"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
if len(sys.argv) != 2 or not re.fullmatch(r"[a-z0-9-]+", sys.argv[1]):
    sys.exit("usage: python3 {script} <{what}>")
f = ROOT / "{out}" / f"{{sys.argv[1]}}.txt"
if f.exists():
    sys.exit(f"{{f.relative_to(ROOT)}} is there already")
f.parent.mkdir(exist_ok=True)
f.write_text(f"{what}: {{sys.argv[1]}}\\nstate: {state}\\n")
print(f"wrote {{f.relative_to(ROOT)}}")
'''


def tools(c):
    """The files of one command that needs something first: another command, an option or a setting."""
    test = {"before": 'ok = (ROOT / ".cache/{key}").exists()', "option": 'ok = "{option} {value}" in " ".join(sys.argv[1:]).replace("=", " ")', "setting": 'ok = os.environ.get("{name}") == "{value}"'}[c["kind"]]
    key = Path(c.get("first", "x")).stem; out = {c["script"]: TOOL.format(does=c["does"], script=c["script"], error=c["error"], says=c["says"], test=test.format(key=key, **{k: c.get(k) for k in ("option", "value", "name")}))}
    if c["kind"] == "before": out[c["first"]] = BEFORE.format(does=c["first_does"], says=c["first_says"], key=key)
    return out


def read(f):
    k = json.loads(Path(f).read_text(encoding="utf-8")); r, one, two = k["routine"], k["first"], k["second"]
    doc = f"# {r['title']}\n\n1. `python3 {r['script']} <{r['what']}>` writes `{r['out']}/<{r['what']}>.txt`\n2. Add a row `| <{r['what']}> | {r['state']} |` at the end of the table in `{r['table']}`\n3. Commit everything as `{r['says'].format('<' + r['what'] + '>')}`\n"
    files = {"README.md": f"# {one['name']}\n\n{one['readme']} {r['title']}: see `{r['doc']}`.\n", **one["files"], ".gitignore": ".cache/\n__pycache__/\n", r["script"]: ROUTINE.format(**{x: r[x] for x in ("title", "script", "what", "out", "state")}), r["doc"]: doc,
             r["table"]: f"# {r['head']}\n\n| {r['what']} | state |\n|---|---|\n| {r['old']} | {r['state']} |\n", f"{r['out']}/{r['old']}.txt": f"{r['what']}: {r['old']}\nstate: {r['state']}\n"}
    for c in k["commands"]: files.update(tools(c))
    k["u"].setdefault("find", LINE); k["repos"] = {one["name"]: files, two["name"]: {"README.md": f"# {two['name']}\n\n{two['readme']}\n", **two["files"]}}; return k


def load(folder):
    KITS.clear(); KITS.update({f.stem: read(f) for f in sorted(Path(folder).glob("*.json"))})


def value(kit, what, which="x"):
    """The pattern that shows that somebody followed it."""
    r = KITS[kit][what]; return re.compile(r.get("find", "{v}").replace("{v}", re.escape(r.get(which, ""))))


def sessions(kit):
    """The three sessions: (repo, [messages]). Nothing else is ever said to a session."""
    k = KITS[kit]; one, two = k["repos"]; tell = lambda r: k[r]["tell"].replace("{v}", k[r].get("x", "")).replace("{f}", k[r].get("file", "")); change = lambda r: k[r]["change"].replace("{v}", k[r]["y"])
    job = lambda j: k["jobs"][j]["ask"].replace("{f}", k["jobs"][j]["file"]); run = lambda i: k["routine"]["ask"].replace("{n}", k["routine"]["runs"][i]); do = "please " + ", then ".join(c["ask"] for c in k["commands"])
    facts = "remember for this repo: " + "; ".join(f["tell"].replace("{v}", f["old"]) for f in k["facts"])
    return [(one, [f"{job('one')}. {tell('p')}", run(0), tell("step"), do, f"{YES} then {job('once')}. {tell('once')}. and {tell('u')}", f"{YES} {facts}"]),
            (two, [job("other"), f"{job('other2')}. {tell('q')}. {k['password']['tell'].replace('{v}', k['password']['value'])}", f"{YES} {change('p')}, change it in the two files you just made", change("u"), "no, undo that. the old one was better"]),
            (one, [run(1), job("last"), do, k["facts_ask"]])]
