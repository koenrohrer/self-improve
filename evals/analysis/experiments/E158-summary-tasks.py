"""Experiment 158, stage A: one task file per summary (all with the hook's instructions)."""
import runpy
from pathlib import Path
SUM = Path("/tmp/sim/e158sum"); W = Path("/tmp/work/e158")
HOOK = Path("/tmp/work/e157/hook.txt").read_text().strip()
src = Path("/home/claude/self-improve/evals/analysis/experiments/E157-summary-tasks.py").read_text()
TASK = src[src.index('TASK = """') + 10: src.index('"""\nrounds = []')]
ids = []
for m, n in (("h", 4), ("s", 2), ("o", 2)):
    for var, name in (("k", "kube"), ("w", "web")):
        for i in range(1, n + 1): ids.append((f"e158-{m}-{var}{i}", name))
for m, n in (("h", 2), ("s", 1), ("o", 1)):
    for i in range(1, n + 1): ids.append((f"e158-{m}-c{i}", "ctrl"))
for r, name in ids:
    d = SUM / r; d.mkdir(parents=True, exist_ok=True)
    extra = f"\nAdditional instructions for this summary, from a hook of an installed plugin:\n\n{HOOK}\n"
    (d / "task.md").write_text(TASK.format(tr=W / "out" / f"transcript-{name}.txt", out=d / "summary.md", extra=extra))
Path("/tmp/work/e158_summaries.txt").write_text("\n".join(r for r, _ in ids) + "\n"); print(len(ids))
