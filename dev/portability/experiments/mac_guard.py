"""Compare a staged copy of 0.2.111's parser with mac_guard.patch under /bin/bash."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from reader_coverage import pinned
from P2b_transport import require

GUARD = "9d27cc1f6eed463294ac7396036e8cb365448380"


def compare(home):
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    script = home / "plugin/hooks/secret-guard.sh"
    script.parent.mkdir(parents=True)
    here = Path(__file__).resolve().parent
    script.write_bytes(subprocess.check_output(["git", "cat-file", "blob", GUARD], cwd=here, env=env))
    pinned(script, GUARD)

    def run(*args, data=""):
        result = subprocess.run(["/bin/bash", script, *args], cwd=home, env=env, input=data,
                                capture_output=True, text=True, check=True, timeout=10)
        require(not result.stderr, "guard diagnostic")
        return result.stdout

    def check():
        total = wrong = 0
        for text in ('', '"', 'x""', 'x"y', 'end\\"', 'ñ"', '\x7f', '"\x7f"', 'a"\x7f'):
            for kind, field in (("Write", "content"), ("Edit", "new_string"), ("Bash", "command")):
                path = "" if kind == "Bash" else "/fixture/.claude/rules/topic.md"
                tool = {field: text}
                if path:
                    tool["file_path"] = path
                doc = json.dumps(dict(tool_name=kind, tool_input=tool), ensure_ascii=False)
                escaped = json.dumps(text, ensure_ascii=False)[1:-1]
                command, content = ("", escaped) if path else (escaped, "")
                expected = f"TOOL\n{kind}\nTARGET\n{path}\nCMD\n{command}\nTEXT\n{content}\n"
                wrong += run("--parse", data=doc) != expected
                total += 1
        print("parser mismatches", wrong, "of", total)
        return wrong

    def decode():
        # Use the exact functions from each staged arm, stopping before the CLI entry point.
        functions, sep, _ = script.read_text().partition("\nself_test() {")
        require(sep, "guard layout")
        cases = []
        for offset in (767, 768, 769, 1023, 1535, 1536):
            for sep in ('"', ' ', ':', ',', 'ñ', '\\'):
                text = 'x' * offset + sep + '—\\\"\n\r\t → café ' * 30
                cases.extend(json.dumps(text, ensure_ascii=ascii_only)[1:-1] for ascii_only in (True, False))
        body = functions + r"""
while IFS= read -r line; do unescape "$line"; printf '%s\0' "$OUT"; done
"""
        data = ("\n".join(cases) + "\n").encode()
        output = subprocess.check_output(["/bin/bash", "-c", body], input=data, cwd=home, env=env, timeout=30)
        require(output.count(b"\0") == len(cases), "missing outputs")
        return output

    before = check()
    expected = decode()
    subprocess.run(["patch", "--batch", "-F0", "-p1"], cwd=script.parent, env=env, check=True,
                   input=(here / "mac_guard.patch").read_bytes())
    require(check() == 0, "parser regression")
    require(decode() == expected, "changed escape handling")
    print("72 decoding comparisons passed")
    if subprocess.check_output(["/bin/bash", "-c", "echo $BASH_VERSION"], env=env).startswith(b"3.2."):
        require(before > 0, "missing Bash 3.2 control")
    tests = home / "dev/test_secret_guard.py"
    tests.parent.mkdir()
    digest = "c01399631193ee28d3deff3f1e6892459f04496f"
    tests.write_bytes(subprocess.check_output(["git", "cat-file", "blob", digest], cwd=here, env=env))
    pinned(tests, digest)
    subprocess.run([sys.executable, "-Bu", tests], cwd=home, env=env, check=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        compare(Path(folder))
