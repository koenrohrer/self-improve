"""Run with python3 -B vscode_inventory.py on a Mac with VS Code installed."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

CODE = "/Applications/Visual Studio Code.app/Contents/MacOS/Code"


def probe(home, harnesses=False):
    repo, ext, data = home / "repo A", home / "test", home / "data"
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               CODEX_HOME=str(home / ".codex"), COPILOT_HOME=str(home / ".copilot"),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
               VSCODE_SKIP_SHELL_ENV="1", COPILOT_OFFLINE="true", COPILOT_AUTO_UPDATE="false")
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
    script = "vscode_harnesses.js" if harnesses else "vscode_inventory.js"
    shutil.copyfile(Path(__file__).with_name(script), ext / "test.js")
    args = [CODE, "--user-data-dir", str(data), "--extensions-dir", str(home / "extensions"),
            "--extensionDevelopmentPath=" + str(ext), "--extensionTestsPath=" + str(ext / "test.js"),
            "--enable-proposed-api=fixture.inventory", "--disable-telemetry", "--skip-welcome", "--skip-release-notes", "--disable-updates",
            "--disable-extension", "vscode.github-authentication", "--use-inmemory-secretstorage"]
    if not harnesses:
        return launch(home, args + ["--disable-extension", "github.copilot-chat", str(repo)], env)

    other = home / "repo B"
    subprocess.run(["git", "init", "-q", str(other)], cwd=home, env=env, check=True)
    workspace = home / "both.code-workspace"
    workspace.write_text(json.dumps({"folders": [{"path": str(p)} for p in (repo, other)]}))
    cli = Path(CODE).parents[1] / "Resources/app/bin/code"

    def manage(action):
        subprocess.run([cli, *args[1:5], "--disable-telemetry", action, "openai.chatgpt"],
                       env=env, cwd=home, check=True, timeout=240)

    (home / ".codex").mkdir()
    (home / ".codex/config.toml").write_text('cli_auth_credentials_store = "file"\n[analytics]\nenabled = false\n')
    manage("--install-extension")
    for stage, target in [("empty", None), ("single", repo), ("multi", workspace), ("restart", workspace),
                          ("switch", other), ("removed", workspace)]:
        if stage == "removed":
            manage("--uninstall-extension")
        launch(home, args + ([str(target)] if target else ["--new-window"]), dict(env, SI_STAGE=stage))


def launch(home, args, env):
    report = home / "report"
    report.unlink(missing_ok=True)
    with subprocess.Popen(args, cwd=home, env=env, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL) as proc:
        try:
            for _ in range(140):
                result = report.read_text() if report.exists() else ""
                marker = "completed" if "SI_STAGE" in env else "passed"
                if result.endswith('{"' + marker + '":true}\n'):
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
        probe(Path(folder), sys.argv[1:] == ["--harnesses"])
