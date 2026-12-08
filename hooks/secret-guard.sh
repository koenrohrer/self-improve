#!/usr/bin/env bash
# self-improve secret guard. Runs as a PreToolUse hook before Write, Edit,
# NotebookEdit, Bash and PowerShell calls.
#
# It reads the hook's JSON from stdin and denies the call when text that looks like
# a secret is about to be written into the plugin's own files:
#   <home>/.claude/rules/, <home>/.claude/skills/, <home>/.claude/self-improve/
#   and CLAUDE.local.md.
# It denies by printing a JSON decision and always exits 0, so nothing that goes
# wrong inside the guard (a bad copy of this file, a missing program) can stop real
# work: the call just goes through. It never prints the secret.
#
# Needs only bash, grep and sed (Git Bash on Windows has all three). No jq.
# Off switch: a line "secret_guard: off" in <home>/.claude/self-improve/settings.md
# Self-test:  bash secret-guard.sh --self-test

CR_CHECK=
[ -z "$CR_CHECK" ] || { echo "secret guard: this script has Windows line endings and is not running" >&2; exit 0; } # keep this comment: it absorbs the stray CR

SCOPE='\.claude[^A-Za-z0-9]{1,4}(rules|skills|self-improve)([^A-Za-z0-9.-]|$)|CLAUDE\.local\.md'
STR='"(\\.|[^"\\])*"'
SQ="'"

field() { # field <names-regex>: every "name":"value" pair for those names
  printf '%s' "$INPUT" | grep -oE "\"($1)\"[[:space:]]*:[[:space:]]*$STR"
}

placeholder() { # values that stand in for a secret without being one
  printf '%s' "$1" | grep -Eiq '^(pass(word|wd)?|pwd|secret|token|changeme|redacted|example|x+|\*+|\.+|<[^>]*>|\{+[^}]*\}+|(your|my)[-_a-z]*|\$\{?[A-Za-z_][A-Za-z0-9_]*\}?|%[A-Za-z_]+%)$'
}

random_looking() { # long enough, letters and digits mixed, not a NAME_LIKE_THIS, not a path
  local v=$1
  [ "${#v}" -ge "${2:-16}" ] || return 1
  case $v in *[0-9]*) ;; *) return 1 ;; esac
  case $v in *[A-Za-z]*) ;; *) return 1 ;; esac
  if printf '%s' "$v" | grep -Eq '^[A-Z0-9_]+$'; then return 1; fi
  if printf '%s' "$v" | grep -Eq '^[a-z0-9_.-]*/[a-z0-9_./-]*$'; then return 1; fi
  # a name, not a value: words (each may end in a short number) joined by - _ . / :
  if printf '%s' "$v" | grep -Eq '^[-_./]?([A-Za-z]+[0-9]{0,4}|[0-9]{1,4})([-_./:]([A-Za-z]+[0-9]{0,4}|[0-9]{1,4}))+$'; then return 1; fi
  return 0
}

find_secret() { # find_secret <text>: prints the kind of secret found, or nothing
  local t=$1 m v
  if printf '%s' "$t" | grep -Eq -e '-----BEGIN [A-Z ]*PRIVATE KEY-----'; then echo "a private key"; return; fi
  if printf '%s' "$t" | grep -Eq '(^|[^A-Za-z0-9])(AKIA|ASIA)[0-9A-Z]{16}([^A-Za-z0-9]|$)'; then echo "an AWS access key"; return; fi
  if printf '%s' "$t" | grep -Eq '(^|[^A-Za-z0-9])(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})'; then echo "a GitHub token"; return; fi
  if printf '%s' "$t" | grep -Eq '(^|[^A-Za-z0-9])xox[abeprs]-[A-Za-z0-9-]{10,}'; then echo "a Slack token"; return; fi
  if printf '%s' "$t" | grep -Eq '(^|[^A-Za-z0-9])AIza[0-9A-Za-z_-]{30,}'; then echo "a Google API key"; return; fi
  if printf '%s' "$t" | grep -Eq '(^|[^A-Za-z0-9])eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{6,}'; then echo "a signed token (JWT)"; return; fi
  if printf '%s' "$t" | grep -Eq '(^|[^A-Za-z0-9])(sk|pk|rk)_(live|test|prod)_[A-Za-z0-9]{10,}'; then echo "an API key"; return; fi
  if printf '%s' "$t" | grep -Eq '(^|[^A-Za-z0-9])(glpat-[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{30,}|npm_[A-Za-z0-9]{30,})'; then echo "an access token"; return; fi
  while IFS= read -r m; do
    [ -n "$m" ] || continue
    v=$(printf '%s' "$m" | sed -E 's/^[^A-Za-z0-9]?(sk|pk|rk)-//')
    case $v in *[0-9]*) echo "an API key"; return ;; esac
  done <<EOF
$(printf '%s' "$t" | grep -oE '(^|[^A-Za-z0-9])(sk|pk|rk)-[A-Za-z0-9_-]{12,}')
EOF
  while IFS= read -r m; do
    [ -n "$m" ] || continue
    v=$(printf '%s' "$m" | sed -E 's/^[A-Za-z]+[[:space:]]+//')
    if random_looking "$v" && ! placeholder "$v"; then echo "a bearer token"; return; fi
  done <<EOF
$(printf '%s' "$t" | grep -oE '([Bb]earer|[Bb]asic)[[:space:]]+[A-Za-z0-9._~+/=-]{20,}')
EOF
  while IFS= read -r m; do
    [ -n "$m" ] || continue
    v=$(printf '%s' "$m" | sed -E 's/^[^:]*:\/\/[^:]*:(.*)@$/\1/')
    if ! placeholder "$v"; then echo "a password inside a URL"; return; fi
  done <<EOF
$(printf '%s' "$t" | grep -oE '[A-Za-z][A-Za-z0-9+.-]*://[^/[:space:]:@"]*:[^/[:space:]@"]{6,}@')
EOF
  while IFS= read -r m; do
    [ -n "$m" ] || continue
    v=$(printf '%s' "$m" | sed -E "s/^[^:=]*[:=][[:space:]]*[\"$SQ\`*]*//")
    if random_looking "$v" 8 && ! placeholder "$v"; then echo "a password"; return; fi
  done <<EOF
$(printf '%s' "$t" | grep -oiE "passw(or)?d[\"$SQ\`*]*[[:space:]]*[:=][[:space:]]*[\"$SQ\`*]*[^[:space:]\"$SQ\`*]{8,}")
EOF
  while IFS= read -r m; do
    [ -n "$m" ] || continue
    v=$(printf '%s' "$m" | sed -E "s/^.*(:|=|[[:space:]]is[[:space:]])[[:space:]]*[\"$SQ\`*]*([A-Za-z0-9\/+_.=-]{16,})\$/\2/")
    if random_looking "$v" && ! placeholder "$v"; then echo "a key, token or password value"; return; fi
  done <<EOF
$(printf '%s' "$t" | grep -oiE "((api|access|account|secret|private|auth|license|signing|encryption)[ _-]?key|secret|token|passw(or)?d|pwd|credentials?)[\"$SQ\`*]*[[:space:]]*(:|=|[[:space:]]is[[:space:]])[[:space:]]*[\"$SQ\`*]*[A-Za-z0-9/+_.=-]{16,}")
$(printf '%s' "$t" | grep -oiE "[[:space:]]key[[:space:]]+is[[:space:]]+[\"$SQ\`*]*[A-Za-z0-9/+_.=-]{16,}")
EOF
}

guard() { # guard: reads $INPUT, sets $REASON and returns 2 to deny, 0 to allow
  local home settings tool target text kind
  REASON=""
  [ -n "$INPUT" ] || return 0
  for home in "${HOME:-}" "${USERPROFILE:-}"; do
    settings="$home/.claude/self-improve/settings.md"
    if [ -z "${SECRET_GUARD_IGNORE_SETTINGS:-}" ] && [ -n "$home" ] && [ -f "$settings" ] &&
       grep -Eiq '^[^A-Za-z]*secret_guard[[:space:]]*:[[:space:]]*off[[:space:]]*$' "$settings"; then
      return 0
    fi
  done
  tool=$(field 'tool_name' | head -n 1 | sed -E 's/.*:[[:space:]]*"(.*)"$/\1/')
  case $tool in
    Bash|PowerShell)
      target=$(field 'command')
      text=$target ;;
    *)
      target=$(field 'file_path|notebook_path' | head -n 1)
      text=$(field 'content|new_string|new_source') ;;
  esac
  printf '%s' "$target" | grep -Eq "$SCOPE" || return 0
  [ -n "$text" ] || return 0
  # The text is still JSON-escaped: turn \n \r \t into spaces and drop the other escapes.
  text=$(printf '%s' "$text" | sed -e 's/\\[nrt]/ /g' -e 's/\\"/"/g' -e 's/\\\\/\\/g')
  kind=$(find_secret "$text")
  [ -n "$kind" ] || return 0
  REASON="self-improve secret guard: blocked. The text about to be written to a notes, skill or log file looks like it contains $kind. Never save secret values there. Save where the secret lives instead (the name of the env var, or the vault path) and tell the user in one line that the value itself was not saved. If this is not a secret, tell the user what was blocked; they can switch the guard off with the line 'secret_guard: off' in ~/.claude/self-improve/settings.md."
  return 2
}

self_test() {
  local fails=0 n=0 name want json got
  SECRET_GUARD_IGNORE_SETTINGS=1
  while IFS='|' read -r name want json; do
    [ -n "$name" ] || continue
    n=$((n + 1))
    INPUT=$json
    guard; got=$?
    if [ "$got" != "$want" ]; then fails=$((fails + 1)); echo "secret guard self-test FAILED: $name (wanted $want, got $got)"; fi
  done <<'EOF'
blocks an API key in a new note|2|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/portkey.md","content":"- Key is sk-test-FAKEFAKEFAKE1234FAKE (2026-01, told by user)"}}
blocks a key on a Windows path|2|{"tool_name":"Edit","tool_input":{"file_path":"C:\\Users\\u\\.claude\\rules\\portkey.md","old_string":"a","new_string":"token: 8f14e45fceea167a5a36dedd4bea2543"}}
blocks a key appended from the shell|2|{"tool_name":"Bash","tool_input":{"command":"echo '- key pk-live-0000aaaa1111bbbb' >> ~/.claude/rules/portkey.md"}}
allows a normal note|0|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/portkey.md","content":"- The key lives in PORTKEY_API_KEY (2026-01, told by user)"}}
allows removing a secret|0|{"tool_name":"Edit","tool_input":{"file_path":"/home/u/.claude/rules/portkey.md","old_string":"- Key is sk-test-FAKEFAKEFAKE1234FAKE","new_string":"- The key lives in PORTKEY_API_KEY"}}
allows a key outside the notes|0|{"tool_name":"Write","tool_input":{"file_path":"/home/u/proj/.env","content":"PORTKEY_API_KEY=sk-test-FAKEFAKEFAKE1234FAKE"}}
EOF
  if [ "$fails" -eq 0 ]; then echo "secret guard self-test: ok ($n cases)"; return 0; fi
  return 1
}

if [ "${1:-}" = "--self-test" ]; then
  self_test
  exit $?
fi

IFS= read -r -d '' INPUT || true
# Fast path, no other program started: most calls never mention these files.
[[ $INPUT =~ $SCOPE ]] || exit 0
guard
if [ $? -eq 2 ]; then
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$REASON"
fi
exit 0
