"""Private, per-session wallpaper handoff. No application pixels enter the web view."""
import base64
import hashlib
import json
import math
import os
import re
from pathlib import Path

TOKEN = re.compile(r'nixonomicon-scene\.[A-Za-z0-9]{8}')

def frame_path(directory, output):
    return Path(directory) / ('wallpaper-' + hashlib.sha256(output.encode()).hexdigest()[:20] + '.png')

def active_scene(runtime):
    runtime = Path(runtime)
    try:
        token = (runtime / 'nixonomicon-freeze').read_text().strip()
        if not TOKEN.fullmatch(token): return None
        directory = runtime / token
        if directory.is_symlink() or not directory.is_dir() or directory.stat().st_uid != os.getuid(): return None
        return directory
    except OSError:
        return None

def save_frame(runtime, directory, output, data):
    if active_scene(runtime) != directory or not isinstance(data,str) or not data.startswith('data:image/png;base64,') or len(data)>48*1024*1024:
        return False
    try:
        raw=base64.b64decode(data.split(',',1)[1],validate=True)
        if not raw.startswith(b'\x89PNG\r\n\x1a\n') or len(raw)<24: return False
        path=frame_path(directory,output)
        tmp=path.with_suffix('.tmp')
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'wb') as f: f.write(raw)
        os.replace(tmp,path)
        return True
    except (OSError,ValueError):
        return False


def plate_path(directory, output):
    return frame_path(directory,output).with_suffix('.plate.jpg')


def save_plate(runtime,directory,output,data):
    if active_scene(runtime)!=directory or not isinstance(data,str) or not data.startswith('data:image/jpeg;base64,') or len(data)>32*1024*1024:
        return False
    try:
        raw=base64.b64decode(data.split(',',1)[1],validate=True)
        if not raw.startswith(b'\xff\xd8') or not raw.endswith(b'\xff\xd9'): return False
        path=plate_path(directory,output); tmp=path.with_suffix('.tmp')
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'wb') as f: f.write(raw)
        os.replace(tmp,path); return True
    except (OSError,ValueError): return False


def state_path(directory, output):
    return frame_path(directory,output).with_suffix('.json')

def save_visual_state(runtime, directory, output, payload):
    """Store only finite, bounded animation coordinates, not arbitrary metadata."""
    if active_scene(runtime) != directory: return False
    try:
        obj=json.loads(payload)
        if not isinstance(obj,dict): return False
        state={}
        for key in ('phase','cpu','mem','memStorm','io','open'):
            v=obj.get(key)
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): return False
            if key=='phase' and not (0<=v<=1e9): return False
            if key!='phase' and not (0<=v<=1): return False
            state[key]=v
        for key in ('t','turn','themeBlend'):
            v=obj.get(key)
            if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) and abs(v)<=1e9:
                state[key]=max(0,min(1,v)) if key=='themeBlend' else v
        if obj.get('ambientPhase') in ('dawn','day','dusk','night'):
            state['ambientPhase']=obj['ambientPhase']
        if 'plate' in obj: save_plate(runtime,directory,output,obj['plate'])
        # Publish state first, then the image as the acknowledgement.
        path=state_path(directory,output); tmp=path.with_suffix('.json.tmp')
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'w') as f: json.dump(state,f,separators=(',',':'))
        os.replace(tmp,path)
        if not save_frame(runtime,directory,output,obj.get('png')):
            path.unlink(missing_ok=True); return False
        return True
    except (OSError,ValueError,TypeError): return False
