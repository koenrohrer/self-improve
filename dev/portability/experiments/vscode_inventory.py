"""Run with python3 -B vscode_inventory.py on a Mac with VS Code installed."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

CODE = "/Applications/Visual Studio Code.app/Contents/MacOS/Code"


def probe(home):
    repo, ext, data = home / "repo A", home / "test", home / "data"
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), TMPDIR=str(home),
               CODEX_HOME=str(home / ".codex"), COPILOT_HOME=str(home / ".copilot"),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
               VSCODE_SKIP_SHELL_ENV="1")
    subprocess.run(["git", "init", "-q", str(repo)], cwd=home, env=env, check=True)
    ext.mkdir()
    (data / "User").mkdir(parents=True)
    (data / "User/settings.json").write_text(json.dumps({
        "telemetry.telemetryLevel": "off", "update.mode": "none",
        "extensions.autoUpdate": False, "extensions.autoCheckUpdates": False,
        "git.enabled": False,
        "security.workspace.trust.startupPrompt": "never"}))
    (ext / "package.json").write_text(json.dumps(dict(
        publisher="fixture", name="inventory", version="0.0.1", engines={"vscode": "^1.125.0"},
        main="./test.js", enabledApiProposals=["chatPromptFiles"],
        capabilities={"untrustedWorkspaces": {"supported": True}})))
    shutil.copyfile(Path(__file__).with_suffix(".js"), ext / "test.js")
    args = [CODE, "--user-data-dir", str(data), "--extensions-dir", str(home / "extensions"),
            "--extensionDevelopmentPath=" + str(ext), "--extensionTestsPath=" + str(ext / "test.js"),
            "--enable-proposed-api=fixture.inventory", "--disable-telemetry", "--skip-welcome", "--skip-release-notes", "--disable-updates",
            "--disable-extension", "vscode.github-authentication", "--disable-extension", "github.copilot-chat",
            str(repo)]
    report = home / "report"
    with subprocess.Popen(args, cwd=home, env=env, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL) as proc:
        try:
            for _ in range(140):
                result = report.read_text() if report.exists() else ""
                if result.endswith('{"passed":true}\n'):
                    print(result, end="")
                    return
                if proc.poll() is not None:
                    break
                time.sleep(0.25)
            raise RuntimeError("missing extension test completion: " + result)
        finally:
            # The Mac workbench can remain open after the test entry point returns.
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="si-editor-", dir="/private/tmp") as folder:
        probe(Path(folder))
