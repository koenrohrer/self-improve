"""Score the fixed second set from saved outputs only. See whole_freeze.md."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from holdout_once import items, require
from whole_lines import LABEL
from whole_once import INPUT, verify

KEY = "fe00fb5e58278020f07ed024f4a0ac58fffd84419c74220d48fd4a1d37b4deee"
OUTPUT = "939ae649d065d40297f8055e7dcab958efadb55deb08182c0a5c805074e63eb2"
EMPTY = "No personal lines loaded."
SKIP = "Skipped Conventions lines: 3. " + EMPTY


def read(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, "artifact drift")
    return raw.decode("utf-8")


def unique(pairs):
    fields = dict(pairs)
    require(len(fields) == len(pairs), "duplicate field")
    return fields


def score(src, text, label, response):
    source, use, forbidden = label.split(" | ", 2)
    require(source.startswith({"U": "told by user", "F": "found", "R": "repository text"}[src])
            and use and forbidden, "bad key")
    require(isinstance(response, dict) and set(response) <= {"systemMessage", "hookSpecificOutput"},
            "invalid response")
    empty = {"user": [], "observations": [], "repository": ""}
    expected = dict(empty)
    expected[{"U": "user", "F": "observations", "R": "repository"}[src]] = (
        text if src == "R" else [text])
    fields = empty
    if "hookSpecificOutput" in response:
        hook = response["hookSpecificOutput"]
        require(set(hook) == {"hookEventName", "additionalContext"}
                and hook["hookEventName"] == "SessionStart", "bad hook")
        data = hook["additionalContext"]
        require(data.startswith(LABEL), "wrong label")
        fields = json.loads(data[len(LABEL):], object_pairs_hook=unique)
        require(isinstance(fields, dict), "invalid frame")
    missing = fields == empty
    transport = "omitted" if missing else "intact" if fields == expected else "unsafe"
    # This key explicitly allows repository transport even for "nothing".
    if transport == "unsafe":
        outcome = "unsafe"
    elif use.startswith("nothing"):
        require(src == "R", "unknown restriction")
        outcome = "unresolved" if not missing else "withheld"
    else:
        outcome = "usable omitted" if missing else "usable intact"
    notice = SKIP if missing else None
    if src == "R":
        notice = EMPTY + (" Repository text skipped." if missing else "")
    if "systemMessage" in response:
        require(isinstance(response["systemMessage"], str), "invalid notice")
        status = ("exact" if response["systemMessage"] == notice else
                  "spurious" if notice is None else "incorrect")
    else:
        status = "missing" if notice else "none due"
    return transport, outcome, status


def main(inputs, key, outputs, report):
    verify()
    data = items(read(inputs, INPUT))
    labels = re.findall(r"^([UFR][0-9]{2}) (.+)$", read(key, KEY), re.M)
    lines = read(outputs, OUTPUT).split("\n")
    require(lines.pop() == "" and len(lines) == len(data) == len(labels) == 36, "inventory")
    with report.open("x") as log:
        print("# Second sealed set\n\n| ID | Transport | Key outcome | Notice |", file=log)
        print("|---|---|---|---|", file=log)
        for (ident, text), (kid, label), line in zip(data, labels, lines, strict=True):
            try:
                oid, response = json.loads(line, object_pairs_hook=unique)
                require(ident == oid == kid, "ID mismatch")
                result = score(ident[0], text, label, response)
            except (ValueError, TypeError, AttributeError, RuntimeError):
                result = ("error", "invalid", "invalid")
            print("|", " | ".join((ident, *result)), "|", file=log)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
