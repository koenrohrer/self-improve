const fs = require('node:fs'), path = require('node:path'), os = require('node:os');
const {editor} = require('../dev/test_copilot_app.cjs');
const code = process.argv[2], arm = process.argv[3];
(async () => {
    const lab = fs.mkdtempSync(path.join(os.tmpdir(), 'si ')), plugin = path.join(lab, 'my plug-ïn');
    fs.mkdirSync(plugin + '/com.github.copilot/hooks', {recursive: true}); fs.mkdirSync(plugin + '/.claude-plugin'); fs.mkdirSync(plugin + '/hooks'); fs.mkdirSync(plugin + '/skills/hello', {recursive: true});
    fs.copyFileSync(__dirname + '/look.ps1', plugin + '/look.ps1');
    fs.writeFileSync(plugin + '/skills/hello/SKILL.md', '---\nname: hello\ndescription: MARKER_SKILL says hello.\n---\nHello.\n');
    const run = w => ({type: 'command', matcher: w === 'start' ? undefined : '.*', bash: ':', powershell: `& "$env:PLUGIN_ROOT/look.ps1" ${w}`, timeoutSec: 30});
    if (arm !== 'claude') {
        fs.writeFileSync(plugin + '/plugin.json', JSON.stringify({$schema: 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json', name: 'look', version: '0.0.1', description: 'x'}));
        fs.writeFileSync(plugin + '/com.github.copilot/hooks/hooks.json', JSON.stringify({version: 1, hooks: {sessionStart: [run('start')], preToolUse: [run('pre'), run('pre2')]}}));
    }
    fs.writeFileSync(plugin + '/.claude-plugin/plugin.json', JSON.stringify({name: 'look', version: '0.0.1', description: 'x'}));
    const c = arm === 'claude' ? {SessionStart: [{hooks: [{type: 'command', command: '& "${CLAUDE_PLUGIN_ROOT}/look.ps1" claude-start'}]}],
        PreToolUse: [{matcher: 'Write', hooks: [{type: 'command', command: '& "${CLAUDE_PLUGIN_ROOT}/look.ps1" claude-pre', if: 'Write(//**/.claude/rules/**)'}]},
                     {matcher: 'Edit', hooks: [{type: 'command', command: 'f="${CLAUDE_PLUGIN_ROOT}/x"; case "$OSTYPE" in msys*) . "$f" ;; *) bash "$f" ;; esac || true', if: 'Edit(//**/.claude/rules/**)', onFailure: 'continue'}]}]}
        : {SessionStart: [{hooks: [{type: 'command', command: '& "${CLAUDE_PLUGIN_ROOT}/look.ps1" WRONGFILE'}]}]};
    fs.writeFileSync(plugin + '/hooks/hooks.json', JSON.stringify({hooks: c}));
    if (process.argv[4]) { fs.rmSync(plugin, {recursive: true}); const cp = (a, b) => { fs.mkdirSync(b, {recursive: true}); for (const d of fs.readdirSync(a, {withFileTypes: true})) d.isDirectory() ? cp(a + '/' + d.name, b + '/' + d.name) : fs.copyFileSync(a + '/' + d.name, b + '/' + d.name); }; cp(process.argv[4], plugin); }
    const ed = await editor({code, lab, plugin}); console.log('INSTALLED', JSON.stringify(ed.installed));
    try {
        console.log('VS Code', ed.version(), 'protocol', editor.protocol);
        const f = path.join(ed.project, 'a.txt');
        const plan = [['powershell', {command: '"V $($PSVersionTable.PSVersion) P $(Get-ExecutionPolicy) pol " + ((Get-ExecutionPolicy -List | % { "$($_.Scope)=$($_.ExecutionPolicy)" }) -join " ") + " enc $([Console]::OutputEncoding.WebName) out $($OutputEncoding.WebName) cwd $PWD"; (Get-CimInstance Win32_Process -Filter "ProcessId=$PID").CommandLine; "é → 漢"', description: 'look'}],
            ['create', {path: f, file_text: 'one\ntwo é\n'}], ['edit', {path: f, old_str: 'one', new_str: 'uno'}], ['create', {path: path.join(ed.project, 'b.txt'), file_text: 'DENYME'}],
            ['create', {path: path.join(ed.project, 'c.txt'), file_text: 'BOTHFORMS'}], ['apply_patch', {input: `*** Begin Patch\n*** Add File: ${path.join(ed.project, 'd.txt')}\n+hello\n*** End Patch\n`}]];
        if (process.argv[4]) plan.push(['create', {path: path.join(ed.home, '.claude', 'rules', 'x.md'), file_text: '- a note\n'}], ['powershell', {command: 'echo ".claude/rules"', description: 'x'}]);
        const r = await ed.session([['Please look around. MARKER_PROMPT', plan], ['And again.', []]]);
        console.log('TOOLS', r.tools.join(' '));
        for (const t of r.turns) { console.log('TURN', t.state, 'asked', t.asked, 'ms', t.ms); t.results.forEach((x, i) => console.log('  RESULT', plan[i] && plan[i][0], '=>', x.slice(0, 1500))); }
        for (const w of ['MARKER_START_ü', 'MARKER_PLAIN', 'MARKER_SKILL', 'MARKER_DENY', 'MARKER_NESTED']) console.log(w, r.first.split(w).length - 1);
        r.messages.forEach((x, i) => { const s = JSON.stringify(x.content); const k = s.indexOf('MARKER_START'); if (k >= 0) console.log('CONTEXT in message', i, x.role, s.slice(Math.max(0, k - 300), k + 200)); });
        console.log('SESSION-START STILL THERE IN TURN 2:', JSON.stringify(ed.model.seen.at(-1).messages).split('MARKER_START_ü').length - 1);
        console.log('CUSTOMIZATIONS', JSON.stringify(r.customizations.filter(c => c.type !== 'directory')).slice(0, 3000));
        for (const t of r.turns) for (const m of t.parts.matchAll(/"content":"([^"]*(?:hook|Hook)[^"]*)"/g)) console.log('NOTICE', m[1].slice(0, 700));
        for (const t of r.turns) if (/hook/i.test(t.parts)) console.log('PARTS', t.parts.match(/.{0,300}hook.{0,500}/i)[0]);
        console.log('schema create', JSON.stringify(ed.model.seen[0] && 1)); console.log('OTHER', ed.model.other.join(' '));
        console.log('--- log'); console.log(fs.existsSync(ed.home + '/look.log') ? fs.readFileSync(ed.home + '/look.log', 'utf8') : 'NO HOOK RAN');
    } finally { await ed.close(); }
})().then(() => process.exit(0), e => { console.error('FAILED', e.stack); process.exit(1); });
