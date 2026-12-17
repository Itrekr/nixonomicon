#!/usr/bin/env python3
"""Read-only Nix activity discovery and short-command session markers.
No command arguments are published, no progress is fabricated, no privileged IPC.
"""
import json
import os
import re
import shlex
import sys
import tempfile
import time
from pathlib import Path

RUNTIME = Path(os.environ.get('XDG_RUNTIME_DIR', str(Path.home() / '.cache'))) / 'nixonomicon-update-activity'
REBUILD = {'switch', 'boot', 'test', 'build', 'dry-activate', 'build-vm', 'build-vm-with-bootloader'}
DIRECT = {'nix-switch', 'nix-update', 'nix-rebuild'}

def program(arg):
    name = os.path.basename(arg).lstrip('.')
    return name.removesuffix('-wrapped')

def mutates(argv):
    """Recognise actual commands, not arbitrary strings mentioning nix."""
    if not argv:
        return False
    args = list(argv)
    name = program(args.pop(0))
    if name in {'sudo', 'doas', 'command', 'exec', 'env'}:
        # Ordinary wrappers, including sudo -u USER and env VAR=value.
        while args and (args[0].startswith('-') or re.match(r'^[A-Za-z_][A-Za-z_0-9]*=', args[0])):
            flag = args.pop(0)
            if flag in {'-u', '-g', '-h', '-C', '--user', '--group', '--host', '--chdir', '-D'} and args:
                args.pop(0)
        return mutates(args)
    if name in {'bash', 'sh', 'zsh'} or re.fullmatch(r'python(?:3(?:\.\d+)?)?', name):
        # NixOS rebuild is often an interpreter plus a store script.
        if args and not args[0].startswith('-') and program(args[0]) in DIRECT | {'nixos-rebuild', 'nixos-rebuild-ng', 'home-manager', 'nix-channel', 'nix-env'}:
            return mutates(args)
        return False
    if name in DIRECT:
        return True
    if name in {'nixos-rebuild', 'nixos-rebuild-ng'}:
        return any(a in REBUILD for a in args)
    if name == 'home-manager':
        return any(a in {'switch', 'build', 'activate'} for a in args)
    if name == 'nix-channel':
        return '--update' in args
    if name == 'nix-env':
        return any(a in {'-u', '--upgrade', '-i', '--install', '-e', '--uninstall'} for a in args)
    if name != 'nix':
        return False
    # Skip known Nix global option values; never match a subcommand embedded in an expression.
    while args and args[0].startswith('-'):
        flag = args.pop(0)
        count = {'--extra-experimental-features': 1, '--experimental-features': 1,
                 '--option': 2, '--log-format': 1, '--store': 1, '--max-jobs': 1,
                 '-j': 1, '--cores': 1, '--arg': 2, '--argstr': 2}.get(flag, 0)
        del args[:count]
    return tuple(args[:2]) in {('flake', 'update'), ('flake', 'lock'), ('profile', 'upgrade'),
                              ('profile', 'install'), ('profile', 'remove'), ('profile', 'rollback')} or bool(args and args[0] == 'build')

def shell_mutates(command):
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=';&|')
        lexer.whitespace_split = True
        chunk = []
        for token in lexer:
            if token and all(c in ';&|' for c in token):
                if mutates(chunk):
                    return True
                chunk = []
            else:
                chunk.append(token)
        return mutates(chunk)
    except ValueError:
        return False

def starttime(pid, proc=Path('/proc')):
    try:
        # comm can contain spaces and parentheses; field 22 follows the last ')'.
        return (proc / str(pid) / 'stat').read_text().rsplit(')', 1)[1].split()[19]
    except (OSError, ValueError, IndexError):
        return None

def process_active(proc=Path('/proc')):
    try:
        entries = list(proc.iterdir())
    except OSError:
        return False
    for entry in entries:
        if not entry.name.isdecimal():
            continue
        try:
            argv = (entry / 'cmdline').read_bytes().decode(errors='replace').rstrip('\0').split('\0')
            if mutates(argv):
                return True
        except OSError:
            continue
    return False

def marker(pid, action, command='', directory=RUNTIME):
    if pid <= 1:
        return
    target = directory / f'{pid}.json'
    if action == 'begin' and not shell_mutates(command):
        return
    if action == 'end':
        try:
            if json.loads(target.read_text()).get('until') is not None:
                return
        except (OSError, ValueError, AttributeError):
            return
    identity = starttime(pid)
    if identity is None:
        return
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=directory, delete=False) as out:
        json.dump({'pid': pid, 'start': identity, 'until': time.monotonic() + 3 if action == 'end' else None}, out)
    os.replace(out.name, target)

def marker_active(directory=RUNTIME, proc=Path('/proc'), now=None):
    now = time.monotonic() if now is None else now
    for entry in directory.glob('*.json'):
        try:
            data = json.loads(entry.read_text())
            if data['until'] is not None:
                if now < data['until']:
                    return True
            elif data['start'] == starttime(data['pid'], proc):
                return True
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return False

class Activity:
    def __init__(self):
        self.until = 0
    def sample(self, active, now):
        if active:
            self.until = now + 3
        return active or now < self.until

def watch(publish):
    activity = Activity()
    while True:
        publish(activity.sample(marker_active() or process_active(), time.monotonic()))
        time.sleep(.5)

if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] in {'begin', 'end'}:
        marker(int(sys.argv[2]), sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else '')
    else:
        print(json.dumps({'processActive': process_active(), 'shellActive': marker_active()}))
