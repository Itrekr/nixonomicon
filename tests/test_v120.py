#!/usr/bin/env python3
"""Regression tests for the actual activation fragment and selected timing parameters.
No native compositor or WASM runtime is exercised here.
"""
import json, math, os, pathlib, subprocess, tempfile, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class ReleaseTests(unittest.TestCase):
    def test_timing(self):
        p=json.loads((ROOT/'modules/smoke-profile.json').read_text())
        self.assertEqual({k:v['effect_duration'] for k,v in p.items()}, {'open':850,'close':950,'move':380,'resize':380})
        for name,v in p.items():
            c=v['effect_parameters']
            self.assertFalse(c['cfg_eye']); self.assertEqual(c['direction'],2 if name in ('open','close') else 0)
            self.assertEqual(c['cfg_drag_hold'],.84)
            tau=c['cfg_reform']/c['cfg_settle_speed']
            self.assertLess(tau,.25)
            # Isolated exponential reform step after motion has decayed.
            self.assertLess(math.exp(-.45/tau),.051)
            self.assertEqual(c['cfg_trail_lifetime'],650)
    def test_activation_cli_and_fallback(self):
        s=(ROOT/'modules/smoke.nix').read_text()
        fragment=s[s.index('        configuration_failed() {'):s.index("      '' else ''",s.index('        configuration_failed() {'))]
        self.assertIn('hyprctl eval -- "$(cat "$lua")"',fragment)
        for scenario in ('ok','error','nonzero'):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as td:
                d=pathlib.Path(td); (d/'profile.lua').write_text('-- leading Lua comment\nhl.config({})\n'); (d/'smoke-load-pending').touch()
                script='''set -euo pipefail
                dir=$1; lua="$dir/profile.lua"; selected=compat; scenario=$2; session=test-session
                disable_live() { touch "$dir/disabled"; }
                hyprctl() {
                  [[ "$#" == 3 && "$1" == eval && "$2" == -- && "$3" == '-- leading Lua comment'* ]] || { echo usage; return 1; }
                  case "$scenario" in ok) echo ok;; error) echo 'Lua config rejected';; nonzero) echo 'IPC failed' >&2; return 1;; esac
                }
                '''+fragment
                r=subprocess.run(['bash','-c',script,'test',td,scenario],capture_output=True,text=True)
                if scenario=='ok':
                    self.assertEqual(r.returncode,0,r.stderr); self.assertFalse((d/'disabled').exists()); self.assertFalse((d/'smoke-load-pending').exists()); self.assertIn('bottom route', (d/'effects-status').read_text()); self.assertFalse((d/'effects-last-error').exists())
                else:
                    self.assertEqual(r.returncode,1); self.assertTrue((d/'disabled').exists()); self.assertEqual((d/'effects-status').read_text().strip(),'native (configuration failed)'); self.assertEqual((d/'effects-last-error').read_text().strip(),'Lua config rejected' if scenario=='error' else 'IPC failed')
if __name__=='__main__': unittest.main(verbosity=2)
