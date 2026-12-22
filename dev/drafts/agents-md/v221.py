import sys
p=sys.argv[1]+"/hooks/lib/prompt.sh"; t=open(p,encoding="utf-8").read()
a=t[t.index("  jfield prompt; prompt=\"$V\"\n"):t.index("  # The text still has its JSON escapes. Without a blank behind it")]
assert a.count("40000")==1
b='''  # A long paste: only its start and its end are looked at, each up to a space, so that no escape is cut in two. Git Bash
  # takes ten seconds for 500 KB, and the hook is stopped after five. Session and folder come from the whole input, above.
  # Its patterns need 30 to 50 ms each for 32,000 characters, so there it looks at half as much.
  local part=16000; [[ $OSTYPE == msys* || $OSTYPE == cygwin* ]] && part=8000
  long_prompt || { jfield prompt; prompt="$V"; }
  if [ "${#prompt}" -gt $((part * 5 / 2)) ]; then
    local head="${prompt:0:$part}" tail="${prompt:$((${#prompt} - part))}"
    prompt="${head% *} \\\\n ${tail#* }"
  fi
'''
t=t.replace(a,b)
f='''long_prompt() {  # for mode_prompt: sets prompt for a long paste, without a look at its middle (part: how much of each end); fails when the plain way has to do it
  # The pattern of jfield walks over every character: Git Bash needs 0.9 s for 500 KB, a Mac 0.03, so this is for Git Bash. After a space no escape is open, so
  # the first bare quote behind one, in the last part of the input, is where a string ends. It is the request if no other
  # string began before: inside a string a quote never follows a comma or a space, it has a backslash in front.
  local rest end re='^([^"\\\\]|\\\\.)*'
  [ "$part" = 8000 ] && [ "${#INPUT}" -gt 100000 ] && [[ ${INPUT:0:8000} =~ \\"prompt\\"[[:space:]]*:[[:space:]]*\\" ]] || return 1
  rest="${INPUT#*"${BASH_REMATCH[0]}"}"
  [ "${#rest}" -gt 90000 ] || return 1
  end="${rest:$((${#rest} - 40000))}"; end="${end#* }"
  [[ ${rest:0:$((${#rest} - ${#end}))} != *[,[:space:]]\\"* ]] || return 1
  [[ $end =~ $re ]] && end="${BASH_REMATCH[0]}"
  [ "${#end}" -ge "$part" ] || return 1
  end="${end:$((${#end} - part))}"; rest="${rest:0:$part}"
  prompt="${rest% *} \\\\n ${end#* }"
}
'''
open(p,"w",encoding="utf-8").write(t)
p=sys.argv[1]+"/hooks/si.sh"; t=open(p,encoding="utf-8").read(); a="plain_words() {"; assert t.count(a)==1; open(p,"w",encoding="utf-8").write(t.replace(a,f+a))      # beside read_input
