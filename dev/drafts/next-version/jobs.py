"""Puts the jobs of the eight experiments behind those of .github/workflows/checks.yml, on a branch of its own, never on main.
  python3 dev/drafts/next-version/jobs.py trial|count <commit of v> <commit of v with 7 seconds> [seed of the trial, 1 to 7]
Each job comes from the run.yml of its plan; only the two commits, the seeds, the words and the numbers of cases are filled in. r is the released 0.2.136; experiment 305 compares v with 7 seconds and v."""
import re, sys
from pathlib import Path
TOP = Path(__file__).resolve().parents[3]; RELEASED = "0f8c3267"
COUNT = {"try-home": "7441 7442 7443", "secret-brackets": "8331 8332 8333", "guard-limit": "9721 9722 9723", "path-words": "8304 8305 8306", "try-everywhere/run.yml": "7421 7422 7423",
         "try-everywhere/run-windows.yml": "7431 7432 7433", "last-word": "8991 8992 8993", "quiet-guard": "9701 9702 9703", "quiet-saves": "9711 9712 9713"}
def job(name, way, v, v7, first):
    f = TOP / "dev/drafts" / (name if name.endswith(".yml") else name + "/run.yml"); t = f.read_text(encoding="utf-8").rstrip("\n") + "\n"; r = v7 if name == "guard-limit" else RELEASED
    seeds = COUNT[name] if way == "count" else "51 52 53" if name in ("try-home", "secret-brackets") else " ".join(str(first + i) for i in range(3))
    for a, b in ((r'(R_COMMIT: )"\w+"', rf'\1"{r}"'), (r'(V_COMMIT: )"\w+"', rf'\1"{v}"'), (r'(SEEDS: )"[\d ]+"', rf'\1"{seeds}"'), (r"\[SEEDS\]", f"[{seeds.replace(' ', ', ')}]"), (r"git archive( -o \S+)? R_COMMIT", rf"git archive\1 {r}"), (r"git archive( -o \S+)? V_COMMIT", rf"git archive\1 {v}"),
                 (r"SET: WORDS", "SET: " + ("counted" if way == "count" else "trial")), (r"PHRASES_FILE", f"phrases-{way}.json")): t = re.sub(a, lambda m, b=b: m.expand(b), t)
    left = re.findall(r"\[SEEDS\]|\bWORDS\b|PHRASES_FILE|(?<![\$\w])[RV]_COMMIT(?!:)", t); assert not left, (name, left); assert v in t and seeds.split()[0] in t, name
    return t
if __name__ == "__main__":
    way, v, v7 = sys.argv[1:4]; assert way in ("trial", "count"); first = int(sys.argv[4]) if len(sys.argv) > 4 else 1; assert 1 <= first <= 7
    p = TOP / ".github/workflows/checks.yml"; t = p.read_text(encoding="utf-8").rstrip("\n") + "\n"; assert "dev/drafts/" not in t.split("\njobs:")[1], "the jobs are there already"
    p.write_text(t + "".join(job(n, way, v, v7, first) for n in COUNT), encoding="utf-8")
