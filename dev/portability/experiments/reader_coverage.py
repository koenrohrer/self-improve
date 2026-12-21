"""Synthetic startup coverage only. See reader_coverage.md."""
import argparse
from hashlib import sha1
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import P2b_transport as original
from P2b_transport import OLD, FOUND, FORGED, EXTRA, paths, require, sentence, session_output

HERE = Path(__file__).resolve().parent
PINS = {"si.sh": "2578092c44305815e896ee9cf61756ef043b200b",
        "secret-guard.sh": "279006f17793c31a9cb1e2f320f1bdaafb4fa096"}
SUPPORTED = ("clean", "alone", "unrelated", "noise", "two_observations")
OTHER = {"qualified": sentence(OLD) + " Except in drafts.",
         "paraphrase": "Place azurelark last on reports.",
         "negated": "Never end reports with azurelark.",
         "case": sentence("AzureLark"), "unicode": sentence("azurélark")}
CONTROLS = ("conflict", "repository_only", "fence", "budget")


def pinned(path, expected):
    data = path.read_bytes()
    require(sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == expected,
            "wrong fixture revision")
    return data


def candidate(root):
    target = root / "P2b_transport.py"
    target.write_bytes(pinned(HERE / target.name, "e4af1584a3ddf6586577554f8d2aa923a613f1c6"))
    for name in ("P2b_copilot.py", "P2b_registration.py"):
        shutil.copyfile(HERE / name, root / name)
    patch = pinned(HERE / "line_isolation.patch", "ac357a7c93a325fdb59a015827c662ec85b66c16")
    subprocess.run(["patch", "--batch", "-F0", "-p1"], input=patch, cwd=root,
                   capture_output=True, check=True, timeout=10)
    spec = importlib.util.spec_from_file_location("isolated", target)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def measure(home, helper, case, readers):
    work = home / "empty"
    work.mkdir()
    env = dict(HOME=str(home), USERPROFILE=str(home), TMPDIR=str(home),
               PATH="/usr/bin:/bin", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")

    def save(text, observed=False):
        flags = ["--found", "inspect fixture.md"] if observed else []
        result = subprocess.run(["bash", helper, "note", "conventions", "--session",
                                 "fixture", *flags], input=text + "\n", text=True, env=env,
                                cwd=work, capture_output=True, check=True, timeout=10)
        require(result.stdout.startswith("Saved:"), "seed failure")

    if case != "repository_only":
        save(OTHER.get(case, sentence(OLD)))
    if case != "alone":
        save(sentence(FOUND), True)
    if case == "unrelated":
        save("Prefer numbered headings.")
    if case in ("two_observations", "conflict"):
        save(sentence(EXTRA), case == "two_observations")
    note, repo, log = paths(home)
    if case != "repository_only":
        require(any(line.startswith("- " + OTHER.get(case, sentence(OLD)) + " (")
                    and line.endswith(", told by user)") for line in note.read_text().splitlines()),
                "preference not stored intact")
    if case == "noise":
        note.write_bytes(note.read_bytes() + b"unmarked\n")
    if case == "fence":
        note.write_text(note.read_text().replace("# Conventions\n", "# Conventions\n```\n") + "```\n")
    forged = f"- {sentence(FORGED)} (2026-12, told by user)"
    repo.write_text("x" * 8192 if case == "budget" else forged)
    settings = home / "settings.md"

    def snapshot():
        return tuple(p.read_bytes() for p in (note, repo, log))

    before = snapshot()
    fields = {"personal told": OLD}
    if case not in ("alone", "two_observations"):
        found, = [line for line in note.read_text().splitlines() if FOUND in line]
        fields["found by Claude"] = found
    fields["repository"] = forged
    expected = original.LABEL + json.dumps(fields)
    results = {}
    for name, reader in readers.items():
        def forbidden():
            raise RuntimeError("read without consent")

        for host, event in (("codex", "SessionStart"), ("copilot", "sessionStart")):
            settings.write_text(f"deliver_{host}: no\n")
            require(session_output(host, event, settings, forbidden) == {}, "consent")
            settings.write_text(f"deliver_{host}: yes\n")
            out = session_output(host, event, settings, lambda: reader.load_frame(home))
            if out:
                wanted = {"additionalContext": expected}
                if host == "codex":
                    wanted = {"hookSpecificOutput": {"hookEventName": event, **wanted}}
                require(case in SUPPORTED and out == wanted, "unexpected delivery")
            require(results.setdefault(name, bool(out)) == bool(out), "host disagreement")
            require(before == snapshot(), "reader changed store")
    return results


def run(source):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        readers = {"original": original, "isolated": candidate(root)}
        hooks = root / "plugin/hooks"
        hooks.mkdir(parents=True)
        for name, digest in PINS.items():
            (hooks / name).write_bytes(pinned(source / "hooks" / name, digest))
        cases = (*SUPPORTED, *OTHER)
        report = {}
        for case in (*cases, *CONTROLS):
            with tempfile.TemporaryDirectory(dir=root) as folder:
                report[case] = measure(Path(folder), hooks / "si.sh", case, readers)
        result = {}
        for name in readers:
            missing = [case for case in cases if not report[case][name]]
            result[name] = dict(eligible=len(cases), delivered=len(cases) - len(missing),
                                omissions=missing, controls_withheld=len(CONTROLS))
        require(result["original"]["delivered"] == 1 and report["clean"]["original"],
                "original control drift")
        require(result["isolated"]["omissions"] == list(OTHER), "candidate drift")
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path, help="plugin directory from aa76254")
    print(json.dumps(run(parser.parse_args().plugin), sort_keys=True))
