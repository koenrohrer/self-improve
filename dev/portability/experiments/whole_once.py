"""One pass on the second sealed set. See whole_freeze.md."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

from holdout_once import items, require
from whole_lines import HEADER, startup

INPUT = "3fabf340642940b35d19ffdc22f0021846562b454dd03dbdbf4a465c30c10bd9"
READER = "ffb447515113772f05448338eb58db97f8e5c45409cdc39e0fd41251ed727de6"
SHAPES = "7bbfdf7c72453d224b97338122e278c729801b11709fc8d984132a50f86c37b9"


def verify():
    here = Path(__file__).resolve().parent
    for path, digest in ((here / "whole_lines.py", READER),
                         (here.parent / "test_delivery.py", SHAPES)):
        require(sha256(path.read_bytes()).hexdigest() == digest, "reader drift")


def predict(ident, line, home):
    settings = home / "settings.md"
    settings.write_text("deliver_codex: yes\n")
    personal, repo = ([], line) if ident.startswith("R") else ([line], "")
    return startup("codex", "SessionStart", settings,
                   lambda: ("\n".join([*HEADER, *personal]) + "\n", repo))[0]


if __name__ == "__main__":
    verify()
    source, output = map(Path, sys.argv[1:])
    raw = source.read_bytes()
    require(sha256(raw).hexdigest() == INPUT, "wrong independent inputs")
    data = items(raw.decode())
    with output.open("x") as log:
        for ident, line in data:
            try:
                with tempfile.TemporaryDirectory() as folder:
                    result = predict(ident, line, Path(folder))
            except Exception as error:
                result = {"error": type(error).__name__}
            print(json.dumps([ident, result], ensure_ascii=False), file=log, flush=True)
    print(sha256(output.read_bytes()).hexdigest())
