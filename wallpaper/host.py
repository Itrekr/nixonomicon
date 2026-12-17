#!/usr/bin/env python3
"""GTK/WebKit background layer; no normal window, keyboard focus or remote navigation."""
import argparse
import json
import subprocess
import signal
import time
import os
from pathlib import Path
from transition import active_scene, save_visual_state, plate_path
from urllib.parse import urlencode
import gi
gi.require_version('Gtk','3.0')
gi.require_version('GtkLayerShell','0.1')
gi.require_version('WebKit2','4.1')
from gi.repository import Gtk, Gdk, GtkLayerShell as Layer, WebKit2, GLib
import cairo

p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=18765); p.add_argument('--theme',choices=['auto','light','dark','system','dawn','day','dusk','night'],default='auto'); p.add_argument('--fps',type=int); p.add_argument('--transparent',action='store_true'); a=p.parse_args()
if not Layer.is_supported(): raise SystemExit('A Wayland compositor with layer-shell is required')
display=Gdk.Display.get_default(); windows=[]; views=[]; pending=0
runtime=Path(os.environ["XDG_RUNTIME_DIR"])
base=f'http://127.0.0.1:{a.port}/'

def outputs():
    try: return json.loads(subprocess.check_output(['hyprctl','-j','monitors'],timeout=1,text=True))
    except (OSError,ValueError,subprocess.SubprocessError): return []

def name_for(m, outs):
    r=m.get_geometry()
    matches=[o['name'] for o in outs if abs(o['x']-r.x)<3 and abs(o['y']-r.y)<3]
    return matches[0] if len(matches)==1 else outs[0]['name'] if len(outs)==1 and display.get_n_monitors()==1 else None

def build():
    global pending
    pending=0
    for w in windows: w.destroy()
    windows.clear(); views.clear(); outs=outputs()
    for i in range(display.get_n_monitors()):
        mon=display.get_monitor(i); name=name_for(mon,outs)
        q={'theme':a.theme,'embedded':'1'}
        if name: q['monitor']=name
        if a.fps: q['fps']=a.fps
        if a.transparent: q['transparent']='1'
        uri=base+'?'+urlencode(q)
        w=Gtk.Window(type=Gtk.WindowType.TOPLEVEL); w.set_decorated(False); w.set_accept_focus(False)
        Layer.init_for_window(w); Layer.set_namespace(w,'nixonomicon-wallpaper'); Layer.set_layer(w,Layer.Layer.BACKGROUND); Layer.set_monitor(w,mon)
        for edge in (Layer.Edge.TOP,Layer.Edge.BOTTOM,Layer.Edge.LEFT,Layer.Edge.RIGHT): Layer.set_anchor(w,edge,True)
        Layer.set_exclusive_zone(w,-1); Layer.set_keyboard_mode(w,Layer.KeyboardMode.NONE)
        view=WebKit2.WebView.new(); view.get_settings().set_enable_developer_extras(False)
        def policy(_view, decision, kind, allowed=uri):
            if kind==WebKit2.PolicyDecisionType.NEW_WINDOW_ACTION:
                decision.ignore(); return True
            if kind==WebKit2.PolicyDecisionType.NAVIGATION_ACTION and decision.get_navigation_action().get_request().get_uri()!=allowed:
                decision.ignore(); return True
            return False
        view.connect('decide-policy',policy); view.connect('context-menu',lambda *args: True)
        view.connect('web-process-terminated',lambda *args: Gtk.main_quit())
        w.add(view); w.connect('realize',lambda win: win.get_window().input_shape_combine_region(cairo.Region(),0,0)); w.show_all(); view.load_uri(uri); windows.append(w); views.append({"view":view,"name":name,"token":None,"busy":False,"retry":0})
    return False

def changed(*_):
    global pending
    if pending: GLib.source_remove(pending)
    pending=GLib.timeout_add(450,build)
for sig in ('monitor-added','monitor-removed'): display.connect(sig,changed)
GLib.unix_signal_add(GLib.PRIORITY_DEFAULT,signal.SIGTERM,lambda: (Gtk.main_quit(),False)[1])
def sync_transition():
    directory=active_scene(runtime)
    token=directory.name if directory else ''
    for entry in list(views):
        if entry['busy'] or not entry['name'] or not entry['view'].get_uri(): continue
        if entry['token']==token: continue
        entry['busy']=True
        started=time.monotonic()
        script='typeof window.nixonomiconTransition === "function" ? window.nixonomiconTransition('+json.dumps(token)+') : null'
        def complete(view, result, _data=None, e=entry, d=directory, t=token, begun=started):
            e['busy']=False
            try:
                value=view.evaluate_javascript_finish(result)
                if value.is_null() or value.is_undefined(): return
                if t:
                    ok=save_visual_state(runtime,d,e['name'],value.to_string())
                    plate=ok and plate_path(d,e['name']).is_file()
                    print(f'Nixonomicon: handoff {e["name"]}: exact frame={ok}, plate={plate}, {round((time.monotonic()-begun)*1000)} ms',flush=True)
                e['token']=t
            except (GLib.Error,ValueError,AttributeError) as error:
                if t and e.get("warned") != t:
                    e["warned"]=t
                    print(f"Nixonomicon: handoff evaluation failed: {error}",flush=True)
        try:
            entry['view'].evaluate_javascript(script,-1,None,None,None,complete,None)
        except (AttributeError,TypeError,GLib.Error):
            entry['busy']=False
    return True
GLib.timeout_add(60,sync_transition)
build(); Gtk.main()
