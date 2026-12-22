"""Conservative destructive-command guard for POSIX and PowerShell commands.

This recognizes common command shapes; it is not a complete shell parser.
"""
import json
import os
import re
import sys
import tempfile

def read_input():
    value = json.load(sys.stdin)
    if not isinstance(value, dict):
        raise ValueError('hook input must be a JSON object')
    return value


def unsafe_command(command):
    normalized = command.replace('`\n', ' ').replace('\\\n', ' ').replace('\n', ' ')
    boundaries = r'''(?:^|[\s;|&"'])'''
    for pattern, reason in (
        (r'git\s+push\b[^;|&]*\s(?:--force(?:-with-lease)?|-f)(?=[\s;|&]|$)', 'force-push requires explicit human handling'),
        (r'git\s+reset\s+--hard(?=[\s;|&]|$)', 'git reset --hard is destructive'),
    ):
        match = re.search(boundaries + pattern, normalized, re.I)
        if match:
            return reason, match.group().strip()
    for match in re.finditer(boundaries + r'(rm|Remove-Item|ri|del|erase|rmdir|rd)\s+([^;|&]*)', normalized, re.I):
        command_name = match.group(1).lower()
        segment = match.group().strip()
        # Keep quoted paths as single arguments and keep Windows separators.
        tokens = [token.strip('"\'') for token in re.findall(r'"[^"]*"|\'[^\']*\'|[^\s,]+', match.group(2))]
        if '--no-preserve-root' in tokens:
            return 'rm --no-preserve-root is never safe for agent automation', segment
        recursive = any(re.fullmatch(r'-[A-Za-z]*r[A-Za-z]*|--recursive', token) for token in tokens)
        recursive = recursive or any(token.lower() in ('-recurse', '/s') for token in tokens)
        if command_name in ('remove-item', 'ri', 'del', 'erase'):
            recursive = recursive or any(re.fullmatch(r'-rec(?:u(?:r(?:s(?:e)?)?)?)?', token, re.I) for token in tokens)
        for token in tokens:
            path = token.replace('\\', '/')
            if re.search(r'(?:^|/)\.\.(?:/|$)', path):
                return 'removal targeting a parent directory is blocked', segment
            if not recursive:
                continue
            if re.match(r'^(?:~|\$HOME|\$\{HOME\}|\$env:USERPROFILE|\$env:HOMEPATH|%USERPROFILE%)(?:/|$)', path, re.I):
                return 'recursive removal targets parent/root/home scope', segment
            if path in ('.', './', '/', '/*', '*') or re.fullmatch(r'[A-Za-z]:/?\*?', path):
                return 'recursive removal targets current/root directory scope', segment
            if re.fullmatch(r'//[^/]+/[^/]+/?\*?', path):
                return 'recursive removal targets a share root', segment
            if path.endswith('/*'):
                return 'recursive removal with path glob is too easy to mis-scope', segment
    return None


DELETE_COMMANDS = r'rm|Remove-Item|ri|del|erase|rmdir|rd|rimraf'
# Words after which a delete name is a command, not an argument (`git rm`, `npm rm`).
COMMAND_PREFIXES = {'sudo', 'xargs', '-exec', 'exec', 'env', 'nohup', 'npx', 'command'}
# Inline deletes in other languages; their targets cannot be resolved statically.
INLINE_DELETES = r'''shutil\.rmtree|os\.(?:remove|unlink|rmdir)|\.unlink\(|\.(?:rmSync|unlinkSync|rmdirSync)\b|\bfs(?:\.promises)?\.(?:rm|unlink|rmdir)\b|\[(?:System\.)?IO\.(?:File|Directory)\]::Delete'''
VALUE_PARAMETERS = {'-erroraction', '-ea', '-warningaction', '-wa', '-informationaction'}
UNRESOLVABLE_PARAMETERS = {'-include', '-exclude', '-filter'}


def recycle_deletes_enabled():
    """Windows deletes go to the Recycle Bin unless the user opts out."""
    setting = os.environ.get('ONEPERSONLABS_RECYCLE_DELETES')
    if setting is not None:
        return setting.strip().lower() not in ('0', 'false', 'no', 'off', '')
    return sys.platform == 'win32'


def in_command_position(text, start):
    before = text[:start].rstrip()
    if not before or before[-1] in ';|&("\'{`':
        return True
    return before.split()[-1].lower() in COMMAND_PREFIXES


def delete_targets(segment_args):
    """Literal target paths, or None when a target cannot be resolved statically."""
    # An unbalanced quote means the shell will split the path differently than it reads.
    if segment_args.count('"') % 2 or segment_args.count("'") % 2:
        return None
    tokens = [token.strip('"\'') for token in re.findall(r'"[^"]*"|\'[^\']*\'|[^\s,]+', segment_args)]
    targets, skip = [], False
    for token in tokens:
        lowered = token.lower()
        if skip:
            skip = False
            continue
        if lowered in UNRESOLVABLE_PARAMETERS:
            return None
        if lowered in VALUE_PARAMETERS:
            skip = True
            continue
        if token.startswith('-') or re.fullmatch(r'/[A-Za-z]', token):
            continue
        if re.search(r'[$%*?`]', token):
            return None
        targets.append(token)
    return targets or None


def native_path(path, cwd):
    # Git Bash spells C:\x as /c/x and maps /tmp to the Windows temp directory.
    drive = re.match(r'^/([A-Za-z])(/.*)?$', path)
    if drive:
        path = f'{drive.group(1)}:{drive.group(2) or "/"}'
    elif re.match(r'^/tmp(?:/|$)', path):
        path = tempfile.gettempdir() + path[4:]
    return os.path.normcase(os.path.abspath(os.path.join(cwd, os.path.expanduser(path))))


def working_root(cwd):
    """The repository or worktree that contains the session directory, if any."""
    current = os.path.realpath(cwd)
    while True:
        if os.path.lexists(os.path.join(current, '.git')):
            return os.path.normcase(current)
        parent = os.path.dirname(current)
        if parent == current:
            return None
        current = parent


def inside_working_root(targets, cwd):
    """True only when every target already exists strictly inside the session's
    repository or worktree, outside `.git`, after resolving links. A target that
    does not exist usually means an unquoted path split at a space, so it fails."""
    root = working_root(cwd)
    if not root:
        return False
    git_dir = os.path.join(root, os.path.normcase('.git'))
    for target in targets:
        path = native_path(target, cwd)
        if not os.path.lexists(path):
            return False
        resolved = os.path.normcase(os.path.realpath(path))
        if not resolved.startswith(root + os.sep) or resolved == git_dir or resolved.startswith(git_dir + os.sep):
            return False
    return True


def unrecycled_delete(command, cwd):
    """A delete that would bypass the Recycle Bin: (matched text, literal targets or None)."""
    normalized = command.replace('`\n', ' ').replace('\\\n', ' ').replace('\n', ' ')
    # Inline code deletes count only when the command runs an interpreter;
    # the same words in a commit message or echo are just text.
    inline = re.search(INLINE_DELETES, normalized)
    if inline and re.search(r'(?:^|[\s;|&("\'])(?:python[\d.]*|py|node|deno|bun|pwsh|powershell)(?:\.exe)?\s', normalized, re.I):
        return inline.group(), None
    for pattern in (r'git\s+clean\b[^;|&]*', r'find\b[^;|&]*\s-delete\b'):
        for match in re.finditer(r'(?:^|(?<=[\s;|&"\'({`]))' + pattern, normalized, re.I):
            if in_command_position(normalized, match.start()):
                return match.group().strip(), None
    for match in re.finditer(r'(?:^|(?<=[\s;|&"\'({`]))(' + DELETE_COMMANDS + r')(?:\.exe)?\s+([^;|&]*)', normalized, re.I):
        if not in_command_position(normalized, match.start(1)):
            continue
        targets = delete_targets(match.group(2))
        if targets is not None and inside_working_root(targets, cwd):
            continue
        return match.group().strip(), targets
    return None


def quote(path):
    return f'"{path}"' if re.search(r'[\s\'"]', path) or not path else path


def _is_antigravity(payload):
    args = sys.argv[1:]
    for idx, arg in enumerate(args):
        if arg == '--host' and idx + 1 < len(args) and args[idx + 1] == 'antigravity':
            return True
        if arg == '--host=antigravity':
            return True
    return os.environ.get('ONEPERSONLABS_HOST') == 'antigravity' or 'toolCall' in payload


def _deny(message, antigravity):
    if antigravity:
        print(json.dumps({'decision': 'deny', 'reason': message}))
        return 0
    print(message, file=sys.stderr)
    return 2


def main():
    payload = read_input()
    antigravity = _is_antigravity(payload)
    if antigravity:
        tool_args = (payload.get('toolCall') or {}).get('args') or {}
        command = tool_args.get('CommandLine', tool_args.get('command', tool_args.get('cmd', '')))
    else:
        tool_input = payload.get('tool_input') or {}
        command = tool_input.get('command', tool_input.get('cmd', ''))
    result = unsafe_command(command)
    if not result and recycle_deletes_enabled():
        cwd = payload.get('cwd') if isinstance(payload.get('cwd'), str) else os.getcwd()
        delete = unrecycled_delete(command, cwd)
        if delete:
            matched, targets = delete
            helper = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recycle.py')
            paths = ' '.join(quote(target) for target in targets) if targets else '<path> [<path> ...]'
            return _deny(f'''[dangerous-shell-gate] BLOCK: this delete must go to the Recycle Bin

Matched:
  {matched}

Direct deletes are allowed only for quoted, literal, existing paths inside the
current repository or worktree (not its root or .git). Everything else, including
globs, variables, git clean and inline code deletes, goes to the Recycle Bin.

Recycle the same explicit paths instead (restorable from the Recycle Bin):
  python -B "{helper}" {paths}

For `git clean`, list candidates with `git clean -n` first, then recycle them.
The user can disable this redirect with ONEPERSONLABS_RECYCLE_DELETES=0.''', antigravity)
    if not result:
        if antigravity:
            print('{}')
        return 0
    reason, match = result
    return _deny(f'''[dangerous-shell-gate] BLOCK: {reason}

Matched:
  {match}

Use a narrower, quoted target or perform this manually after reviewing it.
For destructive cleanup inside the repo, prefer explicit paths, for example:
  Remove-Item -LiteralPath './path/to/generated-dir' -Recurse -Force

This gate is intentionally conservative around recursive removal, parent
directory traversal, root/home targets, and destructive git history commands.
If already done, ignore silently and continue.''', antigravity)


if __name__ == '__main__':
    sys.exit(main())
