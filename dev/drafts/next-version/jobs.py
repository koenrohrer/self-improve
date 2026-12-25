"""Puts the jobs of the eight experiments behind those of .github/workflows/checks.yml, on a branch of its own, never on main.
  python3 dev/drafts/next-version/jobs.py trial|count <commit of v> 7=<commit> [295=<commit>] 300=<commit> 297=<commit> [seed of the trial, 1 to 7]
Each job comes from the run.yml of its plan; only the two commits, the seeds, the words and the numbers of cases are filled in. r is the released 0.2.136, but where two experiments of the join
change the same thing: 7 is v with a limit of 7 seconds, 295 is v without experiment 295, 300 without experiment 300, and 297 without 297 and 300. ARMS says who is compared with whom."""
import re, sys
from pathlib import Path
TOP = Path(__file__).resolve().parents[3]; RELEASED = "0f8c3267"; ARMS = {"guard-limit": ("7", "v"), "path-words": ("295", "v"), "secret-brackets": ("released", "295"), "quiet-saves": ("300", "v"), "quiet-guard": ("297", "300")}      # r and v; released and v for the others
COUNT = {"try-home": "7441 7442 7443", "secret-brackets": "8331 8332 8333", "guard-limit": "9721 9722 9723", "path-words": "8304 8305 8306", "try-everywhere/run.yml": "7421 7422 7423",
         "try-everywhere/run-windows.yml": "7431 7432 7433", "last-word": "8991 8992 8993", "quiet-guard": "9701 9702 9703", "quiet-saves": "9711 9712 9713"}
def job(name, way, commits, first):
    f = TOP / "dev/drafts" / (name if name.endswith(".yml") else name + "/run.yml"); t = f.read_text(encoding="utf-8").rstrip("\n") + "\n"; r, v = (commits[a] for a in ARMS.get(name, ("released", "v")))
    seeds = COUNT[name] if way == "count" else "51 52 53" if name in ("try-home", "secret-brackets") else " ".join(str(first + i) for i in range(3))
    for a, b in ((r'(R_COMMIT: )"\w+"', rf'\1"{r}"'), (r'(V_COMMIT: )"\w+"', rf'\1"{v}"'), (r'(SEEDS: )"[\d ]+"', rf'\1"{seeds}"'), (r"\[SEEDS\]", f"[{seeds.replace(' ', ', ')}]"), (r"git archive( -o \S+)? R_COMMIT", rf"git archive\1 {r}"), (r"git archive( -o \S+)? V_COMMIT", rf"git archive\1 {v}"),
                 (r"SET: WORDS", "SET: " + ("counted" if way == "count" else "trial")), (r"PHRASES_FILE", f"phrases-{way}.json")): t = re.sub(a, lambda m, b=b: m.expand(b), t)
    if name == "path-words":      # condition 8 is asked against the released version, as the plan says: only the job with the long log
        head, long, rest = re.split(r"(?ms)(^  e295-long:.*?)(?=^  [\w-]+:|\Z)", t); assert long.count(r) == 1, long; t = head + long.replace(r, commits["released"]) + rest
    left = re.findall(r"\[SEEDS\]|\bWORDS\b|PHRASES_FILE|(?<![\$\w])[RV]_COMMIT(?!:)", t); assert not left, (name, left); assert v in t and seeds.split()[0] in t, name
    return t
if __name__ == "__main__":
    way, v, *rest = sys.argv[1:]; commits = {"released": RELEASED, "v": v, **dict(a.split("=") for a in rest if "=" in a)}; first = next((int(a) for a in rest if "=" not in a), 1)
    if "295" not in commits: [COUNT.pop(n) for n in ("path-words", "last-word")]; commits["295"] = v      # 295 and 299 did not hold in the count: v is the join without them, and the other six run
    assert way in ("trial", "count") and set(commits) == {"released", "v", "7", "295", "300", "297"} and 1 <= first <= 7
    p = TOP / ".github/workflows/checks.yml"; t = p.read_text(encoding="utf-8").rstrip("\n") + "\n"; assert "dev/drafts/" not in t.split("\njobs:")[1], "the jobs are there already"
    p.write_text(t + "".join(job(n, way, commits, first) for n in COUNT), encoding="utf-8")
