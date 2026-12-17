#!/usr/bin/env python3
"""Send optional notification/error/package events to the local wallpaper bridge."""
import argparse
import fcntl
import json
import os
import tempfile
from pathlib import Path
from telemetry import EVENT_FILE

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('event', choices=['notification', 'error', 'network-error', 'disk-error', 'critical-error', 'update', 'clear-update'])
parser.add_argument('value', nargs='?', type=float, help='update progress, from 0 to 100')
args = parser.parse_args()
if args.event == 'update' and (args.value is None or not 0 <= args.value <= 100):
    parser.error('update requires a value from 0 to 100')
if args.event != 'update' and args.value is not None:
    parser.error('only update takes a value')
EVENT_FILE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
with (EVENT_FILE.parent / 'lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        state = json.loads(EVENT_FILE.read_text())
    except (OSError, ValueError):
        state = {}
    if args.event == 'notification':
        state['notice'] = int(state.get('notice', 0)) + 1
    elif args.event == 'error':
        state['error'] = int(state.get('error', 0)) + 1
    elif args.event == 'critical-error':
        state['critical'] = int(state.get('critical', 0)) + 1
    elif args.event in ('network-error', 'disk-error'):
        key = 'netError' if args.event == 'network-error' else 'diskError'
        state[key] = int(state.get(key, 0)) + 1
    else:
        state['update'] = args.value / 100 if args.event == 'update' else None
    with tempfile.NamedTemporaryFile(mode='w', dir=EVENT_FILE.parent, delete=False) as f:
        json.dump(state, f)
        name = f.name
    os.replace(name, EVENT_FILE)
