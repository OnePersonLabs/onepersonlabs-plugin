import { execFileSync } from 'node:child_process'
import { chmodSync, lstatSync, mkdirSync, readFileSync, readdirSync, realpathSync, unlinkSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { TextDecoder } from 'node:util'

const opl = process.cwd()
const publicRepo = resolve(opl, '../all-your-base-are-belong-to-us-plugin')
const source = 'plugins/opl/skills'
const target = 'plugins/all-your-base/skills'
const skills = ['assimilate', 'assimilate-recon']
const paths = (base) => skills.map((skill) => base + '/' + skill)
const decoder = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true })

// Git hooks inherit repository-local variables that would redirect sibling commands.
const env = { ...process.env }
for (const name of execFileSync('git', ['rev-parse', '--local-env-vars'], { encoding: 'utf8' }).trim().split(/\r?\n/u)) {
  delete env[name]
}

function git(root, ...args) {
  return execFileSync('git', ['--no-optional-locks', '--no-replace-objects', ...args], {
    cwd: root, env, maxBuffer: 64 * 1024 * 1024, stdio: ['ignore', 'pipe', 'pipe'],
  })
}

function checkout(root) {
  const top = git(root, 'rev-parse', '--show-toplevel').toString().trim()
  if (realpathSync(top) !== realpathSync(root)) throw new Error(root + ' must be a Git checkout root.')
}

function entries(buffer) {
  return decoder.decode(buffer).split('\0').filter(Boolean)
}

function snapshot(root, base, revision) {
  const files = new Map()
  const tree = git(root, 'ls-tree', '-rz', '--full-tree', revision, '--', ...paths(base))
  for (const item of entries(tree)) {
    const tab = item.indexOf('\t')
    const [mode, type, id] = item.slice(0, tab).split(' ')
    const name = item.slice(tab + 1)
    if (type !== 'blob' || !['100644', '100755'].includes(mode)) throw new Error('Expected a regular file at ' + name)
    files.set(name.slice(base.length + 1), { data: git(root, 'cat-file', 'blob', id), executable: mode === '100755' })
  }
  return files
}

function workingFiles(root, base) {
  const files = new Map()
  function visit(relative) {
    const path = join(root, relative)
    const info = lstatSync(path, { throwIfNoEntry: false })
    if (!info) return
    if (info.isDirectory()) {
      for (const child of readdirSync(path)) visit(relative + '/' + child)
    } else if (info.isFile()) {
      files.set(relative.slice(base.length + 1), { data: readFileSync(path), executable: Boolean(info.mode & 0o111) })
    } else {
      throw new Error('Expected a regular file or directory at ' + path)
    }
  }
  let parent = root
  for (const segment of base.split('/')) {
    parent = join(parent, segment)
    const info = lstatSync(parent, { throwIfNoEntry: false })
    if (info && !info.isDirectory()) throw new Error('Expected a directory at ' + parent)
  }
  for (const path of paths(base)) visit(path)
  return files
}

function expected(revision) {
  const files = revision ? snapshot(opl, source, revision) : workingFiles(opl, source)
  if (!revision) {
    const included = new Set(entries(git(opl, 'ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', ...paths(source))))
    for (const name of files.keys()) {
      if (!included.has(source + '/' + name)) files.delete(name)
    }
  }
  for (const skill of skills) {
    if (!files.has(skill + '/SKILL.md')) throw new Error('Missing OPL source ' + source + '/' + skill + '/SKILL.md')
  }
  for (const file of files.values()) {
    if (!file.data.includes('opl:assimilate')) continue
    const content = decoder.decode(file.data)
    file.data = Buffer.from(content.replace(/([$\/])opl:assimilate(-recon)?(?![\w-])/gu, '$1all-your-base:assimilate$2'))
  }
  return files
}

function differences(wanted, current, compareMode) {
  const changes = []
  for (const [name, file] of wanted) {
    const existing = current.get(name)
    if (!existing) changes.push({ name, kind: 'missing' })
    else if (!existing.data.equals(file.data) || (compareMode && existing.executable !== file.executable)) {
      changes.push({ name, kind: 'changed' })
    }
  }
  for (const name of current.keys()) {
    if (!wanted.has(name)) changes.push({ name, kind: 'unexpected' })
  }
  return changes
}

function describe(changes) {
  return changes.map(({ name, kind }) => kind + ' ' + target + '/' + name).join('\n')
}

function sync(wanted, current, changes) {
  const dirty = git(publicRepo, 'status', '--porcelain=v1', '--untracked-files=all', '--ignored', '--', ...paths(target))
  const committed = snapshot(publicRepo, target, 'HEAD')
  const edits = differences(committed, current, process.platform !== 'win32')
  if (dirty.length || edits.length) {
    throw new Error('Reconcile local changes in the public skills before syncing.\n' + (dirty.toString() || describe(edits)))
  }
  for (const { name, kind } of changes) {
    const path = join(publicRepo, target, name)
    if (kind === 'unexpected') {
      unlinkSync(path)
    } else {
      const file = wanted.get(name)
      mkdirSync(dirname(path), { recursive: true })
      writeFileSync(path, file.data, { flag: kind === 'missing' ? 'wx' : 'w' })
      if (process.platform !== 'win32') chmodSync(path, file.executable ? 0o755 : 0o644)
    }
  }
  console.log(changes.length ? describe(changes) : 'All Your Base already matches OPL.')
}

function outgoingCommits() {
  const commits = new Set()
  for (const line of readFileSync(0, 'utf8').split(/\r?\n/u).filter(Boolean)) {
    const [, object] = line.split(' ')
    if (!/^(?:[0-9a-f]{40}|[0-9a-f]{64})$/u.test(object)) throw new Error('Invalid Git pre-push input.')
    if (!/^0+$/u.test(object)) commits.add(object)
  }
  return commits
}

function main(action) {
  if (!['--sync', '--check', '--pre-push'].includes(action)) throw new Error('Expected --sync, --check or --pre-push.')
  const revisions = action === '--pre-push' ? outgoingCommits() : null
  if (revisions && !revisions.size) return
  if (!lstatSync(publicRepo, { throwIfNoEntry: false })) {
    if (revisions) return
    throw new Error('Missing sibling checkout ' + publicRepo)
  }
  checkout(opl)
  checkout(publicRepo)
  const manifest = JSON.parse(readFileSync(join(publicRepo, 'plugins/all-your-base/plugin.json'), 'utf8'))
  if (manifest.name !== 'all-your-base') throw new Error('Expected the all-your-base plugin in ' + publicRepo)
  if (revisions) {
    const committed = snapshot(publicRepo, target, 'HEAD')
    for (const revision of revisions) {
      const changes = differences(expected(revision), committed, true)
      if (changes.length) {
        throw new Error('Public HEAD differs from OPL ' + revision + '\n' + describe(changes)
          + '\nSync the matching OPL revision with npm run sync:all-your-base, then review and commit the public export.')
      }
    }
  } else {
    const wanted = expected()
    const current = workingFiles(publicRepo, target)
    const changes = differences(wanted, current, process.platform !== 'win32')
    if (action === '--sync') return sync(wanted, current, changes)
    if (changes.length) throw new Error(describe(changes) + '\nRun npm run sync:all-your-base to update the public copy.')
  }
  console.log('All Your Base matches OPL.')
}

try {
  main(process.argv[2])
} catch (error) {
  console.error(error.stderr?.toString().trim() || error.message)
  process.exitCode = 1
}
