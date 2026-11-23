"""Send files and directories to the Windows Recycle Bin instead of deleting them.

The dangerous-shell gate redirects agent deletes here, so a mistaken delete can
be restored from the Recycle Bin. Usage:

    python -B recycle.py PATH [PATH ...]

Each PATH is resolved against the current directory. Missing paths are
reported and skipped; everything else is moved in one shell operation.
"""
import ctypes
import os
import sys
from ctypes import wintypes

FO_DELETE = 0x0003
FOF_SILENT = 0x0004
FOF_NOCONFIRMATION = 0x0010
FOF_ALLOWUNDO = 0x0040
FOF_NOERRORUI = 0x0400
# Items the Recycle Bin cannot hold (too large, or on a drive without a bin)
# would otherwise be deleted permanently without warning. This flag makes the
# shell ask first, so nothing is silently destroyed.
FOF_WANTNUKEWARNING = 0x4000


class SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [
        ('hwnd', wintypes.HWND),
        ('wFunc', wintypes.UINT),
        ('pFrom', wintypes.LPCWSTR),
        ('pTo', wintypes.LPCWSTR),
        ('fFlags', ctypes.c_ushort),
        ('fAnyOperationsAborted', wintypes.BOOL),
        ('hNameMappings', ctypes.c_void_p),
        ('lpszProgressTitle', wintypes.LPCWSTR),
    ]


def refuse_reason(path):
    """Scopes that are never sent anywhere, even to the Recycle Bin."""
    drive, rest = os.path.splitdrive(path)
    if path.startswith('\\\\') or drive.startswith('\\\\'):
        return 'network paths have no Recycle Bin and would be deleted permanently'
    if rest.strip('\\/') == '':
        return 'refusing to recycle a drive root'
    if os.path.normcase(path) == os.path.normcase(os.path.expanduser('~')):
        return 'refusing to recycle the home directory'
    return None


def recycle(paths):
    if sys.platform != 'win32':
        raise SystemExit('recycle.py: the Recycle Bin is Windows-only. Use your desktop trash (for example `gio trash`) instead.')
    targets, missing = [], []
    for raw in paths:
        path = os.path.abspath(raw)
        if not os.path.lexists(path):
            missing.append(path)
            continue
        reason = refuse_reason(path)
        if reason:
            raise SystemExit(f'recycle.py: {reason}: {path}')
        targets.append(path)
    for path in missing:
        print(f'recycle.py: not found, skipped: {path}', file=sys.stderr)
    if not targets:
        return 1 if missing else 0
    operation = SHFILEOPSTRUCTW(
        wFunc=FO_DELETE,
        pFrom='\0'.join(targets) + '\0\0',
        fFlags=FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI | FOF_WANTNUKEWARNING,
    )
    result = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(operation))
    if result != 0 or operation.fAnyOperationsAborted:
        raise SystemExit(f'recycle.py: the shell did not recycle every item (code {result:#x}, aborted={bool(operation.fAnyOperationsAborted)}).')
    remaining = [path for path in targets if os.path.lexists(path)]
    if remaining:
        raise SystemExit(f'recycle.py: still present after recycling: {", ".join(remaining)}')
    for path in targets:
        print(f'recycled: {path}')
    return 1 if missing else 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    sys.exit(recycle(sys.argv[1:]))
