P=$RV/new/plugin; for hold in 0 3; do H=$(mktemp -d $RV/rc-XXXX); C=$H/.claude; mkdir -p $C/rules $C/self-improve/notes $H/proj; echo 'mode: auto' > $C/self-improve/settings.md
for d in rules self-improve/notes; do printf '%s\n' '<!-- managed by self-improve -->' '# gw' '' '- use the gateway (2026-11, told by user)' '- second (2026-11, told by user)' > $C/$d/gw.md; done
E="env -i PATH=$PATH HOME=$H CLAUDE_PLUGIN_ROOT=$P"; cd $H/proj; printf '%s\n' "#a1 remove $C/rules/gw.md" 'old - use the gateway (2026-11, told by user)' 'End of the edits.' > $C/self-improve/page-edits.md
[ $hold = 0 ] || { echo 1 > $C/self-improve/note.lock; (sleep $hold; rm -f $C/self-improve/note.lock) & }
echo "== lock held $hold s"; $E bash $P/hooks/si.sh page-edit; grep -rn gateway $C/rules/gw.md $C/self-improve/notes/ ; wait; cd /; rm -rf $H; done
