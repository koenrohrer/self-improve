#!/usr/bin/env python3
"""Run dev/test_si.py's sections side by side. Same file, same checks: every top-level statement belongs to one section and runs there once.

  python3 dev/check.py              every section, several at a time. Before every commit that touches the plugin
  python3 dev/check.py --changed    while working: only the sections that a change since the last commit can reach (see touched()), then every test file in OTHERS
  python3 dev/check.py agents lock  only the sections whose title or text has one of these words
  python3 dev/check.py --map        note which functions of the scripts each section runs, for --changed
  ... --times                       also print how long each section took
  ... --shard 2/3                   the second of three parts of them, for three machines side by side. Together the parts are always all of it

A section may use names an earlier one made. Those statements are run again first (found from the names, see before()), and what they
check is not counted. A section with a time limit that fails beside the others is run again alone, and that run decides.
`python3 dev/test_si.py` stays the reference: it runs everything in order, in one process."""
import ast, builtins, json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEST = Path(os.environ.get("CHECK_TEST") or HERE / "test_si.py")
MEMORY = HERE / ".check.json"                           # not in git: which functions each section runs, and how long it took
SCRIPTS = tuple(f.relative_to(HERE.parent).as_posix() for f in sorted((HERE.parent / "plugin/hooks").rglob("*.sh")))
OTHERS = "test_import.py", "test_team.py", "test_track.py", "test_stale.py", "test_try.py", "test_meaning.py", "test_first_note.py", "test_config_dir.py"      # parts with a test file of their own
FUNC = re.compile(r"^([a-z_]+)\(\) \{", re.M)

def flow(node):
    """(needs, makes): the names a statement reads before it has set them itself, and the names it surely sets. Follows the order in which Python runs it."""
    needs, makes = set(), set()
    def go(x, local):
        if isinstance(x, list):
            for y in x: go(y, local)
        elif isinstance(x, ast.Name):
            if isinstance(x.ctx, ast.Load):
                if x.id not in local and x.id not in makes: needs.add(x.id)
            else: makes.add(x.id)
        elif isinstance(x, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            loc = set(local)
            for c in x.generators: go(c.iter, loc); loc |= {y.id for y in ast.walk(c.target) if isinstance(y, ast.Name)}; go(c.ifs, loc)
            go([x.key, x.value] if isinstance(x, ast.DictComp) else x.elt, loc)
        elif isinstance(x, (ast.FunctionDef, ast.Lambda)):
            go(x.args.defaults + [d for d in x.args.kw_defaults if d], local)
            body = x.body if isinstance(x.body, list) else [x.body]
            loc = set(local) | {a.arg for a in ast.walk(x.args) if isinstance(a, ast.arg)} | {y.id for b in body for y in ast.walk(b) if isinstance(y, ast.Name) and isinstance(y.ctx, ast.Store)}
            loc |= {y.name for b in body for y in ast.walk(b) if isinstance(y, ast.FunctionDef)}
            keep = set(makes); go(body, loc); makes.clear(); makes.update(keep)
            if isinstance(x, ast.FunctionDef): go(x.decorator_list, local); makes.add(x.name)
        elif isinstance(x, ast.ClassDef): go(x.bases, local); keep = set(makes); go(x.body, local); makes.clear(); makes.update(keep); makes.add(x.name)
        elif isinstance(x, (ast.Import, ast.ImportFrom)): makes.update((a.asname or a.name).split(".")[0] for a in x.names)
        elif isinstance(x, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            go(x.value, local)
            if isinstance(x, ast.AugAssign) and isinstance(x.target, ast.Name) and x.target.id not in makes | local: needs.add(x.target.id)
            go(x.targets if isinstance(x, ast.Assign) else x.target, local)
        elif isinstance(x, ast.For): go(x.iter, local); go(x.target, local); go(x.body, local); go(x.orelse, local)
        elif isinstance(x, ast.With):
            for w in x.items: go(w.context_expr, local); go(w.optional_vars, local)
            go(x.body, local)
        elif isinstance(x, ast.AST):
            for y in ast.iter_child_nodes(x): go(y, local)
    go(node, set())
    if isinstance(node, (ast.If, ast.Try, ast.While)): makes = set()      # may not have run
    return needs, makes
def stores(n):
    s = {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, (ast.Store, ast.Del))}
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)): s.add(n.name)
    if isinstance(n, (ast.Import, ast.ImportFrom)): s |= {(a.asname or a.name).split(".")[0] for a in n.names}
    return s
class Parts:
    def __init__(self):
        src = TEST.read_text(encoding="utf-8"); self.lines = src.split("\n"); self.body = ast.parse(src).body
        marks = [i + 1 for i, l in enumerate(self.lines) if re.match(r"# -{2,}", l)]
        end = next(n.lineno for n in reversed(self.body) if isinstance(n, ast.Assign) and flow(n)[1] == {"bad"} and "results" in flow(n)[0])
        self.own = {}                                   # section -> its statements; 0 is what stands before the first mark
        for i, n in enumerate(self.body):
            if n.lineno >= end: continue                # the summary
            self.own.setdefault(sum(m <= n.lineno for m in marks), []).append(i)
        self.title = {k: self.lines[marks[k - 1] - 1].strip("# -") if k else "start" for k in self.own}
        self.fixed = set()                              # names that hold no state: functions, classes, modules, CONSTANTS
        for n in self.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)): self.fixed |= stores(n)
        self.fixed |= {x for n in self.body for x in stores(n) if x.isupper()} | set(dir(builtins)) | {"results"}
        self.flow = [flow(n) for n in self.body]
    def wants(self, k):
        live, made = set(), set()
        for i in self.own[k]: live |= self.flow[i][0] - made; made |= self.flow[i][1]
        return live
    def before(self, k):
        """The earlier statements section k needs: those that make a name it uses, and those that touch such a name's object."""
        live = self.wants(k)
        need = []
        for i in range(self.own[k][0] - 1, -1, -1):
            needs, makes = self.flow[i]
            if stores(self.body[i]) & live or needs & (live - self.fixed) or i in self.own.get(0, []):
                need.append(i); live = (live - makes) | needs
        return need[::-1]
    def text(self, k): return "\n".join("\n".join(self.lines[self.body[i].lineno - 1:self.body[i].end_lineno]) for i in self.own[k])
    def timed(self, k): return bool(re.search(r"\b(\w*ms|dt|\w*secs|pause2_after_release)\b\"?\]? *<|time\(\) - t0 *<", self.text(k)))

def worker(k):
    p = Parts(); g = {"__name__": "__main__", "__file__": str(TEST)}; own = set(p.own[k]); t0 = time.time(); before = p.before(k) if k else []
    for i in sorted(own | set(before)):
        exec(compile(ast.Module([p.body[i]], []), str(TEST), "exec"), g)
        if i not in own: g.get("results", []).clear()
    print("\n@@" + json.dumps(dict(section=k, repeated=len(before), seconds=round(time.time() - t0, 2), results=[(n, bool(c), str(d)[:600]) for n, c, d in g["results"]])))

def run(sections, jobs, env=None):
    def one(k):
        q = subprocess.run([sys.executable, "-B", __file__, "--section", str(k)], capture_output=True, text=True, env={**os.environ, **(env(k) if env else {})})
        last = q.stdout.rsplit("\n@@", 1)
        return json.loads(last[1]) if q.returncode == 0 and len(last) == 2 else dict(section=k, repeated=0, seconds=0, results=[("section stopped", False, (q.stderr or q.stdout)[-600:])])
    with ThreadPoolExecutor(jobs) as ex: return list(ex.map(one, sections))

def memory(): return json.loads(MEMORY.read_text()) if MEMORY.exists() else {"seconds": {}, "runs": {}}
def pieces(text):
    """A script cut into its functions, and the rest under "" """
    at = [(m.start(), m.group(1)) for m in FUNC.finditer(text)]; out = {"": text[:at[0][0]] if at else text}
    for (a, n), (b, _) in zip(at, at[1:] + [(len(text), "")]):
        body = text[a:b]; end = re.search(r"^\}.*$", body, re.M) if "\n" in body.split("}", 1)[0] or not re.match(r"[^\n]*\}[^\n]*\n", body) else re.match(r"[^\n]*", body)
        cut = end.end() if end else len(body); out[n] = out.get(n, "") + body[:cut]; out[""] += body[cut:]
    return out
def code(text): return re.sub(r"^\s*#.*$\n?", "", text, flags=re.M)

def touched(p):
    """Sections a change since the last commit can reach -> (sections, why). None = all of them."""
    root = HERE.parent; git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, cwd=root).stdout
    files = [l for l in git("diff", "--name-only", "HEAD").split("\n") + git("ls-files", "-o", "--exclude-standard").split("\n") if l.startswith(("plugin/", "dev/planted", "dev/meaning/")) or l in ["dev/" + x for x in ("test_si.py", *OTHERS)]]
    runs, hit, why = memory()["runs"], set(), []
    if not runs: return None, ["no map yet: run dev/check.py --map once"]
    for f in files:
        old, new = git("show", "HEAD:" + f), (root / f).read_text(encoding="utf-8") if (root / f).exists() else ""
        if f in SCRIPTS:
            a, b = pieces(code(old)), pieces(code(new)); names_ = [n for n in {**a, **b} if a.get(n) != b.get(n)]
            if "" in names_ and re.sub(r"\s+", " ", a[""]) != re.sub(r"\s+", " ", b[""]): return None, [f + ": changed outside its functions"]
            hit |= {k for k in p.own if set(names_) & set(runs.get(p.title[k], names_))}; why += [f"{f}: {n}" + ("" if any(n in r for r in runs.values()) else " (no section runs it yet)") for n in names_ if n]
        elif f == "dev/test_si.py":
            was = set(old.split("\n")); ch = {k for k in p.own if any(l not in was for l in p.text(k).split("\n"))}
            if 0 in ch: return None, ["dev/test_si.py: its first lines changed"]
            hit |= ch; why.append(f"{f}: {len(ch)} sections")
        elif not f.startswith("plugin/"): why.append(f)          # no section reads it; main() runs OTHERS
        else:
            word = f.split("/")[2] if f.startswith("plugin/skills/") else f.split("/")[-1]
            hit |= {k for k in p.own if word in p.text(k) or "PLUGIN.rglob" in p.text(k) or '"skills"' in p.text(k)}; why.append(f)
    return sorted(hit), why

def make_map(p):
    """Run every section once on a copy of the plugin whose functions write down that they ran. What the checks say in that run does not count."""
    top = Path(tempfile.mkdtemp(prefix="check-")); root = HERE.parent; runs = {}
    def env(k):
        d = top / str(k); (d / "dev").mkdir(parents=True); shutil.copytree(root / "plugin", d / "plugin"); shutil.copy(HERE / "test_si.py", d / "dev")
        for x in root.iterdir():
            if x.name not in ("plugin", "dev", ".git"): (d / x.name).symlink_to(x)
        for s in SCRIPTS:
            f = d / s; f.write_text(FUNC.sub(lambda m: m.group(0) + f""" [[ "${{CHECK_RAN:-}}" == *",{m.group(1)},"* ]] || {{ CHECK_RAN="${{CHECK_RAN:-}},{m.group(1)},"; echo {m.group(1)} >> "{d}/ran"; }};""", f.read_text(encoding="utf-8")), encoding="utf-8")
        return {"CHECK_TEST": str(d / "dev/test_si.py")}
    out = run([k for k in p.own if k], max(2, (os.cpu_count() or 4) - 2), env); m = memory()
    for r in out:
        f = top / str(r["section"]) / "ran"; runs[p.title[r["section"]]] = sorted(set(f.read_text().split())) if f.exists() else []
        if r["results"] and r["results"][-1][0] == "section stopped": runs.pop(p.title[r["section"]])          # unknown: --changed then always runs it
    m["runs"] = runs; MEMORY.write_text(json.dumps(m, indent=1)); shutil.rmtree(top, ignore_errors=True)
    print(f"noted the functions of {len(runs)} sections"); return 0

def main(words, times=False, save=None, changed=False, si=False, shard="1/1"):
    p = Parts(); t0 = time.time(); m = memory()
    todo = [k for k in p.own if not words or any(w.lower() in (p.title[k] + "\n" + p.text(k)).lower() for w in words)]
    if changed:
        some, why = touched(p); todo = list(p.own) if some is None else some
        print("because of", "; ".join(why) or "nothing: no change since the last commit to the plugin or to what is run here")
        if not why: return 0
    i, n = map(int, shard.split("/")); todo = todo[i - 1::n]
    todo.sort(key=lambda k: -m["seconds"].get(p.title[k], 1))          # the longest first
    out = run(todo, max(2, (os.cpu_count() or 4) - 2)); again = []
    for i, r in enumerate(out):
        if p.timed(r["section"]) and not all(x[1] for x in r["results"]): out[i] = run([r["section"]], 1)[0]; again.append(p.title[r["section"]])
    out.sort(key=lambda r: r["section"]); res = [r for x in out for r in x["results"]]; bad = [r for r in res if not r[1]]
    m["seconds"].update({p.title[x["section"]]: x["seconds"] for x in out}); MEMORY.write_text(json.dumps(m, indent=1))
    if times:
        for x in sorted(out, key=lambda x: -x["seconds"]): print(f"{x['seconds']:7.2f} s {len(x['results']):4d} checks, {x['repeated']:3d} statements repeated  {p.title[x['section']][:90]}")
    for n, _, d in bad: print("FAIL", n, "\n    ", d.strip())
    for x in again: print("run again alone, because it has a time limit:", x[:100])
    print(f"{len(res) - len(bad)}/{len(res)} passed in {len(todo)} of {len(p.own)} sections, {time.time() - t0:.0f} s", flush=True)
    if save: Path(save).write_text(json.dumps(res))
    if words or si: return bool(bad) or not todo
    with ThreadPoolExecutor(5) as ex: other = max(ex.map(lambda f: subprocess.run([sys.executable, "-B", str(HERE / f)]).returncode, OTHERS))
    return bool(bad) or not (todo or changed) or bool(other)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--section"]: worker(int(a[1])); sys.exit(0)
    if a[:1] == ["--map"]: sys.exit(make_map(Parts()))
    save, shard = (a.pop(a.index(x) + 1) if x in a else None for x in ("--save", "--shard"))
    sys.exit(main([x for x in a if not x.startswith("--")], "--times" in a, save, "--changed" in a, "--si" in a, shard or "1/1"))
