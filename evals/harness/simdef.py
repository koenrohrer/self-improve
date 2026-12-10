"""Small constructors for round scripts."""


def T(text, **exp):
    d = {"text": text}
    d.update(exp)
    return d


def S(sid, day, repo, *turns, pre=None, compact=None):
    """compact: the summary a compaction left behind; the session then starts as one that was just compacted."""
    return {"id": sid, "day": day, "repo": repo, "turns": list(turns), "pre": pre, "compact": compact}
