#!/bin/sh
# each Bash call of the session reads this first: no aliases that stand in the way, and a wildcard without a match stays as it is, like in bash
[ -n "$CLAUDE_ENV_FILE" ] && echo 'unalias g gg 2>/dev/null; [ -n "$ZSH_VERSION" ] && setopt no_nomatch; true' >> "$CLAUDE_ENV_FILE"
exit 0
