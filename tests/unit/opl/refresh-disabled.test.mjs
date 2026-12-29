import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'

const helper = fileURLToPath(new URL('../../../plugins/opl/skills/refresh-local-plugins/scripts/install-local.mjs', import.meta.url))

function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), 'refresh-disabled-'))
  t.after(() => rmSync(root, { recursive: true, force: true }))
  const repo = join(root, 'repo')
  const home = join(root, 'home')
  const fake = join(root, 'cli.mjs')
  const log = join(root, 'commands')
  function save(path, value) {
    mkdirSync(dirname(path), { recursive: true })
    writeFileSync(path, typeof value === 'string' ? value : JSON.stringify(value))
  }
  const plugins = ['alpha', 'beta'].map(name => ({ name, source: './' + name }))
  for (const folder of ['.agents/plugins', '.claude-plugin']) {
    save(join(repo, folder, 'marketplace.json'), { name: 'market', plugins })
  }
  for (const { name } of plugins) {
    const manifest = { name, version: '1.0.0' }
    save(join(repo, name, '.codex-plugin', 'plugin.json'), manifest)
    save(join(repo, name, 'plugin.json'), manifest)
  }
  save(join(home, 'config.toml'), '[plugins."alpha@market"]\nenabled = false\n[plugins."beta@market"]\nenabled = true\n')
  save(join(home, 'config.json'), { plugins: { alpha: { enabled: false }, beta: { enabled: true } } })
  save(fake, `
    import { appendFileSync } from 'node:fs'
    const args = process.argv.slice(2)
    appendFileSync(process.env.LOG, args.join(' ') + '\\n')
    if (args[0] === 'plugin' && args[1] === 'validate') {
      console.log('{}')
      process.exit(0)
    }
    if (args.join(' ') !== 'plugin list --json') process.exit(1)
    console.log(JSON.stringify([{ id: 'alpha@market', enabled: false }, { id: 'beta@market', enabled: true }]))
  `)
  function run(host, ...args) {
    const result = spawnSync(process.execPath, [helper, '--repo', repo, '--target-home', home, '--host', host, ...args], {
      encoding: 'utf8',
      env: { ...process.env, LOG: log, CLAUDE_BIN: fake, CODEX_BIN: fake, AGY_BIN: fake },
    })
    assert.equal(result.status, 0, result.stderr)
    return result.stdout
  }
  return { run, home, log, save }
}

for (const host of ['codex', 'claude', 'antigravity']) {
  test(`${host} skips disabled plugins and leaves enabled selections available`, t => {
    const f = fixture(t)
    const preview = JSON.parse(f.run(host, '--plugin', 'all', '--dry-run'))
    assert.deepEqual(preview.skippedDisabled, ['alpha@market'])
    assert.deepEqual(preview.plugins.map(plugin => plugin.name), ['beta'])
    assert.match(f.run(host, '--plugin', 'alpha'), /Skipping disabled plugin alpha@market/u)
    assert.equal(existsSync(f.log) ? readFileSync(f.log, 'utf8') : '', host === 'claude' ? 'plugin list --json\n'.repeat(2) : '')
    assert.equal(existsSync(join(f.home, 'plugins', 'alpha')), false)
  })
}

test('Codex skips a changed disabled plugin before marketplace registration', t => {
  const f = fixture(t)
  const cache = join(f.home, 'plugins', 'cache', 'market', 'alpha', '1.0.0', 'plugin.json')
  f.save(cache, { name: 'alpha', version: 'old' })
  assert.match(f.run('codex'), /Skipping disabled plugin alpha@market/u)
  assert.equal(JSON.parse(readFileSync(cache, 'utf8')).version, 'old')
  assert.equal(existsSync(f.log), false)
})

test('Antigravity staging preserves disabled bytes and installs the enabled sibling', t => {
  const f = fixture(t)
  const old = join(f.home, 'plugins', 'alpha', 'plugin.json')
  f.save(old, { name: 'alpha', version: 'old' })
  const before = readFileSync(old, 'utf8')
  f.save(join(f.home, 'plugins', 'beta', 'plugin.json'), { name: 'beta', version: 'old' })
  assert.match(f.run('antigravity'), /Skipping disabled plugin alpha@market/u)
  assert.equal(readFileSync(old, 'utf8'), before)
  assert.equal(JSON.parse(readFileSync(join(f.home, 'plugins', 'beta', 'plugin.json'), 'utf8')).version, '1.0.0')
})
