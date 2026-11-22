import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

const repositoryRoot = fileURLToPath(new URL('../../..', import.meta.url))

function readJson(path) {
  return JSON.parse(readFileSync(path, 'utf8'))
}

function commandPaths(value, variable, output = []) {
  if (Array.isArray(value)) {
    for (const item of value) commandPaths(item, variable, output)
  } else if (value && typeof value === 'object') {
    if (typeof value.command === 'string') {
      const match = value.command.match(new RegExp(`\\$\\{${variable}\\}/([^"']+)`, 'u'))
      if (match) output.push(match[1])
    }
    for (const child of Object.values(value)) commandPaths(child, variable, output)
  }
  return output
}

const hostCases = [
  { host: 'codex', hooksFile: 'codex-hooks.json', manifest: '.codex-plugin', variable: 'PLUGIN_ROOT' },
  { host: 'claude', hooksFile: 'claude-hooks.json', manifest: '.claude-plugin', variable: 'CLAUDE_PLUGIN_ROOT' },
]

for (const pluginName of ['onepersonlabs']) {
  for (const { host, hooksFile, manifest, variable } of hostCases) {
    test(`${pluginName} ${host} hook commands resolve inside the plugin`, () => {
      const pluginRoot = join(repositoryRoot, 'plugins', pluginName)
      const hooks = readJson(join(pluginRoot, 'hooks', hooksFile))
      const paths = commandPaths(hooks, variable)
      assert.ok(paths.length > 0)
      for (const path of paths) {
        assert.ok(existsSync(join(pluginRoot, path)), `${pluginName}: ${path}`)
      }
    })

    test(`${pluginName} ${host} manifest exports its hooks`, () => {
      const parsed = readJson(join(repositoryRoot, 'plugins', pluginName, manifest, 'plugin.json'))
      assert.equal(parsed.name, pluginName)
      assert.equal(parsed.hooks, `./hooks/${hooksFile}`)
    })
  }

  // Claude auto-loads hooks/hooks.json, so the Codex definitions must live elsewhere.
  test(`${pluginName} keeps no auto-discovered hooks/hooks.json`, () => {
    assert.ok(!existsSync(join(repositoryRoot, 'plugins', pluginName, 'hooks', 'hooks.json')))
  })
}
