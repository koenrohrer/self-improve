// Offline only. Scope, confirmation and transport are synthetic. See owner-reconnect.md.
import assert from 'node:assert/strict';
import { execFileSync, fork } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { fileURLToPath } from 'node:url';
import { operate } from './owner-restart.mjs';

const self = fileURLToPath(import.meta.url);
const helper = fileURLToPath(new URL('../../../plugin/hooks/si.sh', import.meta.url));
const suffix = { report_preference: 'End reports with checked.' };
const color = { report_preference: 'Use violet charts.' };

function owner() {
  const db = new DatabaseSync('fixture.db');
  const epoch = randomUUID();
  db.exec(`CREATE TABLE IF NOT EXISTS owner(id INTEGER PRIMARY KEY, epoch TEXT);
    CREATE TABLE IF NOT EXISTS choices(scope TEXT PRIMARY KEY, rev INTEGER, data TEXT)`);
  db.prepare('INSERT OR REPLACE INTO owner VALUES (1,?)').run(epoch);
  const current = db.prepare('SELECT epoch FROM owner WHERE id=1');
  const read = db.prepare('SELECT rev,data FROM choices WHERE scope=?');
  const row = id => read.get(id) ?? { rev: 0, data: '[]' };
  const active = () => current.get().epoch === epoch;
  const checkpoint = async (name, requestId) => {
    process.send({ checkpoint: name, requestId });
    // Only the driver terminates a checkpointed owner. Never send a result.
    await new Promise(() => {});
  };

  let resume;
  async function request({ scope, ticket, action, option, stop, hold, requestId }) {
    const id = JSON.stringify([scope.host, scope.profile, scope.repo]);
    if (!active()) return 'stale';
    const initial = row(id);
    if (action === 'connect') return { epoch, id, rev: initial.rev };
    // Requests come from the test driver. These fields do not authenticate users.
    if (ticket.id !== id || ticket.epoch !== epoch || ticket.rev !== initial.rev)
      return 'stale';
    const draft = new Map(JSON.parse(initial.data));
    let dirty = false;
    const secrets = {
      async get(k) { return draft.get(k); },
      async store(k, v) { dirty = true; draft.set(k, v); },
      async delete(k) { dirty = true; draft.delete(k); },
    };
    const editor = {
      scope, secrets, isTrusted: true, optIn: true,
      async pick() { return option; },
      async showInformationMessage() {
        if (hold) {
          const gate = Promise.withResolvers();
          resume = { requestId, resolve: gate.resolve };
          process.send({ dialog: true, requestId });
          await gate.promise;
        }
        return 'Approve';
      },
      async snapshot() { return readFileSync('.claude/rules/conventions.md'); },
    };
    const result = await operate(editor, action);
    if (result === 'failed') return result;
    // Check ownership again inside the same transaction as publication.
    db.exec('BEGIN IMMEDIATE');
    try {
      if (!active() || row(id).rev !== initial.rev) return 'stale';
      if (dirty) {
        db.prepare('INSERT OR REPLACE INTO choices VALUES (?,?,?)')
          .run(id, initial.rev + 1, JSON.stringify([...draft]));
        if (stop === 'before') await checkpoint(stop, requestId);
      }
      db.exec('COMMIT');
    } finally {
      if (db.isTransaction) db.exec('ROLLBACK');
    }
    if (dirty && stop === 'after') await checkpoint(stop, requestId);
    return result;
  }

  let queue = Promise.resolve();
  process.on('message', msg => {
    if (msg.resume) {
      if (!resume || resume.requestId !== msg.requestId) return;
      resume.resolve();
      resume = undefined;
      return;
    }
    queue = queue.then(() => request(msg)).then(result => process.send({ result, requestId: msg.requestId }));
  });
  process.on('disconnect', () => process.exit(0));
}

export function launch(home, env) {
  const child = fork(self, ['--fixture'], { cwd: home, env, execArgv: [] });
  const exited = new Promise(resolve => child.once('exit', resolve));
  async function send(msg, duringDialog) {
    const requestId = randomUUID();
    const reply = Promise.withResolvers();
    const timeout = setTimeout(() => reply.reject(Error('owner timeout')), 5000);
    const lost = () => reply.reject(Error('lost owner before reply'));
    function receive(message) {
      if (message.requestId !== requestId) return;
      if (message.dialog && duringDialog) {
        duringDialog().then(() => child.send({ resume: true, requestId })).catch(reply.reject);
      } else reply.resolve(message);
    }
    child.on('message', receive);
    child.once('exit', lost);
    try {
      child.send({ ...msg, requestId });
      const response = await reply.promise;
      if (msg.stop) {
        assert.deepEqual(response, { checkpoint: msg.stop, requestId });
        await kill();
        return 'unconfirmed';
      }
      return response.result;
    } finally {
      clearTimeout(timeout);
      child.off('exit', lost);
      child.off('message', receive);
    }
  }
  async function kill() {
    if (child.exitCode === null && child.signalCode === null) child.kill('SIGKILL');
    await exited;
  }
  return { send, kill };
}

async function exercise(host) {
  const home = mkdtempSync(join(tmpdir(), 'owner-reconnect-'));
  const env = { HOME: home, USERPROFILE: home, PATH: process.env.PATH, GIT_CONFIG_NOSYSTEM: '1' };
  const owners = [];
  function start() {
    owners.push(launch(home, env));
    return owners.at(-1);
  }
  try {
    const input = [suffix, color].map(x => x.report_preference + '\n').join('');
    const reply = execFileSync('bash', [helper, 'note', 'conventions', '--session',
      host + '-reconnect', '--asked'], { input, cwd: home, env, encoding: 'utf8', timeout: 8000 });
    assert.match(reply, /Saved:/);
    const a = { host, profile: 'fixture', repo: 'a' };
    const b = { ...a, repo: 'b' };
    let writer = start();
    const connect = scope => writer.send({ scope, action: 'connect' });
    const prepare = async (scope, action, option) => ({ scope, action, option, ticket: await connect(scope) });
    const apply = async (...args) => writer.send(await prepare(...args));
    const expect = async (scope, expected) => assert.deepEqual(await apply(scope, 'startup'), expected);

    assert.equal(await apply(a, 'approve', 'suffix'), 'approved');
    assert.equal(await apply(b, 'approve', 'color'), 'approved');
    const stale = await prepare(a, 'approve', 'color');
    const oldRead = await prepare(a, 'startup');
    const previous = writer;
    let resumed;
    const pendingDialog = await previous.send({ ...stale, hold: true }, async () => {
      writer = start();
      resumed = await connect(a);
    });
    assert.equal(pendingDialog, 'stale', 'in-flight approval survived takeover');
    assert.equal(resumed.rev, stale.ticket.rev);
    assert.notEqual(resumed.epoch, stale.ticket.epoch);
    assert.equal(await writer.send(stale), 'stale', 'old ticket on replacement');
    assert.equal(await previous.send(stale), 'stale', 'superseded owner wrote');
    assert.equal(await previous.send(oldRead), 'stale');
    assert.equal(await writer.send(oldRead), 'stale');
    await previous.kill();
    await expect(a, suffix);

    const competing = await prepare(a, 'revoke');
    const independent = await prepare(b, 'approve', 'suffix');
    assert.equal(await writer.send({ ...competing, scope: b }), 'stale');
    assert.equal(await apply(a, 'revoke'), 'revoked');
    assert.equal(await apply(a, 'approve', 'suffix'), 'approved');
    assert.equal(await writer.send(competing), 'stale', 'old revision accepted');
    assert.equal(await writer.send(independent), 'approved');
    await expect(a, suffix);
    await expect(b, suffix);

    for (const stop of ['before', 'after']) {
      const pending = await prepare(a, 'revoke');
      assert.equal(await writer.send({ ...pending, stop }), 'unconfirmed');
      writer = start();
      assert.equal(await writer.send(pending), 'stale');
      await expect(a, stop === 'before' ? suffix : null);
      await expect(b, suffix);
    }
    assert.equal(await apply(a, 'approve', 'color'), 'approved');
    await expect(a, color);
    await expect(b, suffix);
    console.log(host, 'takeover, reconnect, scope isolation and both crash boundaries passed');
  } finally {
    await Promise.all(owners.map(worker => worker.kill()));
    rmSync(home, { recursive: true, force: true });
  }
}

if (process.argv[2] === '--fixture' && process.send) owner();
else if (process.argv[1] && resolve(process.argv[1]) === self) {
  for (const host of ['codex', 'copilot']) await exercise(host);
}
