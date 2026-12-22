# self-improve helper, one part: the self-test and the speed test. si.sh loads it and says for which commands.

# ---------- self-test ----------
self_test() {
  local bad=0 n=0
  t() { n=$((n + 1)); [ "$2" = "$3" ] || { echo "si self-test FAILED: $1: got '$2', want '$3'"; bad=1; }; }
  add_days 2026-12-08 7;  t "add 7"            "$OUT" 2026-12-15
  add_days 2026-12-28 7;  t "year end"         "$OUT" 2027-01-04
  add_days 2028-02-25 7;  t "leap year"        "$OUT" 2028-03-03
  add_days 2026-03-01 -6; t "back over Feb"    "$OUT" 2026-02-23
  add_days 2026-12-08 30; t "add 30"           "$OUT" 2027-01-07
  norm 'C:\Users\Kr\Proj\';      t "windows path"   "$N" /c/users/kr/proj
  norm 'C:\\Users\\Kr\\Proj';    t "escaped path"   "$N" /c/users/kr/proj
  norm '/c/Users/kr/proj/';      t "git bash path"  "$N" /c/users/kr/proj
  INPUT='{"session_id":"abc-123","cwd":"C:\\Users\\kr\\proj","prompt":"say \"hi\" now"}'
  jfield session_id; t "json id"     "$V" abc-123
  jfield prompt;     t "json quotes" "$V" 'say \"hi\" now'
  clean_id '../x y;z'; t "clean id"  "$ID" xyz
  jstr 'a "b" \ <i> & c'$'\t''d'; t "json string" "$J" '"a \"b\" \\ \u003ci> & c\td"'
  [ "$bad" = 0 ] && echo "si self-test: ok ($n cases)"
  return "$bad"
}

speed_test() { # how long one prompt hook call takes on this machine: a new bash, the input through a pipe, an empty profile
  local tmp="${TMPDIR:-/tmp}/si-speed.$$" i t0 t1 n=5 json
  mkdir -p "$tmp" 2>/dev/null || { echo "prompt hook speed: could not measure (no temporary folder)"; return 0; }
  json='{"session_id":"speed","cwd":"'"$tmp"'","prompt":"what does this function do?"}'
  now() { if [ -n "${EPOCHREALTIME:-}" ]; then OUT=${EPOCHREALTIME//[!0-9]/}; OUT=$((10#$OUT / 1000)); else OUT=$((SECONDS * 1000)); fi; }
  now; t0=$OUT
  for ((i = 0; i < n; i++)); do printf '%s' "$json" | HOME="$tmp" USERPROFILE="$tmp" bash "$0" prompt > /dev/null 2>&1; done
  now; t1=$OUT
  case "$tmp" in */si-speed.*) rm -rf "$tmp" 2>/dev/null ;; esac
  echo "prompt hook speed: $(( (t1 - t0) / n )) ms per call"
}
