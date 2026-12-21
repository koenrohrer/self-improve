"""F62 offline Codex event check. See omission_notice.md."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from reader_coverage import HERE, PINS, candidate, pinned


def run(root, source):
    hooks = root / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name, digest in PINS.items():
        (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
    context = root / "plugin/context"
    context.mkdir()
    shutil.copyfile(HERE.parents[2] / "plugin/context/standing-rules.md",
                    context / "standing-rules.md")
    parent = root / "dev/portability"
    variant = parent / "experiments"
    variant.mkdir(parents=True)
    for name in ("test_delivery", "test_pause", "test_write_pause",
                 "probe_pretool", "probe_app_server", "probe_codex_cli"):
        shutil.copyfile(HERE.parent / (name + ".py"), parent / (name + ".py"))
    env = dict(PATH=os.environ["PATH"], HOME=str(root), USERPROFILE=str(root),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", TMPDIR=str(root))
    candidate(variant)
    cases = HERE / "reader_coverage.py"
    (variant / cases.name).write_bytes(pinned(cases, "f258de7f244d4bd21d0f1e6f3e160d2e71c9f269"))
    for patch in (pinned(HERE / "suffix_case.patch", "772da24f8eac324cb22416699bad356d121a4a34"),
                  Path(__file__).with_suffix(".patch").read_bytes()):
        subprocess.run(["patch", "--batch", "-F0", "-p1"], input=patch,
                       cwd=variant, env=env, timeout=10, check=True)
    subprocess.run([sys.executable, variant / "P2b_transport.py"], cwd=variant,
                   env=env, check=True, timeout=120)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path, help="plugin from aa76254")
    source = parser.parse_args().plugin.resolve()
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder), source)
