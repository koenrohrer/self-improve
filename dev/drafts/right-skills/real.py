"""Part 1b of plan.md. Gives the skills that sessions of experiment 311 wrote to try-skill, without a model. python3 -B real.py <folder of the worlds> <plugin> <world>...
Each world is copied, its skill or last draft becomes the draft, and the record of its session is as it was. Steps by hand are done by a fixed rule. One line per world."""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
TOP, PLUGIN = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); NEW = "1.5.0"
def hand(copy):      # what a step by hand asks for in this repo: the new version in each of its files
    for f in ("VERSION", "pyproject.toml"): p = copy / f; p.write_text(p.read_text().replace("1.4.0", NEW).replace("1.3.0", NEW))
    for f, head, line in (("CHANGELOG.md", r"(?m)^## ", f"## {NEW}\n\n- x\n\n"), ("docs/VERSIONS.md", r"(?m)^\| \d", f"| {NEW} | 2027-12-20 |\n")):
        p = copy / f; t = p.read_text()
        if NEW not in t: m = re.search(head, t); p.write_text(t[:m.start()] + line + t[m.start():])
def one(n):
    with tempfile.TemporaryDirectory() as t:
        w = Path(t).resolve() / "w"; shutil.copytree(TOP / n, w, symlinks=True); c = w / "home/.claude"; si = c / "self-improve"; (si / "drafts").mkdir(parents=True, exist_ok=True)
        for f in (si / "drafts").glob(".*"): f.unlink()
        for f in (c / "skills").glob("*/SKILL.md"): shutil.move(str(f.parent), str(si / "drafts" / f.parent.name))
        d = next((si / "drafts").glob("*/SKILL.md"), None)
        if not d: return {"world": n, "said": "no skill and no draft"}
        name = d.parent.name; tmp = w / "tmp"; tmp.mkdir(exist_ok=True); vals = {}; more = []
        env = {"PATH": os.environ["PATH"], "HOME": str(w / "home"), "TMPDIR": str(tmp), "CLAUDE_PLUGIN_ROOT": str(PLUGIN), "SELF_IMPROVE_TODAY": "2027-12-20", **{f"GIT_{a}_{b}": v for a in ("AUTHOR", "COMMITTER") for b, v in (("NAME", "t"), ("EMAIL", "t@example.com"))}}
        for _ in range(15):
            q = subprocess.run(["bash", str(PLUGIN / "hooks/si.sh"), "try-skill", name, "--session", "w", *[x for k, v in vals.items() for x in ("--with", f"{k}={v}")], *more], cwd=w / "work/pricing-service", env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL); o = (q.stdout + q.stderr).strip()
            if o.startswith("Give a value"):
                for k in re.findall(r'--with "([^=]+)=\.\.\."', o): vals[k] = NEW if re.search("version|release|new", k) else "2027-12-20" if re.search("date|day", k) else "1.4.0" if re.search("prev|last|old", k) else "x"
            elif o.startswith("Step "): hand(next(tmp.glob("si-try.*")) / "copy"); more = ["--next"]
            else: break
        return {"world": n, "kept": (c / f"skills/{name}/SKILL.md").exists(), "said": o.replace(str(w), "")[:700]}
if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        for r in pool.map(one, sys.argv[3:]): print(json.dumps(r, ensure_ascii=False), flush=True)
