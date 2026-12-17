"""Visual-state handoff tests; WebKit and the real session lock need VM testing."""
import base64, json, os, sys, tempfile, unittest
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'wallpaper'))
from transition import active_scene, frame_path, state_path, save_visual_state

class StateTests(unittest.TestCase):
    def test_private_ack(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d); s=r/'nixonomicon-scene.Ab12Cd34';s.mkdir(mode=0o700)
            (r/'nixonomicon-freeze').write_text(s.name)
            self.assertEqual(active_scene(r),s)
            from PIL import Image
            import io
            im=io.BytesIO(); Image.new('RGB',(3,3)).save(im,format='PNG')
            jpeg=io.BytesIO(); Image.new('RGB',(3,3)).save(jpeg,format='JPEG')
            state=dict(phase=2.3,cpu=.5,mem=.6,memStorm=.1,io=.3,open=1,t=3.0,turn=.2,themeBlend=1,png='data:image/png;base64,'+base64.b64encode(im.getvalue()).decode(),plate='data:image/jpeg;base64,'+base64.b64encode(jpeg.getvalue()).decode())
            self.assertTrue(save_visual_state(r,s,'eDP-1',json.dumps(state)))
            self.assertEqual(json.loads(state_path(s,'eDP-1').read_text())['phase'],2.3)
            self.assertEqual(frame_path(s,'eDP-1').with_suffix('.plate.jpg').stat().st_mode&0o777,0o600)
            self.assertEqual(json.loads(state_path(s,'eDP-1').read_text())['themeBlend'],1)
            self.assertEqual(frame_path(s,'eDP-1').stat().st_mode&0o777,0o600)
            self.assertFalse(save_visual_state(r,s,'DP-2',json.dumps(dict(state,cpu=999))))
            (r/'nixonomicon-freeze').unlink()
            self.assertFalse(save_visual_state(r,s,'DP-2',json.dumps(state)))
            self.assertIsNone(active_scene(r))
    def test_path_guard(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d);(r/'nixonomicon-freeze').write_text('../etc')
            self.assertIsNone(active_scene(r))
    def test_browser_freeze(self):
        src=(root/'wallpaper/index.html').read_text().replace('new URLSearchParams(location.search)','new URLSearchParams("demo=1&theme=dark&load=32&mem=45")')
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(viewport={'width':1280,'height':800});errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.set_content(src)
            page.wait_for_function('paintCount>2')
            data=page.evaluate('JSON.parse(window.nixonomiconTransition("test"))')
            before=page.evaluate('({phase,t,open,paintCount})');page.wait_for_timeout(450)
            self.assertEqual(before,page.evaluate('({phase,t,open,paintCount})'))
            self.assertEqual(data['png'],page.evaluate('canvas.toDataURL("image/png")'))
            self.assertEqual(data['phase'],before['phase'])
            self.assertTrue(data['plate'].startswith('data:image/jpeg;base64,'))
            self.assertIn('themeBlend',data)
            page.evaluate('window.nixonomiconTransition("")');page.wait_for_function(f'paintCount>{before["paintCount"]}+2')
            after=page.evaluate('({phase,t,open,paintCount})');self.assertGreater(after['phase'],before['phase']);self.assertLess(after['t']-before['t'],.4)
            self.assertFalse(errors,errors);browser.close()
if __name__=='__main__':unittest.main()
