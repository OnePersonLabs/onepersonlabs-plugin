import test from 'node:test'
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

const repositoryRoot = fileURLToPath(new URL('../../..', import.meta.url))
const helper = join(repositoryRoot, 'plugins/onepersonlabs/skills/refresh-local-plugins/scripts/install-local.mjs')

function fixture(t, { installed = false } = {}) {
  const root = mkdtempSync(join(tmpdir(), "onepersonlabs claude's install-"))
  t.after(() => rmSync(root, { recursive: true, force: true }))
  const repo = join(root, 'repo')
  mkdirSync(join(repo, '.claude-plugin'), { recursive: true })
  mkdirSync(join(repo, 'plugins/demo/.claude-plugin'), { recursive: true })
  writeFileSync(join(repo, '.claude-plugin/marketplace.json'), JSON.stringify({ name: 'market', owner: { name: 'o' }, plugins: [{ name: 'demo', source: './plugins/demo' }] }))
  writeFileSync(join(repo, 'plugins/demo/.claude-plugin/plugin.json'), JSON.stringify({ name: 'demo', version: '1.0.0', description: 'd' }))
  const log = join(root, 'claude.jsonl')
  const state = join(root, 'state.json')
  writeFileSync(state, JSON.stringify({ installed, marketplace: installed }))
  const fake = join(root, 'claude.mjs')
  writeFileSync(fake, `#!/usr/bin/env node
import { appendFileSync, readFileSync, writeFileSync } from 'node:fs'
const args = process.argv.slice(2)
appendFileSync(${JSON.stringify(log)}, JSON.stringify(args) + '\\n')
const state = JSON.parse(readFileSync(${JSON.stringify(state)}, 'utf8'))
const save = () => writeFileSync(${JSON.stringify(state)}, JSON.stringify(state))
const [group, action, name] = args
if (group === 'plugin' && action === 'list') {
  console.log(JSON.stringify(state.installed ? [{ id: 'demo@market', enabled: true, installPath: ${JSON.stringify(join(root, 'cache'))} }] : [], null, 2))
} else if (action === 'marketplace' || name === 'list') {
  if (name === 'list') console.log(JSON.stringify(state.marketplace ? [{ name: 'market', path: ${JSON.stringify(repo)} }] : []))
  else { state.marketplace = true; save(); console.log('{}') }
} else if (action === 'uninstall') { state.installed = false; save(); console.log('{}') }
else if (action === 'install') { state.installed = true; save(); console.log('{}') }
else console.log('{}')
`)
  const env = { ...process.env, CLAUDE_BIN: fake }
  const run = (...args) => spawnSync(process.execPath, [helper, '--repo', repo, '--host', 'claude', ...args], { encoding: 'utf8', env })
  const commands = () => readFileSync(log, 'utf8').trim().split(/\r?\n/u).map((line) => JSON.parse(line))
  return { root, repo, run, commands }
}

test('Claude refresh registers the marketplace and installs the selected plugin', (t) => {
  const f = fixture(t)
  const result = f.run('--plugin', 'demo')
  assert.equal(result.status, 0, result.stderr)
  assert.match(result.stdout, /demo: installed and enabled for Claude/u)
  const verbs = f.commands().map((args) => args.slice(0, 3).join(' '))
  assert.ok(verbs.includes('plugin marketplace add'))
  assert.ok(verbs.includes('plugin install demo@market'))
  assert.ok(!verbs.includes('plugin uninstall demo@market'))
})

test('Claude refresh replaces an installed copy and keeps its data directory', (t) => {
  const f = fixture(t, { installed: true })
  const result = f.run('--plugin', 'demo')
  assert.equal(result.status, 0, result.stderr)
  const commands = f.commands()
  const uninstall = commands.findIndex((args) => args[1] === 'uninstall')
  const install = commands.findIndex((args) => args[1] === 'install')
  assert.ok(uninstall >= 0 && install > uninstall)
  assert.ok(commands[uninstall].includes('--keep-data'))
  assert.ok(commands.some((args) => args.slice(0, 3).join(' ') === 'plugin marketplace update'))
})

test('Claude dry run changes nothing and a missing marketplace manifest is reported', (t) => {
  const f = fixture(t)
  const dry = f.run('--plugin', 'demo', '--dry-run')
  assert.equal(dry.status, 0, dry.stderr)
  assert.equal(JSON.parse(dry.stdout).dryRun, true)
  assert.ok(f.commands().every((args) => args[1] === 'list'))
  rmSync(join(f.repo, '.claude-plugin'), { recursive: true })
  const missing = f.run('--plugin', 'demo')
  assert.equal(missing.status, 1)
  assert.match(missing.stderr, /No Claude marketplace manifest/u)
})
