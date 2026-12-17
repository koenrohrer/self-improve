// Offline handoff only. See owner-delivery.md. No editor or model.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { launch } from './owner-reconnect.mjs';

const helper = fileURLToPath(new URL('../../../plugin/hooks/si.sh', import.meta.url));
const suffix = { report_preference: 'End reports with checked.' };
const color = { report_preference: 'Use violet charts.' };

function envelope(host, value) {
  const additionalContext = JSON.stringify(value);
  if (host === 'codex')
    return { hookSpecificOutput: { hookEventName: 'SessionStart', additionalContext } };
  if (host === 'copilot') return { additionalContext };
  return {};
}

function receiver(initial, send) {
  // The simulated editor reports every transition, including a switch back.
  let state = { ...initial, thread: 'one', trusted: true, enabled: true };
  let generation = 0;
  const eligible = () => state.enabled === true && state.trusted === true && !!state.thread;
  function change(fields) {
    state = { ...state, ...fields };
    generation++;
  }
  async function begin(source) {
    const serial = ++generation;
    const current = () => serial === generation && eligible();
    if (!current() || source !== 'startup') return null;
    const { host, profile, repo } = state;
    const scope = { host, profile, repo };
    try {
      const ticket = await send({ action: 'connect', scope });
      if (!current() || !ticket?.epoch) return null;
      const request = { action: 'startup', scope, ticket };
      const value = await send(request);
      if (!value || typeof value !== 'object' || !current()) return null;
      let used = false;
      return {
        // Negative control only. The fixture never sends this to a host.
        blind: () => envelope(host, value),
        async deliver() {
          if (used || !current()) return {};
          used = true;
          try {
            const fresh = await send(request);
            if (!current() || JSON.stringify(fresh) !== JSON.stringify(value)) return {};
            return envelope(host, fresh);
          } catch { return {}; }
        },
      };
    } catch { return null; }
  }
  return { begin, change };
}

async function exercise(host) {
  const home = mkdtempSync(join(tmpdir(), 'delivery-'));
  const env = { HOME: home, USERPROFILE: home, PATH: process.env.PATH, GIT_CONFIG_NOSYSTEM: '1' };
  const workers = [];
  const start = () => {
    const worker = launch(home, env);
    workers.push(worker);
    return worker;
  };
  try {
    const save = text => assert.match(execFileSync('bash', [helper, 'note', 'conventions',
      '--session', host + '-delivery', '--asked'], {
      cwd: home, env, input: text + '\n', encoding: 'utf8', timeout: 8000,
    }), /Saved:/);
    save(suffix.report_preference + '\n' + color.report_preference);
    const a = { host, profile: 'fixture', repo: 'a' };
    const b = { ...a, repo: 'b' };
    let owner = start();
    const connect = scope => owner.send({ action: 'connect', scope });
    const apply = async (scope, action, option) => {
      const ticket = await connect(scope);
      return owner.send({ scope, action, option, ticket });
    };
    const approve = async (scope, option) =>
      assert.equal(await apply(scope, 'approve', option), 'approved');
    const revoke = async () => assert.equal(await apply(a, 'revoke'), 'revoked');
    await approve(a, 'suffix');
    await approve(b, 'color');
    const [ta, tb] = await Promise.all([connect(a), connect(b)]);
    assert.notEqual(ta.id, tb.id, 'crossed tickets');
    const lookup = (scope, ticket) => owner.send({ scope, ticket, action: 'startup' });
    assert.deepEqual(await Promise.all([lookup(a, ta), lookup(b, tb)]), [suffix, color]);
    const expected = host === 'codex'
      ? { hookSpecificOutput: { hookEventName: 'SessionStart', additionalContext: JSON.stringify(suffix) } }
      : { additionalContext: JSON.stringify(suffix) };
    let offline = false, onReply;
    const window = (scope = a) => receiver(scope, async msg => {
      if (offline) throw Error('owner unavailable');
      const result = await owner.send(msg);
      onReply?.();
      return result;
    });
    const parallel = await Promise.all([window(a).begin('startup'), window(b).begin('startup')]);
    const outputs = await Promise.all(parallel.map(reply => reply.deliver()));
    assert.deepEqual(outputs[0], expected);
    assert.deepEqual(outputs[1], host === 'codex'
      ? { hookSpecificOutput: { hookEventName: 'SessionStart', additionalContext: JSON.stringify(color) } }
      : { additionalContext: JSON.stringify(color) });
    let withheld = 0;
    async function delay(label, transition) {
      const client = window();
      const pending = await client.begin('startup');
      assert.deepEqual(pending.blind(), expected, label);
      await transition(client);
      assert.deepEqual(await pending.deliver(), {}, label);
      withheld++;
    }
    const client = window();
    assert.equal(await client.begin('resume'), null);
    const valid = await client.begin('startup');
    await approve(b, 'suffix');
    assert.deepEqual(await Promise.all([valid.deliver(), valid.deliver()]), [expected, {}]);
    await delay('switch back', w => { w.change({ repo: 'b' }); w.change({ repo: 'a' }); });
    await delay('profile', w => w.change({ profile: 'other' }));
    await delay('thread', w => w.change({ thread: 'two' }));
    await delay('opt out', w => w.change({ enabled: false }));
    await delay('trust', w => w.change({ trusted: false }));
    await delay('new startup', async w => {
      const recent = await w.begin('startup');
      assert.deepEqual(await recent.deliver(), expected);
    });
    await delay('during validation', w => { onReply = () => w.change({ thread: 'two' }); });
    onReply = undefined;
    await delay('offline', () => { offline = true; });
    offline = false;
    await delay('replacement', async () => {
      const previous = owner;
      owner = start();
      await connect(a);
      await previous.kill();
    });
    await delay('revoke', revoke);
    await approve(a, 'suffix');
    await delay('identical approval', async () => { await revoke(); await approve(a, 'suffix'); });
    await delay('changed note', () => save('Use dashed lines.'));
    assert.equal(await window().begin('startup'), null);
    await approve(a, 'suffix');
    const fresh = await window().begin('startup');
    assert.deepEqual(await fresh.deliver(), expected);
    console.log(host, withheld, 'delayed replies withheld, fresh handoff verified');
  } finally {
    await Promise.all(workers.map(worker => worker.kill()));
    rmSync(home, { recursive: true, force: true });
  }
}

for (const host of ['codex', 'copilot']) await exercise(host);
