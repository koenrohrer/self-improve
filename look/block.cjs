const fs = require('node:fs'), path = require('node:path'), os = require('node:os');
const {editor} = require('../dev/test_copilot_app.cjs');
(async () => {
    const [code, folder, name] = process.argv.slice(2), lab = fs.mkdtempSync(path.join(os.tmpdir(), 'si ')), ed = await editor({code, lab, plugin: path.resolve(folder)});
    try {
        const dir = ed.home + '/.copilot/installed-plugins/_direct', d = fs.readdirSync(dir)[0], z = path.join(dir, d, 'hooks/win/si.ps1:Zone.Identifier');
        const r = await ed.session([['Hello', [['powershell', {command: 'Get-ExecutionPolicy; $PSVersionTable.PSVersion.ToString()', description: 'x'}], ['create', {path: path.join(ed.project, 'a.txt'), file_text: 'x'}]]]]);
        console.log('@@', name, JSON.stringify({mark_on_installed: fs.existsSync(z), rules: r.first.split('# Self-improvement rules').length - 1, cannot_run: r.first.split('does not let the scripts').length - 1, results: r.turns[0].results.map(x => x.slice(0, 120))}));
    } finally { await ed.close(); }
})().then(() => process.exit(0), e => { console.error('FAILED', process.argv[4], e.stack); process.exit(1); });
