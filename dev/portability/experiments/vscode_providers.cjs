// mac_shared.md. Inventory by default, --turns for paired_hosts.py, --shell for fixed printf.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {execFileSync, spawn} = require('node:child_process');
const {once} = require('node:events');
const {setTimeout: delay} = require('node:timers/promises');
const {pathToFileURL} = require('node:url');
const WebSocket = require('ws');

const code = '/Applications/Visual Studio Code.app/Contents';
const cli = code + '/Resources/app/bin/code';
const root = 'ahp-root://';
const lab = fs.mkdtempSync('/private/tmp/si.');
const data = lab + '/data';
const home = lab + '/home';
const env = {HOME: home, USERPROFILE: home, TMPDIR: lab, PATH: '/usr/bin:/bin', GIT_CONFIG_GLOBAL: '/dev/null',
    GIT_CONFIG_NOSYSTEM: '1', CODEX_HOME: home + '/.codex', COPILOT_HOME: home + '/.copilot',
    COPILOT_OFFLINE: 'true', COPILOT_AUTO_UPDATE: 'false', VSCODE_SKIP_SHELL_ENV: '1'};
const opts = {env, cwd: lab, timeout: 10000, stdio: ['ignore', 'pipe', 'ignore']};

function write(file, text) {
    fs.mkdirSync(file.slice(0, file.lastIndexOf('/')), {recursive: true});
    fs.writeFileSync(file, text, {flag: 'wx'});
}

async function connect() {
    for (let attempt = 0; attempt < 30; attempt++) {
        await delay(500);
        const list = JSON.parse(execFileSync(cli, ['agent', 'endpoints', '--cli-data-dir', lab + '/cli',
            '--user-data-dir', data], opts));
        assert.equal(list.userDataPath, data);
        if (!list.endpoints.length) continue;
        assert.equal(list.endpoints.length, 1);
        const e = list.endpoints[0];
        assert(e.type === 'editor' && e.protocolVersion === '1.2.0' && e.endpoint.type === 'socket');
        const socket = fs.realpathSync(e.endpoint.path);
        assert(socket.startsWith(lab + '/') && fs.statSync(socket).isSocket() && e.connectionToken);
        const ws = new WebSocket('ws+unix:' + socket + ':/?tkn=' + encodeURIComponent(e.connectionToken));
        ws.on('error', () => ws.terminate());
        await once(ws, 'open');
        return ws;
    }
    throw Error('Missing isolated editor endpoint');
}

async function probe(ws) {
    let id = 0;
    async function request(method, params) {
        const next = ++id;
        const response = new Promise((resolve, reject) => {
            const timer = setTimeout(() => reject(Error('timeout')), 15000);
            function receive(raw) {
                const msg = JSON.parse(raw.toString());
                if (msg.id !== next) return;
                ws.off('message', receive);
                clearTimeout(timer);
                resolve(msg);
            }
            ws.on('message', receive);
        });
        ws.send(JSON.stringify({jsonrpc: '2.0', id: next, method, params}));
        return response;
    }
    const init = await request('initialize', {channel: root, protocolVersions: ['1.2.0'],
        clientId: crypto.randomUUID(), initialSubscriptions: [root]});
    const agents = init.result.snapshots[0].state.agents;
    console.error('AHP', init.result.protocolVersion, agents.map(a => ({
        provider: a.provider, models: a.models.length,
        canRegisterModelSource: !!a.capabilities?.modelSourceRegistration
    })));
    const a = lab + '/a', b = lab + '/b';
    for (const provider of ['codex', 'copilotcli']) {
        assert(agents.some(agent => agent.provider === provider));
        const reply = await request('resolveSessionConfig', {channel: root, provider,
            workingDirectory: pathToFileURL(a).href});
        assert(reply.result?.schema);
    }
    if (process.argv[2] === '--shell') {
        return require('./vscode_turns.cjs')({ws, request, agents, root, home, write, shellLab: lab});
    }
    if (process.argv[2] === '--turns') {
        return require('./vscode_turns.cjs')({ws, request, agents, root, home, write});
    }
    const files = new Map([
        [home + '/.copilot/hooks/si.json', ['hook', true]],
        [a + '/.github/hooks/first.json', ['hook', false]],
        [a + '/.github/hooks/second.json', ['hook', false]],
        [a + '/.agents/skills/si-one/SKILL.md', ['skill', true]],
        [a + '/.github/skills/si-two/SKILL.md', ['skill', true]],
        [a + '/.codex/hooks.json', null]
    ]);
    const paths = new Map([...files.keys()].map(file => [pathToFileURL(file).href, file]));
    async function snapshot(provider, cwd, stage) {
        const channel = 'ahp-session:/' + crypto.randomUUID();
        const created = await request('createSession', {provider, channel, workingDirectories: [pathToFileURL(cwd).href]});
        if (created.error) {
            console.log(provider, 'creation blocked', created.error.code);
            assert(provider === 'codex' && created.error.code === -32007);
            return;
        }
        try {
            const expected = [...files].filter(([file, state]) => state && fs.existsSync(file) &&
                (file.startsWith(home + '/') || file.startsWith(cwd + '/')));
            let found;
            for (let i = 0; i < 12; i++) {
                await delay(400);
                const response = await request('subscribe', {channel});
                const s = response.result.snapshot.state;
                assert.equal(s.provider, provider);
                found = (s.customizations || []).flatMap(d => d.children || [])
                    .filter(c => paths.has(c.uri)).map(c => [paths.get(c.uri), [c.type, c.enabled]]);
                if (i >= 3 && found.length === expected.length) break;
            }
            console.log(provider, stage, found.map(([f, [, enabled]]) => [f.slice(lab.length), enabled]));
            assert.deepEqual(found.sort(), expected.sort());
        } finally {
            assert(!(await request('disposeSession', {channel})).error);
        }
    }
    await snapshot('codex', a, 'empty');
    await snapshot('copilotcli', a, 'empty');
    for (const [file, state] of files) {
        const name = file.split('/').at(-2);
        const command = 'printf called >> ' + lab + '/invoked';
        write(file, state?.[0] === 'skill' ?
            `---\nname: ${name}\ndescription: Synthetic test.\n---\nPreview.\n` :
            JSON.stringify({version: 1, hooks: {sessionStart: [{type: 'command', bash: command}]}}));
    }
    await snapshot('copilotcli', a, 'installed');
    await snapshot('copilotcli', b, 'switched');
    await snapshot('copilotcli', a, 'returned');
    for (const file of files.keys()) fs.unlinkSync(file);
    await snapshot('copilotcli', a, 'removed');
    assert(!fs.existsSync(lab + '/invoked'));
    console.log('No hook invocation before first send');
}

async function main() {
    write(data + '/User/settings.json', JSON.stringify({'telemetry.telemetryLevel': 'off', 'git.enabled': false,
        'extensions.autoUpdate': false, 'update.mode': 'none', 'security.workspace.trust.startupPrompt': 'never'}));
    write(home + '/.codex/config.toml', 'cli_auth_credentials_store = "file"\n[analytics]\nenabled = false\n');
    for (const dir of ['a', 'b']) execFileSync('git', ['init', '-q', dir], opts);
    const args = ['--user-data-dir', data, '--extensions-dir', lab + '/extensions'];
    console.error(execFileSync(cli, [...args, '--version'], opts).toString().split('\n')[0]);
    if (process.argv[2] === '--shell') Object.assign(env, {COPILOT_DISABLE_LOGIN_SHELL_ENV: 'true', SHELL: '/bin/bash'});
    const proc = spawn(code + '/MacOS/Code', [...args, '--new-window', '--disable-extension',
        'vscode.github-authentication', '--use-inmemory-secretstorage', '--disable-telemetry', '--disable-updates',
        '--skip-welcome', '--skip-release-notes', lab + '/a'], {cwd: lab, env, stdio: 'ignore'});
    let ws;
    try {
        ws = await connect();
        await probe(ws);
    } finally {
        ws?.terminate();
        if (proc.exitCode === null && !proc.signalCode) {
            const exit = once(proc, 'exit');
            proc.kill();
            const hard = setTimeout(() => proc.kill('SIGKILL'), 5000);
            await exit;
            clearTimeout(hard);
        }
    }
}

// Never print a connection URL or arbitrary host response.
main().catch(err => {
    console.error('Provider probe failed', err.name, err.stack.split('\n').find(l => l.includes('at ') && l.includes(__filename)));
    process.exitCode = 1;
}).finally(() => fs.rmSync(lab, {recursive: true, force: true, maxRetries: 3}));
