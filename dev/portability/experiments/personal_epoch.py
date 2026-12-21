"""Stage both personal replay controls and the row revision variant."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

from reader_coverage import pinned

HERE = Path(__file__).resolve().parent


def main(source, root):
    env = dict(PATH="/usr/bin:/bin", HOME=str(root), USERPROFILE=str(root),
               TMPDIR=str(root), PYTHONPATH=str(HERE), PYTHONDONTWRITEBYTECODE="1")
    script = root / "personal_replay.py"
    script.write_bytes(pinned(HERE / script.name, "68481b5f31f65ba8c935f0f2e2e3ce3e0a214537"))
    control = HERE / "personal_replay.patch"
    script.with_suffix(".patch").write_bytes(control.read_bytes())

    def run():
        subprocess.run([sys.executable, "-B", script, source], cwd=root, env=env,
                       check=True, timeout=120)

    run()
    marker = b"--- si.sh\n"
    harness, helper = (HERE / "personal_epoch.patch").read_bytes().split(marker)
    subprocess.run(["patch", "--batch", "-F0", script], cwd=root, env=env,
                   input=harness, check=True, timeout=5)
    script.with_suffix(".patch").write_bytes(marker + helper)
    run()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path, help="plugin directory from aa76254")
    source = parser.parse_args().plugin.resolve()
    with tempfile.TemporaryDirectory() as folder:
        main(source, Path(folder))
