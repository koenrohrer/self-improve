#!/bin/bash
# Experiment 254 on the user's Mac, from the top of the repo. Nothing is installed; HOME is a made-up folder in the temp folder.
#   /bin/bash dev/drafts/guard-gaps/mac.sh 9011 LOGS      then 9012 and 9013: one seed          -> LOGS/e254 (mac, 9011).log
#   /bin/bash dev/drafts/guard-gaps/mac.sh checks LOGS    once: the script checks of condition 6 -> LOGS/e254-checks (mac, <script>).log
# LOGS is the folder with GitHub's logs, which judge.py reads.
set -e
[ $# = 2 ] && [ -d "$2" ] && [ -f dev/drafts/guard-gaps/probe.py ] || { sed -n 2,5p "$0"; exit 2; }
T="$(mktemp -d)"; mkdir "$T/r" "$T/v" "$T/home"
run() { local log="$2/$1.log"; shift 2; HOME="$T/home" "$@" > "$log" 2>&1 && echo "ended with 0" >> "$log" || echo "ended with an error" >> "$log"; echo "$log: $(tail -n 1 "$log")"; }
if [ "$1" = checks ]; then
  for p in check test_secret_guard test_sync; do run "e254-checks (mac, $p)" "$2" /usr/bin/python3 -B "dev/$p.py"; done
else
  git archive 8b80d75c plugin | tar -x -C "$T/r"; git archive 8c7e5b61 plugin | tar -x -C "$T/v"
  run "e254 (mac, $1)" "$2" env SEED="$1" SET="${SET:-counted}" /usr/bin/python3 -I dev/drafts/guard-gaps/probe.py "$T/r/plugin" "$T/v/plugin"
fi
