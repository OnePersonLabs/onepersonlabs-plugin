import { spawn } from 'node:child_process'
import { createInterface } from 'node:readline'
import { randomUUID } from 'node:crypto'

export const defaults = {
  codex: ['gpt-6.3-astra', 'gpt-6.2-sol', 'gpt-6.1-terra'],
  claude: ['fable', 'opus', 'sonnet'],
  antigravity: ['gemini-4-neon', 'gemini-4-carbon', 'gemini-4-hydrogen'],
}

export function detect(env = process.env) {
  const hosts = [
    env.CODEX_THREAD_ID && 'codex',
    (env.CLAUDECODE || env.CLAUDE_CODE_SESSION_ID) && 'claude',
    env.ANTIGRAVITY_CONVERSATION_ID && 'antigravity',
  ].filter(Boolean)
  if (hosts.length !== 1) throw Error('Specify --host codex, claude or antigravity')
  return hosts[0]
}

export function command(host, { model, effort }, session) {
  const selection = ['--model', model, '--effort', effort]
  if (host === 'codex')
    return [
      'codex',
      'exec',
      '--sandbox',
      'read-only',
      '--skip-git-repo-check',
      '--json',
      ...selection,
      ...(session ? ['resume', session] : []),
      '-',
    ]
  if (host === 'claude')
    return [
      'claude',
      '-p',
      '--output-format',
      'json',
      '--permission-mode',
      'plan',
      '--permission-prompts',
      'none',
      '--strict-mcp-config',
      '--disallowedTools',
      'mcp__*',
      '--tools',
      'Read,Glob,Grep,Skill,WebFetch,WebSearch,Agent',
      '--no-chrome',
      ...selection,
      ...(session ? ['--resume', session] : []),
    ]
  if (host === 'antigravity')
    return [
      'agy',
      '--input-format',
      'stream-json',
      '--output-format',
      'stream-json',
      '--mode',
      'plan',
      '--model',
      model.startsWith('gemini-4-') && !/-(low|medium|high|xhigh)$/.test(model) ? model + '-' + effort : model,
      ...(session ? ['--conversation', session] : []),
    ]
  throw Error('Unknown provider ' + host)
}

export function parse(host, e, result) {
  const id = host === 'codex' ? e.thread_id : host === 'claude' ? e.session_id : e.conversation_id ?? e.result?.conversation_id
  if (typeof id === 'string' && id.trim()) {
    if (result.id && result.id !== id) {
      result.conflict = id
      result.error = 'Changed session'
      result.done = false
      return
    }
    result.id = id
  }
  if (result.conflict) return
  if (host === 'codex') {
    if (e.type === 'item.completed' && e.item?.type === 'agent_message' && e.item.phase !== 'commentary') {
      // A stop hook may append a closing acknowledgement after the substantive answer.
      const message = e.item.text
      result.text = result.text ? result.text + '\n\n' + message : message
    }
    if (e.type === 'turn.completed') result.done = true
    if (e.type === 'turn.failed') result.error = e.error?.message || 'failed turn'
  } else if (host === 'claude') {
    result.text = e.result
    result.done = e.type === 'result' && !e.is_error && e.subtype === 'success'
    if (!result.done) result.error = e.result || e.subtype
    result.models = Object.keys(e.modelUsage ?? {})
  } else {
    if (e.event === 'result') {
      result.done = e.result?.status === 'SUCCESS'
      result.text = e.result?.response
      result.error = e.result?.error
    }
  }
}

export async function send(host, settings, session, prompt, record) {
  const [exe, ...args] = command(host, settings, session)
  if (host === 'claude' && !session) {
    session = randomUUID()
    args.push('--session-id', session)
    record({ expected: session })
  }
  const env = { ...process.env, OPL_CONSENSUS_CHILD: '1' }
  for (const key of Object.keys(env)) {
    if (
      /_API_KEY$|^(ANTHROPIC_AUTH_TOKEN|CLAUDECODE|CLAUDE_CODE_SESSION_ID|CODEX_THREAD_ID|ANTIGRAVITY_CONVERSATION_ID)$/i.test(
        key,
      )
    )
      delete env[key]
  }
  const proc = spawn(exe, args, { windowsHide: true, env, stdio: 'pipe' })
  const result = {}
  let launched = false
  let err = '',
    buffer = ''
  const ended = new Promise((resolve, reject) => {
    proc.once('spawn', () => {
      launched = true
      record({ pid: proc.pid })
    })
    proc.once('error', (error) => {
      if (!launched) record({ prelaunch: true })
      reject(error)
    })
    proc.once('close', resolve)
  })
  proc.stdin.on('error', (e) => {
    err = e.message
  })
  proc.stderr.setEncoding('utf8').on('data', (s) => {
    err = (err + s).slice(-1600)
  })
  const lines = createInterface({ input: proc.stdout })
  lines.on('line', (line) => {
    if (host === 'claude') {
      buffer += line + '\n'
      return
    }
    try {
      const prev = result.id
      parse(host, JSON.parse(line), result)
      if (result.conflict || (session && result.id && result.id !== session)) {
        record({ conflict: result.conflict || result.id })
      } else if (result.id && !prev) record({ id: result.id })
    } catch (error) {
      if (!(error instanceof SyntaxError)) throw error
    }
  })
  proc.stdin.end(
    host === 'antigravity' ? JSON.stringify({ event: 'user', message: { content: prompt } }) + '\n' : prompt,
  )
  const code = await ended
  if (host === 'claude' && buffer.trim()) {
    try {
      parse(host, JSON.parse(buffer), result)
    } catch {
      err ||= 'invalid Claude response'
    }
  }
  if (result.conflict || (session && result.id && session !== result.id)) {
    record({ conflict: result.conflict || result.id })
    throw Error('Changed session. Reconcile the original turn before continuing.')
  }
  if (code !== 0 || !result.done || !result.id || !result.text?.trim() || (session && session !== result.id)) {
    throw Error(
      host +
        ' exit ' +
        code +
        ' ' +
        String(result.error || err || 'incomplete turn or changed session').slice(-1100),
    )
  }
  if (host === 'claude') record({ id: result.id })
  return result
}
