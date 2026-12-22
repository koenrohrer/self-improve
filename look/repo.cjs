const fs = require('node:fs'), path = require('node:path'), os = require('node:os');
const {editor} = require('../dev/test_copilot_app.cjs');
(async () => {
    const lab = fs.mkdtempSync(path.join(os.tmpdir(), 'si ')), plug = path.resolve('plugin'), hj = plug + '/com.github.copilot/hooks/hooks.json', h = JSON.parse(fs.readFileSync(hj, 'utf8'));
    if (h.hooks.sessionStart.length < 2) { h.hooks.sessionStart.push({type: 'command', bash: ':', powershell: '$t = (New-Object IO.StreamReader([Console]::OpenStandardInput(), (New-Object Text.UTF8Encoding($false)))).ReadToEnd(); [IO.File]::AppendAllText("$env:USERPROFILE/seen.log", $t + "`n"); exit 0', timeoutSec: 30}); fs.writeFileSync(hj, JSON.stringify(h)); }
    fs.mkdirSync(path.join(lab, 'Zoë Ü/.claude/self-improve'), {recursive: true}); fs.writeFileSync(path.join(lab, 'Zoë Ü/.claude/self-improve/settings.md'), 'mode: auto\n');
    const ed = await editor({code: process.argv[2], lab, plugin: plug}), C = ed.home + '/.claude/self-improve/';
    try {
        for (let i = 0; i < 6; i++) {
            const r = await ed.session([['x', []]]), all = r.messages.map(x => typeof x.content === 'string' ? x.content : (x.content || []).map(y => y.text || '').join('\n')).join('\n'), form = all.match(/^@'\r?\n<the fact>\r?\n'@ \| & .* --session \S+$/m)[0];
            const s = await ed.session([['x', [['powershell', {command: '$PWD.ProviderPath; ' + 'echo ok', description: 'x'}], ['powershell', {command: form.replace('<the fact>', 'REPO' + i).replace('<topic or repo>', 'repo'), description: 'x'}]]]]);
            const t = await ed.session([['x', []]]); const line = fs.readFileSync(ed.home + '/seen.log', 'utf8').trim().split('\n').map(x => { try { return JSON.parse(x).cwd; } catch { return x; } });
            console.log('@@', i, 'handed over', t.first.split('[this repo] REPO' + i).length - 1, '| shell', JSON.stringify(s.turns[0].results.map(x => x.slice(0, 160))), '| hook cwds', JSON.stringify(line.slice(-3)), '| list', JSON.stringify(fs.readFileSync(C + 'repos.list', 'utf8')));
        }
    } finally { await ed.close(); }
})().then(() => process.exit(0), e => { console.error('FAILED', e.stack); process.exit(1); });
