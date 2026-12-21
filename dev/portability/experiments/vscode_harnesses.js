// mac_shared.md. No chat submission or session credentials.
const vscode = require('vscode');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

exports.run = async () => {
    const home = path.dirname(__dirname);
    const stage = process.env.SI_STAGE;
    const log = data => fs.appendFileSync(path.join(home, 'report'), JSON.stringify(data) + '\n');
    assert.equal(process.env.HOME, home);
    const roots = (vscode.workspace.workspaceFolders || []).map(f => f.uri.fsPath);
    const folders = stage === 'empty' ? [] : stage === 'single' ? ['A'] : stage === 'switch' ? ['B'] : ['A', 'B'];
    assert.deepEqual(roots, folders.map(id => path.join(home, 'repo ' + id)));
    log({stage, version: vscode.version, trusted: vscode.workspace.isTrusted, folders});
    log({providers: vscode.extensions.all.map(e => e.id).filter(id => /copilot|codex|chatgpt/i.test(id))});
    for (const id of ['GitHub.copilot-chat', 'openai.chatgpt']) {
        const ext = vscode.extensions.getExtension(id);
        if (!ext) {
            log({id, available: false});
            continue;
        }
        let failed = false;
        try { await ext.activate(); } catch { failed = true; }
        const {version, contributes} = ext.packageJSON;
        log({id, version, failed, active: ext.isActive,
            sessions: (contributes.chatSessions || []).map(c => c.type)});
        if (stage === 'removed') assert.notEqual(id, 'openai.chatgpt');
    }
    if (stage === 'empty') assert.equal(vscode.extensions.getExtension('openai.chatgpt')?.isActive, true);
    const diagnostics = (await vscode.commands.getCommands(true)).filter(c =>
        /^(github\.copilot|chatgpt|workbench\.action\.chat)/i.test(c) && /hook|skill|harness/i.test(c));
    log({diagnostics});
    const token = new vscode.CancellationTokenSource();
    const files = [];
    for (const root of roots) {
        const name = 'si-' + path.basename(root).slice(-1).toLowerCase();
        for (const rel of ['.agents/skills/' + name + '/SKILL.md', '.github/hooks/first.json',
            '.github/hooks/second.json', '.github/hooks/' + name + '.json', '.codex/hooks.json']) {
            const file = path.join(root, rel);
            if (!fs.existsSync(file)) {
                assert.ok(['single', 'multi'].includes(stage));
                fs.mkdirSync(path.dirname(file), {recursive: true});
                const content = rel.endsWith('.md') ?
                    `---\nname: ${name}\ndescription: Synthetic test skill.\n---\nPreview.\n` :
                    JSON.stringify({hooks: {SessionStart: [{hooks: [{type: 'command', command: 'echo fixture'}]}]}});
                fs.writeFileSync(file, content, {flag: 'wx'});
            }
            files.push(file);
        }
    }
    async function verify(expected) {
        let found;
        for (let i = 0; i < 20; i++) {
            await new Promise(resolve => setTimeout(resolve, 400));
            const all = [...await vscode.chat.getSkills(token.token), ...await vscode.chat.getHooks(token.token)];
            found = all.filter(e => e.uri.fsPath.startsWith(home + '/repo ')).map(e =>
                [path.relative(home, e.uri.fsPath), e.sessionTypes ?? null]).sort();
            if (found.length === expected.length && i >= 3) break;
        }
        log({shared: found});
        const actual = found.map(e => e[0]).sort();
        const missing = expected.filter(f => !actual.includes(f));
        if (missing.length) log({missing});
        if (missing.length) {
            assert.equal(stage, 'multi');
            assert.deepEqual(missing.sort(), expected.filter(f => f.startsWith('repo B/.github/hooks/')).sort());
        }
        assert.deepEqual(actual, expected.filter(f => !missing.includes(f)).sort());
    }
    await verify(files.filter(f => !f.endsWith('.codex/hooks.json')).map(f => path.relative(home, f)));
    if (stage === 'removed') {
        for (const file of files) fs.unlinkSync(file);
        await verify([]);
    }
    token.dispose();
    log({completed: true});
};
