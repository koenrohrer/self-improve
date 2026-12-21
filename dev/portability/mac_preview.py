"""Install, verify and discard the synthetic shared reader on an Apple Silicon Mac."""
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REV = "7d32003579296c843424584d838ea3dd1450233a"
CODE = Path("/Applications/Visual Studio Code.app/Contents/MacOS/Code")
CLAUDE = "@anthropic-ai/claude-code-darwin-arm64"


def preview(lab):
    home = lab / "home"
    home.mkdir()
    env = dict(HOME=str(home), USERPROFILE=str(home), TMPDIR=str(lab), GIT_CONFIG_GLOBAL="/dev/null",
               GIT_CONFIG_NOSYSTEM="1", CODEX_HOME=str(home / ".codex"), COPILOT_HOME=str(home / ".copilot"),
               PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin")
    for program in ("npm", "node", "git", "sandbox-exec"):
        if not shutil.which(program, path=env["PATH"]):
            raise SystemExit(f"Missing {program} in {env['PATH']}")
    hooks = lab / "plugin/hooks"
    hooks.mkdir(parents=True)
    for name in ("si.sh", "secret-guard.sh"):
        data = subprocess.run(["git", "show", f"{REV}:plugin/hooks/{name}"], cwd=HERE, env=env,
                              capture_output=True)
        if data.returncode:
            raise SystemExit(f"Need helper revision {REV} in this local clone")
        (hooks / name).write_bytes(data.stdout)

    packages = ["@openai/codex@0.179.0", "@github/copilot@1.0.129", CLAUDE + "@2.1.354"]
    args = []
    if CODE.is_file():
        packages.append("ws@8.23.4")
        args.append("--vscode")
        print("Testing VS Code Copilot. Editor Codex remains blocked.")
    else:
        print("VS Code not found in /Applications. Testing three CLIs only.")
    print("Temporary npm install", *packages, flush=True)
    subprocess.run(["npm", "install", "--prefix", lab, "--ignore-scripts", "--no-audit", "--no-fund",
                    *packages], env=env, cwd=lab, check=True, timeout=240)
    modules = lab / "node_modules"
    for name in ("codex", "copilot"):
        if not os.access(modules / ".bin" / name, os.X_OK):
            raise SystemExit(f"Missing disposable {name} executable")
    env.update(PATH=str(modules / ".bin") + ":" + env["PATH"], NODE_PATH=str(modules))
    subprocess.run([sys.executable, "-Bu", HERE / "experiments/paired_hosts.py", hooks.parent,
                    "--claude", modules / CLAUDE / "claude", *args], env=env, cwd=lab, check=True)


if __name__ == "__main__":
    if sys.platform != "darwin" or platform.machine() != "arm64":
        raise SystemExit("This preview requires Apple Silicon macOS")
    with tempfile.TemporaryDirectory(prefix="si-preview.", dir="/private/tmp") as folder:
        preview(Path(folder))
    print("Passed. Removed temporary profiles and clients. No personal installation.")
