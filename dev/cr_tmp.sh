d=$(mktemp -d); printf 'a\r\nb\r\n' > "$d/f"; echo "bash $BASH_VERSION ostype $OSTYPE locale ${LC_ALL-} ${LANG-}"
IFS= read -r l < "$d/f"; printf 'read: %q | stripped: %q\n' "$l" "${l%$'\r'}"
while IFS= read -r l || [ -n "$l" ]; do printf 'loop: %q -> %q\n' "$l" "${l%$'\r'}"; done < "$d/f"
s=$'\r'; printf 'cr: %q len %s | var: %q | glob: ' "$s" "${#s}" "${l%"$s"}"; x=$'b\r'; [[ $x == *$'\r' ]] && echo yes || echo no
printf 'direct: %q\n' "${x%$'\r'}"; type -a find | head -3; find "$d/f" -mtime +14; echo "find $?"; touch -d '2020-01-01' "$d/f"; find "$d/f" -mtime +14
. plugin/hooks/si.sh self-test 2>&1 | tail -1
