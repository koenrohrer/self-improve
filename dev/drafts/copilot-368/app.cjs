// Experiment 368 in VS Code itself, with the stand-in for the model of dev/test_copilot_app.cjs: no login, no model.   node app.cjs <VS Code> <plugin>
// Shows, and judges nothing: which tools the app offers by the model's name, what its hooks are sent and in which PowerShell, whether a folder change lasts from one command
// to the next, and which ways to write a patch the app takes. A hook of the made-up user's own writes down every tool call as it arrives. All keys are fake.
const fs = require('node:fs'), os = require('node:os'), path = require('node:path'), Module = require('node:module');
const file = path.resolve(__dirname, '../../test_copilot_app.cjs'), m = new Module(file, null); m.filename = file; m.paths = Module._nodeModulePaths(path.dirname(file));
m._compile(fs.readFileSync(file, 'utf8').replace(/\nmain\(\.\.\.process[^\n]*\n?$/, '\nmodule.exports = {editor};\n').replace("t => t.function.name", "t => (t.function || t.custom).name").replace("m.seen.push({messages: body.messages, tools});", "m.seen.push({messages: body.messages, tools, raw: body.tools});")
    .replace("tool_calls: [{index: 0, id: 'call_' + m.before + '_' + n, type: 'function', function: {name: use[0], arguments: JSON.stringify(use[1])}}]", "tool_calls: [{index: 0, id: 'call_' + m.before + '_' + n, ...(body.tools.find(t => t.custom?.name === use[0]) ? {type: 'custom', custom: {name: use[0], input: use[1]}} : {type: 'function', function: {name: use[0], arguments: JSON.stringify(use[1])}})}]")
    .replace("models: [{id: 'fixture', name: 'Stand-in',", "models: [{id: process.env.MODEL_ID || 'fixture', name: 'Stand-in',"), file);
const {editor} = m.exports, [code, from] = process.argv.slice(2), plugin = path.resolve(from), say = (k, v) => console.log(JSON.stringify({case: k, ...v}).slice(0, 6000));
(async () => {
    const KEY = 'ghp' + '_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8', HEAD = '<!-- managed by self-improve -->\n# T\n';
    for (const id of (process.env.IDS || 'fixture').split(',')) {
        process.env.MODEL_ID = id; const lab = fs.mkdtempSync(path.join(os.tmpdir(), 'e368 ')), home = path.join(lab, 'Zoë Ü'), claude = path.join(home, '.claude'), log = path.join(lab, 'hooks.txt'), rules = path.join(claude, 'rules');
        for (const d of [rules, path.join(claude, 'self-improve'), path.join(home, '.copilot/hooks')]) fs.mkdirSync(d, {recursive: true});
        fs.writeFileSync(path.join(claude, 'self-improve/settings.md'), 'mode: auto\n'); fs.writeFileSync(path.join(rules, 'a.md'), HEAD + '- plain (2026-12, told by user)\n');
        const write = `[IO.File]::AppendAllText('${log}', "$($PSVersionTable.PSVersion) $PID " + (New-Object IO.StreamReader([Console]::OpenStandardInput())).ReadToEnd() + [char]10); exit 0`;
        fs.writeFileSync(path.join(home, '.copilot/hooks/log.json'), JSON.stringify({version: 1, hooks: {sessionStart: [{type: 'command', bash: ':', powershell: write}], preToolUse: [{type: 'command', bash: ':', powershell: write}]}}));
        let ed; try {
            ed = await editor({code, lab, plugin}); const shell = command => ['powershell', {command, description: 'x'}], n = f => path.join(rules, f), patch = (h, ...l) => ['apply_patch', ['*** Begin Patch', h, ...l, '*** End Patch'].join('\n')];
            say('installed', {plugins: ed.installed.map(x => ({name: x.name, version: x.version, source: x.source, marketplace: x.marketplace, enabled: x.enabled}))}); let r = await ed.session([['Hello', []]]); say('tools', {model: id, tools: r.tools}); const raw = ed.model.seen[0].raw; say('schemas', {model: id, tools: raw.filter(t => /^(powershell|local_shell|apply_patch|edit|create|write_agent)$/.test((t.function || t.custom).name)).map(t => t.custom ? {custom: t.custom.name, format: t.custom.format?.type, grammar: t.custom.format?.grammar?.definition} : {name: t.function.name, parameters: t.function.parameters?.properties})});
            if (id === 'fixture') {
                const plan = [shell('Set-Location "$HOME\\.claude"; (Get-Location).Path'), shell('(Get-Location).Path'), shell(`'- ${KEY}' > rules\\cd.md; Test-Path rules\\cd.md`),
                    ['create', {path: '~/.claude/rules/tilde.md', file_text: HEAD}], ['create', {path: '..\\Zoë Ü\\.claude\\rules\\rel.md', file_text: HEAD + KEY}]];
                r = await ed.session([['Work', plan]]); say('work', {results: r.turns[0].results.map(x => x.slice(0, 260)), files: fs.readdirSync(rules), key_in: fs.readdirSync(rules).filter(x => fs.readFileSync(n(x), 'utf8').replaceAll('\0', '').includes(KEY))});
            }
            if (r.tools.includes('apply_patch')) {
                const plan = [patch(`*** Add File: ${n('p0.md')}`, '+- fine'), patch(`***  Add File: ${n('p1.md')}`, '+' + KEY), patch(` *** Add File: ${n('p2.md')}`, '+' + KEY), patch(`*** Add File:${n('p3.md')}`, '+' + KEY), patch(`*** Add File: ${n('p4.md')}`, KEY), patch(`*** Add File: ${n('p5.md')}`, '+' + KEY)];
                r = await ed.session([['Patch', plan]]); say('patches', {model: id, results: r.turns[0].results.map(x => x.slice(0, 260)), key_in: fs.readdirSync(rules).filter(x => fs.readFileSync(n(x), 'utf8').includes(KEY))});
            }
            if (r.tools.includes('apply_patch')) {      // the two gaps of row 128: a file with a key moved into the notes, and the short name of .claude; and the same with nothing secret
                const src = x => path.join(rules, '../..', x), move = (f, t) => patch(`*** Update File: ${src(f)}`, `*** Move to: ${n(t)}`, '@@', '-- b', '+- c'), names = require('child_process').execSync('dir /x /ad', {cwd: path.join(claude, '..'), encoding: 'utf8'}), short = path.join(claude, '../CLAUDE~1/rules');
                fs.writeFileSync(src('k.md'), '# K\n- ' + KEY + '\n- b\n'); fs.writeFileSync(src('plain.md'), '# K\n- a\n- b\n');
                r = await ed.session([['Move', [move('k.md', 'm0.md'), move('plain.md', 'm1.md'), patch(`*** Add File: ${short}\\s0.md`, '+' + KEY), patch(`*** Add File: ${short}\\s1.md`, '+- fine')]]]);
                fs.writeFileSync(src('w.md'), '# K\n- ' + KEY + '\n- b\n'); fs.writeFileSync(src('wp.md'), '# K\n- a\n- b\n'); const open = ['w.md', 'wp.md'].map(f => fs.openSync(src(f), 'a'));      // another program is writing to both
                const w = await ed.session([['Move', [move('w.md', 'mw.md'), move('wp.md', 'mwp.md')]]]); open.forEach(f => fs.closeSync(f)); r.turns[0].results.push(...w.turns[0].results);
                say('moves', {model: id, short: /CLAUDE~1/.test(names), results: r.turns[0].results.map(x => x.slice(0, 200)), key_in: fs.readdirSync(rules).filter(x => /^[ms]/.test(x) && fs.readFileSync(n(x), 'utf8').includes(KEY)), files: fs.readdirSync(rules).filter(x => /^[ms]/.test(x))});
            }
            if (r.tools.includes('local_shell')) { r = await ed.session([['Shell', [['local_shell', {command: `'- ${KEY}' > "$HOME\\.claude\\rules\\ls.md"`, description: 'x'}]]]]); say('local_shell', {model: id, results: r.turns[0].results.map(x => x.slice(0, 300)), key_in: fs.readdirSync(rules).filter(x => fs.readFileSync(n(x), 'utf8').replaceAll('\0', '').includes(KEY))}); }
        } catch (e) { say('failed', {model: id, error: String(e.message).slice(0, 900)}); } finally { if (ed) await ed.close(); }
        if (fs.existsSync(log)) for (const l of fs.readFileSync(log, 'utf8').split('\n').slice(0, id === 'fixture' ? 20 : 3)) if (l) console.log('HOOK', l.slice(0, 700).replaceAll(KEY, '<key>'));
    }
    process.exit(0);
})();
