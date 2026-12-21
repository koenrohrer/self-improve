// Fixed shell identity control for vscode_providers.cjs --shell only.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const input = {command: "printf '%s%s %s' amber jay \"$COPILOT_AGENT_SESSION_ID\"", description: 'Print fixture id'};
const deny = 'Fixture declined shell';
const names = ['sessionStart', 'preToolUse', 'postToolUse'];

if (require.main === module) {
    const [name, arm] = process.argv.slice(2);
    const home = process.env.HOME;
    const e = JSON.parse(fs.readFileSync(0, 'utf8'));
    assert(/^\/private\/tmp\/si\.[a-zA-Z0-9]+\/home$/.test(home));
    assert(names.includes(name) && path.dirname(home) + '/a' === process.cwd());
    assert(e.cwd === process.cwd() && e.sessionId && (name === names[0] ? e.source === 'new' : e.toolName === 'bash'));
    fs.appendFileSync(home + '/events', JSON.stringify([name, e.sessionId]) + '\n');
    console.log(JSON.stringify(arm === 'deny' && name === 'preToolUse' ?
        {permissionDecision: 'deny', permissionDecisionReason: deny} : {}));
}

exports.delta = body => {
    assert(body.tools.some(t => t.function.name === 'bash'));
    const call = {index: 0, id: 'call_fixture', type: 'function', function: {name: 'bash', arguments: JSON.stringify(input)}};
    return {role: 'assistant', tool_calls: [call]};
};

exports.setup = (arm, home, hook, write) => {
    const command = [process.execPath, __filename].map(s => "'" + s.replaceAll("'", "'\\''") + "'").join(' ');
    const hooks = {};
    for (const name of arm === 'baseline' ? names.slice(0, 1) : names) {
        hooks[name] = [{type: 'command', bash: command + ' ' + name + ' ' + arm}];
    }
    write(hook, JSON.stringify({version: 1, hooks}));
    fs.writeFileSync(home + '/events', '');
    let confirmed = false;
    return {
        confirm(active, turnId, send) {
            if (confirmed) return;
            for (const {toolCall: tool} of active?.responseParts || []) {
                if (tool?.status !== 'pending-confirmation') continue;
                assert(arm !== 'deny' && active.id === turnId && tool.toolName === 'bash');
                assert.deepEqual(JSON.parse(tool.toolInput), input);
                assert(tool.options.some(o => o.id === 'allow-once' && o.kind === 'approve'));
                confirmed = true;
                send({type: 'chat/toolCallConfirmed', turnId, toolCallId: tool.toolCallId, approved: true,
                    confirmed: 'user-action', selectedOptionId: 'allow-once'});
                return;
            }
        },
        verify(calls) {
            assert.equal(calls.length, 2);
            const rows = fs.readFileSync(home + '/events', 'utf8').trim().split('\n').map(JSON.parse);
            const sid = rows[0][1];
            const count = {baseline: 1, observe: 3, deny: 2}[arm];
            assert.deepEqual(rows, names.slice(0, count).map(name => [name, sid]));
            const results = calls[1].filter(m => m.role === 'tool' && m.tool_call_id === 'call_fixture');
            assert.equal(results.length, 1);
            const output = JSON.stringify(results[0].content);
            assert.equal(confirmed, arm !== 'deny');
            assert.equal(output.includes(deny), arm === 'deny');
            assert(arm === 'deny' ? !output.includes('amberjay') : output.includes('amberjay ' + sid));
            console.log(arm, 'two requests, matching events', count, confirmed ? 'bound printf' : 'refused');
            calls.length = 0;
        }
    };
};
