# old-notes copy end to end: "password:" on line 39, blank, value on 41; made-up HOME
for v in old new; do for form in blank next; do
H=$RV/on-$v-$form; mkdir -p $H/.claude/skills/deploy $H/.claude/self-improve $H/.claude/rules $H/work
V=Zq7mkTr4vXb9LpWn2sHd8GcY5
{ printf -- '---\nname: deploy\ndescription: deploys\n---\n'; n=34; [ $form = next ] && n=35; for i in $(seq $n); do echo "step $i"; done; echo "password:"; [ $form = blank ] && echo; echo $V; echo done; } > $H/.claude/skills/deploy/SKILL.md
echo '- 2026-12-01 new skill deploy: made' > $H/.claude/self-improve/log.md
echo "== $v $form line $(grep -n password: $H/.claude/skills/deploy/SKILL.md)"
env -i PATH=$PATH HOME=$H CLAUDE_CONFIG_DIR=$H/work CLAUDE_PLUGIN_ROOT=$RV/$v/plugin bash $RV/$v/plugin/hooks/si.sh old-notes copy | sed "s/$V/VALUE/"
grep -c $V $H/work/skills/deploy/SKILL.md
done; done
