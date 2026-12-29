import { existsSync, readdirSync, readFileSync, realpathSync, statSync } from 'node:fs'
import { join, relative, isAbsolute, sep } from 'node:path'
import { homedir } from 'node:os'

function directories(root) {
  if (!existsSync(root)) return []
  return readdirSync(root, { withFileTypes: true })
    .filter(entry => entry.isDirectory() || entry.isSymbolicLink())
    .map(entry => entry.name)
    .sort()
}

function skillName(path, directory) {
  const text = readFileSync(path, 'utf8').replace(/^\uFEFF/u, '').replace(/\r\n/gu, '\n')
  const header = text.match(/^---\n([\s\S]*?)\n---(?:\n|$)/u)?.[1]
  if (header && !/^name:/mu.test(header) && /^description:/mu.test(header)) return directory
  const value = header?.match(/^name:[ \t]+([^\n]+)$/mu)?.[1].trim()
  const name = value?.match(/^(?:"([^"]+)"|'([^']+)'|([^\s#]+))(?:\s+#.*)?$/u)
  return name?.[1] ?? name?.[2] ?? name?.[3]
}

function winner(candidates, incomplete) {
  if (!candidates.length) return { status: 'absent' }
  const first = candidates[0]
  if (incomplete || candidates[1]?.scope === first.scope) return { status: 'unresolved' }
  return { status: 'candidate', path: first.path }
}

export function inspectSkillCollisions(plan, selected, excludedOplSkills) {
  const groups = new Map()
  const issues = []
  const roots = []
  const excluded = new Set()
  const selectedNames = new Set(selected.map(plugin => plugin.name))
  const installed = join(plan.home, 'plugins')
  const workspace = ['.agents', '.agent', '_agents', '_agent'].map(folder => join(plan.root, folder))
  const personal = plan.customHome ? [] : [join(homedir(), '.agents')]
  const cli = plan.customHome ? [] : [join(homedir(), '.gemini', 'antigravity-cli'), join(homedir(), '.gemini')]

  function readable(path) {
    if (!existsSync(path)) return false
    if (plan.customHome) {
      const resolved = realpathSync(path)
      const inside = [plan.home, plan.root].some(root => {
        const local = relative(root, resolved)
        return !isAbsolute(local) && local !== '..' && !local.startsWith('..' + sep)
      })
      if (!inside) {
        issues.push({ path, reason: 'outside isolated roots' })
        return false
      }
    }
    return true
  }

  function manifest(path) {
    if (!readable(path)) return {}
    try {
      const value = JSON.parse(readFileSync(path, 'utf8').replace(/^\uFEFF/u, ''))
      if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('Expected an object')
      return value
    } catch {
      issues.push({ path, reason: 'unreadable manifest' })
      return {}
    }
  }

  function scan(folder, scope, plugin, omit = new Set()) {
    const root = join(folder, 'skills')
    roots.push({ scope, root })
    if (!readable(root)) return
    for (const directory of directories(root)) {
      if (omit.has(directory)) continue
      const folder = join(root, directory)
      if (!readable(folder) || !statSync(folder).isDirectory()) continue
      const path = join(folder, 'SKILL.md')
      if (!readable(path)) {
        if (directories(folder).some(entry => /^v?\d+\.\d+\.\d+/u.test(entry))) {
          issues.push({ path, reason: 'versioned skill package' })
        }
        continue
      }
      if (!statSync(path).isFile()) continue
      if (scope !== 'selected' && scope !== 'installed' && scope !== 'cli' && excluded.has(directory)) continue
      const name = skillName(path, directory)
      if (!name) {
        issues.push({ path, reason: 'unrecognized skill name' })
        continue
      }
      const group = groups.get(name) ?? []
      group.push({ scope, path, ...(plugin ? { plugin, qualifiedName: plugin + ':' + name } : {}) })
      groups.set(name, group)
    }
  }

  for (const folder of [...workspace, plan.home, ...personal]) {
    const path = join(folder, 'skills.json')
    const config = manifest(path)
    for (const name of Array.isArray(config.exclude) ? config.exclude : []) {
      if (typeof name === 'string' && /^[\w.-]+$/u.test(name)) excluded.add(name)
      else issues.push({ path, reason: 'complex exclusion' })
    }
    if (Object.keys(config).some(key => key !== 'exclude') || (config.exclude !== undefined && !Array.isArray(config.exclude))) {
      issues.push({ path, reason: 'additional discovery rules' })
    }
  }
  for (const path of [join(plan.root, '.gemini', 'config.json'), join(plan.home, 'config.json')]) {
    if (manifest(path).personal_customization_dir) issues.push({ path, reason: 'personal workspace override' })
  }
  for (const folder of cli) scan(folder, 'cli')
  for (const folder of workspace) scan(folder, 'workspace')
  scan(plan.home, 'config')
  for (const folder of personal) scan(folder, 'shared')
  const incomplete = issues.length > 0

  function scanPlugin(folder, name, scope, staged = false) {
    const path = join(folder, 'plugin.json')
    const id = staged ? name : manifest(path).name
    if (id !== name) issues.push({ path, reason: 'unresolved plugin identity' })
    scan(folder, scope, id === name ? id : null, staged ? excludedOplSkills : undefined)
  }
  for (const plugin of selected) {
    const staged = plugin.name === 'opl' && !existsSync(join(plugin.source, 'plugin.json'))
    scanPlugin(plugin.source, plugin.name, 'selected', staged)
  }
  if (readable(installed)) {
    for (const name of directories(installed)) {
      if (!selectedNames.has(name)) scanPlugin(join(installed, name), name, 'installed')
    }
  }

  const collisions = []
  const pluginOverlaps = []
  for (const [name, candidates] of groups) {
    if (candidates.length < 2) continue
    const standalone = candidates.filter(item => item.scope !== 'selected' && item.scope !== 'installed')
    if (standalone.length < candidates.length) {
      pluginOverlaps.push({ name, candidates, status: 'unresolved', reason: 'check qualified plugin names and enabled state' })
    }
    if (standalone.length < 2) continue
    const app = standalone.filter(item => item.scope !== 'cli')
    collisions.push({
      name, candidates: standalone,
      app: winner(app, incomplete),
      cli: winner(standalone, incomplete),
    })
  }
  return { isolated: plan.customHome, roots, collisions, pluginOverlaps, issues }
}
