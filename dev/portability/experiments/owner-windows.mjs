// Offline only. SQLite models a conditional commit, not editor storage.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { fileURLToPath } from 'node:url';
import { operate } from './owner-restart.mjs';

const suffix = 'End reports with checked.';
const color = 'Use violet charts.';
const helper = fileURLToPath(new URL('../../../plugin/hooks/si.sh', import.meta.url));

function note(home, host) {
  const reply = execFileSync('bash', [helper, 'note', 'conventions', '--session', host + '-windows',
    '--asked'], { cwd: home, input: suffix + '\n' + color + '\n', encoding: 'utf8', timeout: 8000,
    env: { HOME: home, USERPROFILE: home, PATH: process.env.PATH, GIT_CONFIG_NOSYSTEM: '1' } });
  assert.match(reply, /Saved:/);
  const bytes = readFileSync(join(home, '.claude/rules/conventions.md'));
  assert.ok(bytes.includes(suffix) && bytes.includes(color));
  return bytes;
}

const key = scope => JSON.stringify([scope.host, scope.profile, scope.repo]);

async function run(db, staged, scope, bytes, action, option, pause = async () => {}) {
  const id = key(scope);
  const read = () => db.prepare('SELECT rev, data FROM settings WHERE id=?').get(id);
  const initial = read();
  const draft = new Map(JSON.parse(initial.data));
  let dirty = false;
  function change(fn) {
    if (staged) {
      fn(draft);
      dirty = true;
    } else {
      // Direct control commits each storage call independently.
      const current = new Map(JSON.parse(read().data));
      fn(current);
      db.prepare('UPDATE settings SET rev=rev+1,data=? WHERE id=?')
        .run(JSON.stringify([...current]), id);
    }
  }
  const secrets = {
    async get(k) {
      return (staged ? draft : new Map(JSON.parse(read().data))).get(k);
    },
    async store(k, value) {
      if (!k.endsWith('.revision')) await pause('store');
      change(m => m.set(k, value));
    },
    async delete(k) {
      await pause('delete');
      change(m => m.delete(k));
    },
  };
  const editor = {
    scope, secrets, isTrusted: true, optIn: true,
    async pick() { return option; },
    async showInformationMessage() { return 'Approve'; },
    async snapshot() { await pause('read'); return bytes; },
  };
  const result = await operate(editor, action);
  if (!staged) return result;
  // No lock across UI or awaits. Even identical reapprovals advance rev.
  if (dirty && result !== 'failed') {
    const update = db.prepare('UPDATE settings SET rev=rev+1,data=? WHERE id=? AND rev=?');
    try {
      if (update.run(JSON.stringify([...draft]), id, initial.rev).changes !== 1)
        return action === 'startup' ? null : 'conflict';
    } catch (error) {
      if (error.errcode !== 5) throw error; // SQLITE_BUSY
      return action === 'startup' ? null : 'busy';
    }
  } else if (read().rev !== initial.rev) {
    return action === 'startup' ? null : 'conflict';
  }
  return result;
}

const cases = [
  ['approve', 'store', 'color'],
  ['startup', 'delete', 'color'],
  ['revoke', 'delete', 'color'],
  ['approve', 'store', 'revoke'],
  ['approve', 'store', 'again'],
  ['approve', 'store', 'other'],
  ['startup', 'read', 'revoke'],
];

async function compare(path, host, bytes, staged, [action, point, later]) {
  const scope = { host, profile: 'fixture', repo: 'a' };
  const other = { ...scope, repo: 'b' };
  const a = new DatabaseSync(path), b = new DatabaseSync(path);
  const reached = Promise.withResolvers(), release = Promise.withResolvers();
  const pause = async at => {
    if (point !== at) return;
    reached.resolve();
    await release.promise;
  };
  let pending;
  try {
    a.exec('CREATE TABLE settings(id TEXT PRIMARY KEY, rev INTEGER, data TEXT)');
    for (const target of [scope, other])
      a.prepare("INSERT INTO settings VALUES (?,0,'[]')").run(key(target));
    assert.equal(await run(a, staged, scope, bytes, 'approve', 'suffix'), 'approved');
    const stale = action === 'startup' && point === 'delete' ? Buffer.from('changed') : bytes;
    pending = run(a, staged, scope, stale, action, 'suffix', pause);
    await Promise.race([reached.promise, pending.then(() => assert.fail('missed barrier'))]);
    if (later === 'revoke' || later === 'again')
      assert.equal(await run(b, staged, scope, bytes, 'revoke'), 'revoked');
    if (later !== 'revoke')
      assert.equal(await run(b, staged, later === 'other' ? other : scope, bytes,
        'approve', later === 'again' ? 'suffix' : 'color'), 'approved');
    release.resolve();
    const answer = await pending;
    const expected = { color, again: suffix, other: suffix, revoke: null }[later];
    const fresh = new DatabaseSync(path);
    try {
      const read = async target => {
        const value = await run(fresh, staged, target, bytes, 'startup');
        if (value === null) return null;
        assert.deepEqual(Object.keys(value), ['report_preference']);
        return value.report_preference;
      };
      const kept = await read(scope) === expected &&
        await read(other) === (later === 'other' ? color : null);
      const staleSuccess = later !== 'other' && ['approved', 'revoked'].includes(answer);
      const staleDelivery = action === 'startup' && answer !== null;
      if (later === 'other') assert.equal(answer, 'approved');
      if (staged) {
        assert.ok(kept && !staleSuccess && !staleDelivery);
        if (later !== 'other') assert.equal(answer, action === 'startup' ? null : 'conflict');
      }
      return [Number(!kept), Number(staleSuccess), Number(staleDelivery)];
    } finally { fresh.close(); }
  } finally {
    release.resolve();
    try { await pending; } finally { a.close(); b.close(); }
  }
}

// Additional fault controls, separate from the seven preregistered orders.
async function contention(path, host, bytes) {
  const scope = { host, profile: 'fixture', repo: 'a' };
  const a = new DatabaseSync(path), b = new DatabaseSync(path);
  try {
    a.exec('CREATE TABLE settings(id TEXT PRIMARY KEY, rev INTEGER, data TEXT)');
    a.prepare("INSERT INTO settings VALUES (?,0,'[]')").run(key(scope));
    assert.equal(await run(a, true, scope, bytes, 'approve', 'suffix'), 'approved');
    const state = () => a.prepare('SELECT rev, data FROM settings').get();
    const before = state();
    b.exec('BEGIN IMMEDIATE');
    try {
      assert.equal(await run(a, true, scope, bytes, 'approve', 'color'), 'busy');
      assert.equal(await run(a, true, scope, bytes, 'revoke'), 'busy');
      assert.equal(await run(a, true, scope, null, 'startup'), null);
      assert.deepEqual(state(), before);
    } finally { b.exec('ROLLBACK'); }
    // An uncommitted revocation does not persist. Retry explicitly.
    assert.deepEqual(await run(a, true, scope, bytes, 'startup'), { report_preference: suffix });
    assert.equal(await run(a, true, scope, bytes, 'revoke'), 'revoked');
    assert.equal(await run(b, true, scope, bytes, 'startup'), null);
  } finally { a.close(); b.close(); }
}

for (const host of ['codex', 'copilot']) {
  const home = mkdtempSync(join(tmpdir(), 'window-fixture-'));
  try {
    const bytes = note(home, host);
    await contention(join(home, 'busy.db'), host, bytes);
    for (const staged of [false, true]) {
      const rows = [];
      for (const [i, scenario] of cases.entries()) {
        rows.push(await compare(join(home, staged + '-' + i + '.db'), host, bytes, staged, scenario));
      }
      const affected = column => rows.flatMap((row, i) => row[column] ? [i + 1] : []);
      console.log(host, staged ? 'conditional' : 'direct', {
        lostChoice: affected(0), staleSuccess: affected(1), staleOutput: affected(2),
      });
      if (!staged) assert.ok(rows.some(row => row[0]), 'control did not lose a choice');
    }
  } finally { rmSync(home, { recursive: true, force: true }); }
}
