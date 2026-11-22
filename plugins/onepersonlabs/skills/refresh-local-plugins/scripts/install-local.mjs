#!/usr/bin/env node

import { spawnSync } from 'node:child_process'
import { existsSync, lstatSync, mkdirSync, readFileSync, readdirSync, readlinkSync, realpathSync, statSync } from 'node:fs'
import { homedir } from 'node:os'
import { basename, dirname, isAbsolute, join, relative, resolve, sep } from 'node:path'
import process from 'node:process'
import { fileURLToPath } from 'node:url'
import { parseArgs } from 'node:util'
import { codexCommand } from './codex-command.mjs'
import { ensurePluginHookTrust } from './codex-hooks.mjs'

const marketplaceFiles = [
  '.agents/plugins/marketplace.json',
  '.agents/plugins/api_marketplace.json',
]

function readJson(path) {
  try {
    return JSON.parse(readFileSync(path, 'utf8').replace(/^\uFEFF/u, ''))
  } catch (error) {
    throw new Error(`Cannot read JSON at ${path}: ${error.message}`, { cause: error })
  }
}

function within(root, candidate) {
  const path = relative(root, candidate)
  return path === '' || (path !== '..' && !path.startsWith(`..${sep}`) && !isAbsolute(path))
}

function validName(name) {
  return typeof name === 'string' && /^[a-z0-9][a-z0-9._-]*$/iu.test(name)
}

function canonicalDestination(path) {
  const absolute = resolve(path)
  if (existsSync(absolute)) return realpathSync(absolute)
  if (dirname(absolute) === absolute) throw new Error(`Cannot resolve the destination filesystem root: ${absolute}`)
  return join(canonicalDestination(dirname(absolute)), basename(absolute))
}

const generatedNames = new Set(['__pycache__'])

function sameContents(source, installed, ignoreGenerated = false) {
  if (!existsSync(installed)) return false
  const sourceStat = lstatSync(source)
  const installedStat = lstatSync(installed)
  if (sourceStat.isSymbolicLink() || installedStat.isSymbolicLink()) {
    return sourceStat.isSymbolicLink() && installedStat.isSymbolicLink() && readlinkSync(source) === readlinkSync(installed)
  }
  if (sourceStat.isDirectory() || installedStat.isDirectory()) {
    if (!sourceStat.isDirectory() || !installedStat.isDirectory()) return false
    const keep = (name) => !(ignoreGenerated && generatedNames.has(name))
    const sourceNames = readdirSync(source).filter(keep).sort()
    const installedNames = readdirSync(installed).filter(keep).sort()
    return sourceNames.length === installedNames.length && sourceNames.every((name, index) =>
      name === installedNames[index] && sameContents(join(source, name), join(installed, name), ignoreGenerated))
  }
  return sourceStat.isFile() && installedStat.isFile() && sourceStat.size === installedStat.size && readFileSync(source).equals(readFileSync(installed))
}

function installedCopy(home, marketplace, name, source) {
  const manifest = ['.codex-plugin/plugin.json']
    .map((path) => join(source, path)).find(existsSync)
  if (!manifest) throw new Error(`${name}: no plugin manifest found in ${source}`)
  const version = readJson(manifest).version
  if (typeof version !== 'string' || !version || !validName(version)) throw new Error(`${name}: invalid plugin version in ${manifest}`)
  return join(home, 'plugins', 'cache', marketplace, name, version)
}

function localPluginSource(root, entry, name, beforePreparation = false) {
  const path = typeof entry.source === 'string' ? entry.source : entry.source?.source === 'local' ? entry.source.path : undefined
  if (typeof path !== 'string' || !path || isAbsolute(path)) throw new Error(`${name}: refresh requires a relative local plugin source`)
  if ((path !== '.' && !path.startsWith('./')) || path.split(/[\\/]/u).includes('..')) {
    throw new Error(`${name}: local source path must stay beneath the marketplace root and use ./ (optional for the marketplace root): ${path}`)
  }
  const source = beforePreparation ? canonicalDestination(resolve(root, path)) : realpathSync(resolve(root, path))
  if (!within(root, source)) throw new Error(`${name}: plugin source escapes marketplace root: ${source}`)
  if ((!beforePreparation || existsSync(source)) && !statSync(source).isDirectory()) throw new Error(`${name}: plugin source is not a directory: ${source}`)
  return source
}

function preparationFor(repo) {
  const manifest = join(realpathSync(repo), 'package.json')
  if (!existsSync(manifest)) return undefined
  const pkg = readJson(manifest)
  if (pkg.scripts?.['plugin:prepare-local'] === undefined) return undefined
  if (typeof pkg.scripts['plugin:prepare-local'] !== 'string' || !pkg.scripts['plugin:prepare-local'].trim()) {
    throw new Error('plugin:prepare-local must be a nonempty package script')
  }
  const manager = (pkg.packageManager ?? 'npm').split('@')[0]
  if (!['npm', 'pnpm', 'yarn', 'bun'].includes(manager)) throw new Error(`Unsupported preparation package manager: ${manager}`)
  return { command: `${manager} run plugin:prepare-local` }
}

function installationPlan({ repo = process.cwd(), plugins, targetHome, beforePreparation = false }) {
  if (!Array.isArray(plugins) || !plugins.length) plugins = ['modified']
  if (!targetHome) {
    targetHome = join(homedir(), '.codex')
    if (!existsSync(targetHome) || !statSync(targetHome).isDirectory()) throw new Error(`User-level Codex home does not exist: ${targetHome}`)
  }
  if (!isAbsolute(targetHome)) throw new Error('--target-home requires an absolute Codex home path')
  if (plugins.includes('all') && plugins.length !== 1) throw new Error('--plugin all must be used alone')
  if (plugins.includes('modified') && plugins.length !== 1) throw new Error('--plugin modified must be used alone')
  const root = realpathSync(repo)
  const home = canonicalDestination(targetHome)
  const cache = canonicalDestination(join(home, 'plugins', 'cache'))
  const manifestPath = marketplaceFiles.map((path) => join(root, path)).find(existsSync)
  if (!manifestPath) throw new Error(`No local marketplace manifest found in ${root}; expected ${marketplaceFiles.join(', ')}`)
  const marketplace = readJson(manifestPath)
  if (!validName(marketplace.name) || !Array.isArray(marketplace.plugins) || !marketplace.plugins.length) {
    throw new Error(`Invalid marketplace name or plugins array in ${manifestPath}`)
  }
  const entries = new Map()
  for (const entry of marketplace.plugins) {
    if (!validName(entry?.name) || entries.has(entry.name)) throw new Error(`Invalid or duplicate plugin name in ${manifestPath}: ${entry?.name}`)
    entries.set(entry.name, entry)
  }
  const names = ['all', 'modified'].includes(plugins[0]) ? [...entries.keys()] : [...new Set(plugins)]
  const selected = names.map((name) => {
    const entry = entries.get(name)
    if (!entry) throw new Error(`Unknown plugin ${name}; available: ${[...entries.keys()].join(', ')}`)
    const source = localPluginSource(root, entry, name, beforePreparation)
    if (within(source, home)) throw new Error(`${name}: the Codex home must not be inside the plugin source: ${home}`)
    if (within(cache, source) || within(source, cache)) throw new Error(`${name}: target cache must not overlap the plugin source: ${cache}`)
    return { name, pluginId: `${name}@${marketplace.name}`, source }
  })
  const changed = plugins[0] === 'modified'
    ? selected.filter((plugin) => {
      const installedPlugin = join(home, 'plugins', 'cache', marketplace.name, plugin.name)
      return existsSync(installedPlugin) && statSync(installedPlugin).isDirectory()
        && (beforePreparation || !sameContents(plugin.source, installedCopy(home, marketplace.name, plugin.name, plugin.source)))
    })
    : selected
  return { root, home, marketplace: marketplace.name, plugins: changed }
}

function codexJson(args, { root, home }, environment) {
  const env = { ...environment, CODEX_HOME: home }
  const [command, ...commandArgs] = codexCommand(args, { env })
  const result = spawnSync(command, commandArgs, { cwd: root, env, encoding: 'utf8', windowsHide: true })
  if (result.error) throw new Error(`Codex ${args.join(' ')} could not run: ${result.error.message}`, { cause: result.error })
  if (result.status !== 0) throw new Error(`Codex ${args.join(' ')} failed (${result.status ?? result.signal}): ${result.stderr.trim() || result.stdout.trim()}`)
  if (result.stderr.trim()) process.stderr.write(result.stderr)
  try {
    return JSON.parse(result.stdout)
  } catch (error) {
    throw new Error(`Codex ${args.join(' ')} returned invalid JSON: ${error.message}`, { cause: error })
  }
}

function pythonBin(environment) {
  return environment.PYTHON_BIN || (process.platform === 'win32' ? 'python' : 'python3')
}

export function reconcileOnepersonlabsAgents({ name, pluginRoot, home, env = process.env }) {
  if (name !== 'onepersonlabs') return { reconciled: false }
  pluginRoot = realpathSync(pluginRoot)
  const script = join(pluginRoot, 'scripts', 'codex-config-check.py')
  if (!existsSync(script)) throw new Error(`onepersonlabs: configuration reconciler is missing: ${script}`)
  const result = spawnSync(pythonBin(env), ['-B', '-X', 'utf8', script, 'reconcile', '--home', home, '--plugin-root', pluginRoot], {
    cwd: pluginRoot,
    env,
    encoding: 'utf8',
    windowsHide: true,
  })
  if (result.error) throw new Error(`onepersonlabs: agent configuration reconciliation could not run: ${result.error.message}`, { cause: result.error })
  if (result.status !== 0) {
    const detail = result.stderr.trim() || result.stdout.trim() || 'no diagnostic output'
    throw new Error(`onepersonlabs: agent configuration reconciliation failed (${result.status ?? result.signal}): ${detail}`)
  }
  if (result.stderr.trim()) process.stderr.write(result.stderr)
  if (result.stdout.trim()) process.stdout.write(result.stdout)
  return { reconciled: true, pluginRoot, home }
}


const claudeMarketplaceFile = '.claude-plugin/marketplace.json'

function claudeRun(args, { root, home, env, json = true, allowFailure = false }) {
  const childEnv = { ...env, ...(home ? { CLAUDE_CONFIG_DIR: home } : {}) }
  const configured = env.CLAUDE_BIN || 'claude'
  // A JavaScript entrypoint cannot be executed directly on every platform.
  const command = /[.][cm]?js$/iu.test(configured) ? [process.execPath, configured] : [configured]
  const result = spawnSync(command[0], [...command.slice(1), ...args], { cwd: root, env: childEnv, encoding: 'utf8', windowsHide: true })
  if (result.error) throw new Error(`Claude ${args.join(' ')} could not run: ${result.error.message}`, { cause: result.error })
  if (result.status !== 0 && !allowFailure) {
    throw new Error(`Claude ${args.join(' ')} failed (${result.status ?? result.signal}): ${result.stderr.trim() || result.stdout.trim()}`)
  }
  if (!json) return result
  // Listings are pretty-printed JSON; mutations end with one result line.
  const text = result.stdout.trim()
  try {
    if (!text) return undefined
    try { return JSON.parse(text) } catch { return JSON.parse(text.split(/\r?\n/u).filter(Boolean).at(-1)) }
  } catch (error) {
    if (allowFailure) return undefined
    throw new Error(`Claude ${args.join(' ')} returned invalid JSON: ${error.message}`, { cause: error })
  }
}

function claudePlan({ repo = process.cwd(), plugins, targetHome }) {
  if (!Array.isArray(plugins) || !plugins.length) plugins = ['modified']
  if (targetHome && !isAbsolute(targetHome)) throw new Error('--target-home requires an absolute Claude config path')
  if ((plugins.includes('all') || plugins.includes('modified')) && plugins.length !== 1) throw new Error('--plugin all and --plugin modified must be used alone')
  const root = realpathSync(repo)
  const manifestPath = join(root, claudeMarketplaceFile)
  if (!existsSync(manifestPath)) throw new Error(`No Claude marketplace manifest found in ${root}; expected ${claudeMarketplaceFile}`)
  const marketplace = readJson(manifestPath)
  if (!validName(marketplace.name) || !Array.isArray(marketplace.plugins) || !marketplace.plugins.length) {
    throw new Error(`Invalid marketplace name or plugins array in ${manifestPath}`)
  }
  const entries = new Map()
  for (const entry of marketplace.plugins) {
    if (!validName(entry?.name) || entries.has(entry.name)) throw new Error(`Invalid or duplicate plugin name in ${manifestPath}: ${entry?.name}`)
    entries.set(entry.name, entry)
  }
  const names = ['all', 'modified'].includes(plugins[0]) ? [...entries.keys()] : [...new Set(plugins)]
  const selected = names.map((name) => {
    const entry = entries.get(name)
    if (!entry) throw new Error(`Unknown plugin ${name}; available: ${[...entries.keys()].join(', ')}`)
    return { name, pluginId: `${name}@${marketplace.name}`, source: localPluginSource(root, entry, name) }
  })
  return { root, home: targetHome ? canonicalDestination(targetHome) : undefined, marketplace: marketplace.name, plugins: selected, modifiedOnly: plugins[0] === 'modified' }
}

function installClaude(options) {
  const env = options.env ?? process.env
  const plan = claudePlan(options)
  const context = { root: plan.root, home: plan.home, env }
  const listInstalled = () => {
    const value = claudeRun(['plugin', 'list', '--json'], context)
    if (!Array.isArray(value)) throw new Error('Claude plugin list did not return an array')
    return new Map(value.filter((item) => typeof item?.id === 'string').map((item) => [item.id, item]))
  }
  const installed = listInstalled()
  const selected = plan.modifiedOnly
    ? plan.plugins.filter((plugin) => {
      const current = installed.get(plugin.pluginId)
      return current && !(typeof current.installPath === 'string' && sameContents(plugin.source, current.installPath, true))
    })
    : plan.plugins
  if (options.dryRun) {
    console.log(JSON.stringify({ host: 'claude', ...plan, plugins: selected, dryRun: true }, null, 2))
    return { ...plan, plugins: selected }
  }
  if (!selected.length) {
    console.log('No modified plugins for Claude.')
    return { ...plan, plugins: selected }
  }
  claudeRun(['plugin', 'validate', plan.root], { ...context, json: false })
  for (const plugin of selected) claudeRun(['plugin', 'validate', plugin.source], { ...context, json: false })
  const marketplaces = claudeRun(['plugin', 'marketplace', 'list', '--json'], context)
  const registered = Array.isArray(marketplaces) ? marketplaces.find((item) => item?.name === plan.marketplace) : undefined
  if (registered) {
    const location = [registered.path, registered.installLocation, registered.source?.path, typeof registered.source === 'string' ? registered.source : undefined]
      .find((value) => typeof value === 'string' && value && !/^[a-z][a-z0-9+.-]*:\/\//iu.test(value))
    if (location && existsSync(location) && realpathSync(location) !== plan.root) {
      throw new Error(`Marketplace ${plan.marketplace} is registered at ${location}, not ${plan.root}. Refresh from the registered checkout or resolve that registration before refreshing.`)
    }
    claudeRun(['plugin', 'marketplace', 'update', plan.marketplace, '--json'], context)
  } else {
    claudeRun(['plugin', 'marketplace', 'add', plan.root, '--scope', 'user', '--json'], context)
  }
  for (const plugin of selected) {
    // Claude keys its cache by version, so a same-version update can keep stale
    // bytes. Replace the installation and keep its persistent data directory.
    if (installed.has(plugin.pluginId)) {
      claudeRun(['plugin', 'uninstall', plugin.pluginId, '--scope', 'user', '--keep-data', '--json'], context)
    }
    claudeRun(['plugin', 'install', plugin.pluginId, '--scope', 'user', '--json'], context)
    const current = listInstalled().get(plugin.pluginId)
    if (!current || current.enabled === false) throw new Error(`${plugin.name}: Claude did not report the plugin installed and enabled`)
    console.log(`${plugin.name}: installed and enabled for Claude at ${current.installPath ?? '(unknown path)'}`)
  }
  console.log('Claude refresh complete. Run /reload-plugins or start a new Claude session before using updated components.')
  return { ...plan, plugins: selected }
}

async function installLocal(options) {
  const env = options.env ?? process.env
  const preparation = preparationFor(options.repo ?? process.cwd())
  let plan = installationPlan({ ...options, beforePreparation: Boolean(preparation) })
  if (options.dryRun) {
    console.log(JSON.stringify({ ...plan, ...(preparation && plan.plugins.length ? { preparation, selectionPendingPreparation: true } : {}), dryRun: true }, null, 2))
    return plan
  }
  if (!plan.plugins.length) {
    console.log(`No modified plugins for ${plan.home}.`)
    return plan
  }
  mkdirSync(plan.home, { recursive: true })
  const listed = codexJson(['plugin', 'marketplace', 'list', '--json'], plan, env)
  if (!Array.isArray(listed?.marketplaces)) throw new Error('Codex marketplace list did not return a marketplaces array')
  const registered = listed.marketplaces.find((item) => item.name === plan.marketplace)
  if (registered) {
    if (typeof registered.root !== 'string' || !existsSync(registered.root) || realpathSync(registered.root) !== plan.root) {
      throw new Error(`Marketplace ${plan.marketplace} is registered at ${registered.root ?? '(unknown root)'}, not ${plan.root}. Refresh from the registered checkout or resolve that registration before refreshing.`)
    }
  }
  if (preparation) {
    console.log(`Preparing ${plan.marketplace} in ${plan.root}: ${preparation.command}`)
    // The shell receives only this fixed, allowlisted command. Repository paths
    // travel through cwd, and the package manager owns package-script execution.
    const result = spawnSync(preparation.command, { cwd: plan.root, env, shell: true, stdio: 'inherit', windowsHide: true })
    if (result.error || result.status !== 0) {
      throw new Error(`Plugin preparation failed (${result.status ?? result.signal ?? 'spawn'}): ${result.error?.message ?? preparation.command}`, { cause: result.error })
    }
    const preparedPlan = installationPlan(options)
    if (preparedPlan.marketplace !== plan.marketplace) throw new Error('Preparation changed the marketplace identity; refresh requires a stable marketplace')
    plan = preparedPlan
    if (!plan.plugins.length) {
      console.log(`No modified plugins for ${plan.home} after preparation.`)
      return plan
    }
  }
  if (!registered) {
    codexJson(['plugin', 'marketplace', 'add', plan.root, '--json'], plan, env)
  }
  // Codex stages fresh local bytes and atomically replaces even same-version installs.
  // All modules are already loaded; OnePersonLabs can replace the cache containing this script.
  const trustFailures = []
  for (const plugin of plan.plugins) {
    if (plugin.name === 'onepersonlabs') {
      // Codex replaces the entire cache directory. Move verified role paths to
      // the stable source package first so the later installed reconciliation
      // can still prove ownership after the old manifest and roles are gone.
      reconcileOnepersonlabsAgents({ name: plugin.name, pluginRoot: plugin.source, home: plan.home, env })
      console.log('onepersonlabs: prepared agent registrations from the validated source package.')
    }
    const result = codexJson(['plugin', 'add', plugin.pluginId, '--json'], plan, env)
    if (typeof result?.installedPath !== 'string' || !existsSync(result.installedPath)) {
      throw new Error(`${plugin.name}: Codex install did not return a usable installedPath`)
    }
    plugin.installedPath = realpathSync(result.installedPath)
    console.log(`${plugin.name}: installed and enabled at ${plugin.installedPath}`)
    const reconciliation = reconcileOnepersonlabsAgents({
      name: plugin.name, pluginRoot: plugin.installedPath, home: plan.home, env,
    })
    if (reconciliation.reconciled) console.log('onepersonlabs: reconciled agent registrations from the installed plugin.')
    const manifest = ['.codex-plugin/plugin.json']
      .map((path) => join(plugin.installedPath, path)).find(existsSync)
    const required = existsSync(join(plugin.installedPath, 'hooks', 'hooks.json')) || Boolean(manifest && readJson(manifest).hooks)
    try {
      const hooks = await ensurePluginHookTrust({
        repo: plan.root, home: plan.home, pluginId: plugin.pluginId,
        installedPath: plugin.installedPath, required, env,
      })
      if (hooks.length) console.log(`${plugin.name}: verified trust for ${hooks.length} installed hook(s).`)
    } catch (error) {
      trustFailures.push(`${plugin.pluginId}: ${error.message}`)
      console.error(`${plugin.name}: installed, but automatic hook trust failed: ${error.message}`)
    }
  }
  if (trustFailures.length) throw new Error(`Automatic hook trust failed for ${plan.home}: ${trustFailures.join('; ')}`)
  console.log('Refresh complete. Preparation runs only the repository-declared command; the installer adds no tests or skill evaluations. Start a new Codex session before using updated components.')
  return plan
}

export async function runInstallLocal(args = process.argv.slice(2)) {
  const { values } = parseArgs({ args, options: {
    repo: { type: 'string' },
    plugin: { type: 'string', multiple: true },
    'target-home': { type: 'string' },
    'dry-run': { type: 'boolean' },
    host: { type: 'string', default: 'codex' },
    help: { type: 'boolean', short: 'h' },
  } })
  if (!['codex', 'claude', 'all'].includes(values.host)) throw new Error(`--host must be codex, claude or all, not ${values.host}`)
  if (values.help) {
    console.log('Usage: node install-local.mjs [--repo DIR] [--host codex|claude|all] [--plugin NAME ... | --plugin all | --plugin modified] [--target-home ABSOLUTE_PATH] [--dry-run]')
    console.log('--host defaults to codex. claude installs from .claude-plugin/marketplace.json with the claude CLI (CLAUDE_BIN overrides it); --target-home then names a Claude config directory. all refreshes Codex first, then Claude.')
    console.log("No --plugin selects source bundles changed from their installed copies. Without --target-home, refresh uses the current user's default Codex home.")
    console.log('Authorized installs also trust and verify the selected plugins\' current hooks through Codex, without interactive onboarding.')
    console.log('A declared plugin:prepare-local package script runs before comparison and installation; preparation failure stops installation. Dry runs report preparation without executing it.')
    console.log('--dry-run prints the plan without changing files.')
    console.log('Requires Node.js 22+ and Codex with plugin commands (verified with 0.151.0). CODEX_BIN can select a native executable or JS entrypoint.')
    return
  }
  const options = { repo: values.repo, plugins: values.plugin, targetHome: values['target-home'], dryRun: values['dry-run'] }
  if (values.host === 'claude') return installClaude(options)
  const codexResult = await installLocal(options)
  return values.host === 'all' ? { codex: codexResult, claude: installClaude({ ...options, targetHome: undefined }) } : codexResult
}

if (process.argv[1] && existsSync(process.argv[1]) && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try { await runInstallLocal() } catch (error) {
    console.error(`install-local: ${error.message}`)
    process.exitCode = 1
  }
}
