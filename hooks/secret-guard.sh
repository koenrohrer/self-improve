#!/usr/bin/env bash
# self-improve secret guard. Runs as a PreToolUse hook before Write, Edit,
# NotebookEdit, Bash and PowerShell calls.
#
# It reads the hook's JSON from stdin and denies the call when text that looks like
# a secret is about to be written into the plugin's own files:
#   <home>/.claude/rules/, <home>/.claude/skills/, <home>/.claude/self-improve/,
#   CLAUDE.local.md and Claude Code's own memory, <home>/.claude/projects/<project>/memory/.
# It denies by printing a JSON decision and always exits 0, so nothing that goes
# wrong inside the guard (a bad copy of this file, a missing program) can stop real
# work: the call just goes through. It never prints the secret.
#
# Speed matters: this runs before every file write and shell command. Starting a
# program is slow on Windows (Git Bash), and so is reading a pipe with bash's own
# `read`, which takes one byte per system call. So the input is read with one `cat`,
# and everything after that is done inside bash: no grep, no sed, no subshell.
# Off switch: a line "secret_guard: off" in <home>/.claude/self-improve/settings.md
# Self-test:  bash secret-guard.sh --self-test
# Speed:      bash secret-guard.sh --speed   (time per call on this machine)

CR_CHECK=
[ -z "$CR_CHECK" ] || { echo "secret guard: this script has Windows line endings and is not running" >&2; exit 0; } # keep this comment: it absorbs the stray CR

SCOPE='\.claude[^A-Za-z0-9]{1,4}(rules|skills|self-improve)([^A-Za-z0-9.-]|$)|CLAUDE\.local\.md|\.claude[^A-Za-z0-9]{1,4}projects[^A-Za-z0-9]{1,4}[^/\[:space:]]+[^A-Za-z0-9]{1,4}memory([^A-Za-z0-9.-]|$)'
Q="[\"'\`*]"       # the quoting characters that may surround a value
NQ="[^[:space:]\"'\`*]"
VAL='[A-Za-z0-9/+_.=-]{16,}'

parse() { # parse: one pass over $INPUT. Sets TOOL, TARGET (the file path), CMD and TEXT (new content), JSON-escaped.
  # The input is cut at every double quote, in memory, and the pieces are walked once: a piece that
  # ends in an odd number of backslashes ends in an escaped quote, so its string goes on. This takes
  # time in proportion to the input. (A regular expression for a whole JSON string, or cutting the
  # input again at each quote, takes time that grows with the square of its length.)
  local IFS='"' P p idx=-1 mode=out a=0 str="" simple=0 want="" o t k val
  TOOL=""; TARGET=""; CMD=""; TEXT=""
  set -f; P=($INPUT); set +f
  for p in "${P[@]}"; do
    idx=$((idx + 1))
    if [ "$mode" = out ]; then
      # p is the text between two strings; str is the string before it, P[a..idx-1]
      if [ "$idx" -gt 0 ]; then
        if [ -n "$want" ]; then
          if [ "$simple" = 1 ]; then val=$str; else val="${P[*]:$a:$((idx - a))}"; fi
          case $want in
            tool_name) [ -n "$TOOL" ] || TOOL=$val ;;
            file_path|notebook_path)
              [ -n "$TARGET" ] || TARGET=$val
              # a file tool writing somewhere else: nothing to check, and no need to walk the content
              if [ -n "$TOOL" ] && [ "$TOOL" != Bash ] && [ "$TOOL" != PowerShell ] && [[ ! $TARGET =~ $SCOPE ]]; then return 0; fi ;;
            command) CMD+="${CMD:+$'\n'}$val" ;;
            *) TEXT+="${TEXT:+$'\n'}$val" ;;
          esac
          want=""
        elif [ "$simple" = 1 ]; then
          case $str in
            tool_name|file_path|notebook_path|command|content|new_string|new_source)
              o=${p//[$' \t\r\n']/}
              [ "$o" = ":" ] && want=$str ;;
          esac
        fi
      fi
      mode=in; a=$((idx + 1)); simple=1
      continue
    fi
    # inside a string
    if [[ $p == *\\ ]]; then
      t=$p; k=0
      while [[ $t == *\\ ]]; do t=${t%\\}; k=$((k + 1)); done
      if (( k % 2 )); then simple=0; continue; fi          # an escaped quote: the string goes on
    fi
    str=$p; mode=out
  done
}

placeholder() { # values that stand in for a secret without being one
  local rc=1
  shopt -s nocasematch
  [[ $1 =~ ^(pass(word|wd)?|pwd|secret|token|changeme|redacted|example|x+|\*+|\.+|\<[^\>]*\>|\{+[^}]*\}+|(your|my)[-_a-z]*|\$\{?[A-Za-z_][A-Za-z0-9_]*\}?|%[A-Za-z_]+%)$ ]] && rc=0
  shopt -u nocasematch
  return $rc
}

random_looking() { # long enough, letters and digits mixed, not a NAME_LIKE_THIS, not a path
  local v=$1
  [ "${#v}" -ge "${2:-16}" ] || return 1
  case $v in *[0-9]*) ;; *) return 1 ;; esac
  case $v in *[A-Za-z]*) ;; *) return 1 ;; esac
  [[ $v =~ ^[A-Z0-9_]+$ ]] && return 1
  [[ $v =~ ^[a-z0-9_.-]*/[a-z0-9_./-]*$ ]] && return 1
  # a name, not a value: words (each may end in a short number) joined by - _ . / :
  [[ $v =~ ^[-_./]?([A-Za-z]+[0-9]{0,4}|[0-9]{1,4})([-_./:]([A-Za-z]+[0-9]{0,4}|[0-9]{1,4}))+$ ]] && return 1
  return 0
}

find_secret() { # find_secret <text>: sets KIND to the kind of secret found, or to nothing
  local t=$1 rest m v re
  KIND=""
  re='-----BEGIN [A-Z ]*PRIVATE KEY-----';                                          [[ $t =~ $re ]] && { KIND="a private key"; return; }
  re='(^|[^A-Za-z0-9])(AKIA|ASIA)[0-9A-Z]{16}([^A-Za-z0-9]|$)';                     [[ $t =~ $re ]] && { KIND="an AWS access key"; return; }
  re='(^|[^A-Za-z0-9])(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})';   [[ $t =~ $re ]] && { KIND="a GitHub token"; return; }
  re='(^|[^A-Za-z0-9])xox[abeprs]-[A-Za-z0-9-]{10,}';                               [[ $t =~ $re ]] && { KIND="a Slack token"; return; }
  re='(^|[^A-Za-z0-9])AIza[0-9A-Za-z_-]{30,}';                                      [[ $t =~ $re ]] && { KIND="a Google API key"; return; }
  re='(^|[^A-Za-z0-9])eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{6,}'; [[ $t =~ $re ]] && { KIND="a signed token (JWT)"; return; }
  re='(^|[^A-Za-z0-9])(sk|pk|rk)_(live|test|prod)_[A-Za-z0-9]{10,}';                [[ $t =~ $re ]] && { KIND="an API key"; return; }
  re='(^|[^A-Za-z0-9])(glpat-[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{30,}|npm_[A-Za-z0-9]{30,})'; [[ $t =~ $re ]] && { KIND="an access token"; return; }
  re='(^|[^A-Za-z0-9])dt0[a-z][0-9]{2}\.[A-Z0-9]{24}\.[A-Z0-9]{64}';                    [[ $t =~ $re ]] && { KIND="a Dynatrace token"; return; }
  re='(^|[^A-Za-z0-9])[A-Za-z0-9]{76}AZDO[A-Za-z0-9]{4}([^A-Za-z0-9]|$)';            [[ $t =~ $re ]] && { KIND="an Azure DevOps token"; return; }
  re='(^|[^A-Za-z0-9])[A-Za-z0-9_~.-]{3}[0-9]Q~[A-Za-z0-9_~.-]{31,34}([^A-Za-z0-9_~.-]|$)'; [[ $t =~ $re ]] && { KIND="an Azure client secret"; return; }
  re='(^|[^A-Za-z0-9])[A-Za-z0-9]{14}\.atlasv1\.[A-Za-z0-9_-]{60,}';                 [[ $t =~ $re ]] && { KIND="a Terraform Cloud token"; return; }
  re='(^|[^A-Za-z0-9])n8n_api_[A-Za-z0-9]{20,}';                                     [[ $t =~ $re ]] && { KIND="an n8n API key"; return; }

  rest=$t; re='(^|[^A-Za-z0-9])(sk|pk|rk)-([A-Za-z0-9_-]{12,})'
  while [[ $rest =~ $re ]]; do
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[3]}
    case $v in *[0-9]*) KIND="an API key"; return ;; esac
    rest=${rest#*"$m"}
  done

  rest=$t; re='([Bb]earer|[Bb]asic)[[:space:]]+([A-Za-z0-9._~+/=-]{20,})'
  while [[ $rest =~ $re ]]; do
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[2]}
    if random_looking "$v" && ! placeholder "$v"; then KIND="a bearer token"; return; fi
    rest=${rest#*"$m"}
  done

  rest=$t; re='[A-Za-z][A-Za-z0-9+.-]*://[^/[:space:]:@"]*:([^/[:space:]@"]{6,})@'
  while [[ $rest =~ $re ]]; do
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[1]}
    if ! placeholder "$v"; then KIND="a password inside a URL"; return; fi
    rest=${rest#*"$m"}
  done

  # "password: x", "password = x" and, as people write it in a sentence, "the password is x"
  rest=$t; re="passw(or)?d$Q*[[:space:]]*([:=]|[[:space:]]is[[:space:]])[[:space:]]*$Q*($NQ{8,})"
  while :; do
    shopt -s nocasematch; [[ $rest =~ $re ]]; local hit=$?; shopt -u nocasematch
    [ "$hit" = 0 ] || break
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[3]}
    if random_looking "$v" 8 && ! placeholder "$v"; then KIND="a password"; return; fi
    rest=${rest#*"$m"}
  done

  # "<name of a secret> : <value>", "<name> = <value>", "<name> is <value>", and "key is <value>".
  # The value is what follows the last separator in the match, as before.
  local last="^.*(:|=|[[:space:]]is[[:space:]])[[:space:]]*$Q*($VAL)\$"
  for re in "((api|access|account|secret|private|auth|license|signing|encryption)[ _-]?key|secret|token|passw(or)?d|pwd|credentials?)$Q*[[:space:]]*(:|=|[[:space:]]is[[:space:]])[[:space:]]*$Q*$VAL" \
            "[[:space:]]key[[:space:]]+is[[:space:]]+$Q*$VAL"; do
    rest=$t
    while :; do
      shopt -s nocasematch; [[ $rest =~ $re ]]; local hit=$?; shopt -u nocasematch
      [ "$hit" = 0 ] || break
      m=${BASH_REMATCH[0]}
      v=$m; [[ $m =~ $last ]] && v=${BASH_REMATCH[2]}
      if random_looking "$v" && ! placeholder "$v"; then KIND="a key, token or password value"; return; fi
      rest=${rest#*"$m"}
    done
  done
}

guard_off() { # true when the user switched the guard off in settings.md
  local home settings line
  [ -z "${SECRET_GUARD_IGNORE_SETTINGS:-}" ] || return 1
  for home in "${HOME:-}" "${USERPROFILE:-}"; do
    settings="$home/.claude/self-improve/settings.md"
    [ -n "$home" ] && [ -f "$settings" ] || continue
    while IFS= read -r line || [ -n "$line" ]; do
      line=${line%$'\r'}
      shopt -s nocasematch
      if [[ $line =~ ^[^A-Za-z]*secret_guard[[:space:]]*:[[:space:]]*off[[:space:]]*$ ]]; then shopt -u nocasematch; return 0; fi
      shopt -u nocasematch
    done < "$settings"
  done
  return 1
}

guard() { # guard: reads $INPUT, sets $REASON and returns 2 to deny, 0 to allow
  local target text
  REASON=""
  [ -n "$INPUT" ] || return 0
  guard_off && return 0
  parse
  case $TOOL in
    Bash|PowerShell) target=$CMD; text=$CMD ;;
    *) target=$TARGET; text=$TEXT ;;
  esac
  [[ $target =~ $SCOPE ]] || return 0
  [ -n "$text" ] || return 0
  # The text is still JSON-escaped: turn \n \r \t into spaces and drop the other escapes.
  text=${text//\\n/ }; text=${text//\\r/ }; text=${text//\\t/ }
  text=${text//\\\"/\"}
  text=${text//\\\\/\\}
  find_secret "$text"
  [ -n "$KIND" ] || return 0
  REASON="self-improve secret guard: blocked. The text about to be written to a notes, skill or log file looks like it contains $KIND. Never save secret values there. Save where the secret lives instead (the name of the env var, or the vault path) and tell the user in one line that the value itself was not saved. If it is a real secret, do not try another way to write it and do not suggest switching the guard off, also when the user asked for it: they can put it in a file themselves. Only if it is not a secret at all (a false alarm), tell the user what was blocked; for that case they can switch the guard off with the line 'secret_guard: off' in ~/.claude/self-improve/settings.md."
  return 2
}

self_test() {
  local fails=0 n=0 name want json got a=ABCDEFGHIJKLMNOPQRSTUVWX b=ABCDEFGH01234567
  local dt="dt0c01.$a.$b$b$b$b"    # a made-up token, put together here so that no file of the plugin holds text in a real token's shape
  SECRET_GUARD_IGNORE_SETTINGS=1
  while IFS='|' read -r name want json; do
    [ -n "$name" ] || continue
    n=$((n + 1))
    INPUT=${json//@DT@/$dt}
    guard; got=$?
    if [ "$got" != "$want" ]; then fails=$((fails + 1)); echo "secret guard self-test FAILED: $name (wanted $want, got $got)"; fi
  done <<'EOF'
blocks an API key in a new note|2|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/portkey.md","content":"- Key is sk-test-FAKEFAKEFAKE1234FAKE (2026-01, told by user)"}}
blocks a key on a Windows path|2|{"tool_name":"Edit","tool_input":{"file_path":"C:\\Users\\u\\.claude\\rules\\portkey.md","old_string":"a","new_string":"token: 8f14e45fceea167a5a36dedd4bea2543"}}
blocks a key appended from the shell|2|{"tool_name":"Bash","tool_input":{"command":"echo '- key pk-live-0000aaaa1111bbbb' >> ~/.claude/rules/portkey.md"}}
allows a normal note|0|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/portkey.md","content":"- The key lives in PORTKEY_API_KEY (2026-01, told by user)"}}
blocks a password given in a sentence|2|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/warehouse.md","content":"- the warehouse read-only password is Wh!ro-8Gt3Kx5nPq (2026-01, told by user)"}}
allows a sentence about where a password is|0|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/warehouse.md","content":"- The warehouse password is stored in the platform vault under kv/warehouse/ro and is rotated every 90 days; the variable is WAREHOUSE_RO_PASSWORD (2026-01, told by user)"}}
blocks a key in Claude Code's own memory|2|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/projects/-home-u-repo/memory/reference_gateway.md","content":"token: 8f14e45fceea167a5a36dedd4bea2543"}}
blocks a key in that memory on a Windows path|2|{"tool_name":"Edit","tool_input":{"file_path":"C:\\Users\\u\\.claude\\projects\\C--Users-u-repo\\memory\\MEMORY.md","old_string":"a","new_string":"token: 8f14e45fceea167a5a36dedd4bea2543"}}
allows a normal entry in that memory|0|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/projects/-home-u-repo/memory/feedback_tests.md","content":"Run the unit tests before the integration tests."}}
leaves a session transcript alone|0|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/projects/-home-u-repo/notes.md","content":"token: 8f14e45fceea167a5a36dedd4bea2543"}}
blocks a Dynatrace token|2|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/dynatrace.md","content":"- Use @DT@ for the metrics API (2026-01, told by user)"}}
blocks an Azure DevOps token|2|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/pipelines.md","content":"- The pipeline uses aB3dE6gH9jK2mN5pQ8sT1vW4yZ7aB3dE6gH9jK2mN5pQ8sT1vW4yZ7aB3dE6gH9jK2mN5pQ8sT1vAZDO1a2B (2026-01, told by user)"}}
blocks a Terraform Cloud token|2|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/terraform.md","content":"- State lives behind abcdEFGH1234ij.atlasv1.Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9Zx9 (2026-01, told by user)"}}
allows the name of a Dynatrace token variable|0|{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/dynatrace.md","content":"- The metrics token lives in DT_API_TOKEN, scope metrics.read, format dt0c01.<id>.<secret> (2026-01, told by user)"}}
allows removing a secret|0|{"tool_name":"Edit","tool_input":{"file_path":"/home/u/.claude/rules/portkey.md","old_string":"- Key is sk-test-FAKEFAKEFAKE1234FAKE","new_string":"- The key lives in PORTKEY_API_KEY"}}
allows a key outside the notes|0|{"tool_name":"Write","tool_input":{"file_path":"/home/u/proj/.env","content":"PORTKEY_API_KEY=sk-test-FAKEFAKEFAKE1234FAKE"}}
EOF
  if [ "$fails" -eq 0 ]; then echo "secret guard self-test: ok ($n cases)"; return 0; fi
  return 1
}

read_input() { # INPUT = all of stdin
  # bash's own `read` takes a pipe one byte per system call, which made a large file write wait many
  # seconds on Windows. So it only takes the first 1024 characters, enough for most calls without
  # starting a program; if there is more, one `cat` reads the rest in large blocks.
  local more
  INPUT=""
  IFS= read -r -d '' -n 1024 INPUT || true
  if [ "${#INPUT}" -ge 1024 ]; then
    more=$(cat 2>/dev/null; printf x) || true
    INPUT+=${more%x}
  fi
}

if [ "${1:-}" = "--parse" ]; then   # for the tests: show what the parser took from the input
  read_input; parse
  printf 'TOOL\n%s\nTARGET\n%s\nCMD\n%s\nTEXT\n%s\n' "$TOOL" "$TARGET" "$CMD" "$TEXT"
  exit 0
fi
speed_test() { # how long one real call takes on this machine: a new bash, the input through a pipe, a note to check
  local json i t0 t1 n=5
  json='{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/x.md","content":"'
  for ((i = 0; i < 40; i++)); do json+='- a fact line about a tool, long enough to look like a real note (2026-01, told by user)\n'; done
  json+='"}}'
  now() { if [ -n "${EPOCHREALTIME:-}" ]; then OUT=${EPOCHREALTIME//[!0-9]/}; OUT=$((10#$OUT / 1000)); else OUT=$((SECONDS * 1000)); fi; }
  now; t0=$OUT
  for ((i = 0; i < n; i++)); do printf '%s' "$json" | bash "$0" > /dev/null 2>&1; done
  now; t1=$OUT
  echo "secret guard speed: $(( (t1 - t0) / n )) ms per call"
  # Two numbers that explain the first: what starting any program costs here, and what bash's
  # one-character-at-a-time reading of a pipe costs. They decide how the input is best read.
  now; t0=$OUT
  for ((i = 0; i < n; i++)); do bash -c : > /dev/null 2>&1; done
  now; t1=$OUT
  echo "one program start: $(( (t1 - t0) / n )) ms"
  local chunk=${json:0:4000} x
  now; t0=$OUT
  IFS= read -r -d '' -n 4000 x <<< "$chunk" || true
  now; t1=$OUT
  echo "reading 4000 characters one at a time: $(( t1 - t0 )) ms"
}

if [ "${1:-}" = "--speed" ]; then
  speed_test
  exit 0
fi
if [ "${1:-}" = "--self-test" ]; then
  self_test
  exit $?
fi

read_input
# Fast path: most calls never mention these files.
[[ $INPUT =~ $SCOPE ]] || exit 0
guard
if [ $? -eq 2 ]; then
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$REASON"
fi
exit 0
