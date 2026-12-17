"""Conservative per-output window coverage estimates for Hyprland (no window titles exposed)."""
import json
import os
import select
import socket
import subprocess
import time
from pathlib import Path


def union_area(rects):
    xs = sorted({x for a, _, b, _ in rects for x in (a, b)})
    area = 0
    for a, b in zip(xs, xs[1:]):
        spans = sorted((y, z) for x, y, w, z in rects if x < b and w > a)
        end = None
        for y, z in spans:
            if end is None or y > end:
                area += (b-a)*(z-y)
                end = z
            elif z > end:
                area += (b-a)*(z-end)
                end = z
    return area


def clip(r, box):
    a,b,c,d = max(r[0],box[0]),max(r[1],box[1]),min(r[2],box[2]),min(r[3],box[3])
    return (a,b,c,d) if a<c and b<d else None


def coverage(monitors, clients, ignore_classes=()):
    result = {}
    for m in monitors:
        name = m['name']; mid = m['id']; scale = float(m.get('scale',1))
        w,h = m['width']/scale,m['height']/scale
        if int(m.get('transform',0)) % 2: w,h = h,w
        if w<=0 or h<=0: continue
        x,y = m['x'],m['y']; box = (x,y,x+w,y+h)
        active = m['activeWorkspace']['id']; special = m.get('specialWorkspace',{}).get('id',0)
        rects=[]; fullscreen=False
        for c in clients:
            if not c.get('mapped',True) or c.get('hidden',False): continue
            if c.get('class') in ignore_classes or c.get('initialClass') in ignore_classes: continue
            if c.get('monitor') != mid: continue
            ws=c.get('workspace',{}).get('id')
            if not (ws==active or (special and ws==special) or c.get('pinned',False)): continue
            a,b=c['at']; cw,ch=c['size']; fs=c.get('fullscreen',0)
            # Internal state 2 = fullscreen; 1 = maximised; 3 = both.
            if isinstance(fs,int) and not isinstance(fs,bool) and fs & 2:
                fullscreen=True; rects.append(box); continue
            # A small inset makes ordinary rounded corners/gaps count conservatively.
            inset=min(8,cw/4,ch/4)
            r=clip((a+inset,b+inset,a+cw-inset,b+ch-inset),box)
            if r: rects.append(r)
        # Weight both total coverage and the principal animated regions (seal, ocean).
        # The artwork uses a centred 1440x900 design space for the eye, and a stretched ocean.
        sc=min(w/1440,h/900); ox=x+(w-1440*sc)/2; oy=y+(h-900*sc)/2
        regions=[(box,.25),((ox+490*sc,oy+190*sc,ox+950*sc,oy+650*sc),.40),((x,y+h*.54,x+w,y+h),.35)]
        weighted=0
        for r,weight in regions:
            ar=(r[2]-r[0])*(r[3]-r[1]); weighted+=weight*union_area([v for z in rects if (v:=clip(z,r))])/ar
        result[name]={'coverage':round(min(1,max(0,weighted)),4),'screenCoverage':round(union_area(rects)/(w*h),4),'fullscreen':fullscreen,'dpms':bool(m.get('dpmsStatus',True)) and not m.get('disabled',False),'refresh':m.get('refreshRate')}
    return result


def query(cmd):
    return json.loads(subprocess.run(['hyprctl','-j',*cmd],capture_output=True,text=True,check=True,timeout=.8).stdout)


def watch(publish, ignore_classes=()):
    """Event-driven snapshots, coalesced at 200ms; periodic refresh covers missing events."""
    sig=os.environ.get('HYPRLAND_INSTANCE_SIGNATURE'); runtime=os.environ.get('XDG_RUNTIME_DIR')
    if not sig or not runtime: return
    path=Path(runtime)/'hypr'/sig/'.socket2.sock'
    interesting=('workspace','focusedmon','openwindow','closewindow','movewindow','fullscreen','changefloatingmode','monitor','activespecial','pin','configreloaded','windowtitle','dpms','moveworkspace')
    while True:
        try:
            with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as conn:
                conn.settimeout(1); conn.connect(str(path)); conn.setblocking(False)
                last=0; dirty=True; buf=b''
                while True:
                    now=time.monotonic()
                    if (dirty and now-last>=.2) or now-last>=2.0:
                        dirty=False; last=now
                        try: publish(coverage(query(['monitors','all']),query(['clients']),ignore_classes))
                        except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError): publish(None)
                    ready,_,_=select.select([conn],[],[],.2)
                    if ready:
                        data=conn.recv(65536)
                        if not data: raise OSError('Hyprland socket closed')
                        buf+=data
                        while b'\n' in buf:
                            line,buf=buf.split(b'\n',1)
                            event=line.split(b'>>',1)[0].decode(errors='replace')
                            if event.startswith(interesting): dirty=True
                        if len(buf)>65536: buf=b''
        except OSError:
            publish(None); time.sleep(3)
