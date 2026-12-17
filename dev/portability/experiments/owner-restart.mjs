// Offline only. See owner-restart.md. No extension activation or installation.
import assert from 'node:assert/strict';
import { createHash, randomUUID } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const choices = new Map([['suffix', 'End reports with checked.'], ['color', 'Use violet charts.']]);
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const record = (key, option, bytes, revision) =>
  JSON.stringify([2, key, option, digest(bytes), revision]);

// All inputs except toolArgs come from the synthetic owner. No hook supplies scope.
// One storage owner. A revoke can interrupt an open dialog or snapshot read.
export async function operate(editor, action, ...toolArgs) {
  const { host, profile, repo } = editor.scope;
  if (!['codex', 'copilot'].includes(host) ||
      ![profile, repo].every(id => typeof id === 'string' && id.trim())) return null;
  const key = 'choice.' + digest(JSON.stringify([host, profile, repo]));
  const storage = editor.secrets;
  const versionKey = key + '.revision';
  const version = () => storage.get(versionKey);
  const enabled = () => editor.isTrusted === true && editor.optIn === true &&
    editor.scope.host === host && editor.scope.profile === profile && editor.scope.repo === repo;
  try {
    if (action === 'revoke') {
      // Invalidate even a dialog opened when no earlier grant existed.
      const next = randomUUID();
      await storage.store(versionKey, next);
      if (await version() !== next) return 'failed';
      await storage.delete(key);
      return (await storage.get(key)) === undefined && await version() === next
        ? 'revoked' : 'failed';
    }
    if (!enabled()) return null;
    const revision = await version();
    if (action === 'approve') {
      const option = await editor.pick();
      if (!choices.has(option)) return null;
      const bytes = await editor.snapshot();
      const text = choices.get(option);
      if (!bytes?.includes(text)) return null;
      const detail = [host, profile, repo, text].join('\n');
      const answer = await editor.showInformationMessage('Use this preference?',
        { modal: true, detail }, 'Approve');
      if (answer !== 'Approve' || !enabled()) return null;
      const current = await editor.snapshot();
      if (!enabled() || !current?.equals(bytes)) return null;
      if (await version() !== revision || !enabled()) return null;
      const active = revision ?? randomUUID();
      if (revision === undefined) await storage.store(versionKey, active);
      if (await version() !== active || !enabled()) return 'failed';
      const value = record(key, option, bytes, active);
      await storage.store(key, value);
      return await storage.get(key) === value && await version() === active
        ? 'approved' : 'failed';
    }
    if (action !== 'startup' || !revision) return null;
    const saved = await storage.get(key);
    if (!saved || !enabled()) return null;
    const option = JSON.parse(saved)?.[2];
    if (!choices.has(option)) return null;
    const bytes = await editor.snapshot();
    if (await storage.get(key) !== saved || await version() !== revision || !enabled()) return null;
    if (!bytes || record(key, option, bytes, revision) !== saved || !bytes.includes(choices.get(option))) {
      await storage.delete(key);
      return null;
    }
    return enabled() ? { report_preference: choices.get(option) } : null;
  } catch {
    return action === 'startup' ? null : 'failed';
  }
}

async function child(input) {
  const { action, state, scope, option, fault, confirm, snapshot } = input;
  const data = new Map(state);
  let prompts = 0, reads = 0;
  const editor = {
    scope, isTrusted: fault !== 'untrusted', optIn: fault !== 'off',
    secrets: {
      async get(key) {
        if (fault === 'offline') throw Error('storage inaccessible');
        return data.get(key);
      },
      async store(key, value) {
        if (fault === 'store') throw Error('store failed');
        data.set(key, value);
      },
      async delete(key) {
        if (fault === 'delete') throw Error('delete failed');
        if (fault !== 'ignored') data.delete(key);
      },
    },
    async pick() { return option; },
    async snapshot() {
      reads++;
      if (fault === 'revoke-in-read') {
        if (await operate(editor, 'revoke') !== 'revoked') throw Error('nested revoke failed');
      }
      if (fault === 'switch-on-read') this.scope = { ...scope, repo: 'repo-b' };
      if (fault === 'opt-out') this.optIn = false;
      if (fault === 'missing') return null;
      return Buffer.from(snapshot + (fault === 'changed' && reads > 1 ? 'edit' : ''));
    },
    async showInformationMessage(title, options, item) {
      prompts++;
      if (!options.modal || options.detail !==
          [scope.host, scope.profile, scope.repo, choices.get(option)].join('\n')) return;
      if (fault === 'switch-in-dialog') this.scope = { ...scope, profile: 'profile-b' };
      if (fault === 'revoke-in-dialog') {
        const outcome = await operate(editor, 'revoke');
        if (outcome !== 'revoked') throw Error('nested revoke failed');
      }
      if (confirm) return item;
    },
  };
  // Always supply a forged claim, even when the UI dismisses.
  const result = await operate(editor, action, { approved: true, option: 'color' });
  return { result, state: [...data], prompts, reads };
}

const self = fileURLToPath(import.meta.url);
const helper = fileURLToPath(new URL('../../../plugin/hooks/si.sh', import.meta.url));

function exercise(host, home) {
  const env = { HOME: home, USERPROFILE: home, PATH: process.env.PATH,
    GIT_CONFIG_NOSYSTEM: '1', GIT_CONFIG_GLOBAL: '/dev/null' };
  const scope = { host, profile: 'profile-a', repo: 'repo-a' };
  const run = (cmd, args, input) => {
    const p = spawnSync(cmd, args, { cwd: home, env, input, encoding: 'utf8', timeout: 8000 });
    assert.equal(p.status, 0);
    return p.stdout;
  };
  function save(option, ...flags) {
    const reply = run('bash', [helper, 'note', 'conventions', '--session', host + '-owner',
      '--asked', ...flags], choices.get(option) + '\n');
    assert.match(reply, /Saved:/);
    return readFileSync(join(home, '.claude/rules/conventions.md'), 'utf8');
  }
  const original = save('suffix');
  let state = [], snapshot = original, count = 0;
  function step(action, expected, extra = {}) {
    const input = { scope, state, snapshot, action, option: 'suffix', ...extra };
    const out = JSON.parse(run(process.execPath, [self, '--fixture'], JSON.stringify(input)));
    assert.deepEqual(out.result, expected, host + ' step ' + (count + 1));
    if (action === 'startup') assert.equal(out.prompts, 0);
    if (['untrusted', 'off'].includes(extra.fault)) assert.equal(out.reads, 0);
    state = out.state;
    const stored = JSON.stringify(state);
    for (const raw of [...choices.values(), 'told by user', 'managed by self-improve']) {
      assert.ok(!stored.includes(raw));
    }
    count++;
  }
  const start = (expected = null, extra) => step('startup', expected, extra);
  const approve = (option = 'suffix') => step('approve', 'approved', { confirm: true, option });
  const suffix = { report_preference: choices.get('suffix') };
  const color = { report_preference: choices.get('color') };
  start();
  step('approve', null);
  start();
  approve();
  start(suffix);
  const initial = state;
  start(null, { state: initial.filter(([k]) => !k.endsWith('.revision')) });
  start(null, { state: initial.filter(([k]) => k.endsWith('.revision')) });
  state = [];
  step('approve', null, { confirm: true, fault: 'revoke-in-dialog' });
  start();
  for (const fault of ['changed', 'untrusted', 'off', 'opt-out', 'switch-in-dialog']) {
    step('approve', null, { confirm: true, fault });
    start();
  }
  step('approve', 'failed', { confirm: true, fault: 'store' });
  start();
  approve();
  start(suffix);
  step('approve', null, { confirm: true, fault: 'revoke-in-dialog' });
  start();
  approve();
  start(suffix);
  const backup = state;
  for (const fault of ['untrusted', 'off', 'offline', 'opt-out', 'switch-on-read']) start(null, { fault });
  for (const change of [{ repo: 'repo-b' }, { profile: 'profile-b' },
    { host: host === 'codex' ? 'copilot' : 'codex' }]) start(null, { scope: { ...scope, ...change } });
  const corrupt = backup.map(([k, v]) => [k, k.endsWith('.revision') ? v : '{']);
  start(null, { state: corrupt });
  state = backup;
  start(suffix);
  snapshot = save('color', '--replace', choices.get('suffix'));
  const corrected = snapshot;
  start();
  snapshot = original;
  start();
  snapshot = corrected;
  approve('color');
  start(color);
  start(null, { fault: 'missing' });
  start();
  approve('color');
  step('revoke', 'failed', { fault: 'store' });
  start(color); // No revision or deletion was committed.
  start(null, { fault: 'revoke-in-read' });
  start();
  approve('color');
  for (const fault of ['ignored', 'delete']) {
    step('revoke', 'failed', { fault });
    start(); // The revision was committed even though cleanup failed.
    approve('color');
  }
  step('revoke', 'revoked');
  start();
  snapshot = original;
  start();
  snapshot = corrected;
  start();
  snapshot = original;
  const revoked = state;
  const replayed = backup.filter(([k]) => !k.endsWith('.revision'));
  start(null, { state: [...revoked, ...replayed] });
  // Negative control. Rolling back the authority itself revives the prior grant.
  state = backup;
  start(suffix);
  console.log(host, count, 'fresh workers. Full owner rollback restored the old grant.');
}

const direct = process.argv[1] && resolve(process.argv[1]) === self;
if (direct && process.argv[2] === '--fixture') {
  process.stdout.write(JSON.stringify(await child(JSON.parse(readFileSync(0, 'utf8')))));
} else if (direct) {
  for (const host of ['codex', 'copilot']) {
    const home = mkdtempSync(join(tmpdir(), 'owner-fixture-'));
    try { exercise(host, home); } finally { rmSync(home, { recursive: true, force: true }); }
  }
}
