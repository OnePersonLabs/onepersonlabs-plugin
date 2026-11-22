import test from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { pythonBin } from '../../../tools/runtime.mjs'
const repositoryRoot = fileURLToPath(new URL('../../../', import.meta.url))
const pluginRoot = join(repositoryRoot, 'plugins', 'onepersonlabs')
function runHookStatus(name, input, env = {}, root = pluginRoot) {
  try {
    const stdout = execFileSync(pythonBin(), ['-B', '-X', 'utf8', join(root, 'scripts', name)], {
      cwd: env.CODEX_PROJECT_DIR ?? pluginRoot,
      env: { ...process.env, NODE_BIN: process.execPath, CODEX_BIN: join(repositoryRoot, 'missing-test-codex'), ...env },
      input: JSON.stringify(input),
      encoding: 'utf8',
      stdio: ['pipe', 'pipe', 'pipe'],
    })
    return { status: 0, stdout, stderr: '' }
  } catch (error) {
    return {
      status: error.status,
      stdout: error.stdout?.toString() ?? '',
      stderr: error.stderr?.toString() ?? '',
    }
  }
}

test('dangerous shell blocks PowerShell root, home, parent, and glob removals', () => {
  for (const command of [
    'Remove-Item -LiteralPath "C:\\" -Recurse -Force',
    'Remove-Item -LiteralPath $HOME -Recurse -Force',
    'Remove-Item -LiteralPath "..\\shared" -Recurse -Force',
    'Remove-Item -Path "C:\\work\\*" -Recurse -Force',
    'rtk proxy powershell -Command "Remove-Item -LiteralPath $HOME -Recurse"',
    'git push origin main --force',
    'git push -f origin main',
  ]) {
    const result = runHookStatus('codex-dangerous-shell-gate.py', { tool_input: { command } })
    assert.equal(result.status, 2, `${command}\n${result.stderr}`)
  }
})

function workingRepository(t) {
  const temp = mkdtempSync(join(tmpdir(), 'opl-delete-gate-'))
  const repo = join(temp, 'repo')
  for (const path of [join(repo, 'build output'), join(repo, 'dist'), join(temp, 'outside')]) mkdirSync(path, { recursive: true })
  execFileSync('git', ['init', '-q'], { cwd: repo })
  t.after(() => rmSync(temp, { recursive: true, force: true }))
  return { repo, outside: join(temp, 'outside') }
}

const gate = (cwd, command, recycle = '1') =>
  runHookStatus('codex-dangerous-shell-gate.py', { cwd, tool_input: { command } }, { ONEPERSONLABS_RECYCLE_DELETES: recycle })

test('targeted deletes of existing literal paths inside the working repository run directly', t => {
  const { repo } = workingRepository(t)
  for (const command of [
    'Remove-Item -LiteralPath "./build output" -Recurse -Force',
    'rm -rf dist',
    'git rm dist/x.js',
    'npm rm left-pad',
    // Delete words inside text are not commands.
    'git commit -m "Explain that git clean and shutil.rmtree go to the bin"',
  ]) assert.equal(gate(repo, command).status, 0, command)
})

test('every other delete is redirected to the Recycle Bin helper', t => {
  const { repo, outside } = workingRepository(t)
  for (const command of [
    `rm -rf "${outside}"`,
    'rm -rf ./build output',
    'Remove-Item -LiteralPath "./build output -Recurse',
    'rm -rf missing-dir',
    'rm -rf $BUILD',
    'rm -rf .git',
    `rm -rf "${repo}"`,
    'git clean -fdx',
    'python -c "import shutil; shutil.rmtree(\'dist\')"',
  ]) {
    const result = gate(repo, command)
    assert.equal(result.status, 2, command)
    assert.match(result.stderr, /recycle\.py/, command)
  }
  assert.equal(gate(repo, `rm -rf "${outside}"`, '0').status, 0, 'the opt-out restores direct deletes')
})
