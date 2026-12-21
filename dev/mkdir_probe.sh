#!/bin/bash
# Diagnosis: is "mkdir as a lock" exclusive here? Six writers take and leave the lock; while holding it each creates a file that
# bash opens with O_EXCL (noclobber). If that fails, two of them held the lock at once. $1: the mkdir to use; $2: rounds a writer.
MK=$1; N=$2; D=$(mktemp -d); cd "$D"; printf '%s: ' "$MK"; "$MK" --version 2>/dev/null | head -1
w() { local i=0 bad=0; while [ $i -lt "$N" ]; do until "$MK" lock 2>/dev/null; do :; done
      if ( set -C; : > own ) 2>/dev/null; then :; else bad=$((bad+1)); fi; : ; rm -f own; rmdir lock 2>/dev/null || echo x >> gone; i=$((i+1)); done; echo $bad > "n.$1"; }
for k in 1 2 3 4 5 6; do w $k & done; wait
echo "$MK: held by two at once $(cat n.* | paste -sd+ | bc) times, lock gone at release $( [ -f gone ] && wc -l < gone || echo 0) times, of $((6*N))"
