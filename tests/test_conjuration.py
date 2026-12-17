#!/usr/bin/env python3
"""Portable policy tests: no Wayland, GPU or Nix build is implied."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
EFFECT=ROOT/'effects/conjuration'
MODULE=ROOT/'modules'

class ConjurationTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('g++'),'C++ compiler unavailable')
    def test_motion_and_edge_policy(self):
        code=r'''
#include "ConjurationPolicy.hpp"
#include <cassert>
#include <limits>
using namespace conjuration;
void check_bounds(Rect capture,Rect screen) {
    Rect full{-800,-800,capture.w+1600,capture.h+1600};
    auto b=visible_bounds(full,capture,screen);
    // The full native capture stays enclosed, including partly off-screen windows.
    assert(b.x<=0 && b.y<=0 && b.x+b.w>=capture.w && b.y+b.h>=capture.h);
    // Every visible pixel of the original effect remains inside the requested raster.
    double l=std::max(full.x,screen.x-capture.x),t=std::max(full.y,screen.y-capture.y);
    double r=std::min(full.x+full.w,screen.x+screen.w-capture.x);
    double d=std::min(full.y+full.h,screen.y+screen.h-capture.y);
    if(r>l&&d>t) assert(b.x<=l&&b.y<=t&&b.x+b.w>=r&&b.y+b.h>=d);
    assert(b.w<=full.w && b.h<=full.h);
}
int main() {
    MotionHold m;
    for (int i=0;i<600;i++) assert(m.update(1./60,true,true,i%120==0)==1);
    assert(m.update(1./60,true,false,false)==0); // release immediately removes floor
    assert(m.update(1./60,true,false,true)==.76); // tiled reflow or keyboard move
    for(int i=0;i<6;i++) assert(m.update(1./60,true,false,false)==.76);
    for(int i=0;i<4;i++) m.update(1./60,true,false,false);
    assert(m.update(0,true,false,false)==0); // finite tail, not stuck
    assert(m.update(0,false,true,true)==0); // disabled/workspace transition
    Rect a{0,0,500,500}, b{600,0,500,500}, c{0,0,700,400};
    assert(delta(a,b).x==600); assert(delta(a,c).w==200);
    assert(choose_motion(true,delta(a,b),true,delta(a,c)).x==600); // no duplicate impulse
    assert(choose_motion(false,{},true,delta(a,b)).x==600); // actual presented motion fallback
    assert(!meaningful(choose_motion(false,{},false,delta(a,b)))); // no motion signal
    assert(!meaningful(delta(a,a))); // pure focus changes are not motion
    assert(!meaningful(delta(a,{NAN,0,500,500})));
    Rect screen{0,0,1280,800};
    for(double x=-400;x<=1200;x+=20) for(double y=-300;y<=750;y+=25)
        check_bounds({x,y,500,400},screen);
    check_bounds({-1910,-90,900,740},{-1920,-100,1920,1080});
    check_bounds({3500,200,600,900},{1440,0,2560,1600});
    check_bounds({0,0,1280,800},screen);
    auto normal=grid(1600,900,320),vm=grid(1600,900,224),portrait=grid(900,1600,224);
    assert(normal.w==320 && normal.h==180);assert(vm.w==224 && vm.h==126);
    assert(portrait.w==126 && portrait.h==224);
    assert(grid(10000,1,224).h==16);assert(grid(NAN,0,999).w==320);
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/'policy.cpp';src.write_text(code);exe=src.with_suffix('')
            subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(EFFECT/'source'),str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
    def test_independent_derivation(self):
        native=(MODULE/'smoke.nix').read_text();guest=(EFFECT/'default.nix').read_text();flake=(ROOT/'flake.nix').read_text()
        self.assertIn('conjurationSrc',flake)
        self.assertIn('nixonomiconConjurationSrc',native)
        self.assertIn('patches = (old.patches or []) ++ [ ./patches/hyprimate-mapped-blur.patch ]',native)
        self.assertNotIn('eye-and-drag.patch',native)
        self.assertIn('ninjaFlags = [ "wasm-smoke-package" ]',guest)
        self.assertIn('"-DHYPRIMATE_COMPOSITORS=none"',guest)
        self.assertIn('motion-and-bounds.patch',guest)
        self.assertIn('generated-shaders/wasm-smoke/.',guest)
        patch=(EFFECT/'patches/motion-and-bounds.patch').read_text()
        for k in ('HYPRIMATE_WINDOW_RESIZE_HELD','HYPRIMATE_WINDOW_SELECTED_MOTION_ACTIVE','conjuration::choose_motion','conjuration::visible_bounds','params.motion_hold > 0'):
            self.assertIn(k,patch)
    def test_profiles(self):
        template=(MODULE/'smoke.lua').read_text()
        for mode,grid,blur in [('full',320,'true'),('compat',224,'false')]:
            path='/nix/store/test-conjuration-'+mode+'/effect.json'
            lua=template.replace('@conjuration_effect@',path).replace('@conjuration_grid@',str(grid)).replace('@conjuration_blur@',blur)
            self.assertEqual(lua.count('effect = "'+path+'"'),4)
            for params in re.findall(r'effect_parameters = \[\[(.*?)\]\]',lua):
                self.assertEqual(json.loads(params)['cfg_grid'],grid)
            self.assertIn('blur = { enabled = '+blur+' }',lua)
            if shutil.which('texlua'):
                mock='hl={config=function(c) assert(c.plugin.hyprimate.window.movement.enabled); assert(c.plugin.hyprimate.window.open.enabled); assert(c.plugin.hyprimate.window.close.enabled); assert(c.plugin.hyprimate.window.move.effect==c.plugin.hyprimate.window.resize.effect) end}\n'
                with tempfile.TemporaryDirectory() as tmp:
                    p=Path(tmp)/'test.lua';p.write_text(mock+lua)
                    subprocess.run(['texlua',str(p)],check=True)
    def test_keybindings(self):
        lua=(ROOT/'config/hyprland.lua').read_text()
        self.assertIn('hl.dsp.focus({ direction = direction })',lua)
        self.assertIn('"SUPER + SHIFT + " .. key, hl.dsp.window.move',lua)
        self.assertIn('"SUPER + ALT + " .. key, hl.dsp.window.swap',lua)
        self.assertIn('hl.on("config.reloaded"',lua)

if __name__=='__main__': unittest.main(verbosity=2)
