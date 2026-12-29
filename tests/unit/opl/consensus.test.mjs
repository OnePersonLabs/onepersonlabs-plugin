import { test } from 'node:test'
import assert from 'node:assert/strict'
import { mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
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
    if (host === 'claude') {
      assert.ok(args.includes('--strict-mcp-config'))
      assert.equal(args[args.indexOf('--disallowedTools') + 1], 'mcp__*')
      assert.equal(args[args.indexOf('--permission-prompts') + 1], 'none')
      const tools = args[args.indexOf('--tools') + 1].split(',')
      assert.deepEqual(tools, ['Read', 'Glob', 'Grep', 'Skill', 'WebFetch', 'WebSearch', 'Agent'])
    }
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
  const claude = {}
  parse(
    'claude',
    { type: 'result', subtype: 'success', result: 'yes', session_id: 'y', is_error: true },
    claude,
  )
  assert.equal(claude.done, false)
  parse('antigravity', { event: 'result', result: { status: 'SUCCESS', conversation_id: 'z' } }, result)
  assert.equal(result.done, false)
  assert.equal(result.id, 'x')
  assert.equal(result.conflict, 'z')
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
    '- VETO: risk\nACCEPT',
    '1. **VETO:** risk\nACCEPT',
    '> VETO: risk\nACCEPT',
    'STAND ASIDE: .',
    'STAND ASIDE: --',
    'STAND ASIDE: 🎵',
    '~~~\nACCEPT',
    '> ~~~\nVETO: real\n> ~~~\nACCEPT',
    '    ~~~\nVETO: real\n    ~~~\nACCEPT',
    ' ACCEPT',
    'ACCEPT ',
    'STAND ASIDE: note ',
  ])
    assert.equal(vote(response), false)
  assert.equal(vote('~~~\nVETO: example\n~~~\nACCEPT'), true)
  assert.equal(vote('STAND ASIDE: 留保'), true)
  const s = { phase: 'vote', people: ['a', 'b', 'c'] }
  assert.equal(next(s, { a: 'ACCEPT', b: 'ACCEPT', c: 'VETO: risk' }), 'moderate')
  assert.equal(next(s, { a: 'ACCEPT', b: 'ACCEPT', c: 'STAND ASIDE: concern' }), 'complete')
  s.phase = 'moderate'
  for (const [id, expected] of [
    ['p', 'discuss'],
    ['q', 'discuss'],
    ['p', 'discuss'],
    ['q', 'discuss'],
    ['q', 'ruling'],
  ]) {
    assert.equal(next(s, { moderator: 'ISSUE: ' + id + '\nACTION: STALLED' }), expected)
  }
  assert.equal(next(s, { moderator: 'New evidence reopens the issue\nACTION: DISCUSS' }), 'discuss')
  assert.equal(next(s, { moderator: 'ISSUE: q\nACTION: STALLED' }), 'discuss')
})

test('manual seats survive interrupted rounds, user ruling, revised proposal and final vote', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'opl-consensus-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  const runner = resolve('plugins/opl/skills/multi-model-consensus/scripts/consensus.mjs')
  const file = join(dir, 'input')
  const state = () => JSON.parse(readFileSync(join(dir, 'state.json'), 'utf8'))
  const invoke = (...args) => {
    const [op, ...flags] = args
    return spawnSync(process.execPath, [runner, op, dir, ...flags], {
      encoding: 'utf8',
      env: { ...process.env, OPL_CONSENSUS_CHILD: '' },
    })
  }
  const call = (...args) => {
    const res = invoke(...args)
    assert.equal(res.status, 0, res.stderr)
    return res.stdout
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
  const proposal = 'revised A 🎵\r\nACTION: RATIFY'
  reply('moderator', proposal)
  const draft = join(dir, state().draft)
  const checkChanged = (...args) => {
    writeFileSync(draft, proposal.replace('\r\n', '\n'))
    assert.match(invoke(...args).stderr, /Changed or unverified turn file/)
    writeFileSync(draft, proposal)
  }
  checkChanged('run')
  call('run')
  reply('a', 'ACCEPT')
  writeFileSync(file, 'STAND ASIDE: note')
  checkChanged('import', '--member', 'b', '--input', file)
  assert.equal(state().phase, 'vote')
  reply('b', 'STAND ASIDE: note')
  assert.equal(state().phase, 'complete')
  assert.equal(call('deliver'), proposal)
  checkChanged('status')
  checkChanged('deliver')
  const complete = state()
  const checkpoint = join(dir, 'state.json')
  writeFileSync(checkpoint, JSON.stringify({ ...complete, last: { ...complete.last, a: '5-a.md' } }))
  assert.match(invoke('deliver').stderr, /Unverified ballot/)
  const ballot = complete.replies[complete.last.a]
  const binding = ballot.proposal
  ballot.proposal = 'previous proposal'
  writeFileSync(checkpoint, JSON.stringify(complete))
  assert.match(invoke('deliver').stderr, /Unverified ballot/)
  ballot.proposal = binding
  writeFileSync(checkpoint, JSON.stringify(complete))
  writeFileSync(join(dir, state().last.a), 'VETO: changed')
  assert.match(invoke('deliver').stderr, /Changed or unverified turn file/)
})

test('reconcile stopped native sessions without replay or accepting another session', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'opl-recovery-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  const runner = resolve('plugins/opl/skills/multi-model-consensus/scripts/consensus.mjs')
  const file = join(dir, 'state.json')
  const prompt = 'original prompt'
  const hash = createHash('sha256').update(prompt).digest('hex')
  for (const member of ['codex', 'claude']) writeFileSync(join(dir, '1-' + member + '.prompt.md'), prompt)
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
      replies: {},
      pending: { codex: { id: 'thread-1', prompt: hash }, claude: { id: 'session-2', prompt: hash } },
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
  const original = readFileSync(file)
  const stale = JSON.parse(original)
  stale.sessions.claude = 'session-2'
  stale.pending.claude = { expected: 'session-2', prompt: hash }
  writeFileSync(file, JSON.stringify(stale))
  assert.match(restore('session-2').stderr, /Unknown dispatch/)
  assert.match(call('run', '--retry', 'claude').stderr, /Unknown dispatch/)
  stale.pending.claude.expected = 'thread-1'
  stale.sessions.claude = 'thread-1'
  writeFileSync(file, JSON.stringify(stale))
  assert.match(call('run', '--retry', 'claude').stderr, /already belongs/)
  assert.match(call('run').stderr, /already belongs/)
  writeFileSync(file, original)
  assert.match(restore('other').stderr, /Verify the native session ID/)
  assert.match(call('run', '--retry', 'codex').stderr, /import it instead/)
  assert.match(call('import', '--member', 'codex', '--session', 'thread-1', '--input', reply).stderr, /Changed/)
  const preserved = join(dir, '1-codex.md')
  const recovered = call('import', '--member', 'codex', '--session', 'thread-1', '--input', preserved)
  assert.match(recovered.stderr, /outstanding turn for claude/)
  assert.equal(restore('session-2').status, 0)
  const updated = JSON.parse(readFileSync(file, 'utf8'))
  assert.equal(updated.phase, 'moderate')
  assert.deepEqual(updated.sessions, { codex: 'thread-1', claude: 'session-2' })
  assert.equal(readFileSync(join(dir, '1-codex.md'), 'utf8'), 'preserved answer')
})

test('a missing executable permits retry but a PID-only launch never does', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'opl-dispatch-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  const runner = resolve('plugins/opl/skills/multi-model-consensus/scripts/consensus.mjs')
  const file = join(dir, 'state.json')
  const call = (op, ...args) =>
    spawnSync(process.execPath, [runner, op, dir, ...args], {
      cwd: dir,
      encoding: 'utf8',
      env: { PATH: dir, SystemRoot: process.env.SystemRoot },
    })
  writeFileSync(join(dir, 'brief'), 'research')
  writeFileSync(join(dir, 'config'), JSON.stringify({ people: ['codex', 'peer'], peer: { manual: true } }))
  assert.match(call('start', '--host', 'codex', '--brief', 'brief', '--config', 'config').stderr, /ENOENT/)
  const retry = () => call('run', '--retry', 'codex')
  assert.match(retry().stderr, /ENOENT/)
  const s = JSON.parse(readFileSync(file, 'utf8'))
  assert.equal(s.pending.codex.prelaunch, true)
  delete s.pending.codex.prelaunch
  s.pending.codex.pid = 2147483647
  writeFileSync(file, JSON.stringify(s))
  const before = readFileSync(file)
  assert.match(retry().stderr, /Unknown dispatch/)
  assert.match(call('import', '--member', 'codex', '--session', 'guessed', '--input', 'brief').stderr, /Unknown dispatch/)
  assert.deepEqual(readFileSync(file), before)
  writeFileSync(join(dir, '1-codex.prompt.md'), 'replaced')
  assert.match(retry().stderr, /Changed or unverified turn file/)
})
