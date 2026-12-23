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
        const body = JSON.parse(raw), tools = (body.tools || []).map(t => t.function.name), k = body.messages.filter(x => x.role === 'tool').length, n = k - (m.before ??= k);
        m.seen.push({messages: body.messages, tools}); if (m.silent) return;      // a model that never answers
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
    async function session(turns, {again, keep, wait = 180000} = {}) {      // again: the address of a session that was left open, to go on with it
        const channel = again || 'ahp-session:/' + crypto.randomUUID(); m.seen = []; const from = heard.length;
        if (!again) { const made = await request('createSession', {channel, provider: PROVIDER, config: {isolation: 'folder'}, workingDirectories: [pathToFileURL(project).href]}); if (made.error) throw Error('createSession: ' + JSON.stringify(made.error)); }
        const chat = (await state(channel)).defaultChat, out = [], had = (await state(chat)).turns || []; m.before = again ? null : 0;
        for (const [j, [text, plan]] of turns.entries()) {
            const i = had.length + j;
            m.plan = plan; const turnId = crypto.randomUUID(), answered = new Set(), t0 = Date.now(); let turn, took = false;
            dispatch(chat, {type: 'chat/turnStarted', turnId, startedAt: new Date().toISOString(), message: {origin: {kind: 'user'}, model: {id: chosen.id}, text}});
            while (!turn && Date.now() - t0 < wait) {
                await delay(200); const s = await state(chat); turn = s.turns?.[i];
                for (const {toolCall: c} of s.activeTurn?.responseParts || []) if (c?.status === 'pending-confirmation' && !answered.has(c.toolCallId)) {      // the user clicks "allow once"
                    answered.add(c.toolCallId); const o = c.options?.find(o => o.kind === 'approve');
                    dispatch(chat, {type: 'chat/toolCallConfirmed', turnId, toolCallId: c.toolCallId, approved: true, confirmed: 'user-action', ...(o ? {selectedOptionId: o.id} : {})});
                }
                // a chat of a VS Code that was killed can still count as open in it: "Session Open in Another Process". The user clicks "Take Over"
                for (const {kind, request: a} of s.activeTurn?.responseParts || []) if (kind === 'inputRequest' && a.questions?.[0]?.id === 'sessionInUse' && !answered.has(a.id)) {
                    answered.add(a.id); took = true; dispatch(chat, {type: 'chat/inputCompleted', requestId: a.id, response: 'accept', answers: {sessionInUse: {state: 'submitted', value: {kind: 'selected', value: 'takeOver'}}}});
                }
            }
            if (!turn) throw Error('the turn did not end; asked the model ' + m.seen.length + ' times; ' + JSON.stringify((await state(chat)).activeTurn?.responseParts).slice(0, 4000));
            const last = m.seen.at(-1)?.messages || [], results = last.filter(x => x.role === 'tool').slice(m.before).map(x => typeof x.content === 'string' ? x.content : JSON.stringify(x.content));
            m.before += results.length; out.push({state: turn.state, results, asked: answered.size, took, ms: Date.now() - t0, parts: JSON.stringify(turn)});
        }
        const s = await state(channel), first = m.seen[0]; if (!keep) await request('disposeSession', {channel});
        return {channel, turns: out, first: first ? JSON.stringify(first.messages) : '', tools: first?.tools || [], messages: first?.messages || [], customizations: s.customizations || [], heard: heard.slice(from)};
    }
    async function close() { ws.terminate(); m.server.close(); m.server.closeAllConnections(); if (proc.exitCode === null) { try { execFileSync('taskkill', ['/pid', String(proc.pid), '/t', '/f'], {stdio: 'ignore'}); } catch {} } await delay(1500); }
    return {session, close, home, project, data, installed, model: m, version: () => execFileSync(q(cli), ['--version'], {env, shell: true}).toString().split(/\r?\n/)[0]};
}

// ---------- the plugin in the app: node test_copilot_app.cjs <VS Code> <plugin> [count | hang]. count: no failure for the arm without this part. hang: the model is silent after VS Code was closed, and this has to fail ----------
async function main(code, from, only) {
    const lab = fs.mkdtempSync(path.join(os.tmpdir(), 'si ')), plugin = path.join(lab, 'my plug-ïn'), claude = path.join(lab, 'Zoë Ü', '.claude'), write = (f, t) => { fs.mkdirSync(path.dirname(f), {recursive: true}); fs.writeFileSync(f, t); };
    const copy = (a, b) => { fs.mkdirSync(b, {recursive: true}); for (const d of fs.readdirSync(a, {withFileTypes: true})) d.isDirectory() ? copy(a + '/' + d.name, b + '/' + d.name) : fs.copyFileSync(a + '/' + d.name, b + '/' + d.name); };      // cpSync of Node 22 garbles the ï
    copy(from, plugin); const HEAD = '<!-- managed by self-improve -->\n# T\n', KEY = 'ghp' + '_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8', count = (t, w) => t.split(w).length - 1; let bad = 0, n = 0; const counts = {};
    const read = f => fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : ''; const ok = (name, good, detail) => { n++; if (!good) { bad++; if (only !== 'count') console.log('FAIL', name, '|', String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 1500)); } };
    write(claude + '/self-improve/settings.md', 'mode: auto\n'); write(claude + '/rules/working-style.md', HEAD + '- MARKER_PERSONAL_é (2026-12, told by user)\n');
    let ed = await editor({code, lab, plugin}); const rules = path.join(claude, 'rules', 'a.md'), f = path.join(ed.project, 'a.txt');
    try {
        console.log('VS Code', ed.version()); ok('installed and switched on', ed.installed.some(x => x.name === 'self-improve' && x.enabled), ed.installed);
        // work that has nothing to do with the notes
        let plan = [['create', {path: f, file_text: 'one\n'}], ['edit', {path: f, old_str: 'one', new_str: 'uno'}], ['view', {path: f}], ['powershell', {command: 'Get-Content a.txt', description: 'x'}], ['create', {path: path.join(ed.project, 'keys.txt'), file_text: KEY}], ['create', {path: rules, file_text: HEAD + '- plain (2026-12, told by user)\n'}]];
        let r = await ed.session([['Hello', plan], ['And again', []]]), t = r.turns[0]; const first = r.first; const no = t.results.filter(x => /^Denied/.test(x)).length; counts.other = {denied: no, of: plan.length, ms: t.ms};
        ok('no other work is blocked', t.results.length === plan.length && !no, t.results); ok('no word of a failing hook in the chat', !/hook from [^"]* failed/.test(r.turns.map(x => x.parts).join('')), t.parts);
        ok('the rules and the personal notes are in what the model gets, once each', count(r.first, '# Self-improvement rules') === 1 && count(r.first, 'MARKER_PERSONAL_é') === 1, r.first.slice(-3000)); ok('and still there in the second turn', count(JSON.stringify(ed.model.seen.at(-1).messages), 'MARKER_PERSONAL_é') === 1);
        const all = r.messages.map(x => typeof x.content === 'string' ? x.content : (x.content || []).map(y => y.text || '').join('\n')).join('\n'), form = (all.match(/^@'\r?\n<the fact>\r?\n'@ \| & .* --session \S+$/m) || [''])[0]; ok('and how to save', form, all.slice(-2500));
        // the guard. Claude Code compares a hook's filter with a command without its "> file" (experiment 215), so a command is written in every way here, and no tool that runs one may be left out by the matcher
        const m = JSON.parse(read(plugin + '/com.github.copilot/hooks/hooks.json') || '{}').hooks?.preToolUse?.[0]?.matcher || '', shells = r.tools.filter(x => /shell|bash|terminal/i.test(x) && !/^(read|list|stop)_/.test(x)); counts.shells = shells;
        ok('every tool that runs a command goes to the guard', shells.length && shells.every(x => new RegExp('^(?:' + m + ')$').test(x)), [m, r.tools]);
        const to = x => `"$HOME\\.claude\\rules\\${x}.md"`, shell = command => ['powershell', {command, description: 'x'}];
        plan = [['create', {path: path.join(claude, 'rules', 'b.md'), file_text: '- key ' + KEY}], ['edit', {path: rules, old_str: 'plain', new_str: KEY}], shell(`'- ${KEY}' | Set-Content ${to('c')}`), shell(`'- ${KEY}' > ${to('d')}`),
            shell(`echo '- ${KEY}' >> ${to('e')}`), shell(`'- ${KEY}' | Out-File ${to('f')}`), shell(`[IO.File]::WriteAllText(${to('g')}, '- ${KEY}')`)];
        r = await ed.session([['Save it', plan]]); const held = r.turns[0].results.filter(x => /^Denied by preToolUse hook: self-improve secret guard/.test(x)).length; counts.guard = {denied: held, of: plan.length}; counts.start = {rules: count(first, '# Self-improvement rules'), notes: count(first, 'MARKER_PERSONAL_é'), how: form ? 1 : 0};
        ok('a made-up key is kept out of the notes, by each of seven ways', held === plan.length && !fs.readdirSync(claude + '/rules').some(x => read(claude + '/rules/' + x).replaceAll('\0', '').includes(KEY)), r.turns[0].results);
        // saving with the command from the start text, the next session, undo
        const save = (text, topic) => ['powershell', {command: form.replace('<the fact>', text).replace('<topic or repo>', topic), description: 'save'}];
        r = await ed.session([['Remember', [save('MARKER_SAVED "Zürich" → 你好', 'portkey'), save('MARKER_REPO holds here', 'repo'), save('the password: ' + KEY, 'portkey')]]]); t = r.turns[0].results;
        ok('two facts are saved, a secret is not', /^Saved: MARKER_SAVED "Zürich" → 你好 -> ~\/\.claude\/rules\/portkey\.md/.test(t[0]) && /^Saved: MARKER_REPO/.test(t[1]) && !/^Saved/.test(t[2] || '') && !read(claude + '/rules/portkey.md').includes(KEY), t);
        r = await ed.session([['Next day', [['powershell', {command: `& "${(form.match(/& "([^"]+)"/) || [])[1]}" undo`, description: 'undo'}]]]], {keep: true}); ok('the next session has both, once', count(r.first, 'MARKER_SAVED') === 1 && count(r.first, '[this repo] MARKER_REPO') === 1, r.first.slice(-1500));
        ok('undo takes the last one back', /^Undone: no longer saved: MARKER_REPO/.test(r.turns[0].results[0] || ''), r.turns[0].results);
        // ask mode: a line the user told changes with their answer, and only then; a change by hand goes through, since nobody can say here what was agreed to
        const asks = claude + '/rules/asks.md', set = claude + '/self-improve/settings.md', other = (more, text) => { const c = save(text, 'asks'); c[1].command += ' --replace "MARKER_ASK" ' + more; return c; }; write(asks, HEAD + '- MARKER_ASK one (2026-12, told by user)\n'); write(set, 'mode: ask\n');
        const asked = await ed.session([['Tidy up', [other('--ok', 'MARKER_TWO'), other('--ok --answer "yes, do that"', 'MARKER_THREE'), ['edit', {path: asks, old_str: 'MARKER_THREE', new_str: 'MARKER_FOUR'}]]]]); t = asked.turns[0].results; const text = read(asks);
        counts.ask = {without: /^Not changed: the user told you this line/.test(t[0] || ''), with: /^Saved: MARKER_THREE/.test(t[1] || ''), by_hand: text.includes('MARKER_FOUR')}; ok('ask mode: refused without the answer, changed with it, and by hand', counts.ask.without && counts.ask.with && counts.ask.by_hand, [t, text]);
        fs.rmSync(asks, {force: true}); write(set, 'mode: auto\n');
        // the same chat after VS Code was closed
        const open = r.channel, before = r.first; await ed.close(); ed = await editor({code, lab});
        counts.next_day = count(before, 'MARKER_SAVED') + count(before, '[this repo] MARKER_REPO'); ed.model.silent = only === 'hang';
        try { r = await ed.session([['Still there?', []]], {again: open, ...(only === 'hang' ? {wait: 20000} : {})}); const last = JSON.stringify(ed.model.seen.at(-1).messages); counts.resumed = {notes: count(last, '[portkey] MARKER_SAVED'), rules: count(last, '# Self-improvement rules'), messages: r.messages.length, taken_over: r.turns[0].took}; } catch (e) { counts.resumed = String(e.message); }
        ok('the chat goes on after VS Code was closed', typeof counts.resumed === 'object', counts.resumed); ed.model.silent = false;
        r = await ed.session([['A new day', []]]); ok('after a restart of VS Code a new session has the notes, without the one taken back', count(r.first, 'MARKER_SAVED') === 1 && !r.first.includes('MARKER_REPO'), r.first.slice(-1200));
    } finally { await ed.close(); }
    console.log(JSON.stringify({part: 'app', failed: bad, of: n, ...counts})); return only === 'count' ? 0 : bad;
}
// only the closing and the opening again, TIMES over: node test_copilot_app.cjs <VS Code> <plugin or none> reopen <TIMES>
async function reopen(code, from, _, times, forced) {
    const lab = fs.mkdtempSync(path.join(os.tmpdir(), 'si ')), claude = path.join(lab, 'Zoë Ü', '.claude'); let plugin;
    if (from !== 'none') { plugin = path.join(lab, 'plug'); fs.cpSync(from, plugin, {recursive: true}); }
    for (const d of ['self-improve', 'rules']) fs.mkdirSync(path.join(claude, d), {recursive: true}); fs.writeFileSync(claude + '/self-improve/settings.md', 'mode: auto\n'); fs.writeFileSync(claude + '/rules/a.md', '<!-- managed by self-improve -->\n# T\n- MARKER (2026-12, told by user)\n');
    let ed = await editor({code, lab, plugin}), went = 0; const stuck = [], taken = [], wrong = [];
    const locks = () => { const out = [], walk = d => { for (const x of fs.existsSync(d) ? fs.readdirSync(d, {withFileTypes: true}) : []) { const f = path.join(d, x.name); if (x.isDirectory()) walk(f); else if (/^inuse\./.test(x.name)) { const pid = (x.name.match(/\d+/) || [])[0]; let who = ''; try { who = pid ? execFileSync('tasklist', ['/fi', 'PID eq ' + pid, '/fo', 'csv', '/nh']).toString().trim() : ''; } catch {} let t = '(held)'; try { t = fs.readFileSync(f, 'utf8').slice(0, 200); } catch {} out.push([f, t, pid, who]); } } }; walk(path.join(lab, 'Zoë Ü', '.copilot')); return out; };
    try {
        console.log('VS Code', ed.version());
        for (let i = 0; i < times; i++) {
            const {channel} = await ed.session([['Hello', [['powershell', {command: 'echo ok', description: 'x'}]]]], {keep: true}); await ed.close(); const l = locks();
            if (forced) for (const [f, , pid] of l) if (f.endsWith('.lock')) fs.writeFileSync(f.replace('inuse.' + pid, 'inuse.' + process.pid), fs.readFileSync(f, 'utf8').replaceAll(pid, process.pid));      // as if Windows had given the number to a new process
            ed = await editor({code, lab}); if (!i) console.log('LOCKS', JSON.stringify(l));
            try {
                const r = await ed.session([['Still there?', []]], {again: channel, wait: 60000}), last = JSON.stringify(ed.model.seen.at(-1).messages), k = last.split('MARKER').length - 1; went++; if (k !== (from.endsWith('none') || from.includes('probe-r') ? 0 : 1)) wrong.push([i, k]);
                if (r.turns[0].took) { taken.push(i); console.log('TAKEN', i, 'notes', k, r.turns[0].ms, 'ms; the locks that were left', JSON.stringify(l.map(([f, t, , who]) => [path.basename(f), t, who])), 'and who has the numbers now', JSON.stringify(locks().map(([f, , , who]) => [path.basename(f), who]))); }
            } catch (e) { stuck.push(i); console.log('STUCK', i, e.message); }
        }
    } finally { await ed.close(); }
    console.log(JSON.stringify({part: 'reopen', of: +times, went, stuck, taken, wrong})); return 0;
}
module.exports = {editor};
if (require.main === module) (process.argv[4] === 'reopen' ? reopen : main)(...process.argv.slice(2)).then(b => process.exit(b ? 1 : 0), e => { console.error('FAILED', e.stack); process.exit(1); });
