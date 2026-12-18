// Extension test entry point for the disposable workbench only.
const vscode = require('vscode');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

exports.run = async () => {
    const home = path.dirname(__dirname);
    const repo = path.join(home, 'repo A');
    assert.equal(process.env.HOME, home);
    assert.equal(vscode.workspace.workspaceFolders[0].uri.fsPath, repo);
    const log = data => fs.appendFileSync(path.join(home, 'report'), JSON.stringify(data) + '\n');
    log({version: vscode.version, trusted: vscode.workspace.isTrusted,
        skills: typeof vscode.chat.getSkills, hooks: typeof vscode.chat.getHooks});
    const files = ['.agents/skills/si-agent/SKILL.md', '.github/skills/si-github/SKILL.md',
        '.github/hooks/first.json', '.github/hooks/second.json', '.codex/hooks.json'];
    const token = new vscode.CancellationTokenSource();
    async function snapshot() {
        const entries = [...await vscode.chat.getSkills(token.token), ...await vscode.chat.getHooks(token.token)];
        return entries.map(e => path.relative(repo, e.uri.fsPath)).filter(f => files.includes(f)).sort();
    }
    assert.deepEqual(await snapshot(), []);
    for (const f of files) {
        const uri = vscode.Uri.file(path.join(repo, f));
        const name = path.basename(path.dirname(f));
        const body = f.endsWith('.md') ? `---\nname: ${name}\ndescription: Synthetic inventory fixture.\n---\nPreview.\n` :
            JSON.stringify({hooks: {SessionStart: [{hooks: [{type: 'command', command: 'echo fixture'}]}]}});
        await vscode.workspace.fs.createDirectory(vscode.Uri.file(path.dirname(uri.fsPath)));
        await vscode.workspace.fs.writeFile(uri, Buffer.from(body));
    }
    await new Promise(resolve => setTimeout(resolve, 3000));
    const found = await snapshot();
    log({found});
    for (const f of files) await vscode.workspace.fs.delete(vscode.Uri.file(path.join(repo, f)));
    await new Promise(resolve => setTimeout(resolve, 3000));
    const removed = await snapshot();
    log({removed});
    assert.deepEqual(removed, []);
    assert.deepEqual(found, files.slice(0, 4).sort());
    log({passed: true});
    token.dispose();
};
