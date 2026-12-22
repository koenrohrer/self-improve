const fs = require('node:fs'), path = require('node:path'), os = require('node:os');
const {editor} = require('../dev/test_copilot_app.cjs');
(async () => {
    const lab = fs.mkdtempSync(path.join(os.tmpdir(), 'si ')), ed = await editor({code: process.argv[2], lab});
    const say = (n, r) => console.log('@@', n, JSON.stringify(r.error ? {error: String(r.error.message).split('\\n')[0].split('\n')[0].slice(0, 500)} : r.result ?? null).slice(0, 900));
    const root = {channel: 'ahp-root://', provider: 'copilotcli'}, list = async () => say('  installed', await ed.request('vscode/listPluginInstallations', root));
    try {
        for (const source of ['koenrohrer/self-improve', 'koenrohrer/self-improve:plugin', 'https://github.com/koenrohrer/self-improve']) { const t = Date.now(); say('install ' + source, await ed.request('vscode/installPlugin', {...root, source})); console.log('   ms', Date.now() - t); await list(); }
        say('add marketplace', await ed.request('vscode/addPluginMarketplace', {...root, source: 'koenrohrer/self-improve'}));
        say('browse', await ed.request('vscode/browsePluginMarketplace', {...root, name: 'self-improve'}));
        say('install from it', await ed.request('vscode/installPlugin', {...root, source: 'self-improve@self-improve'})); await list();
    } finally { await ed.close(); }
})().then(() => process.exit(0), e => { console.error('FAILED', e.stack); process.exit(1); });
