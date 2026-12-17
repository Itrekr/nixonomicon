#!/usr/bin/env python3
"""Local-only telemetry for the wallpaper. Standard library; no elevated privileges."""
import argparse
import json
import re
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
from visibility import watch
from ambient import phase as solar_phase
from update_activity import watch as watch_updates

EVENT_FILE = Path(os.environ.get("XDG_RUNTIME_DIR", str(Path.home() / ".cache"))) / "nixonomicon-wallpaper-events" / "state.json"

ROOT = Path(__file__).resolve().parent
STATE = {'vpn': 'unknown', 'cpu': 0.0, 'mem': 0.0, 'rx': 0.0, 'tx': 0.0, 'cores': os.cpu_count(), 'ramTotal': None, 'ramUsed': None, 'cpuPressure': None, 'memPressure': None, 'ioPressure': None, 'onAC': None, 'uptime': None, 'storageTotal': None, 'storageAvailable': None, 'battery': None, 'charging': False, 'usb': None, 'workspace': None, 'notice': 0, 'error': 0, 'update': None, 'updateActive': False, 'disk': 0.0, 'readBps': 0.0, 'writeBps': 0.0, 'critical': 0, 'io': 0.0, 'netError': 0, 'diskError': 0}
LOCK = threading.Lock()
VISIBILITY = None
VIS_LOCK = threading.Lock()

def publish_update(active):
    with LOCK:
        STATE["updateActive"] = active

def publish_visibility(data):
    global VISIBILITY
    with VIS_LOCK:
        VISIBILITY = data



def cpu_sample():
    values = list(map(int, Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
    return sum(values), values[3] + values[4], values[4]


def disk_sample():
    # Whole non-virtual block devices only. Field 13 is milliseconds doing I/O.
    try:
        out = {}
        for row in Path('/proc/diskstats').read_text().splitlines():
            v = row.split(); name = v[2]
            if name.startswith(('loop', 'ram', 'zram', 'dm-', 'md')) or not (Path('/sys/block') / name).exists():
                continue
            out[name] = (int(v[12]), int(v[5]), int(v[9]))
        return out
    except (OSError, ValueError, IndexError):
        return {}


def network_sample():
    # Exclude loopback; sums interface counters, not unique wire bytes (tunnels can double count).
    rx = tx = 0
    for line in Path('/proc/net/dev').read_text().splitlines()[2:]:
        name, fields = line.split(':', 1)
        if name.strip() == 'lo':
            continue
        v = list(map(int, fields.split()))
        rx += v[0]
        tx += v[8]
    return rx, tx


def memory_state():
    d = {k: int(v.split()[0]) for k, v in (line.split(':', 1) for line in Path('/proc/meminfo').read_text().splitlines())}
    total = d['MemTotal'] * 1024
    used = max(0, min(total, total - d['MemAvailable'] * 1024))
    return {'mem': 100 * used / total, 'ramTotal': total, 'ramUsed': used}


def storage_state(path):
    # statvfs f_bavail excludes blocks reserved for privileged users.
    try:
        v = os.statvfs(path)
        size = v.f_frsize or v.f_bsize
        return {'storageTotal': v.f_blocks * size,
                'storageAvailable': max(0, v.f_bavail * size)}
    except OSError:
        return {'storageTotal': None, 'storageAvailable': None}


def pressure_state():
    result = {}
    for resource, key, kind in [('cpu', 'cpuPressure', 'some'), ('memory', 'memPressure', 'full'), ('io', 'ioPressure', 'full')]:
        result[key] = None
        try:
            row = next(r for r in Path('/proc/pressure', resource).read_text().splitlines() if r.startswith(kind + ' '))
            result[key] = float(dict(v.split('=') for v in row.split()[1:])['avg10'])
        except (OSError, ValueError, KeyError, StopIteration):
            pass
    return result


def ac_state():
    values = []
    for p in Path('/sys/class/power_supply').glob('*'):
        try:
            if (p / 'type').read_text().strip() != 'Battery' and (p / 'online').is_file():
                values.append((p / 'online').read_text().strip() == '1')
        except OSError:
            continue
    return any(values) if values else None


def vpn_status():
    try:
        result = subprocess.run(['mullvad', 'status'], capture_output=True, text=True, timeout=1.5, check=True, env={**os.environ, 'LC_ALL': 'C'})
        first = result.stdout.strip().splitlines()[0]
        if re.match(r'^\s*(?:Tunnel status:\s*)?Connected\b', first, re.I):
            return 'connected'
        if re.match(r'^\s*(?:Tunnel status:\s*)?Disconnected\b', first, re.I):
            return 'disconnected'
    except (OSError, subprocess.SubprocessError, IndexError):
        pass
    return 'unknown'


def battery_state():
    values, charging = [], False
    try:
        for p in Path('/sys/class/power_supply').glob('*'):
            if (p / 'type').read_text().strip() != 'Battery':
                continue
            if (p / 'present').exists() and (p / 'present').read_text().strip() == '0':
                continue
            cap = float((p / 'capacity').read_text())
            values.append(max(0, min(100, cap)))
            charging |= (p / 'status').read_text().strip() == 'Charging'
    except (OSError, ValueError):
        pass
    return {'battery': sum(values) / len(values) if values else None, 'charging': charging}


def usb_count():
    try:
        root = Path('/sys/bus/usb/devices')
        if not root.is_dir():
            return None
        # USB device nodes, excluding host/root/external hubs. Internal devices may count.
        return sum(1 for p in root.iterdir() if (p / 'idVendor').exists() and (p / 'bDeviceClass').read_text().strip() != '09')
    except OSError:
        return None


def workspace_id():
    if not os.environ.get('HYPRLAND_INSTANCE_SIGNATURE'):
        return None
    try:
        r = subprocess.run(['hyprctl', 'activeworkspace', '-j'], capture_output=True, text=True, timeout=.5, check=True)
        n = json.loads(r.stdout).get('id')
        return n if isinstance(n, int) else None
    except (OSError, subprocess.SubprocessError, ValueError, AttributeError):
        return None


def event_state():
    try:
        d = json.loads(EVENT_FILE.read_text())
        result = {k: max(0, int(d.get(k, 0))) for k in ('notice', 'error', 'netError', 'diskError', 'critical')}
        progress = d.get('update')
        result['update'] = max(0., min(1., float(progress))) if progress is not None else None
        return result
    except (OSError, ValueError, TypeError, AttributeError):
        return {'notice': 0, 'error': 0, 'netError': 0, 'diskError': 0, 'critical': 0, 'update': None}


def collector(storage_path):
    last_cpu = cpu_sample()
    last_net = network_sample()
    last_disk = disk_sample()
    last_time = time.monotonic()
    last_vpn = 0
    while True:
        time.sleep(1)
        try:
            now = time.monotonic()
            cpu = cpu_sample(); net = network_sample(); disks = disk_sample()
            total, idle = cpu[0] - last_cpu[0], cpu[1] - last_cpu[1]
            usage = min(100, max(0, 100 * (1 - idle / total))) if total > 0 else 0
            dt = max(0.001, now - last_time)
            update = {'cpu': round(usage, 2), 'rx': max(0, (net[0]-last_net[0])/dt), 'tx': max(0, (net[1]-last_net[1])/dt), 'uptime': float(Path('/proc/uptime').read_text().split()[0])}
            update['io'] = max(0, min(100, 100*(cpu[2]-last_cpu[2])/total)) if total > 0 else 0
            update['disk'] = max(0, min(100, max((disks[k][0]-last_disk[k][0])/(dt*10) for k in disks.keys() & last_disk.keys()))) if disks.keys() & last_disk.keys() else 0
            for field, index in [('readBps', 1), ('writeBps', 2)]:
                update[field] = sum(max(0, disks[k][index]-last_disk[k][index])*512/dt for k in disks.keys() & last_disk.keys())
            last_cpu, last_net, last_disk, last_time = cpu, net, disks, now
            update.update(memory_state())
            update.update(storage_state(storage_path))
            update.update(pressure_state())
            update.update(battery_state(), onAC=ac_state())
            update.update(usb=usb_count(), workspace=workspace_id())
            update.update(event_state())
            update["solarPhase"] = solar_phase()
            if now - last_vpn >= 2:
                update['vpn'] = vpn_status()
                last_vpn = now
            with LOCK:
                STATE.update(update)
        except (OSError, ValueError, KeyError):
            with LOCK:
                STATE['vpn'] = 'unknown'


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Reject foreign Host headers (including DNS-rebinding attempts).
        allowed = {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}
        if self.headers.get('Host') not in allowed:
            self.send_error(403); return
        route = self.path.split('?', 1)[0]
        if route == '/api/visibility':
            with VIS_LOCK:
                data = json.dumps({'outputs': VISIBILITY, 'locked': bool(os.environ.get('XDG_RUNTIME_DIR') and (Path(os.environ['XDG_RUNTIME_DIR']) / 'nixonomicon-locked').exists())}).encode()
            content_type = 'application/json'
        elif route == '/api/state':
            with LOCK:
                data = json.dumps(STATE).encode()
            content_type = 'application/json'
        elif route in ('/', '/index.html'):
            data = (ROOT / 'index.html').read_bytes(); content_type = 'text/html; charset=utf-8'
        else:
            self.send_error(404); return
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers(); self.wfile.write(data)

    def log_message(self, *_):
        pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--storage-path', default=str(Path.home()), help='Filesystem to measure (default: home directory)')
    parser.add_argument('--ignore-window-class', action='append', default=[], help='Exclude a wallpaper host window class (repeatable); layer-shell hosts need no exclusion')
    args = parser.parse_args()
    threading.Thread(target=watch, args=(publish_visibility, args.ignore_window_class), daemon=True).start()
    threading.Thread(target=watch_updates, args=(publish_update,), daemon=True).start()
    threading.Thread(target=collector, args=(args.storage_path,), daemon=True).start()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    print(f'Wallpaper: http://127.0.0.1:{args.port}/', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
