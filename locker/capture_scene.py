#!/usr/bin/env python3
"""Best-effort pre-lock scene. No titles or contents in the layout metadata.
Screenshots are optional, private runtime files; never displayed before PAM success.
All subprocesses share a short deadline. Failure must not stop locking.
"""
import concurrent.futures
import json
import os
import subprocess
import sys
import time
from pathlib import Path
# In the packaged locker the same small helper is copied alongside this file.
try:
    from transition import frame_path, state_path, plate_path
except ImportError:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"wallpaper"))
    from transition import frame_path, state_path, plate_path


def scene_layout(monitors, clients):
    scenes = {}
    for m in monitors:
        name = m.get('name')
        if not isinstance(name, str) or not name or m.get('disabled') or not m.get('dpmsStatus', True):
            continue
        scale = max(.01, float(m.get('scale', 1)))
        w, h = m['width']/scale, m['height']/scale
        if int(m.get('transform', 0)) % 2:
            w, h = h, w
        if w <= 0 or h <= 0:
            continue
        x, y = m['x'], m['y']
        active = m.get('activeWorkspace', {}).get('id')
        special = m.get('specialWorkspace', {}).get('id', 0)
        rects = []
        for c in clients:
            if not c.get('mapped', True) or c.get('hidden') or c.get('monitor') != m['id']:
                continue
            ws = c.get('workspace', {}).get('id')
            if not (ws == active or (special and ws == special) or c.get('pinned')):
                continue
            a, b = c.get('at', (0, 0)); cw, ch = c.get('size', (0, 0))
            l, t, r, d = max(x,a), max(y,b), min(x+w,a+cw), min(y+h,b+ch)
            if r > l and d > t:
                rects.append({'x':(l-x)/w, 'y':(t-y)/h, 'w':(r-l)/w, 'h':(d-t)/h})
        scenes[name] = {'rects':rects[:32], 'snapshot':'','wallpaper':'','plate':'','visual':{}}
    return scenes


def run(cmd, deadline, **kwargs):
    return subprocess.run(cmd, timeout=max(.01, deadline-time.monotonic()), check=True, **kwargs)


def capture(directory, screenshots=True, budget=.85):
    start = time.monotonic()
    deadline = start+budget
    def query(kind):
        try:
            return json.loads(run(['hyprctl','-j',kind], deadline, capture_output=True, text=True).stdout)
        except (OSError, ValueError, subprocess.SubprocessError):
            return []
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        a,b = pool.submit(query,'monitors'),pool.submit(query,'clients')
        scenes = scene_layout(a.result(), b.result())
    # Wait briefly for the native host to acknowledge its exact frozen frame.
    # Never hold up locking indefinitely, even if the wallpaper is missing.
    until=min(deadline-.24,time.monotonic()+.56)
    while scenes and time.monotonic()<until and not all(frame_path(directory,name).is_file() for name in scenes):
        time.sleep(.015)
    for name,scene in scenes.items():
        p=frame_path(directory,name)
        if p.is_file():
            scene['wallpaper']=p.as_uri()
            plate=plate_path(directory,name)
            if plate.is_file(): scene['plate']=plate.as_uri()
            try: scene['visual']=json.loads(state_path(directory,name).read_text())
            except (OSError,ValueError): pass
    if screenshots:
        def shot(item):
            i,(name,scene) = item
            p = directory / f'output-{i}.png'
            try:
                run(['grim','-l','0','-o',name,str(p)], deadline, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if p.stat().st_size > 0:
                    p.chmod(0o600)
                    scene['snapshot'] = p.as_uri()
            except (OSError,subprocess.SubprocessError):
                p.unlink(missing_ok=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(shot, enumerate(list(scenes.items())[:8])))
    for name,scene in scenes.items():
        print('Nixonomicon: %s: frame=%s plate=%s snapshot=%s windows=%d' % (name,bool(scene['wallpaper']),bool(scene['plate']),bool(scene['snapshot']),len(scene['rects'])),file=sys.stderr)
    print('Nixonomicon: capture completed in %d ms' % ((time.monotonic()-start)*1000),file=sys.stderr)
    print('Nixonomicon: frozen wallpaper frames %d/%d; desktop snapshots %d/%d; continuity plates %d/%d' % (sum(bool(s['wallpaper']) for s in scenes.values()),len(scenes),sum(bool(s['snapshot']) for s in scenes.values()),len(scenes),sum(bool(s['plate']) for s in scenes.values()),len(scenes)), file=sys.stderr)
    return scenes

if __name__ == '__main__':
    try:
        print(json.dumps(capture(Path(sys.argv[1]).resolve(), sys.argv[2] == '1'), separators=(',',':')))
    except Exception:
        print('{}')
