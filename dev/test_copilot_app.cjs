// VS Code's own Copilot runtime on GitHub's Windows machine: no login, no Copilot subscription, no model. A stand-in on this machine answers as the model
// and asks for the tool calls of a fixed plan, so this shows what the app does with the plugin's hooks and says nothing about what a model makes of them.
// How the app is driven was worked out in dev/portability/experiments/vscode_providers.cjs. Needs `npm install ws` beside it. All keys are fake.
const fs = require('node:fs'), os = require('node:os'), path = require('node:path'), http = require('node:http'), assert = require('node:assert/strict');
const {execFileSync, spawn} = require('node:child_process'), {once} = require('node:events'), {setTimeout: delay} = require('node:timers/promises'), {pathToFileURL} = require('node:url');
const ROOT = 'ahp-root://', FORMAT = 'code.visualstudio.com/byok-endpoints@1', PROVIDER = 'copilotcli';

// ---------- the stand-in for the model: one answer per request, tool calls first, then a closing word ----------
function model() {
    const m = {plan: [], seen: [], other: []};
    m.server = http.createServer(async (req, res) => {
        let raw = ''; req.setEncoding('utf8'); for await (const c of req) raw += c;
        if (req.method !== 'POST' || !req.url.endsWith('/chat/completions')) { m.other.push(req.method + ' ' + req.url); return res.writeHead(404).end(); }
        const body = JSON.parse(raw), tools = (body.tools || []).map(t => t.function.name), n = body.messages.filter(x => x.role === 'tool').length - m.before;
        m.seen.push({messages: body.messages, tools});
        const use = tools.length && m.plan[n], base = {id: 'chatcmpl-x', created: 1700000000, model: body.model, object: 'chat.completion.chunk'};
        const delta = use ? {role: 'assistant', tool_calls: [{index: 0, id: 'call_' + m.before + '_' + n, type: 'function', function: {name: use[0], arguments: JSON.stringify(use[1])}}]} : {role: 'assistant', content: 'StandInDone'};
        if (!body.stream) return res.writeHead(200, {'content-type': 'application/json'}).end(JSON.stringify({...base, object: 'chat.completion', choices: [{index: 0, message: delta, finish_reason: use ? 'tool_calls' : 'stop'}]}));
        res.writeHead(200, {'content-type': 'text/event-stream'});
        for (const c of [{index: 0, delta, finish_reason: null}, {index: 0, delta: {}, finish_reason: use ? 'tool_calls' : 'stop'}]) res.write('data: ' + JSON.stringify({...base, choices: [c]}) + '\n\n');
        res.end('data: [DONE]\n\n');
    });
    m.before = 0; return m;
}

// ---------- VS Code with a profile and a home folder of its own ----------
async function editor({code, lab, plugin, settings = {}, env: extra = {}}) {
    const WebSocket = require('ws'), home = path.join(lab, 'Zoë Ü'), data = path.join(lab, 'data'), cli = path.join(code, 'bin', 'code.cmd'), project = path.join(lab, 'my pröj');
    for (const d of [home, project, path.join(data, 'User'), path.join(lab, 'tmp')]) fs.mkdirSync(d, {recursive: true});
    fs.writeFileSync(path.join(data, 'User/settings.json'), JSON.stringify({'telemetry.telemetryLevel': 'off', 'git.enabled': false, 'extensions.autoUpdate': false, 'update.mode': 'none',
        'security.workspace.trust.startupPrompt': 'never', ...settings}));
    const env = {...Object.fromEntries(Object.entries(process.env).filter(([k]) => !/^(GITHUB_|RUNNER_|ACTIONS_|HOME$|PSMODULEPATH$|CLAUDE|COPILOT)/i.test(k))),
        USERPROFILE: home, APPDATA: path.join(home, 'AppData/Roaming'), LOCALAPPDATA: path.join(home, 'AppData/Local'), TEMP: path.join(lab, 'tmp'), TMP: path.join(lab, 'tmp'),
        COPILOT_OFFLINE: 'true', COPILOT_AUTO_UPDATE: 'false', VSCODE_SKIP_SHELL_ENV: '1', ...extra};
    for (const d of [env.APPDATA, env.LOCALAPPDATA]) fs.mkdirSync(d, {recursive: true});
    const args = ['--user-data-dir', data, '--extensions-dir', path.join(lab, 'extensions')];
    const proc = spawn(path.join(code, 'Code.exe'), [...args, '--new-window', '--disable-extension', 'vscode.github-authentication', '--use-inmemory-secretstorage', '--disable-telemetry', '--disable-updates',
        '--skip-welcome', '--skip-release-notes', '--disable-workspace-trust', project], {cwd: lab, env, stdio: 'ignore'});
    const q = s => '"' + s + '"';
    let ws;
    for (let i = 0; i < 60 && !ws; i++) {
        await delay(1000);
        let list; try { list = JSON.parse(execFileSync(q(cli), ['agent', 'endpoints', '--cli-data-dir', q(path.join(lab, 'cli')), '--user-data-dir', q(data)], {env, cwd: lab, shell: true, timeout: 20000, stdio: ['ignore', 'pipe', 'pipe']})); } catch (e) { if (i > 57) throw Error('endpoints: ' + String(e.stderr || e).slice(0, 600)); continue; }
        const e = list.endpoints.find(x => x.type === 'editor'); if (!e) continue;
        editor.protocol = e.protocolVersion;
        ws = new WebSocket('ws+unix:' + e.endpoint.path + ':/?tkn=' + encodeURIComponent(e.connectionToken)); ws.on('error', () => {}); await once(ws, 'open');
    }
    if (!ws) throw Error('VS Code opened no endpoint');
    let id = 0, seq = 0; const heard = []; ws.on('message', r => { const m = JSON.parse(r); if (m.method) heard.push(r.toString()); });
    const request = (method, params) => new Promise((yes, no) => {
        const mine = ++id, t = setTimeout(() => no(Error('no answer to ' + method)), 30000), on = r => { const m = JSON.parse(r); if (m.id !== mine) return; ws.off('message', on); clearTimeout(t); yes(m); };
        ws.on('message', on); ws.send(JSON.stringify({jsonrpc: '2.0', id: mine, method, params}));
    });
    const dispatch = (channel, action) => ws.send(JSON.stringify({jsonrpc: '2.0', method: 'dispatchAction', params: {channel, clientSeq: ++seq, action}}));
    const state = async channel => { const r = await request('subscribe', {channel}); if (r.error) throw Error(JSON.stringify(r.error)); return r.result.snapshot.state; };
    const init = await request('initialize', {channel: ROOT, protocolVersions: [editor.protocol], clientId: crypto.randomUUID(), initialSubscriptions: [ROOT]});
    if (init.error) throw Error('initialize: ' + JSON.stringify(init.error));
    // what the Plugins page sends for "+ next to User": the runtime installs the folder itself
    let installed = [];
    if (plugin) {
        const r = await request('vscode/installPlugin', {channel: ROOT, provider: PROVIDER, source: plugin}); if (r.error) throw Error('install: ' + JSON.stringify(r.error));
        const l = await request('vscode/listPluginInstallations', {channel: ROOT, provider: PROVIDER}); installed = l.result || [];
    }
    const m = model(); m.server.listen(0, '127.0.0.1'); await once(m.server, 'listening');
    const source = 'fixture-' + crypto.randomUUID(), endpoint = {type: 'openai', wireApi: 'completions', baseUrl: `http://127.0.0.1:${m.server.address().port}/v1`};
    dispatch(ROOT, {type: 'root/modelSourceRegisterRequested', provider: PROVIDER, modelSourceId: source, displayName: 'Stand-in', registration: {format: FORMAT, definition: {requiresCredential: false,
        models: [{id: 'fixture', name: 'Stand-in', endpoint, toolCalling: true, maxInputTokens: 200000, maxOutputTokens: 4096}]}}});
    let chosen; for (let i = 0; i < 60 && !chosen; i++) { await delay(500); chosen = (await state(ROOT)).agents.find(a => a.provider === PROVIDER)?.models?.[0]; }
    if (!chosen) throw Error('the stand-in was not taken as a model source: ' + JSON.stringify((await state(ROOT)).modelSources || []).slice(0, 800));
    // one session: each entry of turns is [text, plan]; gives back what the model was sent and what the chat shows
    async function session(turns, folder = project) {
        const channel = 'ahp-session:/' + crypto.randomUUID(); m.seen = []; m.before = 0; const from = heard.length;
        const made = await request('createSession', {channel, provider: PROVIDER, config: {isolation: 'folder'}, workingDirectories: [pathToFileURL(folder).href]});
        if (made.error) throw Error('createSession: ' + JSON.stringify(made.error));
        const chat = (await state(channel)).defaultChat, out = []; await state(chat);
        for (const [i, [text, plan]] of turns.entries()) {
            m.plan = plan; const turnId = crypto.randomUUID(), answered = new Set(), t0 = Date.now(); let turn;
            dispatch(chat, {type: 'chat/turnStarted', turnId, startedAt: new Date().toISOString(), message: {origin: {kind: 'user'}, model: {id: chosen.id}, text}});
            while (!turn && Date.now() - t0 < 180000) {
                await delay(200); const s = await state(chat); turn = s.turns?.[i];
                for (const {toolCall: c} of s.activeTurn?.responseParts || []) if (c?.status === 'pending-confirmation' && !answered.has(c.toolCallId)) {      // the user clicks "allow once"
                    answered.add(c.toolCallId); const o = c.options?.find(o => o.kind === 'approve');
                    dispatch(chat, {type: 'chat/toolCallConfirmed', turnId, toolCallId: c.toolCallId, approved: true, confirmed: 'user-action', ...(o ? {selectedOptionId: o.id} : {})});
                }
            }
            if (!turn) throw Error('the turn did not end; asked the model ' + m.seen.length + ' times; ' + JSON.stringify((await state(chat)).activeTurn).slice(0, 1500));
            const last = m.seen.at(-1)?.messages || [], results = last.filter(x => x.role === 'tool').slice(m.before).map(x => typeof x.content === 'string' ? x.content : JSON.stringify(x.content));
            m.before += results.length; out.push({state: turn.state, results, asked: answered.size, ms: Date.now() - t0, parts: JSON.stringify(turn)});
        }
        const s = await state(channel), first = m.seen[0]; await request('disposeSession', {channel});
        return {turns: out, first: first ? JSON.stringify(first.messages) : '', tools: first?.tools || [], messages: first?.messages || [], customizations: s.customizations || [], heard: heard.slice(from)};
    }
    async function close() { ws.terminate(); m.server.close(); m.server.closeAllConnections(); if (proc.exitCode === null) { try { execFileSync('taskkill', ['/pid', String(proc.pid), '/t', '/f'], {stdio: 'ignore'}); } catch {} } await delay(1500); }
    return {session, close, home, project, data, installed, model: m, version: () => execFileSync(q(cli), ['--version'], {env, shell: true}).toString().split(/\r?\n/)[0]};
}
module.exports = {editor};
