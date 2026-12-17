"""Pure scene geometry and best-effort capture tests; no actual screenshot is taken."""
import importlib.util, tempfile, subprocess, unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('capture_scene',root/'locker/capture_scene.py')
scene=importlib.util.module_from_spec(spec); spec.loader.exec_module(scene)
M=[dict(name='eDP-1',id=0,width=1920,height=1200,scale=1.5,x=0,y=0,activeWorkspace={'id':1}),dict(name='DP-1',id=1,width=1080,height=1920,scale=1,transform=1,x=1280,y=0,activeWorkspace={'id':2})]
C=[dict(monitor=0,workspace={'id':1},at=[-20,20],size=[660,400],title='private title'),dict(monitor=0,workspace={'id':9},at=[0,0],size=[100,100]),dict(monitor=1,workspace={'id':2},at=[1280,0],size=[960,540]),dict(monitor=0,workspace={'id':1},at=[0,0],size=[100,100],hidden=True)]
class Tests(unittest.TestCase):
    def test_layout(self):
        x=scene.scene_layout(M,C); self.assertEqual(len(x['eDP-1']['rects']),1); self.assertEqual(x['eDP-1']['rects'][0]['w'],.5);self.assertEqual(x['DP-1']['rects'][0]['w'],.5);self.assertNotIn('private',str(x))
    def test_disabled(self):
        self.assertEqual(scene.scene_layout([dict(M[0],dpmsStatus=False)],C),{})
    def test_capture(self):
        import json
        def fake(cmd, deadline, **kw):
            if cmd[0]=='hyprctl':return SimpleNamespace(stdout=json.dumps(M if cmd[-1]=='monitors' else C))
            Path(cmd[-1]).write_bytes(b'test');return SimpleNamespace()
        with tempfile.TemporaryDirectory() as d,patch.object(scene,'run',side_effect=fake):
            x=scene.capture(Path(d));self.assertTrue(x['DP-1']['snapshot'].startswith('file:'));self.assertEqual(len(list(Path(d).glob('*.png'))),2);self.assertTrue(all(p.stat().st_mode & 0o777==0o600 for p in Path(d).glob('*.png')))
    def test_no_capture(self):
        import json
        def fake(cmd, deadline, **kw):
            self.assertEqual(cmd[0],'hyprctl');return SimpleNamespace(stdout=json.dumps(M if cmd[-1]=='monitors' else C))
        with tempfile.TemporaryDirectory() as d,patch.object(scene,'run',side_effect=fake):
            x=scene.capture(Path(d),screenshots=False);self.assertEqual(x['eDP-1']['snapshot'],'');self.assertEqual(list(Path(d).iterdir()),[])
    def test_failed_capture(self):
        import json
        def fake(cmd, deadline, **kw):
            if cmd[0]=='hyprctl': return SimpleNamespace(stdout=json.dumps(M if cmd[-1]=='monitors' else C))
            Path(cmd[-1]).write_bytes(b'partial');raise subprocess.TimeoutExpired(cmd,.1)
        with tempfile.TemporaryDirectory() as d,patch.object(scene,'run',side_effect=fake):
            x=scene.capture(Path(d));self.assertEqual(x['eDP-1']['snapshot'],'');self.assertEqual(list(Path(d).iterdir()),[])
    def test_auth_gate(self):
        s=(root/'locker/SceneBridge.qml').read_text();self.assertIn("source: bridge.authenticated && bridge.scene.snapshot",s);self.assertIn('opacity: bridge.authenticated && status===Image.Ready && bridge.useSnapshot',s)
        s=(root/'locker/shell.qml').read_text();self.assertEqual(s.count('root.authenticated = true'),1);self.assertIn('if (result === PamResult.Success)',s);self.assertIn('if (root.authenticated && lock.secure) { lock.locked = false',s);self.assertNotIn('root.fault = 0; Quickshell.execDetached',s)
if __name__=='__main__':unittest.main()
