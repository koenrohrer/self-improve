"""Run suffix_case.py OLD NEW. See suffix_case.md for inputs and scope."""
import argparse
import importlib.util
from pathlib import Path
import subprocess
import tempfile

import line_isolation
import reader_coverage as baseline
from P2b_transport import require

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compare(variant, env, source, reference):
    cases = variant / "reader_coverage.py"
    cases.write_bytes(baseline.pinned(HERE / cases.name, "f258de7f244d4bd21d0f1e6f3e160d2e71c9f269"))
    subprocess.run(["patch", "--batch", "-F0", "-p1"], cwd=variant, env=env,
                   input=(HERE / "suffix_case.patch").read_bytes(), check=True, timeout=10)
    reader = load("suffix_reader", variant / "P2b_transport.py")
    measure = load("suffix_measure", cases).measure
    with tempfile.TemporaryDirectory() as folder:
        hooks = Path(folder) / "plugin/hooks"
        hooks.mkdir(parents=True)
        for name, digest in baseline.PINS.items():
            (hooks / name).write_bytes(baseline.pinned(source / "hooks" / name, digest))
        missed = []
        for case in (*baseline.SUPPORTED, *baseline.OTHER, *baseline.CONTROLS):
            with tempfile.TemporaryDirectory() as tmp:
                result = measure(Path(tmp), hooks / "si.sh", case, {"exact": reader})
            if case in baseline.CONTROLS:
                require(not result["exact"], "unsafe delivery")
            elif not result["exact"]:
                missed.append(case)
    require(reference["isolated"]["delivered"] == 5, "reference drift")
    require(missed == ["qualified", "paraphrase", "negated"], "unexpected omissions")
    print("isolated 5/10, exact 7/10, four controls withheld", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path, help="plugin from 0b67a35")
    parser.add_argument("new", type=Path, help="plugin from aa76254")
    args = parser.parse_args()
    reference = baseline.run(args.new)
    with tempfile.TemporaryDirectory() as folder:
        line_isolation.main(Path(folder), args.old.resolve(),
                            lambda variant, env: compare(variant, env, args.new, reference))
