#!/usr/bin/env python3
"""Check the local profile and compile the added route code against a small ABI stub.

Not a replacement for a native Hyprimate build or compositor test.
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / 'modules'
PATCH = (ROOT/'effects/conjuration/patches/eye-and-drag.patch').read_text()
PROFILE = json.loads((MOD/'smoke-profile.json').read_text())
LUA = (MOD/'smoke.lua').read_text()

class SmokeProfileTests(unittest.TestCase):
    def test_selectors(self):
        self.assertEqual(set(PROFILE), {'open','close','move','resize'})
        for name, event in PROFILE.items():
            self.assertEqual(event['effect'], '@conjuration_effect@')
            self.assertGreater(event['effect_duration'], 0)
            self.assertFalse(event['effect_parameters']['cfg_eye'])
            self.assertEqual(event['effect_parameters']['direction'], 2 if name in ('open','close') else 0)
        self.assertIn('movement = { enabled = true, workspace_movement = false }', LUA)
        self.assertIn('during_workspace_switch = false', LUA)

    def test_parameters_and_lua(self):
        bounds = {'cfg_density':(.25,2),'cfg_variation':(0,1),'cfg_strength':(0,1.5),
                  'cfg_turbulence':(0,1),'cfg_trail':(0,1),'cfg_drag_follow':(0,1),
                  'cfg_trail_length':(0,2400),'cfg_trail_lifetime':(0,4000),
                  'cfg_trail_thickness':(.25,2.5),'cfg_reform':(.15,1.5),
                  'cfg_settle_speed':(.1,2),'cfg_mass':(.15,1),'cfg_roundness':(0,1),
                  'cfg_transit_turbulence':(0,1),'cfg_drag_hold':(0,1),'direction':(-1,4),'cfg_grid':(128,320)}
        matches = re.findall(r'effect_parameters = \[\[(.*?)\]\]', LUA)
        self.assertEqual([json.loads(m.replace("@conjuration_grid@", "320")) for m in matches],
                         [v['effect_parameters'] for v in PROFILE.values()])
        for event in PROFILE.values():
            for k,v in event['effect_parameters'].items():
                if k == 'cfg_eye': self.assertIs(type(v), bool)
                else:
                    low, high = bounds[k]
                    self.assertLessEqual(low, v); self.assertLessEqual(v, high)
        self.assertIn("'cfg_eye': {'type':'bool','default':False}",PATCH)
        module = (MOD/'smoke.nix').read_text()
        for name in ['../effects/conjuration','hyprimate-mapped-blur.patch','smoke.lua']:
            self.assertIn(name,module)

    @unittest.skipUnless(shutil.which('g++'), 'C++ compiler unavailable')
    def test_route_geometry_cpp(self):
        added = '\n'.join(l[1:] for l in PATCH.splitlines() if l.startswith('+') and not l.startswith('+++'))
        start = added.index('    if (cfg.eye) {')
        end = added.index('    }', added.index('// Bad geometry:', start)) + len('    }')
        route = added[start:end] + '\n'
        # Compile the actual new route branch, not a separately reimplemented formula.
        source = r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <limits>
struct Vec2 { double x=0,y=0; };
struct Box { double x,y,w,h; };
struct SmokeRoute { bool edge=false; Vec2 direction; double reach=0; bool eye=false; };
struct HyprimateWindowObservationV1 { int event; double screen[4],rest_capture[4],capture[4]; };
constexpr int HYPRIMATE_OPEN=0, HYPRIMATE_CLOSE=1;
Box box(const double (&v)[4]) {return {v[0],v[1],v[2],v[3]};}
struct { bool eye=true; } cfg;
SmokeRoute edge_route(const HyprimateWindowObservationV1 &o) {
''' + route + r'''
    return {};
}
void check(HyprimateWindowObservationV1 o) {
    const auto r=edge_route(o); assert(r.eye && r.edge);
    const auto c=box(o.event==HYPRIMATE_OPEN ? o.rest_capture:o.capture);
    const auto s=box(o.screen);
    assert(std::abs(c.x+c.w*.5+r.direction.x*r.reach-(s.x+s.w*.5))<1e-8);
    assert(std::abs(c.y+c.h*.5+r.direction.y*r.reach-(s.y+s.h*.5-36.0*std::min(s.w/1440.0,s.h/900.0)))<1e-8);
    assert(std::abs(std::hypot(r.direction.x,r.direction.y)-1.0)<1e-8);
}
int main() {
    check({HYPRIMATE_OPEN,{0,0,1440,900},{80,80,600,700},{500,500,40,40}});
    check({HYPRIMATE_CLOSE,{0,0,1440,900},{80,80,600,700},{800,80,560,700}});
    check({HYPRIMATE_OPEN,{-1920,-100,1920,1080},{-1800,0,600,800},{0,0,1,1}});
    check({HYPRIMATE_CLOSE,{1440,100,2560,1600},{0,0,1,1},{3500,400,400,600}});
    assert(!edge_route({HYPRIMATE_OPEN,{0,0,0,900},{80,80,600,700},{0,0,1,1}}).eye);
    assert(!edge_route({HYPRIMATE_OPEN,{0,0,1440,900},{80,80,-1,700},{0,0,1,1}}).eye);
    assert(!edge_route({HYPRIMATE_OPEN,{0,0,1440,900},{NAN,80,600,700},{0,0,1,1}}).eye);
    assert(!edge_route({HYPRIMATE_OPEN,{0,0,1440,900},{-9000,80,600,700},{0,0,1,1}}).eye);
    check({HYPRIMATE_OPEN,{0,0,1440,900},{420,214,600,400},{0,0,1,1}}); // exact eye centre
    check({HYPRIMATE_CLOSE,{0,0,3440,1440},{0,0,1,1},{100,200,600,800}}); // ultrawide
    check({HYPRIMATE_OPEN,{0,0,900,1440},{20,200,600,400},{0,0,1,1}}); // portrait
    cfg.eye=false;
    assert(!edge_route({HYPRIMATE_OPEN,{0,0,1440,900},{80,80,600,700},{0,0,1,1}}).eye);
}
'''
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'route.cpp'; p.write_text(source)
            exe=Path(d)/'route'
            subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror',str(p),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)

if __name__ == '__main__': unittest.main(verbosity=2)
