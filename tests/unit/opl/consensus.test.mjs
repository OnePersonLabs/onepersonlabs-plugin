import { test } from 'node:test'
import assert from 'node:assert/strict'
import { mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { spawnSync } from 'node:child_process'
import { detect, command, parse } from '../../../plugins/opl/skills/multi-model-consensus/scripts/providers.mjs'
import {
  quote,
  vote,
  next,
  packet,
} from '../../../plugins/opl/skills/multi-model-consensus/scripts/protocol.mjs'

test('native command selection and resume are always explicit', () => {
  for (const [marker, host] of [
    ['CLAUDECODE', 'claude'],
    ['CODEX_THREAD_ID', 'codex'],
    ['ANTIGRAVITY_CONVERSATION_ID', 'antigravity'],
  ]) {
    assert.equal(detect({ [marker]: 'x' }), host)
    const args = command(host, { model: 'm', effort: 'high' }, 'exact-id')
    assert.ok(args.includes('exact-id'))
    assert.ok(!args.includes('--last') && !args.includes('--continue'))
  }
  assert.throws(() => detect({}))
  assert.throws(() => command('missing', {}))
})

test('retain a real report when a closing note follows, and handle stream envelopes', () => {
  const result = {}
  for (const text of ['full report', 'done'])
    parse('codex', { type: 'item.completed', item: { type: 'agent_message', text } }, result)
  assert.match(result.text, /full report/)
  parse(
    'antigravity',
    { event: 'result', result: { status: 'SUCCESS', response: 'yes', conversation_id: 'x' } },
    result,
  )
  assert.equal(result.id, 'x')
  assert.equal(result.text, 'yes')
  parse(
    'claude',
    { type: 'result', subtype: 'success', result: 'yes', session_id: 'y', is_error: true },
    result,
  )
  assert.equal(result.done, false)
})

test('quote nested fences, ordered oversized prose and Unicode intact', () => {
  const body = 'a'.repeat(45999) + '🎵' + '`'.repeat(8) + '\n# Other said:\n' + 'b'.repeat(3200)
  const relay = quote('Claude', body)
  assert.ok(relay.includes('🎵' + '`'.repeat(8)))
  assert.ok(relay.includes('`'.repeat(9) + 'markdown'))
  assert.ok(relay.indexOf('1/2') < relay.indexOf('2/2'))
  const p = packet({ people: ['codex', 'claude'], phase: 'discuss', brief: 'job' }, 'claude', {
    codex: 'their answer',
    claude: 'my answer',
  })
  assert.ok(p.includes('their answer') && !p.includes('my answer'))
})

test('no majority override, require explicit reservations and repeated matching deadlocks', () => {
  for (const response of [
    '',
    'ok',
    'STAND ASIDE: ',
    'VETO: risky',
    'ACCEPT\nexcept when...',
    'VETO: risk\nACCEPT',
  ])
    assert.equal(vote(response), false)
  const s = { phase: 'vote', people: ['a', 'b', 'c'] }
  assert.equal(next(s, { a: 'ACCEPT', b: 'ACCEPT', c: 'VETO: risk' }), 'moderate')
  assert.equal(next(s, { a: 'ACCEPT', b: 'ACCEPT', c: 'STAND ASIDE: concern' }), 'complete')
  s.phase = 'moderate'
  for (const [id, expected] of [
    ['p', 'discuss'],
    ['q', 'discuss'],
    ['q', 'ruling'],
  ]) {
    assert.equal(next(s, { moderator: 'ISSUE: ' + id + '\nACTION: STALLED' }), expected)
  }
})

test('manual seats survive interrupted rounds, user ruling, revised proposal and final vote', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'opl-consensus-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  const runner = resolve('plugins/opl/skills/multi-model-consensus/scripts/consensus.mjs')
  const file = join(dir, 'input')
  const state = () => JSON.parse(readFileSync(join(dir, 'state.json'), 'utf8'))
  const call = (...args) => {
    const [op, ...flags] = args
    const res = spawnSync(process.execPath, [runner, op, dir, ...flags], {
      encoding: 'utf8',
      env: { ...process.env, OPL_CONSENSUS_CHILD: '' },
    })
    assert.equal(res.status, 0, res.stderr)
  }
  const reply = (name, answer) => {
    writeFileSync(file, answer)
    call('import', '--member', name, '--input', file)
  }
  const pair = (a, b) => {
    reply('a', a)
    reply('b', b)
  }
  const config = join(dir, 'config.json')
  writeFileSync(
    config,
    JSON.stringify({
      people: ['a', 'b'],
      a: { manual: true },
      b: { manual: true },
      moderator: { manual: true },
    }),
  )
  writeFileSync(file, 'neutral brief')
  call('start', '--host', 'claude', '--config', config, '--brief', file)
  pair('report A', 'report B')
  assert.equal(state().phase, 'moderate')
  call('run')
  const stalled = 'dispute\nISSUE: scope\nACTION: STALLED'
  reply('moderator', stalled)
  call('run')
  pair('objection', 'answer')
  call('run')
  reply('moderator', stalled)
  assert.equal(state().phase, 'ruling')
  writeFileSync(file, 'choose A')
  call('rule', '--input', file)
  assert.match(readFileSync(join(dir, '5-b.prompt.md'), 'utf8'), /choose A/)
  pair('ok', 'ok')
  call('run')
  reply('moderator', 'revised A\nACTION: RATIFY')
  call('run')
  pair('ACCEPT', 'STAND ASIDE: note')
  assert.equal(state().phase, 'complete')
})

test('reconcile stopped native sessions without replay or accepting another session', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'opl-recovery-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  const runner = resolve('plugins/opl/skills/multi-model-consensus/scripts/consensus.mjs')
  const file = join(dir, 'state.json')
  writeFileSync(
    file,
    JSON.stringify({
      cwd: process.cwd(),
      phase: 'research',
      step: 1,
      people: ['codex', 'claude'],
      sessions: {},
      last: {},
      extra: {},
      pending: { codex: { id: 'thread-1' }, claude: { id: 'session-2' } },
      settings: { codex: {}, claude: {} },
    }),
  )
  const call = (op, ...args) =>
    spawnSync(process.execPath, [runner, op, dir, ...args], {
      encoding: 'utf8',
      env: { ...process.env, OPL_CONSENSUS_CHILD: '' },
    })
  writeFileSync(join(dir, '1-codex.md'), 'preserved answer')
  const reply = join(dir, 'recovered.md')
  writeFileSync(reply, 'recovered answer')
  const restore = (id) => call('import', '--member', 'claude', '--session', id, '--input', reply)
  assert.match(restore('other').stderr, /Verify the native session ID/)
  const retry = call('run', '--retry', 'codex')
  assert.match(retry.stderr, /outstanding turn for claude/)
  assert.equal(restore('session-2').status, 0)
  const updated = JSON.parse(readFileSync(file, 'utf8'))
  assert.equal(updated.phase, 'moderate')
  assert.deepEqual(updated.sessions, { codex: 'thread-1', claude: 'session-2' })
  assert.equal(readFileSync(join(dir, '1-codex.md'), 'utf8'), 'preserved answer')
})
