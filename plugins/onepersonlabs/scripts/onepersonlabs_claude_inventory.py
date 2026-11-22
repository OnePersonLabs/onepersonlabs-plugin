"""Read-only Claude Code inventory for the advisory compatibility checker.

Returns the same structure as ``onepersonlabs_codex_inventory.collect_inventory``.
Plugins come from ``claude plugin list --json``. Skills and MCP declarations are
read from files, so no MCP server is started and no session is created. Servers
that exist only as claude.ai connectors have no local declaration; MCP results
are therefore reported as incomplete.
"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import time

MAX_FILE_BYTES = 2 * 1024 * 1024


def _read_json(path):
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return None
        return json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError, UnicodeError):
        return None


def _frontmatter_name(skill_file):
    try:
        text = skill_file.read_text(encoding='utf-8-sig')[:4096]
    except (OSError, UnicodeError):
        return None
    if not text.startswith('---'):
        return None
    for line in text.splitlines()[1:]:
        if line.strip() == '---':
            break
        key, _, value = line.partition(':')
        if key.strip() == 'name' and value.strip():
            return value.strip().strip('\'"')
    return None


def _skills_in(directory):
    try:
        entries = sorted(directory.iterdir())
    except OSError:
        return
    for entry in entries:
        skill_file = entry / 'SKILL.md'
        if skill_file.is_file():
            yield _frontmatter_name(skill_file) or entry.name, skill_file


def _mcp_names(document):
    servers = document.get('mcpServers') if isinstance(document, dict) else None
    return sorted(servers) if isinstance(servers, dict) else []


def _plugin_list(timeout, environment):
    executable = os.environ.get('CLAUDE_BIN', 'claude')
    command = [shutil.which(executable) or executable, 'plugin', 'list', '--json']
    completed = subprocess.run(command, capture_output=True, text=True, encoding='utf-8',
                               timeout=timeout, env=environment, check=False)
    if completed.returncode != 0:
        raise RuntimeError('claude plugin list failed')
    value = json.loads(completed.stdout)
    if not isinstance(value, list):
        raise ValueError('claude plugin list returned an unexpected shape')
    return value


def collect_inventory(cwd, *, codex_home=None, timeout=20.0, kinds=None, mcp_plugins=None):
    """Signature matches the Codex inventory; ``codex_home`` is the Claude config dir."""
    result = {'items': [], 'complete': {'plugin': False, 'skill': False, 'mcp': False},
              'diagnostics': [], 'watchPaths': []}
    requested = {'plugin', 'skill', 'mcp'} if kinds is None else set(kinds)
    if requested - {'plugin', 'skill', 'mcp'}:
        raise ValueError('kinds must contain only plugin, skill, or mcp')
    if not requested:
        return result
    cwd = Path(cwd).resolve()
    home = Path(codex_home).resolve() if codex_home else Path.home() / '.claude'
    environment = os.environ.copy()
    environment['CLAUDE_CONFIG_DIR'] = str(home)
    deadline = time.monotonic() + timeout

    def diagnostic(code, message, kind=None, **fields):
        item = {'code': code, 'message': message, **fields}
        if kind:
            item['kind'] = kind
        result['diagnostics'].append(item)

    plugins = []
    try:
        plugins = _plugin_list(max(deadline - time.monotonic(), 1.0), environment)
        result['complete']['plugin'] = True
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        diagnostic('claude_plugin_list_failed', f'Claude plugin metadata is unavailable: {type(error).__name__}.', 'plugin')

    if 'plugin' in requested:
        for entry in plugins:
            if isinstance(entry, dict) and isinstance(entry.get('id'), str):
                identity = entry['id']
                enabled = entry.get('enabled') if isinstance(entry.get('enabled'), bool) else None
                result['items'].append({'kind': 'plugin', 'name': identity.split('@', 1)[0], 'id': identity,
                                        'plugin': identity, 'enabled': enabled})

    def plugin_roots():
        for entry in plugins:
            if isinstance(entry, dict) and isinstance(entry.get('id'), str) and isinstance(entry.get('installPath'), str):
                enabled = entry.get('enabled') if isinstance(entry.get('enabled'), bool) else None
                yield entry['id'], Path(entry['installPath']), enabled

    if 'skill' in requested:
        scan = [(None, home / 'skills', True)]
        for parent in [cwd, *cwd.parents]:
            scan.append((None, parent / '.claude' / 'skills', True))
        for identity, root, enabled in plugin_roots():
            scan.append((identity, root / 'skills', enabled))
        for identity, directory, enabled in scan:
            result['watchPaths'].append(str(directory))
            for name, path in _skills_in(directory):
                prefix = identity.split('@', 1)[0] + ':' if identity else ''
                result['items'].append({'kind': 'skill', 'name': name, 'qualifiedName': prefix + name,
                                        'id': 'skill:' + (identity or '') + ':' + str(path),
                                        'plugin': identity, 'path': str(path), 'enabled': enabled})
                result['watchPaths'].append(str(path))
        result['complete']['skill'] = result['complete']['plugin']

    if 'mcp' in requested:
        user_config = home.parent / '.claude.json' if home == Path.home() / '.claude' else home / '.claude.json'
        document = _read_json(user_config)
        names = {name: None for name in _mcp_names(document)}
        projects = document.get('projects') if isinstance(document, dict) else None
        if isinstance(projects, dict):
            for key, value in projects.items():
                try:
                    applies = Path(key).resolve() in (cwd, *cwd.parents)
                except (OSError, ValueError):
                    applies = False
                if applies:
                    names.update({name: None for name in _mcp_names(value)})
        result['watchPaths'].append(str(user_config))
        for parent in [cwd, *cwd.parents]:
            project_file = parent / '.mcp.json'
            result['watchPaths'].append(str(project_file))
            names.update({name: None for name in _mcp_names(_read_json(project_file))})
        for name in sorted(names):
            result['items'].append({'kind': 'mcp', 'name': name, 'id': 'mcp:' + name, 'enabled': None, 'plugin': None})
        for identity, root, enabled in plugin_roots():
            if mcp_plugins is not None and mcp_plugins and identity not in mcp_plugins:
                continue
            for name in _mcp_names(_read_json(root / '.mcp.json')):
                result['items'].append({'kind': 'mcp', 'name': name, 'id': 'mcp:' + identity + ':' + name,
                                        'plugin': identity, 'enabled': enabled})
        diagnostic('claude_mcp_connectors_unavailable',
                   'Claude connector (claude.ai) MCP servers have no local declaration and are not inventoried.', 'mcp')

    result['watchPaths'] = sorted(set(result['watchPaths']))
    return result
