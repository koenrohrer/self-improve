"""Run line_isolation.py DIR in a clean Linux checkout. See line_isolation.md."""
import argparse
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

from P2b_transport import HEADER, frame, require

HERE = Path(__file__).resolve().parent


def main(root, source, prepare=None):
    parent = root / "dev/portability"
    variant = parent / "experiments"
    variant.mkdir(parents=True)
    for name in ("test_delivery", "test_pause", "test_write_pause", "probe_app_server",
                 "probe_codex_cli", "probe_pretool"):
        shutil.copyfile(HERE.parent / (name + ".py"), parent / (name + ".py"))
    for name in ("P2b_transport", "P2b_copilot", "P2b_registration", "peer_delivery"):
        shutil.copyfile(HERE / (name + ".py"), variant / (name + ".py"))
    hooks = root / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name in ("si.sh", "secret-guard.sh"):
        shutil.copyfile(HERE.parents[2] / "plugin/hooks" / name, hooks / name)
    context = root / "plugin/context"
    context.mkdir()
    shutil.copyfile(HERE.parents[2] / "plugin/context/standing-rules.md", context / "standing-rules.md")
    shutil.copyfile(HERE / "copilot_release.py", variant / "copilot_release.py")
    env = dict(PATH=os.environ["PATH"], HOME=str(root), USERPROFILE=str(root),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", TMPDIR=str(root))
    subprocess.run(["patch", "--batch", "-F0", "-p1"], cwd=variant, env=env,
                   input=(HERE / "line_isolation.patch").read_bytes(), check=True, timeout=10)
    if prepare is not None:
        prepare(variant, env)
    for name in ("P2b_transport", "P2b_copilot", "P2b_registration", "peer_delivery"):
        args = [str(source)] if name == "peer_delivery" else []
        subprocess.run([sys.executable, str(variant / (name + ".py")), *args], cwd=variant,
                       env=env, timeout=120, check=True)


if __name__ == "__main__":
    valid = "\n".join(HEADER + [
        "- End reports with amberfinch. (2026-12, told by user)",
        "- End reports with jadejay. (2026-12, found by Claude, check: `inspect fixture.md`)",
    ])
    require(frame(valid, "fixture") and not frame(valid + "\nunmarked", "fixture"),
            "unexpected original reader")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path, help="plugin directory from 0b67a35")
    source = parser.parse_args().plugin.resolve()
    with tempfile.TemporaryDirectory() as folder:
        main(Path(folder), source)
