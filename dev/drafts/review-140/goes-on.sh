# notes that go on in an indented line (366), beside the other parts. RV as in the README; old = 0.2.139
M='<!-- managed by self-improve -->'; S='(2026-11, told by user)'
for v in old new; do P=$RV/$v/plugin; echo "######## $v"
n(){ H=$(mktemp -d $RV/go-XXXX); C=$H/.claude; mkdir -p $C/rules $C/self-improve/notes $H/proj; echo 'mode: auto' > $C/self-improve/settings.md; cd $H/proj; E="env -i PATH=$PATH HOME=$H CLAUDE_PLUGIN_ROOT=$P SELF_IMPROVE_TODAY=2026-12-08 bash $P/hooks/si.sh"; }
echo "== 1 joining two folders: the same second line under two notes"; n
printf '%s\n' "$M" '# gw' '' "- Deploys go through the gateway $S" '  except on Fridays' > $C/rules/gw.md; printf '%s\n' "$M" '# gw' '' "- Backups run at night $S" '  except on Fridays' > $C/self-improve/notes/gw.md
echo "a new fact" | $E note gw | head -1; tail -n +4 $C/rules/gw.md; ls $C/self-improve/notes
echo "== 2 joining two folders: only one copy has the second line"; n
printf '%s\n' "$M" '# gw' '' "- Deploys go through the gateway $S" "- Never delete a backup $S" > $C/rules/gw.md; printf '%s\n' "$M" '# gw' '' "- Deploys go through the gateway $S" '  except on Fridays' > $C/self-improve/notes/gw.md
echo "a new fact" | $E note gw | head -1; tail -n +4 $C/rules/gw.md
echo "== 3 undo of a note that got a second line by hand"; n
printf '%s\n' "$M" '# gw' '' "- Never delete a backup $S" > $C/rules/gw.md; echo "Deploys go through the gateway" | $E note gw > /dev/null; echo '  except on Fridays' >> $C/rules/gw.md; $E undo; tail -n +4 $C/rules/gw.md
echo "== 4 saving the words of the first line alone"; n
printf '%s\n' "$M" '# gw' '' "- Deploys go through the gateway $S" '  except on Fridays' "- old wording $S" > $C/rules/gw.md; echo "Deploys go through the gateway" | $E note gw | head -1; echo "Deploys go through the gateway" | $E note gw --replace "old wording" | head -1; tail -n +4 $C/rules/gw.md
echo "== 5 old-notes copy"; n; mkdir -p $H/work
printf '%s\n' "$M" '# gw' '' "- Deploys go through the gateway $S" '  except on Fridays' > $C/rules/gw.md; env -i PATH=$PATH HOME=$H CLAUDE_CONFIG_DIR=$H/work CLAUDE_PLUGIN_ROOT=$P bash $P/hooks/si.sh old-notes copy | head -1; cat $H/work/rules/gw.md
echo "== 6 handed to Codex"; n; echo 'codex_notes: on' >> $C/self-improve/settings.md
printf '%s\n' "$M" '# gw' '' "- Deploys go through the gateway $S" '  except on Fridays' > $C/rules/gw.md; printf '{"session_id":"a","cwd":"%s","source":"startup"}' $H/proj | $E agent-start codex | grep -o "Deploys go through.*"
echo "== 7 page edit with sync on, a new wording that sync does not share"; n; mkdir $H/share; echo "sync_folder: $H/share" >> $C/self-improve/settings.md
printf '%s\n' "$M" '# gw' '' "- Deploys go through the gateway $S" > $C/rules/gw.md; $E page $H/proj > /dev/null
printf '{"session_id":"s","cwd":"%s","hook_event_name":"UserPromptSubmit","prompt":"Save these edits from my notes page (%s):\\n#a1 change %s\\nold - Deploys go through the gateway (2026-11, told by user)\\nnew see @~/x.md\\nEnd of the edits."}' $H/proj $(cat $C/self-improve/page.key) $C/rules/gw.md | $E prompt | tail -3
done; cd /; rm -rf $RV/go-*
