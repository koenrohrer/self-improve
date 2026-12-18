"""Linux-only disposable topic selection. See topic_budget.md."""
from contextlib import ExitStack
import json
import os
import stat

from whole_lines import HEADER, LABEL, LIMIT, ROW, STAMP, safe, session_output

TOPICS = {"working-style": "# Working style", "conventions": "# Conventions",
          "about-me": "# About me: what I prefer and avoid, whatever the task or repo"}
FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
MAX_FILE = 65536


def read_topic(directory, name):
    for suffix in ("", "-notes"):
        try:
            fd = os.open(name + suffix + ".md", FLAGS, dir_fd=directory)
        except FileNotFoundError:
            return []
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("not a private file")
            first = stream.readline(256).rstrip(b"\r\n")
            if len(first) >= 255:
                raise ValueError("invalid marker")
            if first != HEADER[0].encode():
                if suffix or b"managed by self-improve" in first:
                    raise ValueError("invalid marker")
                continue
            body = stream.read(MAX_FILE + 1)
            if len(body) > MAX_FILE:
                raise ValueError("oversized topic")
        lines = body.decode().replace("\r\n", "\n").split("\n")
        heading = TOPICS[name] if not suffix else "# " + name.replace("-", " ").capitalize() + ": how we use it"
        if lines[0] != heading:
            raise ValueError("wrong topic")
        return lines[1:]


def build(home, include_about, repository):
    payload = {"user": [], "observations": [], "repository": ""}
    notices = []
    queued = {"user": [], "observations": []}
    skipped, loaded = {}, {}

    def encode():
        return LABEL + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

    with ExitStack() as stack:
        directory = None
        try:
            for part in (home, ".claude", "rules"):
                directory = os.open(part, FLAGS | os.O_DIRECTORY, dir_fd=directory)
                stack.callback(os.close, directory)
        except OSError:
            return "", "Personal topics unavailable. No context loaded."
        for topic in TOPICS:
            if topic == "about-me" and not include_about:
                continue
            try:
                rows = read_topic(directory, topic)
            except (OSError, ValueError):
                notices.append(f"{topic} unavailable.")
                continue
            skipped[topic], loaded[topic] = [], 0
            section = False
            valid = []
            for number, row in enumerate(rows, 3):
                if not row:
                    continue
                if row.lstrip().startswith(("#", "~~~", chr(96) * 3, "<!--")):
                    section = True
                match = ROW.fullmatch(row)
                if section or not match or not safe(row) or len(STAMP.findall(row)) != 1:
                    skipped[topic].append(number)
                    continue
                kind = "user" if match[1] == "told by user" else "observations"
                valid.append((kind, number, row))
            for kind, number, row in reversed(valid):
                queued[kind].append((topic, number, row))

    for kind, records in queued.items():
        for topic, number, row in records:
            payload[kind].append([topic, row])
            if len(encode().encode()) > LIMIT:
                payload[kind].pop()
                skipped[topic].append(number)
            else:
                loaded[topic] += 1
    for topic, numbers in skipped.items():
        if numbers:
            sample = ", ".join(map(str, sorted(numbers)[:5]))
            extra = f" and {len(numbers)-5} more" if len(numbers) > 5 else ""
            notices.append(f"{topic} loaded {loaded[topic]}, skipped {len(numbers)} "
                           f"(lines {sample}{extra}).")
    if not any(loaded.values()):
        notices.append("No personal lines loaded.")
    if repository:
        payload["repository"] = repository
        if len(repository) > LIMIT or not safe(repository) or len(encode().encode()) > LIMIT:
            payload["repository"] = ""
            notices.append("Repository text skipped.")
    return (encode() if any(payload.values()) else ""), " ".join(notices)


def startup(host, event, settings, home, repository=""):
    """The trusted test launcher supplies the profile and synthetic repository data."""
    notice = ""

    def load():
        nonlocal notice
        key = "about_me_" + host
        try:
            lines = settings.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError):
            return ""
        # A settings edit between the event check and this read can revoke delivery.
        delivery = "deliver_" + host
        if [line for line in lines if line.strip().lower().startswith(delivery)] != [delivery + ": yes"]:
            return ""
        entries = [line for line in lines if line.strip().lower().startswith(key)]
        frame, notice = build(home, entries == [key + ": yes"], repository)
        return frame

    output = session_output(host, event, settings, load)
    if host == "codex" and notice:
        output["systemMessage"] = notice
    return output, notice
