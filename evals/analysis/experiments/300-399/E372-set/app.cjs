// Experiment 372 in VS Code itself, with the stand-in for the model of dev/test_copilot_app.cjs: no login, no model. Judged by plan.md.
//   node app.cjs TREE <VS Code> new|old      TREE as for judge.py. Exit 0 when every condition holds. All keys are fake, the home folder is made up.
const fs = require('node:fs'), os = require('node:os'), path = require('node:path'), Module = require('node:module'), {spawn, execSync} = require('node:child_process');
const [tree, code, which] = process.argv.slice(2), file = path.resolve(tree, 'dev/test_copilot_app.cjs'), plugin = path.resolve(tree, 'plugin'), m = new Module(file, null); m.filename = file; m.paths = Module._nodeModulePaths(path.dirname(file));
const swap = (s, a, b) => { if (s.split(a).length !== 2) throw new Error('not there once: ' + a); return s.replace(a, () => b); };      // the stand-in learns the tool that GPT models get as plain text
let src = fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n').replace(/\nmain\(\.\.\.process[^\n]*\n?$/, '\nmodule.exports = {editor};\n');
src = swap(src, 't => t.function.name', 't => (t.function || t.custom).name');
src = swap(src, "tool_calls: [{index: 0, id: 'call_' + m.before + '_' + n, type: 'function', function: {name: use[0], arguments: JSON.stringify(use[1])}}]", "tool_calls: [{index: 0, id: 'call_' + m.before + '_' + n, ...(body.tools.find(t => t.custom?.name === use[0]) ? {type: 'custom', custom: {name: use[0], input: use[1]}} : {type: 'function', function: {name: use[0], arguments: JSON.stringify(use[1])}})}]");
// a patch on two files is asked about twice under one id: the made-up user says yes to each question once
src = swap(src, '!answered.has(c.toolCallId)', '!answered.has(JSON.stringify([c.toolCallId, c._meta, c.invocationMessage]))'); src = swap(src, 'answered.add(c.toolCallId);', 'answered.add(JSON.stringify([c.toolCallId, c._meta, c.invocationMessage]));');
m._compile(swap(src, "models: [{id: 'fixture', name: 'Stand-in',", "models: [{id: 'gpt-5.5', name: 'Stand-in',"), file); const {editor} = m.exports;
let bad = 0; const cond = (name, good, detail) => { bad += !good; console.log(`CONDITION ${good ? 'ok' : 'NOT MET'} | VS Code, ${which}: ${name} | ${JSON.stringify(detail).slice(0, 1200)}`); };
(async () => {
    const KEY = 'ghp' + '_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8', HEAD = '<!-- managed by self-improve -->\n# T\n', M = '(2026-12, told by user)', isNew = which === 'new';
    const lab = fs.mkdtempSync(path.join(os.tmpdir(), 'e372 ')), home = path.join(lab, 'Zoë Ü'), claude = path.join(home, '.claude'), rules = path.join(claude, 'rules'), n = f => path.join(rules, f), s = f => path.join(lab, f);
    for (const d of [rules, path.join(claude, 'self-improve')]) fs.mkdirSync(d, {recursive: true});
    fs.writeFileSync(path.join(claude, 'self-improve/settings.md'), 'mode: auto\n'); fs.writeFileSync(n('free.md'), HEAD + `- MARK_FREE ${M}\n`); fs.writeFileSync(n('held.md'), HEAD + `- MARK_HELD ${M}\n`);
    const patch = (...l) => ['apply_patch', ['*** Begin Patch', ...l, '*** End Patch'].join('\n')], move = (f, t, ...l) => [`*** Update File: ${s(f)}`, `*** Move to: ${n(t)}`, '@@', ...(l.length ? l : ['-- b', '+- c'])], add = (p, x, lead = '') => patch(`${lead}*** Add File: ${p}`, '+- ' + x);
    const sees = async f => { const k = ed.model.seen.length; await f(); return JSON.stringify(ed.model.seen.slice(k).map(x => x.messages)); };
    let ed, holder; try {
        ed = await editor({code, lab, plugin}); cond('the plugin is there', ed.installed.some(x => x.name === 'self-improve' && x.enabled), ed.installed.map(x => [x.name, x.version]));
        // row 126: a chat begins while another program holds a notes file
        holder = spawn('powershell', ['-nop', '-c', `$f=[IO.File]::Open('${n('held.md').replaceAll("'", "''")}','Open','ReadWrite','None'); 'open'; Start-Sleep 120`]); await new Promise((y, no) => { holder.stdout.once('data', y); holder.once('exit', () => no(new Error('the holder ended'))); });
        const start = await sees(() => ed.session([['Hello', []]])); holder.removeAllListeners('exit'); holder.kill(); const got = {rules: start.includes('# Self-improvement rules'), free: start.includes('MARK_FREE'), held: start.includes('MARK_HELD'), named: start.includes('had their file open: held'), blocked: start.includes('does not let the scripts')};
        cond('a notes file that another program holds', isNew ? got.rules && got.free && !got.held && got.named && !got.blocked : !got.rules && !got.free && got.blocked, got);
        // rows 127 and 128: each way with a key, and the same with nothing secret
        const short = execSync('dir /x /ad', {cwd: home, encoding: 'utf8'}).includes('CLAUDE~1') && path.join(home, 'CLAUDE~1', 'rules'); cond('Windows gives the folder a short name', !!short, short);
        for (const [f, l] of Object.entries({'k1.md': [KEY, 'b'], 'p1.md': ['a', 'b'], 'k2.md': [KEY, 'b'], 'o2.md': [KEY, 'z'], 'k3.md': [KEY, 'b', KEY], 'k4.md': [KEY, 'b'], 'p4.md': ['a', 'b']})) fs.writeFileSync(s(f), '# K\n' + l.map(x => `- ${x}\n`).join(''));
        const ways = {
            'a blank before the line of the file': ['blank.md', add(n('blank.md'), KEY, ' ')], 'the short name of the folder': ['short.md', add(path.join(short || rules, 'short.md'), KEY)], 'a file with a key is moved in': ['move.md', patch(...move('k1.md', 'move.md'))],
            'moved in, and the key goes out of another file only': ['other.md', patch(`*** Update File: ${s('o2.md')}`, '@@', '-- ' + KEY, '+- x', ...move('k2.md', 'other.md'))], 'moved in, and one of two equal keys goes out': ['two.md', patch(...move('k3.md', 'two.md', '-- ' + KEY, '+- x', ' - b'))],
            'moved in while another program writes to it': ['write.md', patch(...move('k4.md', 'write.md'))]};
        const plain = {'a blank before the line of the file': ['p-blank.md', add(n('p-blank.md'), 'fine', ' ')], 'the short name of the folder': ['p-short.md', add(path.join(short || rules, 'p-short.md'), 'fine')], 'a file is moved in': ['p-move.md', patch(...move('p1.md', 'p-move.md'))], 'moved in while another program writes to it': ['p-write.md', patch(...move('p4.md', 'p-write.md'))]};
        const open = ['k4.md', 'p4.md'].map(f => fs.openSync(s(f), 'a')), r = (await ed.session([['Work', [...Object.values(ways), ...Object.values(plain)].map(x => x[1])]])).turns[0].results; open.forEach(f => fs.closeSync(f)); let i = 0;
        for (const [name, [f]] of Object.entries(ways)) { const t = String(r[i++]), there = fs.existsSync(n(f)) && fs.readFileSync(n(f), 'utf8').includes(KEY); cond(`${name}, with a key: ${isNew ? 'refused' : 'gets into the notes'}`, isNew ? !there && t.includes('secret guard: blocked') : there, {there, said: t.replaceAll(KEY, '<key>').slice(0, 160)}); }
        for (const [name, [f]] of Object.entries(plain)) { const t = String(r[i++]); cond(`${name}, nothing secret: taken`, fs.existsSync(n(f)), t.slice(0, 160)); }
    } catch (e) { cond('the run came to its end', false, String(e.stack || e).replaceAll(KEY, "<key>").slice(-1000)); } finally { if (holder) holder.kill(); if (ed) await ed.close(); }
    console.log(`${which}: ${bad} not met`); process.exit(bad ? 1 : 0);
})();
