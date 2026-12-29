import { readFileSync, writeFileSync, renameSync, mkdirSync, existsSync, unlinkSync } from 'node:fs'
import { resolve, join } from 'node:path'
import { parseArgs } from 'node:util'
import { defaults, detect, send } from './providers.mjs'
import { packet, next } from './protocol.mjs'

const str = { type: 'string' }
const {
  positionals: [op, folder],
  values: o,
} = parseArgs({
  allowPositionals: true,
  options: {
    host: str,
    brief: str,
    config: str,
    input: str,
    member: str,
    evidence: str,
    rounds: str,
    retry: str,
    session: str,
  },
})
if (process.env.OPL_CONSENSUS_CHILD) throw Error('Nested panel dispatch refused')
if (!folder) throw Error('Expected operation and campaign directory')
const dir = resolve(folder)
const path = (f) => join(dir, f)
const read = (f) => readFileSync(path(f), 'utf8')
const write = (f, v) => {
  writeFileSync(path(f + '.tmp'), v, { mode: 0o600 })
  renameSync(path(f + '.tmp'), path(f))
}
const load = (f) => JSON.parse(readFileSync(f, 'utf8'))
const file = 'state.json'
const save = () => write(file, JSON.stringify(s, null, 2))
let s
if (op !== 'status') {
  if (op === 'start') mkdirSync(dir, { recursive: true, mode: 0o700 })
  writeFileSync(path('driver.pid'), String(process.pid), { flag: 'wx', mode: 0o600 })
  process.once('exit', () => unlinkSync(path('driver.pid')))
}
if (op === 'start') {
  const config = o.config ? load(o.config) : {}
  const host = o.host || detect()
  const people = config.people || Object.keys(defaults)
  if (
    !defaults[host] ||
    people.length < 2 ||
    new Set(people).size !== people.length ||
    people.some((k) => !/^[-\w]+$/.test(k) || k === 'moderator' || k in Object.prototype)
  )
    throw Error('Invalid host or panel')
  const settings = {},
    delegation = {}
  for (const k of [...people, 'moderator']) {
    const provider = k === 'moderator' ? host : k
    const selected = config[k]?.provider || provider
    settings[k] = {
      provider: selected,
      model: defaults[selected]?.[k === 'moderator' ? 1 : 0],
      effort: 'high',
      ...config[k],
    }
    if (!defaults[settings[k].provider] && !settings[k].manual) throw Error('Use manual mode for ' + k)
    const family = defaults[settings[k].provider] || []
    delegation[k] =
      config.delegation ??
      'Use bounded native subagents for independent research where supported. Assign leads ' +
        family[1] +
        ' medium, optionally one level of ' +
        family[2] +
        ' medium scouts at their discretion. Stay inside host limits. Use the closest available subscription option, report differences and complete unsupported work inline.'
  }
  s = {
    people,
    settings,
    delegation,
    brief: readFileSync(o.brief, 'utf8'),
    cwd: process.cwd(),
    phase: 'research',
    step: 1,
    sessions: {},
    pending: {},
    last: {},
    extra: {},
  }
  writeFileSync(path(file), JSON.stringify(s, null, 2), { flag: 'wx', mode: 0o600 })
} else s = load(path(file))
const status = () =>
  console.log(
    JSON.stringify(
      { phase: s.phase, step: s.step, pending: s.pending, last: s.last, plan: s.draft, settings: s.settings },
      null,
      2,
    ),
  )
if (op === 'status') {
  status()
  process.exit()
}
if (process.cwd() !== s.cwd) throw Error('Return to ' + s.cwd)
const targets = () => (s.phase === 'moderate' ? ['moderator'] : s.people)
const stem = (k) => s.step + '-' + k
function reconcile(k) {
  if (!targets().includes(k) || !s.pending[k]) throw Error('No outstanding turn for ' + k)
  const { pid, id } = s.pending[k]
  if (pid) {
    try {
      process.kill(pid, 0)
      throw Error('Process still running: ' + pid)
    } catch (e) {
      if (e.code !== 'ESRCH') throw e
    }
  }
  if (id && s.sessions[k] && s.sessions[k] !== id) throw Error('Session mismatch')
  if (id) s.sessions[k] = id
}
if (op === 'import') {
  reconcile(o.member)
  if (!s.settings[o.member].manual && (!o.session || o.session !== s.sessions[o.member]))
    throw Error('Verify the native session ID')
  const reply = readFileSync(o.input, 'utf8')
  if (!reply.trim()) throw Error('Empty manual reply')
  if (existsSync(path(stem(o.member) + '.md')))
    throw Error('Reply already saved. Reconcile with --retry instead.')
  write(stem(o.member) + '.md', reply)
  ;(s.completed ??= {})[o.member] = s.step
  delete s.pending[o.member]
  save()
} else if (op === 'rule') {
  if (s.phase !== 'ruling') throw Error('No ruling pending')
  const ruling = readFileSync(o.input, 'utf8')
  if (!ruling.trim()) throw Error('Missing user ruling')
  s.extra['User ruling ' + s.step] = ruling
  s.phase = 'discuss'
  s.stalled = null
  save()
} else if (!['start', 'run'].includes(op)) throw Error('Unknown operation')
if (o.evidence) {
  if (s.phase !== 'moderate' || Object.keys(s.pending).length)
    throw Error('Add evidence before a moderator round')
  s.extra['Supplementary evidence ' + s.step] = readFileSync(o.evidence, 'utf8')
  save()
}
if (o.retry) {
  reconcile(o.retry)
  if (existsSync(path(stem(o.retry) + '.md')) && read(stem(o.retry) + '.md').trim()) {
    ;(s.completed ??= {})[o.retry] = s.step
  }
  if (o.config) {
    const { model, effort } = load(o.config)
    if (model) s.settings[o.retry].model = model
    if (effort) s.settings[o.retry].effort = effort
  }
  delete s.pending[o.retry]
  save()
}
const rounds = Number(o.rounds ?? 1)
if (!Number.isSafeInteger(rounds) || rounds < 1) throw Error('Invalid step count')
for (let i = 0; i < rounds && !['complete', 'ruling'].includes(s.phase); i++) {
  const reports = Object.fromEntries(Object.entries(s.last).map(([k, f]) => [k, read(f)]))
  if (s.draft) reports.moderator = read(s.draft)
  const result = await Promise.allSettled(
    targets().map(async (k) => {
      const name = stem(k) + '.md'
      if (s.completed?.[k] === s.step && !s.pending[k]) {
        if (!read(name).trim()) throw Error('Missing completed reply: ' + name)
        return
      }
      if (existsSync(path(name))) throw Error('Unexpected existing reply: ' + name)
      if (s.pending[k]?.manual) return
      if (s.pending[k]) throw Error('Reconcile the outstanding turn for ' + k)
      const updates = Object.fromEntries(
        Object.entries(s.extra).filter(
          ([label]) =>
            !label.startsWith('Supplementary evidence ') || Number(label.split(' ').at(-1)) >= s.step - 1,
        ),
      )
      const prompt = packet(s, k, { ...reports, ...updates })
      write(stem(k) + '.prompt.md', prompt)
      const settings = s.settings[k]
      s.pending[k] = { manual: !!settings.manual }
      save()
      if (settings.manual) return
      const reply = await send(settings.provider, settings, s.sessions[k], prompt, (info) => {
        Object.assign(s.pending[k], info)
        save()
      })
      s.sessions[k] = reply.id
      if (reply.models) settings.observed = reply.models
      save()
      write(name, reply.text)
      ;(s.completed ??= {})[k] = s.step
      delete s.pending[k]
      save()
      console.log('Received ' + name)
    }),
  )
  for (const r of result)
    if (r.status === 'rejected') {
      console.error(r.reason.message)
      process.exitCode = 1
    }
  if (Object.keys(s.pending).length || process.exitCode) break
  const files = Object.fromEntries(targets().map((k) => [k, stem(k) + '.md']))
  if (s.phase === 'moderate') s.draft = files.moderator
  else s.last = files
  s.phase = next(s, Object.fromEntries(Object.entries(files).map(([k, f]) => [k, read(f)])))
  s.step++
  save()
}
status()
