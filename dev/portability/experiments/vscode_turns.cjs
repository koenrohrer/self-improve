// Called from vscode_providers.cjs for paired_hosts.py --vscode and the fixed --shell test.
const http = require('node:http');
const fs = require('node:fs');
const {once} = require('node:events');
const assert = require('node:assert/strict');
const {setTimeout: delay} = require('node:timers/promises');
const {pathToFileURL} = require('node:url');
const {createInterface} = require('node:readline');

const warning = 'Self-improve could not load some notes.';
const prompt = 'FixtureMaple00.';
const answer = 'SyntheticReplyBirch';

function scripted(calls, shell) {
    return http.createServer(async (req, res) => {
        let raw = '';
        req.setEncoding('utf8');
        for await (const chunk of req) raw += chunk;
        calls.push(null);
        if (req.method !== 'POST' || req.url !== '/v1/chat/completions') return res.writeHead(400).end();
        const body = JSON.parse(raw);
        if (body.model !== 'fixture' || body.stream !== true) return res.writeHead(400).end();
        if (raw.includes(warning) || raw.includes('damaged.md')) return res.writeHead(400).end();
        calls[calls.length - 1] = body.messages;
        const base = {id: 'chatcmpl-fixture', created: 1700000000, model: 'fixture', object: 'chat.completion.chunk'};
        const first = shell && calls.length === 1;
        const delta = first ? shell.delta(body) : {role: 'assistant', content: answer};
        res.writeHead(200, {'content-type': 'text/event-stream'});
        for (const choice of [{index: 0, delta, finish_reason: null}, {index: 0, delta: {}, finish_reason: first ? 'tool_calls' : 'stop'}]) {
            res.write('data: ' + JSON.stringify({...base, choices: [choice]}) + '\n\n');
        }
        res.end('data: [DONE]\n\n');
    });
}

module.exports = async function turns({ws, request, agents, root, home, write, shellLab}) {
    const lab = shellLab || process.cwd();
    const shell = shellLab && require('./vscode_shell.cjs');
    if (!shell) assert(/^\/private\/tmp\/si-paired\.[a-zA-Z0-9_-]+$/.test(lab) && fs.existsSync(lab + '/offline-fixture'));
    const provider = 'copilotcli';
    const format = 'code.visualstudio.com/byok-endpoints@1';
    const source = 'fixture-' + crypto.randomUUID();
    const agent = agents.find(a => a.provider === provider);
    assert(agent.capabilities.modelSourceRegistration.formats.some(f => f.format === format));
    assert(!agent.models.length);
    const calls = [];
    const server = scripted(calls, shell);
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    let seq = 0;
    function dispatch(channel, action) {
        ws.send(JSON.stringify({jsonrpc: '2.0', method: 'dispatchAction', params: {channel, clientSeq: ++seq, action}}));
    }
    async function state(channel) {
        return (await request('subscribe', {channel})).result.snapshot.state;
    }
    async function selected() {
        const catalog = await state(root);
        const models = catalog.agents.find(a => a.provider === provider).models;
        if (!models.length) return;
        assert(models.length === 1 && models[0].modelSourceId === source);
        const live = catalog.modelSources.find(s => s.id === source);
        assert(live.state.kind === 'ready' && live.registration.definition.models[0].endpoint.baseUrl === baseUrl);
        return {id: models[0].id};
    }
    const baseUrl = 'http://127.0.0.1:' + server.address().port + '/v1';
    const hook = home + '/.copilot/hooks/si.json';
    const lines = shell ? ['deny', 'observe', 'baseline'] : createInterface({input: process.stdin});
    try {
        const endpoint = {type: 'openai', wireApi: 'completions', baseUrl};
        const definition = {requiresCredential: false, models: [{id: 'fixture', name: 'Offline Fixture', endpoint,
            toolCalling: true, maxInputTokens: 64000, maxOutputTokens: 2048}]};
        dispatch(root, {type: 'root/modelSourceRegisterRequested', provider, modelSourceId: source,
            displayName: 'Fixture', registration: {format, definition}});
        for (let i = 0; i < 30 && !await selected(); i++) await delay(200);
        assert(await selected());
        console.log('ready');
        for await (const line of lines) {
            const {folder, install, worktree, duplicate, repeat, warn} = shell ? {folder: 'a'} : JSON.parse(line);
            assert(['a', 'b'].includes(folder));
            if (install && !fs.existsSync(hook)) {
                const file = (__dirname + '/vscode_start.py').replaceAll("'", "'\\''");
                const bash = "SI_PAIR=" + lab + " /usr/bin/python3 -B '" + file + "' ";
                write(hook, JSON.stringify({version: 1, hooks: {
                    sessionStart: [{type: 'command', bash: bash + 'start'}],
                    userPromptSubmitted: [{type: 'command', bash: bash + 'prompt'}]
                }}));
            }
            if (!install && fs.existsSync(hook)) fs.unlinkSync(hook);
            const probe = shell?.setup(line, home, hook, write);
            const second = home + '/.copilot/hooks/duplicate.json';
            if (duplicate) {
                const {sessionStart} = JSON.parse(fs.readFileSync(hook)).hooks;
                write(second, JSON.stringify({version: 1, hooks: {sessionStart}}));
            }
            let notifications = 0;
            function count(raw) {
                if (raw.includes(warning) && JSON.parse(raw.toString()).method) notifications++;
            }
            ws.on('message', count);
            const channel = 'ahp-session:/' + crypto.randomUUID();
            const config = {isolation: worktree ? 'worktree' : 'folder'};
            const workingDirectories = [pathToFileURL(lab + '/' + folder).href];
            const created = await request('createSession', {channel, provider, config, workingDirectories});
            assert(!created.error);
            try {
                const session = await state(channel);
                const chat = session.defaultChat;
                assert(session.config.values.isolation === config.isolation && chat.startsWith('ahp-chat:'));
                await state(chat);
                for (let index = 0; index < (repeat ? 2 : 1); index++) {
                    const model = await selected();
                    assert(model);
                    const turnId = crypto.randomUUID();
                    dispatch(chat, {type: 'chat/turnStarted', turnId, startedAt: new Date().toISOString(),
                        message: {origin: {kind: 'user'}, model, text: index ? 'FixtureMaple01.' : prompt}});
                    let turn;
                    for (let i = 0; i < 80 && !turn; i++) {
                        await delay(250);
                        const current = await state(chat);
                        turn = current.turns?.[index];
                        probe?.confirm(current.activeTurn, turnId, action => dispatch(chat, action));
                    }
                    assert(turn?.state === 'complete' && JSON.stringify(turn.responseParts).includes(answer));
                    if (probe) {
                        probe.verify(calls);
                        continue;
                    }
                    assert(calls.length === 1 && JSON.stringify(calls[0]).includes(prompt));
                    // Only synthetic inputs go over this private pipe. No request headers.
                    const messages = calls.pop();
                    if (index) {
                        const raw = JSON.stringify(messages);
                        for (const text of [prompt, 'FixtureMaple01.', answer]) assert.equal(raw.split(text).length, 2);
                    }
                    const inTurn = JSON.stringify(turn).includes(warning);
                    if (warn) {
                        assert(notifications > 0 && inTurn);
                        console.error('VS Code warning notifications', notifications, 'in turn', inTurn);
                    } else {
                        assert(!notifications && !inTurn);
                    }
                    console.log(JSON.stringify(messages));
                }
            } finally {
                ws.off('message', count);
                if (probe) fs.unlinkSync(hook);
                if (duplicate) fs.unlinkSync(second);
                assert(!(await request('disposeSession', {channel})).error);
            }
        }
    } finally {
        if (!shell) lines.close();
        server.close();
        server.closeAllConnections();
    }
};
