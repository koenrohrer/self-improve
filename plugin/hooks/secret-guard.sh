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
# work: the call just goes through. One exception, in hooks.json: a file edit in <home>/.claude/rules/, in self-improve/notes/ or of a CLAUDE.local.md
# is stopped when this script does not start, does not get to its end or takes over 30 seconds. It never prints the secret.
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

# The folder Claude Code uses, as a pattern: .claude, or the one CLAUDE_CONFIG_DIR names. That one is known by its last name (behind a link by both), for a command can write the way
# to it in many forms; a text that names another folder of that name is looked at as well. CIN: the folder with nothing behind it, asked more strictly, for its name may be any word
C='\.claude'; CIN=$C; CONF="${CLAUDE_CONFIG_DIR:-}"
if [ -n "$CONF" ]; then
  case $OSTYPE in msys*|cygwin*) CONF="${CONF//\\//}" ;; esac
  case "$CONF" in /*|[A-Za-z]:/*) ;; *) CONF="${CLAUDE_PROJECT_DIR:-$PWD}/$CONF" ;; esac
  while [[ $CONF == */ && ${#CONF} -gt 1 ]]; do CONF="${CONF%/}"; done
  conf_names() { local LC_ALL=C b n=""; for b in "$CONF" "$(cd -P "$CONF" 2>/dev/null && printf '%s' "$PWD")"; do b="${b##*/}"; [[ $b != *[A-Za-z0-9]* ]] || n+="${n:+|}${b//[^A-Za-z0-9]/[^A-Za-z0-9]+}"; done; NAMES="${n:-CLAUDE_CONFIG_DIR}"; }
  conf_names
  C='(\.claude|CLAUDE_CONFIG_DIR[}]?|(^|[^A-Za-z0-9_.-])('"$NAMES"'))'
  CIN='(\.claude|CLAUDE_CONFIG_DIR[}]?|([/\]|(cd|pushd|Set-Location)[^A-Za-z0-9]{1,4})('"$NAMES"'))'
fi
SCOPE="$C"'[^A-Za-z0-9]{1,4}(rules|skills|self-improve)([^A-Za-z0-9.-]|$)|CLAUDE\.local\.md|'"$C"'[^A-Za-z0-9]{1,4}projects[^A-Za-z0-9]{1,4}[^/\'$' \t\n\r\v\f'']+[^A-Za-z0-9]{1,4}memory([^A-Za-z0-9.-]|$)'
# A shell variable followed by one of the plugin's folders ("$d/rules/x.md", "${D}\\skills\\..."). Looked at
# only when the command also names .claude: the variable may be holding that folder.
VARSCOPE='\$[{]?[A-Za-z_][A-Za-z0-9_:]*[}]?[^A-Za-z0-9]{1,4}(rules|skills|self-improve)([^A-Za-z0-9.-]|$)'
# The folder .claude itself (or a project's folder in it), and behind it a path that begins inside: "cd ~/.claude; ... > rules/x.md". The
# folder the command runs in counts too. Two searches, one behind the other: a single one takes time with the square of the length.
INFOLDER="$CIN"'([/\]+projects([/\]+[^/\[:space:]]+)?)?[/\]*(\\[nrt"]|[^A-Za-z0-9_./\-]|$)'
SHORTPATH='(^|[^A-Za-z0-9_./\$}-])([.][/\]+)*(rules|skills|self-improve|(-|[A-Za-z]--)[A-Za-z0-9._-]*[/\]+memory|memory)([^A-Za-z0-9.-]|$)'
# Into the folder of the projects: behind it every .../memory counts, however the project's own folder is written (a star, a variable, in quotes).
INPROJECTS='('"$C"'[/\]+|(^|[^A-Za-z0-9_./\$}-])([.][/\]+)*)projects([^A-Za-z0-9.-]|$)'
MEMORYPATH='[/\]memory([^A-Za-z0-9.-]|$)'
Q="[\"'\`*]"       # the quoting characters that may surround a value
NQ="[^[:space:]\"'\`*]"
VAL='[A-Za-z0-9/+_.=-]{16,}'

in_scope() { # in_scope TEXT TOOL : does it name one of the plugin's folders? In any capitals: .Claude/Rules is the same folder on a Mac and on Windows
  local r=1 x had=${LC_ALL+x} old=${LC_ALL-}; shopt -s nocasematch; LC_ALL=C      # byte by byte: every pattern here is ASCII, and it is faster
  [[ $1 =~ $SCOPE ]] && r=0
  [ $r = 0 ] || case $2 in Bash|PowerShell|any) if [[ $1 == *.claude* || ( -n $CONF && $1 =~ $C ) ]]; then
    if [[ $1 == *\$* && $1 =~ $VARSCOPE ]]; then r=0
    elif [[ ( $OSTYPE == msys* || $OSTYPE == cygwin* ) && $1 != *rules* && $1 != *skills* && $1 != *self-improve* && $1 != *memory* ]]; then :      # in Git Bash the next search takes 12 ms for 30 KB, these four 2
    elif [[ $1 =~ $INFOLDER ]]; then x=${BASH_REMATCH[0]}; x+=${1#*"$x"}
      if [[ ${x#*"${BASH_REMATCH[0]}"} =~ $SHORTPATH ]]; then r=0
      elif [[ $x =~ $INPROJECTS ]]; then [[ ${x#*"${BASH_REMATCH[0]}"} =~ $MEMORYPATH ]] && r=0; fi
    fi
  fi ;; esac
  shopt -u nocasematch; if [ -n "$had" ]; then LC_ALL=$old; else unset LC_ALL; fi; return $r
}
parse() { # parse: one pass over $INPUT. Sets TOOL, TARGET (the file path), CMD, CWD and TEXT (new content), JSON-escaped.
  # The input is cut at every double quote, in memory, and the pieces are walked once: a piece that
  # ends in an odd number of backslashes ends in an escaped quote, so its string goes on. This takes
  # time in proportion to the input. (A regular expression for a whole JSON string, or cutting the
  # input again at each quote, takes time that grows with the square of its length.)
  local IFS='"' P p idx=-1 mode=out a=0 str="" simple=0 want="" o t k val oldb=0
  (( BASH_VERSINFO[0] < 4 )) && oldb=1
  TOOL=""; TARGET=""; CMD=""; CWD=""; TEXT=""
  set -f; P=($INPUT); set +f
  for p in "${P[@]}"; do
    idx=$((idx + 1))
    # a text full of quotes is mostly pieces that end in one backslash or three, an escaped quote: they are asked for first and in one step
    case $mode$p in i*[!\\]\\|i*[!\\]\\\\\\)
      simple=0; continue ;;
    esac
    if [ "$mode" = out ]; then
      # p is the text between two strings; str is the string before it, P[a..idx-1]
      if [ "$idx" -gt 0 ]; then
        if [ -n "$want" ]; then
          if [ "$simple" = 1 ]; then val=$str
          elif [ "$oldb" = 1 ]; then val="${P[*]:$a:$((idx - a - 1))}\"$str"      # bash 3.2 puts a stray \177 where a joined piece is empty, and only the last one of a string can be
          else val="${P[*]:$a:$((idx - a))}"; fi
          case $want in
            tool_name) [ -n "$TOOL" ] || TOOL=$val ;;
            file_path|notebook_path)
              [ -n "$TARGET" ] || TARGET=$val
              # a file tool writing somewhere else: nothing to check, and no need to walk the content
              if [ -n "$TOOL" ] && [ "$TOOL" != Bash ] && [ "$TOOL" != PowerShell ] && ! in_scope "$TARGET" file; then return 0; fi ;;
            cwd) [ -n "$CWD" ] || CWD=$val ;;
            command) CMD+="${CMD:+$'\n'}$val" ;;
            *) TEXT+="${TEXT:+$'\n'}$val" ;;
          esac
          want=""
        elif [ "$simple" = 1 ]; then
          case $str in
            tool_name|file_path|notebook_path|cwd|command|content|new_string|new_source)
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

made_up() { # values that documentation and tests use: abcdef..., 123456, example, dummy (asked only by the newer rules)
  local rc=1
  shopt -s nocasematch
  [[ $1 =~ abcdef|abc123|012345|123456|^1234|xxxx|example|dummy|sample|placeholder|fake|changeit|somevery|(^|[^a-z])test([^a-z]|$) ]] && rc=0
  # counting runs and well-known constants, as test vectors use them for keys
  [[ $1 =~ 00010203|01020304|00112233|fffefdfc|ffeeddcc|deadbeef|cafebabe|27182818|31415926|aaaaaaaa|11111111 ]] && rc=0
  shopt -u nocasematch
  return $rc
}
test_vector() { # a hex key that counts (40414243..., 0f0e0d0c...) or is mostly zeros: a test value
  local v=$1 z d i a b
  z=${v//[^0fF]/}
  (( ${#z} * 2 > ${#v} )) && return 0
  a=$((16#${v:0:2})); b=$((16#${v:2:2})); d=$((b - a))
  for i in 2 3 4 5 6 7; do
    a=$b; b=$((16#${v:i*2:2}))
    [ $((b - a)) = "$d" ] || return 1
  done
  return 0
}
few_chars() { # true when the value is made of one or two different characters: 1000000, aaaa, 0x0x
  local v=$1 a b
  a=${v:0:1}; v=${v//"$a"/}
  [ -z "$v" ] && return 0
  b=${v:0:1}; v=${v//"$b"/}
  [ -z "$v" ]
}
assigned_secret() { # assigned_secret VALUE [NAME-PREFIX]: true when the value of "password = <value>" reads like a secret
  local v=$1 pre=${2:-} name=${3:-} rc=0
  placeholder "$v" && return 1
  made_up "$v" && return 1
  few_chars "$v" && return 1
  case $v in
    *[\(\)\{\}\[\]\<\>\$%\\\*\|\&]*) return 1 ;;                   # code, a template, a variable
    /*|./*|~*|*://*|@*|\#*|:*|-*) return 1 ;;                       # a path, a URL, an option
    *[![:ascii:]]*) return 1 ;;                                     # a translated label, not a value
  esac
  if [[ $v =~ ^[A-Z][A-Z0-9_]+$ ]]; then                            # THE_NAME_OF_A_VARIABLE, unless it is long with no "_": base32
    [[ $v == *_* || ${#v} -lt 24 ]] && return 1
  fi
  [[ $v =~ ^[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)+$ ]] && return 1      # a vault path
  [[ $v =~ ^[A-Za-z_][A-Za-z0-9_]*(\.|::|-\>)[A-Za-z_] ]] && return 1   # config.password, Foo::bar
  [[ $v =~ ^[a-z]+(-[a-z]+)+$ ]] && return 1                        # the-name-of-something
  [[ $v =~ ^(0x[0-9a-fA-F]+|[0-9]{1,5})$ ]] && return 1             # a small number
  shopt -s nocasematch
  # ordinary words that follow "password:" in code and in prose
  [[ $v =~ ^(true|false|null|none|nil|undefined|yes|no|string|str|text|int|integer|bool|boolean|required|optional|empty|blank|default|value|hidden|prompt|stdin|input|unknown|pending|rotated|expired|disabled|enabled|changed|unset|missing|removed|shared|personal|temporary|username|user|standard|keyword)[!?.:]?$ ]] && rc=1
  # a name that says what it holds: client_secret, secret-refresh-token, passphrase2
  [[ $v =~ ^[A-Za-z0-9_-]+$ && $v =~ pass|secret|token|key|credential ]] && rc=1
  [[ $v =~ password|^(pass|file|env|fd|stdin|plain): ]] && rc=1       # pass:password, env:NAME (openssl and friends)
  # "pass" is a password only next to a user, a service or nothing: start_pass and two_pass are something else
  if [[ $name =~ ^[^A-Za-z]?(pass|pwd?)$ ]]; then
    local p2=${pre%[^A-Za-z0-9]}; p2=${p2##*[^A-Za-z]}
    [[ -z $p2 || $p2 =~ ^(user|db|database|admin|auth|smtp|mail|ftp|ssh|root|login|my|the|proxy|key|store|keystore|truststore|redis|mysql|pg|postgres|mongo|rabbit|amqp|ldap|wifi|api|master|default|new|old|hex)$ ]] || rc=1
  fi
  # the text of a label in a user interface: LABEL_PASSWORD, forgotPassword, password_hint
  [[ $pre =~ label|title|forgot|mandatory|placeholder|hint|msg|message|error|invalid|confirm|change|reset|enter|your|lockroom|show|hide|strength|tooltip|prompt|descr|help|remove|repeat|wrong|weak|strong|missing|required|expired|^no$|^no_ ]] && rc=1
  shopt -u nocasematch
  [ "$rc" = 0 ] || return 1
  # all lower-case letters and short: more likely a word than a value
  [[ $v =~ ^[a-z]+$ ]] && [ "${#v}" -lt 6 ] && return 1
  # "token" is also what parsers and text analysis call a word, so its value has to look generated:
  # letters with digits, or upper and lower case mixed, eight characters or more
  if [[ $name == [Tt][Oo][Kk][Ee][Nn] ]]; then
    [ "${#v}" -ge 8 ] || return 1
    [[ $v =~ [0-9] && $v =~ [A-Za-z] ]] || [[ ${#v} -ge 10 && $v =~ [a-z] && $v =~ [A-Z] ]] || return 1
  fi
  return 0
}
placeholder() { # values that stand in for a secret without being one
  local rc=1
  shopt -s nocasematch
  [[ $1 =~ ^(pass(word|wd)?|pwd|secret|token|changeme|redacted|example|x+|\*+|\.+|\<[^\>]*\>|\{+[^}]*\}+|(your|my)[-_a-z]*|\$\{?[A-Za-z_][A-Za-z0-9_]*\}?|%[A-Za-z_]+%)$ ]] && rc=0
  shopt -u nocasematch
  return $rc
}

name_by_parts() { # true when a string of 16 characters or more reads as a name: words and numbers joined by punctuation
  # Judged by its parts, cut at every character that is not a letter or a digit:
  #   plain   a word (also customerId, RegionCode), a number, a word and then a number (ed25519, node07), a number and
  #           up to three letters (1b, 0300Z), a short form with a count in it (k8s, i18n),
  #           or an id in capital hex digits (how fingerprints and entity ids are written)
  #   heavy   12 characters or more in which letters, capitals and digits keep changing: what a generated value looks like
  # A string with a heavy part is a value. Without one it is a name when at least a third of its letters and digits
  # are in plain parts, so that a short odd piece (1ubuntu1, arm64v8, k8s, prime256v1) does not make a file's name a key.
  # A UUID anywhere in it is a generated value, whatever its groups of four happen to look like (b70c, e724).
  [[ $1 =~ (^|[^0-9A-Fa-f])[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}([^0-9A-Fa-f]|$) ]] && return 1
  local v=$1 p c x t total=0 plain=0 n=0 mixed=0 IFS='-_./:+=@~,;!#$%^&*()[]{}<>?|\\ '
  local parts; set -f; parts=($v); set +f
  IFS=$' \t\n'      # bash 3.2 takes every character in IFS literally inside [[ ]], also the * and [ of a pattern
  for p in "${parts[@]}"; do
    [ -n "$p" ] || continue
    n=$((n + 1)); total=$((total + ${#p}))
    [[ $p == *[0-9]* && $p == *[A-Za-z]* ]] && mixed=$((mixed + 1))
    if [[ $p =~ ^(([a-z]+([A-Z][a-z]+)*|[A-Z]+|([A-Z][a-z]+)+)[0-9]*|[0-9]+([a-z]{1,3}|[A-Z]{1,3})?|[0-9A-F]+|[A-Za-z][0-9][0-9]?[A-Za-z])$ ]]; then plain=$((plain + ${#p})); continue; fi
    [ "${#p}" -ge 12 ] || continue
    if [[ $p =~ ^[0-9a-f]+$ ]]; then [ "${#p}" -ge 16 ] && return 1; continue; fi      # up to 15: the short hash of a commit, an image or a layer in a name
    c=${p//[0-9]/0}; c=${c//[a-z]/l}; c=${c//[A-Z]/U}      # 0, no letter: the next step would take it for one
    x=${c//l0/}; t=$(( (${#c} - ${#x}) / 2 ))
    x=${c//0l/}; t=$(( t + (${#c} - ${#x}) / 2 ))
    x=${c//lU/}; t=$(( t + (${#c} - ${#x}) / 2 ))
    x=${c//U0/}; t=$(( t + (${#c} - ${#x}) / 2 ))
    x=${c//0U/}; t=$(( t + (${#c} - ${#x}) / 2 ))
    [ "$t" -ge 4 ] && [ $((t * 5)) -ge "${#p}" ] && return 1
  done
  # a product key: four groups or more of capitals and digits, most of them with both (K7M2Q-9XB4T-...)
  if [ "$n" -ge 4 ] && [ $((mixed * 2)) -gt "$n" ] && [[ $v =~ ^[A-Z0-9]{4,6}(-[A-Z0-9]{4,6}){3,}$ ]]; then return 1; fi
  [ $((plain * 3)) -ge "$total" ]
}

random_looking() { # long enough, letters and digits mixed, not a NAME_LIKE_THIS, not a path, not a name with numbers in it
  local v=$1
  [ "${#v}" -ge "${2:-16}" ] || return 1
  case $v in *[0-9]*) ;; *) return 1 ;; esac
  case $v in *[A-Za-z]*) ;; *) return 1 ;; esac
  if [[ $v =~ ^[A-Z0-9_]+$ ]]; then
    # capitals and digits only: a constant's name, an id, a fingerprint ... unless letters beyond F and digits keep
    # taking turns with no underscore anywhere, as in a base32 secret
    local c x t
    case $v in *_*) return 1 ;; esac
    [ "${#v}" -ge 16 ] && [[ $v =~ [G-Z] ]] || return 1
    c=${v//[0-9]/d}; x=${c//[A-Z]d/}; t=$(( (${#c} - ${#x}) / 2 ))
    c=${v//[A-Z]/U}; x=${c//[0-9]U/}; t=$(( t + (${#c} - ${#x}) / 2 ))
    [ "$t" -ge 4 ] && return 0
    return 1
  fi
  [[ $v =~ ^[a-z0-9_.-]*/[a-z0-9_./-]*$ ]] && return 1
  if [ "${#v}" -lt 16 ]; then
    # a short value (a password): the test as it was. A name is two words and then more, joined by - or _,
    # or words (each may end in a short number) joined by - _ . / :
    [[ $v =~ ^[A-Za-z]{3,}[_-][A-Za-z]{2,}[_-][A-Za-z0-9_-]+$ ]] && return 1
    [[ $v =~ ^[-_./]?([A-Za-z]+[0-9]{0,4}|[0-9]{1,4})([-_./:]([A-Za-z]+[0-9]{0,4}|[0-9]{1,4}))+$ ]] && return 1
    return 0
  fi
  case $v in *[!A-Za-z0-9]*) name_by_parts "$v" && return 1 ;; esac
  return 0
}

line_secret() { # the newer rules, on one line of text; sets KIND
  local t=$1 rest m v re long=1 named=1
  # First two short looks: is there a long value at all, and does a name stand right before a separator? Most lines have neither, and each expression below costs Git Bash almost a millisecond.
  [[ $t =~ [A-Za-z0-9+/_=-]{24} ]] || long=0
  re="(pass|secret|token|key|credential|pw)[A-Za-z0-9_-]*\\\\?[\"']?\\]?[[:space:]]*[:=]"; shopt -s nocasematch; [[ $t =~ $re ]] || named=0; shopt -u nocasematch
  # "key = <32 or more hex digits>": a raw key, whatever the key is called. All one digit is a test value.
  rest=$t; re="((^|[^A-Za-z])key|secret|seed)[A-Za-z0-9_]*$Q?[[:space:]]*(=>|:=|[:=])[[:space:]]*$Q?([0-9a-fA-F]{32,})([^0-9a-fA-F]|\$)"
  while [ "$long" = 1 ]; do
    shopt -s nocasematch; [[ $rest =~ $re ]]; local hk=$?; shopt -u nocasematch
    [ "$hk" = 0 ] || break
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[4]}
    if ! few_chars "$v" && ! made_up "$v" && ! test_vector "$v"; then KIND="a key"; return; fi
    rest=${rest#*"$m"}
  done

  # A value given to something named like a secret, the way code and config files write it:
  #   password = "x"    TOKEN: x    apikey => 'x'
  # The value is in quotes, or it runs to the end of the line (the "(2026-12, told by user)" that closes a
  # note counts as the end). Whether it is a secret is decided by assigned_secret: no code, no variable
  # name, no placeholder, no ordinary word.
  # The name may carry a prefix (POSTGRES_PASSWORD, userPassword) but must end as a secret's name does:
  # "secretName", "tokenizer" and "password_length" hold something else. "pass", "pw" and "pwd" count
  # only as whole names (user_pass, pw), so that "bypass:" and "compass =" do not.
  local NAME='([A-Za-z0-9_.-]*)(passw(or)?d|passwd|passphrase|secret|token|api[_-]?key|secret[_-]?key|access[_-]?key|credentials?|(^|[^A-Za-z])(pass|pwd?))([_-]?(key|token|secret|value|val|string|str|text|plain|raw|[0-9]+))?'
  local SEP='[[:space:]]*(=>|:=|[:=])[[:space:]]*' NL=$'\n' BQ='\\?["'"'"']'
  # 1: in quotes, as code writes it (also \"name\":\"value\" inside a string, and config["NAME"] = "value")
  # 2: bare, to the end of the line or of the note
  # 3: bare after "=", ended by a quote or an "&": a query string or a command line
  # 4: NAME=value and then a blank, with the name in capitals: a shell variable
  for re in "$NAME($BQ)?\\]?$SEP$BQ([^\"'\`[:space:]\\\\]{4,200})$BQ" \
            "$NAME($BQ)?$SEP([^\"'\`[:space:],;]{4,200})[,;]?[[:space:]]*(\$|$NL|#|//|\\(20[0-9][0-9]-[0-9][0-9], )" \
            "$NAME()=([^\"'\`[:space:],;&\\\\]{4,200})[\"'&\\\\]" \
            "$NAME()=([^\"'\`[:space:],;&\\\\]{4,200})([[:space:]]|\$)"; do
    rest=$t
    while [ "$named" = 1 ]; do
      shopt -s nocasematch; [[ $rest =~ $re ]]; local ah=$?; shopt -u nocasematch
      [ "$ah" = 0 ] || break
      m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[10]}
      [ "$SECONDS" -lt "$LATE_AT" ] || { KIND="$LATE"; return; }            # Git Bash needs seconds for one part full of names
      [[ $re == *'()='* ]] && v=${BASH_REMATCH[9]}
      # the fourth form, NAME=value followed by a blank, is how a shell sets a variable: the name must be in capitals
      if [[ $re == *'([[:space:]]|$)' && $re == *'()='* ]] && [[ ! "${BASH_REMATCH[1]}${BASH_REMATCH[2]}" =~ ^[A-Z0-9_]+$ ]]; then rest=${rest#*"${m:0:${#m}/2}"}; continue; fi
      if assigned_secret "$v" "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}" && ! modifier_of_other "${t%%"$m"*}" "$m"; then KIND="a password, token or secret value"; return; fi
      rest=${rest#*"${m:0:${#m}/2}"}
    done
  done

  # Something called a key, an auth value, a salt, a nonce or a seed, with a long generated value:
  #   azureKey = 'FFc5jn...='    keyAuth: "weQIG4amL7..."    setAppKey("C4BE64C4...")
  rest=$t; re="([A-Za-z0-9_.-]*)(key|auth|verifier|salt|nonce|seed)([A-Za-z0-9_]*)$Q?\\]?([[:space:]]*(=>|:=|[:=])[[:space:]]*|\\()$Q?([A-Za-z0-9+/_=-]{24,200})([^A-Za-z0-9+/_=(-]|\$)"
  while [ "$long" = 1 ]; do
    shopt -s nocasematch; [[ $rest =~ $re ]]; local lk=$?; shopt -u nocasematch
    [ "$lk" = 0 ] || break
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[6]}
    local kpre=${BASH_REMATCH[1]} ksuf=${BASH_REMATCH[3]} kskip=1
    shopt -s nocasematch
    # a public or wrapped key is not a secret; an id, a name or a path is not a key
    [[ $kpre =~ public|pub|peer|encrypted|wrapped|cache|sort|primary|foreign|partition|host|known || $ksuf =~ (id|ids|name|names|url|uri|type|types|method|mode|path|file|len|length|size|hash|pub|public)$ ]] && kskip=0
    shopt -u nocasematch
    if [ "$kskip" = 1 ] && random_looking "$v" 24 && ! made_up "$v" && ! few_chars "$v" && ! { [[ $v =~ ^[0-9a-fA-F]+$ ]] && test_vector "$v"; } && ! { [ -z "$kpre" ] && modifier_of_other "${t%%"$m"*}" "$m"; }; then KIND="a generated key"; return; fi
    rest=${rest#*"${m:0:${#m}/2}"}
  done
}
lower_head() { # bash 3.2 replaces with an eye on capitals even under nocasematch: there head is made lower case first
  (( BASH_VERSINFO[0] >= 4 )) && return
  local c u=ABCDEFGHIJKLMNOPQRSTUVWXYZ l=abcdefghijklmnopqrstuvwxyz
  for ((c = 0; c < 26; c++)); do head=${head//${u:c:1}/${l:c:1}}; done
}
modifier_of_other() { # modifier_of_other <text before the name of a secret> <from the name on>: true when that name only says what something else is for
  # "Azure tenant id for the platform team's credentials: <id>", "Ticket tracking the rotation of the webhook credentials: <id>":
  # the line is about an id or a ticket, and the word "credentials" hangs on it by "for" or "of". Looked at from the
  # last comma, colon, bracket or line break on; a name of a secret before the "for" keeps the line a secret's
  # ("Passphrase for the SSH key: x").
  local seg=${1##*[,;:!?($'\n']} rc=1 line=${1##*$'\n'} head two whole
  local OTHER='id|kid|uuid|guid|arn|ticket|issue|incident|case|commit|hash|sha|checksum|digest|fingerprint|thumbprint|trace|span|build|run|job|link|url|uri|address|email|path|file|folder|version|revision|release|name|alias|number|serial|reference|ref|tag|label|tenant|subscription|workspace|project|region|vault|bucket|group|image|session|record|audit|owner|contact|channel|thread|message|request|order|invoice|date|policy|pipeline|certificate|cert'
  seg=${seg##*". "}; line=${line##*". "}
  shopt -s nocasematch
  # A line that opens with an id is about that id, wherever the name of a secret comes later:
  # "Request id returned when the old API key was revoked: ...", "Workspace id the credential scanner reports into: ...".
  # Not when a secret is named before the id ("private key ID and secret: x"; "key id" and "token id" name ids), nor when every
  # id there is a piece of a path, a file name, an option or a longer name ("Set-Content '/x/ab3_id_9.md' 'token: x'").
  local OWNID='(^|[[:space:]])([^[:space:]/\\-][^[:space:]/\\]*[^A-Za-z[:space:]/\\]|[^A-Za-z[:space:]/\\-])?(ids?|uuid|guid)([^A-Za-z0-9_./\\-]|$)'
  if [[ $line =~ ^(.*[^A-Za-z])?(ids?|uuid|guid)([^A-Za-z]|$) ]]; then
    head=${BASH_REMATCH[1]}; two=${BASH_REMATCH[2]}; lower_head
    head=${head//key vault/}; head=${head//key id/}; head=${head//token id/}; head=${head//credential id/}
    head=${head//secret version/}; head=${head//secret name/}; head=${head//key version/}; head=${head//key name/}; head=${head//token name/}
    case "$head $two" in
      *key*|*secret*|*token*|*passw*|*passphrase*|*pwd*|*credential*) ;;
      *) [[ $line =~ $OWNID ]] && { shopt -u nocasematch; return 0; } ;;
    esac
  fi
  # "n8n login for the admin account uses the password x": what follows a verb is its own statement again
  if [[ $seg =~ [[:space:]](uses|use|using|has|have|holds|needs|takes|requires|with|via)[[:space:]]+([^[:space:]]+[[:space:]]+){0,4}$ ]] && [[ ! $seg =~ [[:space:]](that|which|who)[[:space:]]+(uses|use|has|have|holds|needs|takes|requires)[[:space:]]+([^[:space:]]+[[:space:]]+){0,4}$ ]]; then
    :
  elif [[ $seg =~ ^(.*[A-Za-z][^[:space:]]*)[[:space:]]+(for|of|about|tracking|regarding|holding|containing|storing)[[:space:]] ]]; then
    head=${BASH_REMATCH[1]}; whole=$head; lower_head
    head=${head//key vault/}; head=${head//keyvault/}; head=${head//password manager/}; head=${head//secret manager/}; head=${head//secrets manager/}
    head=${head//key id/}; head=${head//token id/}
    case $head in
      *key*|*secret*|*token*|*passw*|*passphrase*|*pwd*|*credential*) ;;                       # the line is about a secret after all
      so|and|but|also|then|now|or|as|note|fyi|btw|ok|okay|well|yes|please|just|hi|hey|*[!A-Za-z]so|*[!A-Za-z]and|*[!A-Za-z]but|*[!A-Za-z]also|*[!A-Za-z]then|*[!A-Za-z]now) ;;  # "so for the n8n node the token is x": no head before the "for"
      # "Login for the admin portal password: x" is about the password. The words before "for" have to name what else the value could
      # be, unless the name is "credentials": those hang on something else more often than not ("Okta app for the console credentials: ...").
      *) if [[ $2 =~ ^[^A-Za-z]*([A-Za-z]+[_-])*credential || $whole =~ (^|[^A-Za-z])($OTHER)s?([^A-Za-z]|$) ]]; then rc=0; fi ;;
    esac
  fi
  shopt -u nocasematch
  return $rc
}

generated() { # generated VALUE CLOSING-BRACKET: true when what stands in brackets is a value and not the name of one
  placeholder "$1" && return 1
  made_up "$1" && return 1
  if [ "${#1}" -ge 16 ]; then random_looking "$1"; return; fi
  # short, and only in <...>, because {name1} is how code writes a variable: letters and digits take turns, or it is not made of
  # words and numbers (sha256sum, Base64Key, API_KEY_2)
  [ "$2" = ">" ] && random_looking "$1" 8 || return 1
  [[ $1 =~ [A-Za-z][0-9]+[A-Za-z]+[0-9]|[0-9][A-Za-z]+[0-9]+[A-Za-z] ]] && return 0
  [[ ! $1 =~ ^([A-Z]{0,2}[a-z]{2,}|[A-Z]{2,}|[0-9]+|[-_.])+$ ]]
}
unwrap() { # unwrap TEXT: OUT = the text, and under it once more each generated value that stands in brackets, without them and with
  # the words before it, for the rules to judge: "<your-token>" stands for a secret, "<Qw7h...>" is one. Cut at the brackets, not
  # searched with an expression: that took ten seconds for 100 KB of markup.
  local p v c="" first=1 a IFS='<{'
  OUT=$1; set -f; a=($1.); set +f
  for p in "${a[@]}"; do
    v=${p%%[>\}]*}
    if [ "$first" = 0 ] && [ "$v" != "$p" ]; then
      case $v in
        *[[:space:]\"\(\)]*) ;;
        *[0-9]*) if generated "$v" "${p:${#v}:1}"; then
          case $c in *\") v+=\" ;; *\') v+=\' ;; esac               # the quote before the bracket closes after it
          OUT+=$'\n'$c$v
        fi ;;
      esac
    fi
    first=0; c+=$p; [ "${#c}" -le 200 ] || c=${c:${#c}-200}
  done
}
unwrap_round() { # unwrap_round TEXT: adds to OUT the same for a generated value in round brackets that stands right behind ":", "=" or "is", "password: (Qw7h...)".
  # Elsewhere they hold a remark or the arguments of a call. Judged like a short value in <...>: "(none)", "(see 1Password)" and "(OPS-1234)" are no values.
  local p v w x c="" b="(" a named NAMED='pass|pwd|secret|token|key|credential|auth|verifier|salt|nonce|seed|(^|[^a-z])(pw|pat)'
  shopt -s nocasematch; [[ $1 =~ $NAMED ]]; named=$?; shopt -u nocasematch; [ "$named" = 0 ] || return      # no name of a secret: no rule would look at the values
  # Only a line with the name of a secret and the one behind it can hold such a value: the others are left out first, for in a build log each bracket costs time
  local IFS=$'\n' near="" left=0 open=0; set -f; a=(${1//$'\n\n'/$'\n.\n'}); set +f      # a blank line stays one between two others
  shopt -s nocasematch
  for p in "${a[@]}"; do
    if [[ $p =~ $NAMED ]]; then left=1; elif [ "$left" = 1 ]; then left=0
    else [ "$open" = 0 ] || case $p in *[\(\)]*) open=0; case ${p%%\(*} in *\)*) near+=$')\n' ;; esac ;; esac; continue; fi      # the end of a bracket that opened in a line kept
    near+=$p$'\n'; case $p in *[\(\)]*) case ${p##*\(} in *\)*) open=0 ;; *) open=1 ;; esac ;; esac
  done
  shopt -u nocasematch
  case $near in *\(*) set -- "$near" ;; *) return ;; esac
  IFS='('      # b: the text between the last bracket and this one, c: what stands before this one, 200 to 400 signs of it
  set -f; a=($1.); set +f; IFS=$' \t\n'
  for p in "${a[@]}"; do
    case $b in *[:=]|*[:=][[:space:]]|*[[:space:]]is[[:space:]])
      v=${p%%)*}
      [ "$v" = "$p" ] || case $v in *[[:space:]\"\']*) ;; *[0-9]*)
        w=${c##*$'\n'}; case ${w//[[:space:]]/} in ""|[Ii][Ss]) x=${c%$'\n'*}; [ "$x" = "$c" ] || w=${x##*$'\n'}$'\n'$w ;; esac      # its own line, and the one before when it opens the line: a name further up says nothing about the value
        [ "${#w}" -le 200 ] || w=${w:${#w}-200}
        shopt -s nocasematch; [[ $w =~ $NAMED ]]; named=$?; shopt -u nocasematch
        [ "$named" = 0 ] && generated "$v" ">" && OUT+=$'\n'$w$v ;; esac ;;
    esac
    [ "$b" = "(" ] && [ -z "$c" ] && c=$p || c+="($p"
    [ "${#c}" -le 400 ] || c=${c:${#c}-200}
    b=$p
  done
}
typed_password() { # typed_password VALUE [word]: true when the word that stands where a sentence tells a password was made up as one. Stricter than behind "password:", for in a sentence a word
  # with a digit is more often something else: letters and digits take turns, or it is not made of words and numbers (OPS-1234, 2026-01-05), or it is a word and a number that names no method and
  # no place (Falcon88, not SHA256, Argon2id or Section12). A word with a number at its end only with "word": it is as often the name of a thing (Grafana11, Appendix12, Easter2026)
  local v=$1 path='^[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)+$|^[^@]+@[^@]+[.][A-Za-z]+$|^[A-Za-z]+#[0-9]+$' turns='[A-Za-z][0-9]+[A-Za-z]+[0-9]|[0-9][A-Za-z]+[0-9]+[A-Za-z]' method rc
  case $v in [/~\$\#@.%-]*|*://*|*[\(\{\<=]*) return 1 ;; esac      # a path, a variable, an option, code
  random_looking "$v" 6 && ! placeholder "$v" && ! made_up "$v" && ! few_chars "$v" && [[ ! $v =~ $path ]] || return 1
  method='^(sha|md|aes|rsa|hmac|blake|argon|scrypt|bcrypt|oauth|pbkdf|base|ascii|utf|ucs|win|windows|macos|ios|android|chrome|firefox|safari|edge|crc|u?int|float|ed|curve|sec[pt]|prime|chacha|python|py|node|java|ubuntu|debian|postgres|mysql|section|page|step|table|figure|chapter|sprint|build|version|release|rule|policy|ticket|issue|line|level|phase|week|room|host|server|srv|user|port|slot|key|nist|iso|rfc|faq|office|iphone|ipad|galaxy|route|gate|team|group|building|floor|terminal|platform|unit|part|lesson|module)[-_]?[0-9]'
  shopt -s nocasematch; [[ $v =~ $method ]]; rc=$?; shopt -u nocasematch; [ "$rc" = 1 ] || return 1
  [[ $v =~ $turns ]] && return 0
  if [[ $v =~ ^[A-Za-z]*[a-z][A-Za-z]*[0-9]{2,}[A-Za-z]*$ ]]; then [[ -n ${2:-} || $v =~ [0-9][A-Za-z]{3,}$ ]]; return; fi
  [[ ! $v =~ ^([A-Z]{0,2}[a-z]{2,}|[A-Z]{2,}|[0-9]+[A-Za-z]?|[-_.:])+$ ]]
}
SAID_P="(^|[^A-Za-z0-9_-])(passw(or)?d|passphrase)$Q*"; SAID_W="([[:blank:]]+[(]?[A-Za-z0-9][A-Za-z0-9'-]{0,19}[),]?)"
# a word that says that the sentence is about something else than the password itself
SAID_ELSE='(^|[^A-Za-z])(ids?|uuid|guid|hash|checksum|digest|commit|ticket|issue|build|version|policy|rule|manager|vault|store|length|type|name|algorithm|provider|expiry|rotation|field|hint|link|url|path|file|column|variable|line|title|subject|heading|chapter|section|screen|page|dialog|button|message|mail|flow|form|view|route|tests?|api|step|errors?|rate|time|modal|menu|matrix|policie)(s|es)?([^A-Za-z]|$)'
# the same, but a word that may stand in front of the name ("X is the workshop password"), so it counts only behind it
SAID_MORE='(^|[^A-Za-z])(banner|footer|header|logo|icon|background|wallpaper|theme|design|layout|widget|popup|bug|fix|story|epic|task|audit|review|workshop|training|course|lesson|talk|meeting|campaign|contest|quiz|poster|flyer|leaflet|event|report|statistic|stats|article|guide|manual|tutorial|video|module|plugin|library|package|generator|checker|standard|guideline|change|encryption|hashing|storage|strength|meter|prompt|reset|history|sync|help|hotline|desk|box|tool|job|newsletter|survey|month|tip|idea|agenda|summary|advice|changelog)(s|es)?([^A-Za-z]|$)'
SAID_FILL='^([[:blank:]]+(was|is|has|have|had|been|get|got|gets|gotten|just|now|again|temporarily|finally|already|recently|also|currently|actually|then|today|once|only|simply|still|inside|should|will|must|be|to))*[[:blank:]]*-?$'      # words between the name and "changed to" or "reads" that name nothing
SAID_NOT='(^|[^A-Za-z])(ids?|hash|commit|ticket|issue|reset|forgot|forgotten|change|changed|rotate|rotated|no|not|without|missing|wrong|weak)([^A-Za-z]|$)'      # the same in front of the name, in a line that is only a title
said_password() { # said_password LINE: sets KIND when it tells a password in a plain way with no ":", "=" or "is" before the value (experiment 351):
  # "the password was changed to X", "the password reads X", "password [X]", "X is the password". Each is asked for only where its own letters stand
  local t=$1 re v a hit
  case $t in *[Gg][Ee][Dd]*[[:blank:]][Tt][Oo][[:blank:]]*|*[Ss][Ee][Tt]*[[:blank:]][Tt][Oo][[:blank:]]*|*[TtHh][Ee][Dd]*[[:blank:]][Tt][Oo][[:blank:]]*|*[Rr][Ee][Aa][Dd][Ss][[:blank:]]*)
    re="$SAID_P($SAID_W{0,8})[[:blank:]]+((changed|set|reset|updated|switched)([[:blank:]]+(back|again|today|yesterday|from([[:blank:]]+[A-Za-z0-9'-]+){1,3}),?)?[[:blank:]]+to|reads)[[:blank:]]+$Q*($NQ{6,})"
    said "$t" "$re" 4 11 bare && return ;;
  esac
  case $t in *[\"\'\`*DdEe]\[*|*[\"\'\`*DdEeSs[:blank:]][[:blank:]]\[*) re="$SAID_P([[:blank:]]+is)?[[:blank:]]*\\[$Q*([^][[:space:]\"'\`*]{6,})$Q*\\]([^(]|\$)"; said "$t" "$re" 4 5 && return ;; esac
  case $t in *[[:blank:]][Ii][Ss][[:blank:]]*[Pp][Aa][Ss][Ss][WwPp]*|*[[:blank:]][Ww][Aa][Ss][[:blank:]]*[Pp][Aa][Ss][Ss][WwPp]*|*[[:blank:]][Bb][Ee][Cc][Aa][Mm][Ee][[:blank:]]*[Pp][Aa][Ss][Ss][WwPp]*|*[[:blank:]][BbAa][EeSs][[:blank:]]*[Pp][Aa][Ss][Ss][WwPp]*|*[Tt]\'[Ss][[:blank:]]*[Pp][Aa][Ss][Ss][WwPp]*)
    re="(^|[[:space:]\"'\`*(])($NQ{6,})$Q*([[:blank:]]+-)?[[:blank:]]+(is|was|became|will[[:blank:]]+be|as|that's|that[[:blank:]]+is)[[:blank:]]+((now|still|again|currently|also|just|always|actually)[[:blank:]]+)?(the|our|my|a|your)($SAID_W{0,3})[[:blank:]]+(passw(or)?d|passphrase)([[:blank:]]+(for|of|on|to|in|at|there|now|since|and|until|you|we|i|he|she|they|it|that|which|if|when|till|by|but|so|because|as|only|instead|too|here|from|with|after|again|today|this)([^A-Za-z]|\$)|[^A-Za-z0-9_[:blank:]-]|[[:blank:]]*\$)"
    said "$t" "$re" 8 2 word && return ;;
  esac
}
said() { # said LINE EXPRESSION WORDS VALUE [word|bare]: does the line say it so, and is the value one? WORDS and VALUE are the numbers of the brackets that hold them. A word with a number at its end
  # (Grafana11) is as often the name of a thing: it counts with "word", with "bare" when no other thing is named between, and else not
  local rest=$1 m v a w y
  shopt -s nocasematch
  while [[ $rest =~ $2 ]]; do
    m=${BASH_REMATCH[0]}; a=${BASH_REMATCH[$3]}; v=${BASH_REMATCH[$4]};
    for w in for of on in at from to under behind inside below near you we that which; do a=${a%%[[:blank:]]$w[[:blank:]]*}; done      # behind "for" and the like: what the password is for
    if [[ ! $a =~ $SAID_ELSE && ( ${5:-} = word || ! $a =~ $SAID_MORE ) ]]; then
      y=${5:-}; [[ $y = bare && ! $a =~ $SAID_FILL ]] && y=""
      shopt -u nocasematch
      while :; do case $v in *[].,\;:\)?\\]) v=${v%?} ;; *) break ;; esac; done
      typed_password "$v" "$y" && ! modifier_of_other "${1%%"$m"*}" "$m" && { KIND="a password"; return 0; }
      shopt -s nocasematch
    fi
    rest=${rest#*"${m:0:${#m}/2 + 1}"}
  done
  shopt -u nocasematch; return 1
}
find_secret() { # find_secret <text>: sets KIND to the kind of secret found, or to nothing
  local t=$1 rest m v re
  KIND=""      # each rule first asks for the fixed letters in it: that costs Git Bash next to nothing, and an expression over a whole part some milliseconds
  re='-----BEGIN [A-Z ]*PRIVATE KEY( BLOCK)?-----'; [[ $t == *-----BEGIN* ]] && [[ $t =~ $re ]] && { KIND="a private key"; return; }
  re='(^|[^A-Za-z0-9])(AKIA|ASIA)[0-9A-Z]{16}([^A-Za-z0-9]|$)'; [[ $t == *A[KS]IA* ]] && [[ $t =~ $re ]] && { KIND="an AWS access key"; return; }
  re='(^|[^A-Za-z0-9])(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})'; [[ $t == *gh[pousr]_* || $t == *github_pat_* ]] && [[ $t =~ $re ]] && { KIND="a GitHub token"; return; }
  re='(^|[^A-Za-z0-9])xox[abeprs]-[A-Za-z0-9-]{10,}'; [[ $t == *xox[abeprs]-* ]] && [[ $t =~ $re ]] && { KIND="a Slack token"; return; }
  re='(^|[^A-Za-z0-9])AIza[0-9A-Za-z_-]{30,}'; [[ $t == *AIza* ]] && [[ $t =~ $re ]] && { KIND="a Google API key"; return; }
  re='(^|[^A-Za-z0-9])eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{6,}'; [[ $t == *eyJ*.*.* ]] && [[ $t =~ $re ]] && { KIND="a signed token (JWT)"; return; }
  re='(^|[^A-Za-z0-9])(sk|pk|rk)_(live|test|prod)_[A-Za-z0-9]{10,}'; [[ $t == *[spr]k_[ltp]* ]] && [[ $t =~ $re ]] && { KIND="an API key"; return; }
  re='(^|[^A-Za-z0-9])(glpat-[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{30,}|npm_[A-Za-z0-9]{30,})'; [[ $t == *glpat-* || $t == *hf_* || $t == *npm_* ]] && [[ $t =~ $re ]] && { KIND="an access token"; return; }
  re='(^|[^A-Za-z0-9])dt0[a-z][0-9]{2}\.[A-Z0-9]{24}\.[A-Z0-9]{64}'; [[ $t == *dt0[a-z]* ]] && [[ $t =~ $re ]] && { KIND="a Dynatrace token"; return; }
  re='(^|[^A-Za-z0-9])[A-Za-z0-9]{76}AZDO[A-Za-z0-9]{4}([^A-Za-z0-9]|$)'; [[ $t == *AZDO* ]] && [[ $t =~ $re ]] && { KIND="an Azure DevOps token"; return; }
  re='(^|[^A-Za-z0-9])[A-Za-z0-9_~.-]{3}[0-9]Q~[A-Za-z0-9_~.-]{31,34}([^A-Za-z0-9_~.-]|$)'; [[ $t == *[0-9]Q~* ]] && [[ $t =~ $re ]] && { KIND="an Azure client secret"; return; }
  re='(^|[^A-Za-z0-9])[A-Za-z0-9]{14}\.atlasv1\.[A-Za-z0-9_-]{60,}'; [[ $t == *.atlasv1.* ]] && [[ $t =~ $re ]] && { KIND="a Terraform Cloud token"; return; }
  re='(^|[^A-Za-z0-9])n8n_api_[A-Za-z0-9]{20,}'; [[ $t == *n8n_api_* ]] && [[ $t =~ $re ]] && { KIND="an n8n API key"; return; }
  # Formats with a fixed opening that experiment 145 found missing, in one expression so that the cost is one match.
  re='(^|[^A-Za-z0-9])(hvs\.[A-Za-z0-9_-]{24,}|pypi-AgEI[A-Za-z0-9_-]{20,}|dckr_pat_[A-Za-z0-9_-]{20,}|SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}|dapi[0-9a-f]{32}|lin_api_[A-Za-z0-9]{32,}|shp(at|ca|pa|ss)_[0-9a-f]{32}|key-[0-9a-f]{32}|GOCSPX-[A-Za-z0-9_-]{20,}|AGE-SECRET-KEY-1[A-Z0-9]{50,}|SK[0-9a-f]{32}|[0-9]{8,10}:AA[A-Za-z0-9_-]{33}|[MNO][A-Za-z0-9_-]{23,25}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27,}|IQoJb3JpZ2luX2Vj[A-Za-z0-9+/=]{50,})([^A-Za-z0-9_-]|$)'
  case $t in *hvs.*|*pypi-AgEI*|*dckr_pat_*|*SG.*|*dapi*|*lin_api_*|*shp??_*|*key-*|*GOCSPX-*|*AGE-SECRET-KEY-1*|*SK*|*:AA*|*IQoJb3JpZ2luX2Vj*|*.??????.*) [[ $t =~ $re ]] && { KIND="an access token"; return; } ;; esac
  case $t in *hooks.slack.com/services/*) re='hooks\.slack\.com/services/T[A-Z0-9]+/B[A-Z0-9]+/[A-Za-z0-9]{20,}'; [[ $t =~ $re ]] && { KIND="a Slack webhook address"; return; } ;; esac
  case $t in *sig=*)                      re='[?&]sig=[A-Za-z0-9%+/=]{30,}';                                      [[ $t =~ $re ]] && { KIND="a signed address (SAS)"; return; } ;; esac
  case $t in *client-key-data:*)          re='client-key-data:[[:space:]]*[A-Za-z0-9+/=]{40,}';                   [[ $t =~ $re ]] && { KIND="a private key"; return; } ;; esac

  case $t in *[\<\{]*) case $t in *[\>\}]*) unwrap "$t"; t=$OUT ;; esac ;; esac
  # Is one of the words that name a secret in the text at all, in any of the three lists below? Most notes have none, and then one look does for the three.
  local word=0; shopt -s nocasematch; case $t in *pass*|*pw*|*secret*|*token*|*key*|*credential*|*auth*|*verifier*|*salt*|*nonce*|*seed*|*pat*) word=1 ;; esac; shopt -u nocasematch
  re='[:=][[:space:]]?\(|[[:space:]]is[[:space:]]\('; [ "$word" = 1 ] && [[ $t =~ $re ]] && { OUT=$t; unwrap_round "$t"; t=$OUT; }

  rest=$t; re='(^|[^A-Za-z0-9])(sk|pk|rk)-([A-Za-z0-9_-]{12,})'
  while [[ $rest == *[spr]k-* && $rest =~ $re ]]; do
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[3]}
    case $v in *[0-9]*) KIND="an API key"; return ;; esac
    rest=${rest#*"$m"}
  done

  rest=$t; re='([Bb]earer|[Bb]asic)[[:space:]]+([A-Za-z0-9._~+/=-]{20,})'
  while [[ $rest == *[Bb]earer* || $rest == *[Bb]asic* ]] && [[ $rest =~ $re ]]; do
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[2]}
    if random_looking "$v" && ! placeholder "$v"; then KIND="a bearer token"; return; fi
    rest=${rest#*"$m"}
  done

  rest=$t; re='[A-Za-z][A-Za-z0-9+.-]*://([^/[:space:]:@"]*):([^/[:space:]@"]{4,})@'
  while [[ $rest == *://*:*@* && $rest =~ $re ]]; do
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[2]}
    if [ "${#v}" -ge 6 ]; then
      if ! placeholder "$v"; then KIND="a password inside a URL"; return; fi
    elif [ "$v" != "${BASH_REMATCH[1]}" ] && ! placeholder "$v" && ! made_up "$v" && [[ ! $v =~ ^(pass|pwd|pw|user|root|admin|guest|[0-9]+)$ ]] && [[ $v != *[%\$\{\}\<\>]* ]]; then
      KIND="a password inside a URL"; return
    fi
    rest=${rest#*"$m"}
  done

  # Is there one that the expressions below know? Asked once, cheaply.
  local hasname=0
  [ "$word" = 0 ] || { shopt -s nocasematch; case $t in *key*|*secret*|*token*|*passw*|*passphrase*|*pwd*|*credential*|*[[:space:]]pat[!A-Za-z]*) hasname=1 ;; esac; shopt -u nocasematch; }

  # "password: x", "password = x" and, as people write it in a sentence, "the password is x"
  rest=$t; re="(passw(or)?d|passphrase)$Q*([[:space:]]+[(]?[A-Za-z][A-Za-z0-9'-]{0,19}[)]?){0,6}[[:space:]]*([:=]|[[:space:]]is[[:space:]])[[:space:]]*$Q*($NQ{6,})"
  local pre="(passw(or)?d|passphrase)[]\"'\`*()A-Za-z0-9[:space:]-]*([:=]|[[:space:]]is[[:space:]])"      # the same without counting, which is what costs
  while [ "$hasname" = 1 ]; do
    shopt -s nocasematch; [[ $rest == *pass* && $rest =~ $pre && $rest =~ $re ]]; local hit=$?; shopt -u nocasematch
    [ "$hit" = 0 ] || break
    m=${BASH_REMATCH[0]}; v=${BASH_REMATCH[5]}
    case $v in *\(*|\{SHA*|\{SSHA*|\$2[aby]\$*|\$[156]\$*|\$apr1\$*) rest=${rest#*"$m"}; continue ;; esac     # code, or a stored hash
    shopt -s nocasematch; [[ $m =~ ^(passw(or)?d|passphrase)s?[[:blank:]]+(names?|types?|versions?|hash|length|policy|manager|algorithm|provider|vault|store|expiry|rotation)([^A-Za-z]|\$) ]]; hit=$?; shopt -u nocasematch
    if [ "$hit" = 0 ]; then rest=${rest#*"$m"}; continue; fi                                                # "password manager", "password policy": not the password
    shopt -s nocasematch; [[ $m =~ [[:space:]](ids?|uuid|guid)[[:blank:]]*([:=]|[[:blank:]]is[[:blank:]])[[:space:]]*$Q*[^[:space:]]*$ ]]; hit=$?; shopt -u nocasematch
    if [ "$hit" = 0 ]; then rest=${rest#*"$m"}; continue; fi                                                # "... password current version id: ...": an id
    if random_looking "$v" 6 && ! placeholder "$v" && ! modifier_of_other "${t%%"$m"*}" "$m"; then KIND="a password"; return; fi
    rest=${rest#*"$m"}
  done

  # Formats with a fixed opening: an NKEY seed (NATS) and an NTLM message.
  re='(^|[^A-Za-z0-9])S[ACNOPUX][A-Z2-7]{56}([^A-Za-z0-9]|$)'; [[ $t == *S[ACNOPUX]* ]] && [[ $t =~ $re ]] && { KIND="an NKEY seed"; return; }
  re='(^|[^A-Za-z0-9+/])TlRMTVNTUAA[A-Za-z0-9+/=]{20,}'; [[ $t == *TlRMTVNTUAA* ]] && [[ $t =~ $re ]] && { KIND="an NTLM token"; return; }

  # The newer rules look at one line at a time, and only at lines that name something secret-like, so a
  # large file costs little. A very long line is looked at in pieces.
  local ln piece lines named near=$t pend="" alone=0 hit v KW='pass|pwd|secret|token|key|credential|auth|verifier|salt|nonce|seed|(^|[^a-z])pw'
  local ONLY="^[[:space:]]*(([-*>]+|•)[[:blank:]]+|[0-9]+[.)][[:blank:]]+)?$Q*($NQ{6,})$Q*([[:blank:]]+\\([^)]*\\))?[[:space:]]*\$"
  local ALONE="^[[:space:]]*([-*>#]+[[:blank:]]+|•[[:blank:]]+|[0-9]+[.)][[:blank:]]+)?$Q*(([A-Za-z][A-Za-z0-9'-]*,?[[:blank:]]+(-[[:blank:]]+)?){0,5})([Pp][Aa][Ss][Ss][Ww]([Oo][Rr])?[Dd]|[Pp][Aa][Ss][Ss][Pp][Hh][Rr][Aa][Ss][Ee])$Q*,?(([[:blank:]]+[(]?[A-Za-z0-9][A-Za-z0-9'-]*[),]?|[[:blank:]]+[(][^()]*[)]|[[:blank:]]+-){0,6})$Q*[[:blank:]]*[-:]?$Q*[[:space:]]*\$"
  named=1; [ "$word" = 0 ] || { shopt -s nocasematch; case $t in *pass*|*pwd*|*secret*|*token*|*key*|*credential*|*auth*|*verifier*|*salt*|*nonce*|*seed*) named=0 ;; *pw*) [[ $t =~ $KW ]]; named=$? ;; esac; shopt -u nocasematch; }
  if [ "$named" = 0 ]; then
    near=""      # for the last two rules: only the lines that can hold a match: one with a name and the next one that is not blank, when a long value stands in one of them
    local IFS=$'\n'; set -f; lines=($t); set +f; IFS=$' \t\n'     # split into lines in memory: reading 250 KB line by line is slow
    shopt -s nocasematch
    for ln in "${lines[@]}"; do
      if [[ $alone != 0 ]]; then case $ln in *[![:space:]\`]*)      # the line before was the name of a password and nothing else: is this one a value and nothing else?
        hit=$alone; alone=0; if [[ $ln =~ $ONLY ]]; then v=${BASH_REMATCH[3]}; shopt -u nocasematch; [ "$hit" = 1 ] && hit=word || hit=""; typed_password "$v" "$hit" && { KIND="a password"; return; }; shopt -s nocasematch; fi ;;
      esac; fi      # set and unset only around a line that counts: in a build log of thousands the two cost more than the look
      case $ln in *pass*|*pwd*|*secret*|*token*|*key*|*credential*|*auth*|*verifier*|*salt*|*nonce*|*seed*) hit=0 ;; *pw*) [[ $ln =~ $KW ]]; hit=$? ;; *) hit=1 ;; esac      # the letters first: an expression is built anew for every line
      if [ "$hit" = 0 ]; then
        if [[ $ln =~ $VAL ]]; then near+=$pend$'\n'$ln; pend=$'\n'; else pend=$'\n'$ln; fi      # pend: what the next line needs in front of it
      else
        case $ln in
          *[[:space:]]pat[!A-Za-z]*|pat[!A-Za-z]*) if [[ $ln =~ $VAL ]]; then near+=$pend$'\n'$ln; pend=$'\n'; else pend=$'\n'$ln; fi ;;
          *) [ -z "$pend" ] || case $ln in *[![:space:]]*) [[ ! $ln =~ $VAL ]] || near+=$pend$'\n'$ln; pend="" ;; esac ;;
        esac
        continue
      fi
      shopt -u nocasematch
      case $ln in *[Pp][Aa][Ss][Ss][WwPp]*)
        if [[ ${#ln} -lt 200 && $ln =~ $ALONE ]]; then v=${BASH_REMATCH[7]}; m=${BASH_REMATCH[2]}; shopt -s nocasematch; [[ $v =~ ^[[:blank:]]+(for|of|on|in|at|to)[[:blank:]] ]] && v=""; if [[ ! $v =~ $SAID_ELSE && ! $v =~ $SAID_MORE && ! $m =~ $SAID_NOT ]]; then alone=1; [[ $v =~ $SAID_FILL ]] || alone=2; fi; shopt -u nocasematch; fi ;;
      esac
      while [ -n "$ln" ]; do
        piece=${ln:0:3000}
        case $piece in *[Pp][Aa][Ss][Ss][WwPp]*) case $piece in *[0-9]*) said_password "$piece"; [ -z "$KIND" ] || return ;; esac ;; esac
        case $piece in *[:=\(]*) line_secret "$piece" ;; esac       # each of its rules needs one of the three; asking first saves most of the time
        [ -n "$KIND" ] && return
        [ "${#ln}" -gt 3000 ] && ln=${ln:2700} || ln=""
      done
      shopt -s nocasematch
    done
    shopt -u nocasematch
  fi

  # "<name of a secret> : <value>", "<name> = <value>", "<name> is <value>", and "key is <value>".
  # Between the name and the separator: up to twelve pieces on the same line, of any kind but a ":" or "=" and
  # not ending a sentence ("Dynatrace API token for metric ingest, prod tenant: x", "npm token for the @acme scope: x").
  # The separator may also be a dash, an arrow or "equals"; and the value may follow the name directly, or
  # after one bracket ("Datadog API key x", "Redis password (cache cluster, prod) x").
  # The value is what follows the last separator in the match, as before.
  local GAP="([[:blank:]]+(\\([^)]{1,60}\\)[,]?|[^[:space:]:=]{0,39}[^[:space:]:=.;!?])){0,12}" SEPS="(:|=|[[:blank:]]is[[:blank:]]|[[:blank:]](-|--|->|=>|equals|holds|set[[:blank:]]+to|stored[[:blank:]]+as|saved[[:blank:]]+as)[[:blank:]])"
  local NAMES="((api|access|account|secret|private|auth|license|signing|encryption)[ _-]?key|secret|token|passw(or)?d|passphrase|pwd|credentials?|[[:space:]](key|pat))"
  local last="^.*(:|=|[[:space:]]is[[:space:]]|[[:space:]](-|--|->|=>|equals|holds|set[[:space:]]+to|stored[[:space:]]+as|saved[[:space:]]+as)[[:space:]]|[[:space:]]|[\"'\`*])($VAL)\$"
  # A word right behind the name that says the line is about something the secret has, not the secret:
  # "key id", "token id", "password manager", "secret name", "Key Vault". And a value behind "SHA256:" is a fingerprint.
  local ATTR="^[[:space:]]*(((api|access|account|secret|private|auth|license|signing|encryption)[ _-]?)?(key|token|credential)s?[[:blank:]]+ids?|((api|access|account|secret|private|auth|license|signing|encryption)[ _-]?)?(key|secret|token|passw(or)?d|passphrase|pwd|credential)s?[[:blank:]]+(names?|types?|versions?|fingerprints?|thumbprints?|hash|length|policy|algorithm|provider|expiry|rotation|records?|owner))([^A-Za-z]|\$)"
  local HOLDER="^[[:space:]]*((api|access|account|secret|private|auth|license|signing|encryption)[ _-]?)?(key|secret|token|passw(or)?d|passphrase|pwd|credential)s?[[:blank:]]+(vault|store|manager)([^A-Za-z]|\$)"
  # A label that ends in "id" names an id, whatever stands before it ("secret lease id for the database credentials: ...");
  # an AppRole's "secret id" is the one id that is a secret.
  local ENDSID="[[:space:]](ids?|uuid|guid)([[:blank:]]*(:|=|[[:blank:]]is[[:blank:]])[[:space:]]*$Q*[^[:space:]]*\$|[[:blank:]]+(for|of|on|in|used|holding)[[:blank:]])" SECRETID="secret[ _-]?ids?([[:blank:]]*(:|=|[[:blank:]]is[[:blank:]])[[:space:]]*$Q*[^[:space:]]*\$|[[:blank:]]+(for|of|on|in|used|holding)[[:blank:]])"
  local PRINT="((sha[0-9]+|md5)[[:blank:]]*:[[:blank:]]*|(ssh-(rsa|dss|ed25519)|ecdsa-sha2-[a-z0-9-]+)[[:blank:]]+|[[:space:]:=]age1)$Q*[^[:space:]]*\$"
  local SUM="^[^(]*\\((sha-?[0-9]+|md5|checksum|hash|digest|fingerprint)[[:blank:]a-z]*\\)[[:blank:]]*(:|=|[[:blank:]]is[[:blank:]])[[:space:]]*$Q*[0-9a-f]{32,128}\$"      # "token (sha256) = <checksum>"
  # ... and a public key is not a secret: "public key", an age recipient (age1...), an SSH key line. ("public API key" is one.)
  local PUBLIC="(public|pub)[[:space:]]*\$" CALL="(^|[^A-Za-z0-9])[bfruBFRU]?[\"'\`][^\"'\`]*\$"
  for re in "$NAMES[,)]?$Q*$GAP[[:blank:]]*$SEPS[[:space:]]*$Q*$VAL" \
            "$NAMES$Q*([[:blank:]]+\\([^)]{1,60}\\))?[[:blank:]]+$Q*$VAL"; do
    rest=$t
    while [ "$hasname" = 1 ]; do      # first a look at the few lines of near: Git Bash needs some 25 ms for a whole part
      shopt -s nocasematch; [[ $near =~ $re && $rest =~ $re ]]; local hit=$?; shopt -u nocasematch
      [ "$hit" = 0 ] || break
      m=${BASH_REMATCH[0]}
      # "key: x" and "key = x" with nothing between belong to the rules for code and config above, which know a test key
      if [[ $m =~ ^[[:space:]][Kk][Ee][Yy][[:space:]]*[:=] ]]; then rest=${rest#*"$m"}; continue; fi
      shopt -s nocasematch; [[ $m =~ $PRINT || $m =~ $SUM || ( $m =~ $ENDSID && ! $m =~ $SECRETID ) ]]; hit=$?; shopt -u nocasematch
      if [ "$hit" = 0 ]; then rest=${rest#*"$m"}; continue; fi
      # a name inside a bracket that is still open is a remark ("API key id (not the key value) is ..."),
      # but not inside a quote that is still open: that is the text of a call, write('- token is x'), sub(/a/, "token is x")
      v=${rest%%"$m"*}; v=${v##*\)}
      case $v in *\(*) if [[ ! ${v##*\(} =~ $CALL ]]; then rest=${rest#*"${m:0:5}"}; continue; fi ;; esac
      # Behind a vault, a store or a manager the search goes on, so that a secret named later on the line is still found
      # ("Key Vault secret is x"). A public key is not a secret either.
      shopt -s nocasematch; [[ $m =~ $HOLDER || $m =~ $ATTR || ( $m =~ ^[[:space:]]key && ${rest%%"$m"*} =~ $PUBLIC ) ]]; hit=$?; shopt -u nocasematch
      if [ "$hit" = 0 ]; then rest=${rest#*"${m:0:5}"}; continue; fi
      v=$m; [[ $m =~ $last ]] && v=${BASH_REMATCH[3]}
      if random_looking "$v" && ! placeholder "$v" && ! modifier_of_other "${t%%"$m"*}" "$m"; then KIND="a key, token or password value"; return; fi
      rest=${rest#*"$m"}
    done
  done
}

conf_dirs() {  # CD: the folders whose settings count: the one CLAUDE_CONFIG_DIR names once it has some, or else ~/.claude (lib/old-notes.sh)
  CD=(); if [ -n "$CONF" ] && [ -f "$CONF/self-improve/settings.md" ]; then CD=("$CONF"); return; fi
  [ -z "${HOME:-}" ] || CD+=("$HOME/.claude"); [ -z "${USERPROFILE:-}" ] || CD+=("$USERPROFILE/.claude"); [ "${#CD[@]}" -gt 0 ] || CD=("")
}
guard_off() { # true when the user switched the guard off in settings.md, read as setting() in si.sh reads it: the last line wins, and one behind a "#" is none
  local home line v CD; conf_dirs
  [ -z "${SECRET_GUARD_IGNORE_SETTINGS:-}" ] || return 1
  for home in "${CD[@]}"; do
    [ -n "$home" ] && [ -f "$home/self-improve/settings.md" ] || continue
    v=""
    while IFS= read -r line || [ -n "$line" ]; do line="${line#$'\xef\xbb\xbf'}"; [[ $line =~ ^[[:space:]]*-?[[:space:]]*secret_guard:[[:space:]]*(.*[^[:space:]]) ]] && v="${BASH_REMATCH[1]}"; done < "$home/self-improve/settings.md"
    [ "$v" = off ] && return 0
  done
  return 1
}

ask_mode() { # true when the user wants to be asked before a note is written
  local home line m CD; conf_dirs
  for home in "${CD[@]}"; do
    [ -n "$home" ] && [ -f "$home/self-improve/settings.md" ] || continue
    m=""
    while IFS= read -r line || [ -n "$line" ]; do line="${line#$'\xef\xbb\xbf'}"; [[ $line =~ ^[[:space:]]*-?[[:space:]]*mode:[[:space:]]*(.*[^[:space:]]) ]] && m="${BASH_REMATCH[1]}"; done < "$home/self-improve/settings.md"
    [ "$m" = ask ] && return 0
  done
  return 1
}

LT=""; GT=""                                                       # what \u003c and \u003e become in unescape; empty: a letter, like every other escape
LATE="more than could be checked in time"; LATE_AT=7      # seconds. For the plugin's own saves and for other apps, which wait 10; a call of Claude Code, which waits 30, gets 15 (at the end of this file)
find_in_parts() { # find_in_parts TEXT: find_secret, for a long text on one part after the other, so that the time grows with its length and
  # not with the square of it (bash 3.2: over twenty seconds for 200 KB, and a hook that takes too long stops nothing).
  # Parts end at a line's end, or else at a space, and begin some lines before the end of the last one.
  local t=$1 n at=0 part next had=${LC_ALL+x} old=${LC_ALL-}
  LC_ALL=C; n=${#t}
  while :; do
    LC_ALL=C; part=${t:at:6000}; next=$n
    if [ $((at + 6000)) -lt "$n" ]; then
      case $part in *$'\n'*) part=${part%$'\n'*} ;; *' '*) part=${part% *} ;; esac
      [ "${#part}" -gt 1000 ] || part=${t:at:6000}
      next=$((at + ${#part} - 600))
    fi
    if [ -n "$had" ]; then LC_ALL=$old; else unset LC_ALL; fi
    if [ "$at" -gt 0 ]; then case ${part:0:500} in *$'\n'*) part=${part#*$'\n'} ;; esac; fi
    find_secret "$part"
    [ -z "$KIND" ] && [ "$next" -lt "$n" ] || return 0
    # hooks.json gives the guard 30 seconds, and past them the app lets the write through: a text that takes longer than LATE_AT is refused instead
    [ "$SECONDS" -lt "$LATE_AT" ] || { KIND="$LATE"; return 0; }
    at=$next
  done
}
plain_signs() { # plain_signs TEXT, in the C locale: OUT = the text with "-" for a long dash and "->" for an arrow (separators in front of a value), a plain
  # blank for every other kind, and without the signs that nobody sees: a copied "token: <one of them>x" hid its value. Cut at the first byte of
  # those signs and walked once, so that a long text takes no longer than its length.
  local b p a first IFS=$' \t\n'
  OUT=$1
  for b in $'\xe2' $'\xc2' $'\xef\xbb\xbf' $'\xe3\x80\x80' $'\xe1\x9a\x80'; do
    case $OUT in *"$b"*) b=${b:0:1} ;; *) continue ;; esac
    set -f; IFS=$b; a=($OUT.); IFS=$' \t\n'; set +f
    OUT=""; first=1
    for p in "${a[@]}"; do
      if [ "$first" = 1 ]; then OUT=$p; first=0; continue; fi
      case $b$p in
        $'\xe2\x80\x93'*|$'\xe2\x80\x94'*) OUT+=-${p#??} ;;
        $'\xe2\x86\x92'*) OUT+="->${p#??}" ;;
        $'\xc2\xa0'*|$'\xc2\x85'*) OUT+=" ${p#?}" ;;
        $'\xe2\x80'[$'\x80'-$'\x8a'$'\xa8'$'\xa9'$'\xaf']*|$'\xe2\x81\x9f'*|$'\xe3\x80\x80'*|$'\xe1\x9a\x80'*) OUT+=" ${p#??}" ;;
        $'\xc2\xad'*) OUT+=${p#?} ;;
        $'\xe2\x80'[$'\x8b'-$'\x8f'$'\xaa'-$'\xae']*|$'\xe2\x81'[$'\xa0'-$'\xaf']*|$'\xef\xbb\xbf'*) OUT+=${p#??} ;;
        *) OUT+=$b$p ;;
      esac
    done
    OUT=${OUT%.}
  done
  # What is left of the byte A0 is part of a letter, but =~ in Git Bash takes it for a blank when no language is set, and the rules stopped reading a
  # password there. The letter next to it does as well: the text is only judged, never shown.
  case $OSTYPE in msys*|cygwin*) case $OUT in *$'\xa0'*) OUT=${OUT//$'\xa0'/$'\xa1'} ;; esac ;; esac
}
unescape_old() { # the same text as unescape gives, for macOS's bash 3.2, where one replacement in a 100 KB text takes over a minute:
  # the text is split at its backslashes instead and walked once. What is done goes to t 1,000 letters or more at a time: this bash copies all of a text to add to it.
  local t=$1 s="" p a first=1 two=0 IFS=$' \t\n'                 # two: the text so far ends in a backslash that still waits for its second
  case $t in *\\*)
    set -f; IFS='\'; a=($t.); IFS=$' \t\n'; set +f
    t=""                                                       # in order: bash 3.2 finds a[i] by walking there from the start
    for p in "${a[@]}"; do
      if [ $first = 1 ]; then t=$p; first=0; continue; fi
      case $p in
        "") if [ $two = 1 ]; then two=0; else s+='\'; two=1; fi; continue ;;      # of two backslashes one is written
        \"*) s+=$p ;;
        n*) s+=$'\n'${p#?} ;;
        [rt]*) s+=" ${p#?}" ;;
        u201[34]*) s+=-${p#?????} ;;
        u200[b-fB-F]*|u202[a-eA-E]*|u206*|u[fF][eE][fF][fF]*|u00[aA][dD]*) p=${p#?????}; [ -n "$p" ] || continue; s+=$p ;;
        u1680*|u200[0-9aA]*|u202[89fF]*|u205[fF]*|u3000*|u00[aA]0*|u0085*) s+=" ${p#?????}" ;;
        u2192*) s+="->${p#?????}" ;;
        u003[cC]*) s+=${LT:-U}${p#?????} ;;
        u003[eE]*) s+=${GT:-U}${p#?????} ;;
        u[0-9a-fA-F][0-9a-fA-F][0-9a-fA-F][0-9a-fA-F]*) s+=U${p#?????} ;;
        *) [ $two = 1 ] || s+='\'; s+=$p ;;
      esac
      two=0
      case ${#s} in ????*) t+=$s; s="" ;; esac
    done
    t+=$s; t=${t%.} ;;
  esac
  OUT=$t
}
unescape() { # unescape TEXT: OUT = the text that the JSON-escaped TEXT stands for
  # Turns \n into a line end, \r and \t into spaces, and drops the other escapes. \u00f6 and the like are
  # letters, not digits: without the U, "Lösenord" written that way looks random.
  # This runs in the C locale, where bash replaces byte by byte. In a UTF-8 locale the same replacements took
  # some forty times as long on a large file (eight seconds for 250 KB). The patterns are ASCII, and no byte of
  # a longer UTF-8 character is an ASCII byte, so the text that comes out is the same.
  local t had=${LC_ALL+x} old=${LC_ALL-}
  LC_ALL=C; plain_signs "$1"; t=$OUT
  if (( BASH_VERSINFO[0] < 4 )); then unescape_old "$t"; if [ -n "$had" ]; then LC_ALL=$old; else unset LC_ALL; fi; return; fi
  t=${t//\\n/$'\n'}; t=${t//\\r/ }; t=${t//\\t/ }
  # A long dash or an arrow before a value is a separator, written out or as an escape: both become "-" and "->".
  case $t in *\\u20[012]*|*\\u21*) t=${t//\\u201[34]/-}; t=${t//\\u2192/->} ;; esac
  case $t in *\\u20[0256]*|*\\u[fF][eE]*|*\\u00[aA8]*|*\\u30*|*\\u1680*)      # the same blanks and unseen signs as in plain_signs
    t=${t//\\u200[b-fB-F]/}; t=${t//\\u202[a-eA-E]/}; t=${t//\\u206?/}; t=${t//\\u[fF][eE][fF][fF]/}; t=${t//\\u00[aA][dD]/}
    t=${t//\\u200[0-9aA]/ }; t=${t//\\u202[89fF]/ }; t=${t//\\u205[fF]/ }; t=${t//\\u3000/ }; t=${t//\\u1680/ }; t=${t//\\u00[aA]0/ }; t=${t//\\u0085/ } ;; esac
  case $LT$t in *\<*\\u003*) t=${t//\\u003[cC]/<}; t=${t//\\u003[eE]/>} ;; esac
  t=${t//\\u[0-9a-fA-F][0-9a-fA-F][0-9a-fA-F][0-9a-fA-F]/U}
  t=${t//\\\"/\"}
  t=${t//\\\\/\\}
  if [ -n "$had" ]; then LC_ALL=$old; else unset LC_ALL; fi
  OUT=$t
}

typed() { # typed TEXT: OUT = the lines of the JSON-escaped TEXT with a typed \n, \r or \t in a value (the backslash is doubled there), each with the line before it. An unseen sign keeps
  # the two apart, and unescape drops it: without, it takes them for a line end or a blank. That is right for printf in a command, and cuts a password in a file in two.
  # Right for these too, which stay as they are: the folders of a path (C:\new\tools, ~\notes), and a line end as code writes it: at the end of a word, before a "name:" or "NAME=", or behind
  # ":", "=", a number, a variable or a placeholder ("password: %s\n2 tries left").
  local had=${LC_ALL+x} old=${LC_ALL-} p a ln="" last="" was="" first=1 two=0 hit=0 word=0 IFS='\' at="(^|[\"'\`(<=:])([A-Za-z]:|~|[.][A-Za-z.]*|%[A-Za-z_]+%|[\$][A-Za-z_:]+|[0-9]{5,}|%[a-z])\$|[}>=:]\$" code="^.[A-Za-z_][A-Za-z0-9_-]*[[:space:]]?[:=]"
  LC_ALL=C; set -f; a=($1.); set +f; IFS=$' \t\n'; OUT=""
  for p in "${a[@]}"; do
    if [ $first = 1 ]; then ln=$p; was=$p; first=0; continue; fi
    [ "$SECONDS" -lt "$LATE_AT" ] || { KIND="$LATE"; break; }
    if [ $two = 1 ]; then two=0
      case $word:$p in 1:[nrt][!\"\'\`\)\>[:space:]]*) if [[ $p =~ $code ]]; then word=0; else ln+='\u2060'; hit=1; fi ;; esac
      ln+=$p
    else case $p in
      "") ln+='\\'; two=1; if [ $word = 0 ]; then word=1; [[ ${was##*[[:space:]]} =~ $at ]] && word=2; fi; continue ;;      # word: 0 no backslash in it yet, 1 one, 2 one that is no part of a value
      n*) if [ $hit = 1 ]; then OUT+=$last$ln$'\n'; last=""; hit=0; else case ${ln%'\r'} in *[![:space:]]*) last=$ln$'\n' ;; esac; fi; p=${p#n}; ln=$p; word=0 ;;
      *) ln+='\'$p; case $p in [rt]*) p=${p#?}; word=0 ;; esac ;;
    esac; fi
    was=$p; case $p in *[[:space:]]*) word=0 ;; esac
  done
  [ $hit = 0 ] || OUT+=$last${ln%.}
  if [ -n "$had" ]; then LC_ALL=$old; else unset LC_ALL; fi
}
find_in_escaped() { # find_in_escaped TEXT [TOOL]: find_secret, for a JSON-escaped text: up to three looks, each only when the ones before found nothing
  unescape "$1"; find_in_parts "$OUT"
  [ -n "$KIND" ] || case $1 in *\\u003[cCeE]*) LT="<"; GT=">"; unescape "$1"; LT=""; GT=""; find_in_parts "$OUT" ;; esac      # < and > written as escapes, as some programs do: with the real ones
  [ -n "$KIND" ] || case ${2:-}:$1 in Bash:*|PowerShell:*) ;; *'\\'[nrt]*) typed "$1"; [ -z "$KIND" ] || return 0; LT="<"; GT=">"; unescape "$OUT"; LT=""; GT=""; find_in_parts "$OUT" ;; esac
}

guard() { # guard: reads $INPUT, sets $REASON and returns 2 to deny, 0 to allow
  local target text
  REASON=""
  [ -n "$INPUT" ] || return 0
  guard_off && return 0
  parse
  case $TOOL in
    Bash|PowerShell) target=$CWD$'\n'$CMD; text=$CMD ;;
    *) target=$TARGET; text=$TEXT ;;
  esac
  in_scope "$target" "$TOOL" || return 0
  [ -n "$text" ] || return 0
  find_in_escaped "$text" "$TOOL"
  [ -n "$KIND" ] || return 0
  if [ "$KIND" = "$LATE" ]; then
    REASON="self-improve secret guard: blocked. This text is too long to be checked for secrets in time, so nothing was written. Write it in smaller pieces, and tell the user in one line."
    return 2
  fi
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
blocks a key when the folder is written in capitals|2|{"tool_name":"Write","tool_input":{"file_path":"/Users/u/.Claude/Rules/portkey.md","content":"- Key is sk-test-FAKEFAKEFAKE1234FAKE (2026-01, told by user)"}}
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
  # Whether that was all, read itself says. Counting does not: the bash of a Mac stops after 1024 bytes, which are fewer characters as soon as one is not ASCII.
  if IFS= read -r -d '' -n 1024 INPUT; then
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
  local json i n=5
  json='{"tool_name":"Write","tool_input":{"file_path":"/home/u/.claude/rules/x.md","content":"'
  for ((i = 0; i < 40; i++)); do json+='- a fact line about a tool, long enough to look like a real note (2026-01, told by user)\n'; done
  json+='"}}'
  spent() { local TIMEFORMAT=%3R; OUT=$({ time "$@" > /dev/null 2>&1; } 2>&1); OUT=${OUT//[!0-9]/}; OUT=$((10#$OUT)); }      # in ms. EPOCHREALTIME is not there before bash 5, and a Mac has 3.2
  calls() { local i; for ((i = 0; i < n; i++)); do printf '%s' "$json" | bash "$0"; done; }
  starts() { local i; for ((i = 0; i < n; i++)); do bash -c :; done; }
  one_by_one() { local x; IFS= read -r -d '' -n 4000 x <<< "${json:0:4000}"; }
  spent calls; echo "secret guard speed: $((OUT / n)) ms per call"
  # Two numbers that explain the first: what starting any program costs here, and what bash's
  # one-character-at-a-time reading of a pipe costs. They decide how the input is best read.
  spent starts; echo "one program start: $((OUT / n)) ms"
  spent one_by_one; echo "reading 4000 characters one at a time: $OUT ms"
}

as_saved() { local had=${LC_ALL+x} old=${LC_ALL-}; LC_ALL=C; plain_signs "$1"; if [ -n "$had" ]; then LC_ALL=$old; else unset LC_ALL; fi; }      # a line as the check of a save reads it
scan() { # scan [FILE...]: the lines already saved that look like they hold a secret, by file and number, never the value. Without a file:
  # the notes, the log, the backups, the skills and the CLAUDE.local.md of this folder. An older guard may have let one in.
  # Of related.txt only the words: the note behind them is named in its own file, and its line here goes at the end of the turn in which that is changed. told.cache follows the notes too, and so does the page unless page_refresh is off.
  local home="${HOME:-${USERPROFILE:-}}" conf="${CONF:-${HOME:-${USERPROFILE:-}}/.claude}" f line files=0 hits=0 at more i show words
  local -a list L
  list=("$@")
  if [ $# = 0 ]; then
    while IFS= read -r f; do list+=("$f"); done < <(find "$conf/rules" "$conf/self-improve" "$conf/skills" -type f \( -name '*.md' -o -name '*.txt' -o -name '*.sh' -o -name '*.py' -o -name '*.ps1' -o -name '*.js' -o -name '*.json' -o -name '*.yml' -o -name '*.yaml' -o -name '*.env' \) 2> /dev/null | LC_ALL=C sort)
    list+=(CLAUDE.local.md)
  fi
  for f in "${list[@]}"; do
    [ -f "$f" ] && [ -r "$f" ] || continue
    files=$((files + 1)); at=0; more=1; show=$f; words=""
    case $f in "$home"/*) show="~/${f#"$home"/}" ;; esac
    [ "$f" != "$conf/self-improve/related.txt" ] || words=1
    while [ "$more" = 1 ]; do
      L=()
      while [ "${#L[@]}" -lt 40 ]; do
        IFS= read -r line || { more=0; [ -n "$line" ] || break; }
        line="${line%$'\r'}"; [ -z "$words" ] || [[ $line != *$'\t'*$'\t'*$'\t'* ]] || line="${line%$'\t'*}"
        L+=("$line"); [ "$more" = 1 ] || break
      done
      [ "${#L[@]}" -gt 0 ] || break
      SECONDS=0; printf -v line '%s\n' "${L[@]}"; as_saved "$line"; find_in_parts "$OUT"          # forty lines at once; one by one only where there is something
      if [ -n "$KIND" ]; then
        local all=$KIND before=$hits
        for i in "${!L[@]}"; do
          [ -n "${L[i]}" ] || continue
          SECONDS=0; as_saved "${L[i]}"; find_in_parts "$OUT"
          [ -z "$KIND" ] || { hits=$((hits + 1)); echo "$show:$((at + i + 1)): $KIND"; }
        done
        [ "$hits" -gt "$before" ] || { hits=$((hits + 1)); echo "$show:$((at + 1)) to $((at + ${#L[@]})): $all"; }
      fi
      at=$((at + ${#L[@]}))
    done < "$f"
  done
  if [ "$hits" = 0 ]; then echo "secret guard scan: nothing that looks like a secret in $files files"
  else
    [ $# = 0 ] && [ -s "$conf/self-improve/notes.html" ] && [[ $(cat "$conf/self-improve/settings.md" 2> /dev/null) =~ (^|$'\n')[[:space:]]*-?[[:space:]]*page_refresh:[[:space:]]*off ]] &&
      echo "${conf/#"$home"/~}/self-improve/notes.html shows the notes as they were when it was built, and page_refresh is off: once these places are clean, build it again with si.sh page."
    echo "secret guard scan: $hits places that look like a secret, in $files files. The values are not shown."; fi
}

if [ "${1:-}" = "--scan" ]; then
  shift; scan "$@"
  exit 0
fi
if [ "${1:-}" = "--speed" ]; then
  speed_test
  exit 0
fi
if [ "${1:-}" = "--self-test" ]; then
  self_test
  exit $?
fi

read_input
DONE=0; [ "${1:-}" = --signed ] && DONE=42      # hooks.json asks so for a file edit in the notes folders or of a CLAUDE.local.md, and the plugin for its own saves (note_secret); any other end, a quiet one too, is no answer. lib/import.sh looks whether DONE is set
# Fast path: most calls never mention these files.
names_record() { local r t="${INPUT#*\"tool_input\"}"; shopt -s nocasematch; [[ $t == *.jsonl* && ( $t == *.claude*projects* || ( -n $CONF && $t =~ $C.*projects ) ) ]]; r=$?; shopt -u nocasematch; return $r; }      # a record of Claude Code's; that of the session itself stands in front of the tool's input in every call
in_scope "$INPUT" any || [[ $INPUT =~ si\.sh.*(note|undo|agent-save|prompt)|agent-notes\.sh ]] || names_record || exit "$DONE"
[[ $INPUT != *'"session_id"'* ]] || LATE_AT=15      # a call of Claude Code. The same number: lib/own.sh, win/secret-guard.ps1, win/own.ps1. The other 15 seconds are for the start of the shell and the last step
guard
if [ $? -eq 2 ]; then
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$REASON"
elif [[ $INPUT == *'"session_id"'* ]] && ask_mode; then      # lines the user told, in ask mode: lib/own.sh. Without a session it is a note being checked for secrets (note_secret)
  # That check starts a shell of its own, which on a busy Windows machine needs ten seconds for a long text: less than 3 left are not enough
  if [ "$SECONDS" -ge $((LATE_AT - 3)) ]; then
    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "self-improve: not run. Ask mode is on, and this is $LATE for the lines the user told. Do it in smaller parts."
  else printf '%s' "$INPUT" | bash "${BASH_SOURCE[0]%/*}/si.sh" own-edit "$SECONDS" 2>/dev/null ||
    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "self-improve: not run. Ask mode is on, and the check for lines the user told did not answer. Try once more; if it stays so, tell the user in one line: /self-improve:doctor finds the cause."
  fi
fi
exit "$DONE"
