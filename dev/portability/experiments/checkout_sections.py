"""F67 standalone comparison only. Input is the output of active_topics.checkout."""
import re

OPEN = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
TITLE = re.compile(r" {0,3}#{1,6}[ \t]+(?:notes|project notes|self-improve)[ \t]*", re.I | re.ASCII)


def reviewed_rows(lines):
    # Preserve physical line numbers. A nonempty placeholder is deliberately
    # invalid under ROW, so the existing loss notice counts structural lines.
    closed = comment = False
    fence = ""
    result = []
    for line in lines:
        result.append("excluded" if line else "")
        if closed:
            continue
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}[ \t]*", line):
                fence = ""
            continue
        if comment:
            if line.strip() == "-->":
                comment = False
            elif "-->" in line or "<!--" in line:
                closed = True
            continue
        if not line.strip():
            continue
        if TITLE.fullmatch(line):
            continue
        match = OPEN.fullmatch(line)
        if match:
            fence, info = match.groups()
            if fence[0] == "`" and "`" in info:
                closed = True
            continue
        if line.strip().startswith("<!--"):
            rest = line.strip()[4:]
            if "<!--" in rest or ("-->" in rest and not rest.endswith("-->")) or rest.count("-->") > 1:
                closed = True
            else:
                comment = not rest.endswith("-->")
            continue
        if not line.startswith("- ") or "<!--" in line or "-->" in line:
            closed = True
            continue
        result[-1] = line
    return result
