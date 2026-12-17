#!/usr/bin/env python3
"""Compile the actual edited target/settling fragment and exercise held drag.
This isolates the numerical change, not the complete native/WASM solver.
"""
import pathlib, shutil, subprocess, tempfile, unittest, json, re
ROOT=pathlib.Path(__file__).resolve().parents[1]
PATCH=(ROOT/'effects/conjuration/patches/eye-and-drag.patch').read_text()
class DragTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('g++'), 'C++ compiler unavailable')
    def test_drag_floor_and_release(self):
        section=PATCH.split('diff --git a/src/window/smoke/Smoke.cpp')[1]
        code='\n'.join(l[1:] for l in section.splitlines() if l.startswith((' ','+')) and not l.startswith('+++'))
        code=code[code.index('            const double held_floor'):]
        src=r'''
#include <algorithm>
#include <cmath>
#include <cassert>
double safe_param(double v,double fallback,double lo,double hi){return std::isfinite(v)?std::clamp(v,lo,hi):fallback;}
double smoothstep(double a,double b,double v){double t=std::clamp((v-a)/(b-a),0.,1.);return t*t*(3-2*t);}
double blend(double a,double b,double t){return a+(b-a)*t;}
struct Params{double strength=1.35,drag_hold=.84;};
double tick(double m_motion_smoke,double m_motion_speed,bool pointer_drag,bool TRANSITION=false,Params params={}){
    const auto m_params=params;
    const double STEP=1./240, REFORM=.72/.85;
'''+code+r'''
    return m_motion_smoke;
}
int main(){
    double x=0;
    // Slow and stationary held drag becomes smoke without requiring a speed spike.
    for(int i=0;i<240;i++) x=tick(x,0,true);
    assert(x>.83 && x<=.84);
    // Ten seconds of alternating fast movement and pauses cannot flatten the window.
    for(int i=0;i<2400;i++) {x=tick(x,i%480<240?340:0,true);assert(x>.83);}
    auto held=x;
    x=tick(x,0,false);assert(x<held && x>held*.99);
    for(int i=0;i<2400;i++)x=tick(x,0,false);
    assert(x<.001);
    assert(tick(0,0,false)==0);
    assert(tick(0,0,true,true)==0); // transition itself is not altered by held floor
    assert(tick(0,0,true,false,{0,.84})==0); // strength zero remains disabled
    assert(tick(0,0,true,false,{1.35,0})==0); // opt out
    assert(tick(0,300,false)>0); // keyboard/layout motion retained
}
'''
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'drag.cpp'; p.write_text(src)
            exe=p.with_suffix('');subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
    def test_ownership_and_profile(self):
        self.assertIn('model.active() || held_smoke',PATCH)
        self.assertIn('pointer_drag && params.strength > 0 && params.drag_hold > 0',PATCH)
        profile=json.loads((ROOT/'modules/smoke-profile.json').read_text())
        self.assertTrue(all(v['effect_parameters']['cfg_drag_hold']==.84 for v in profile.values()))
        self.assertIn("'cfg_drag_hold':fl(0, 0, 1)",PATCH)
    def test_wallpaper_coordinates(self):
        html=(ROOT/'wallpaper/index.html').read_text()
        self.assertIn('W=1440,H=900,CX=720,CY=414',html)
        self.assertIn('Math.min(canvas.width/W,canvas.height/H)',html)
        self.assertIn('screen.y + screen.h * .5 - 36.0 * scale',PATCH)
if __name__=='__main__':unittest.main(verbosity=2)
