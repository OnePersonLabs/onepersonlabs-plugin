import assert from 'node:assert/strict'
import { execFileSync, spawnSync } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'

const driver = fileURLToPath(new URL('../../../tools/all-your-base.mjs', import.meta.url))
const source = 'plugins/opl/skills'
const target = 'plugins/all-your-base/skills'
const brief = '$opl:assimilate /opl:assimilate-recon $opl:assimilate-extra $opl:multi-model-consensus'
const publicBrief = '$all-your-base:assimilate /all-your-base:assimilate-recon $opl:assimilate-extra $opl:multi-model-consensus'

function write(path, data) {
  mkdirSync(dirname(path), { recursive: true })
  writeFileSync(path, data)
}

function fixture(t, { sibling = true } = {}) {
  const root = mkdtempSync(join(tmpdir(), 'opl-public-export-'))
  t.after(() => rmSync(root, { recursive: true, force: true }))
  const opl = join(root, 'opl')
  const peer = join(root, 'all-your-base-are-belong-to-us-plugin')
  const env = { ...process.env }
  for (const key of execFileSync('git', ['rev-parse', '--local-env-vars'], { encoding: 'utf8' }).trim().split(/\r?\n/u)) {
    delete env[key]
  }
  function git(cwd, ...args) {
    return execFileSync('git', ['-c', 'core.hooksPath=/dev/null', ...args], { cwd, env, stdio: 'pipe' }).toString().trim()
  }
  function commit(cwd) {
    git(cwd, 'add', '-A')
    git(cwd, 'commit', '-qm', 'fixture')
    return git(cwd, 'rev-parse', 'HEAD')
  }
  for (const cwd of sibling ? [opl, peer] : [opl]) {
    mkdirSync(cwd)
    git(cwd, 'init', '-q')
    git(cwd, 'config', 'user.name', 'Test')
    git(cwd, 'config', 'user.email', 'test@example.invalid')
    git(cwd, 'config', 'core.autocrlf', 'false')
    write(join(cwd, '.gitignore'), '*.local\n')
  }
  write(join(opl, source, 'assimilate/SKILL.md'), brief)
  write(join(opl, source, 'assimilate-recon/SKILL.md'), 'recon')
  write(join(opl, source, 'assimilate-recon/assets/image.bin'), Buffer.from([0, 255, 1]))
  write(join(opl, source, 'multi-model-consensus/SKILL.md'), 'private')
  const revision = commit(opl)
  if (sibling) {
    write(join(peer, 'plugins/all-your-base/plugin.json'), '{"name":"all-your-base"}')
    write(join(peer, target, 'assimilate/SKILL.md'), 'old')
    write(join(peer, target, 'assimilate/references/old.md'), 'obsolete')
    write(join(peer, 'README.md'), 'public')
    commit(peer)
  }
  function run(action, ...ids) {
    const input = ids.map(id => 'refs/heads/test ' + id + ' refs/heads/test ' + '0'.repeat(40) + '\n').join('')
    return spawnSync(process.execPath, [driver, action], {
      cwd: opl, input, encoding: 'utf8', env: { ...env, GIT_DIR: join(opl, '.git') },
    })
  }
  return { opl, peer, revision, git, commit, run }
}

test('exports both packages, preserves binary data and translates only scoped calls', (t) => {
  const { opl, peer, run } = fixture(t)
  const root = join(peer, target)
  write(join(opl, source, 'assimilate/ignored.local'), 'private')
  write(join(peer, 'README.md'), 'public edit')
  const check = run('--check')
  assert.equal(check.status, 1)
  assert.match(check.stderr, /changed .*assimilate\/SKILL.md/u)
  assert.match(check.stderr, /missing .*assimilate-recon\/SKILL.md/u)
  assert.match(check.stderr, /unexpected .*references\/old.md/u)
  assert.equal(readFileSync(join(root, 'assimilate/SKILL.md'), 'utf8'), 'old')
  const sync = run('--sync')
  assert.equal(sync.status, 0, sync.stderr)
  assert.equal(readFileSync(join(root, 'assimilate/SKILL.md'), 'utf8'), publicBrief)
  assert.deepEqual(readFileSync(join(root, 'assimilate-recon/assets/image.bin')), Buffer.from([0, 255, 1]))
  assert.equal(existsSync(join(root, 'assimilate/references/old.md')), false)
  assert.equal(existsSync(join(root, 'assimilate/ignored.local')), false)
  assert.equal(existsSync(join(root, 'multi-model-consensus')), false)
  assert.equal(readFileSync(join(peer, 'README.md'), 'utf8'), 'public edit')
  assert.equal(run('--check').status, 0)
})

test('compares every outgoing object against committed public HEAD and skips deletions', (t) => {
  const { opl, peer, revision, commit, run } = fixture(t)
  assert.equal(run('--sync').status, 0)
  assert.equal(run('--pre-push', revision).status, 1)
  commit(peer)
  write(join(opl, source, 'assimilate/SKILL.md'), 'newer branch')
  const newer = commit(opl)
  assert.equal(run('--pre-push', revision).status, 0)
  const mismatch = run('--pre-push', revision, newer)
  assert.equal(mismatch.status, 1)
  assert.match(mismatch.stderr, /npm run sync:all-your-base/u)
  assert.equal(run('--pre-push', '0'.repeat(40)).status, 0)
})

test('protects staged, untracked and ignored edits before writing either package', (t) => {
  const { peer, git, run } = fixture(t)
  const skill = join(peer, target, 'assimilate/SKILL.md')
  for (const path of ['assimilate-recon/draft.md', 'assimilate-recon/draft.local', 'assimilate/SKILL.md']) {
    const edit = join(peer, target, path)
    write(edit, 'peer change')
    if (edit === skill) git(peer, 'add', target + '/' + path)
    const result = run('--sync')
    assert.equal(result.status, 1)
    assert.match(result.stderr, /Reconcile local changes/u)
    assert.equal(readFileSync(edit, 'utf8'), 'peer change')
    assert.equal(existsSync(join(peer, target, 'assimilate-recon/SKILL.md')), false)
    if (edit !== skill) rmSync(edit)
  }
})

test('only pre-push skips an absent sibling and a present invalid sibling blocks it', (t) => {
  const { peer, revision, run } = fixture(t, { sibling: false })
  assert.equal(run('--pre-push', revision).status, 0)
  assert.equal(run('--sync').status, 1)
  assert.equal(run('--check').status, 1)
  mkdirSync(peer)
  assert.equal(run('--pre-push', revision).status, 1)
})
