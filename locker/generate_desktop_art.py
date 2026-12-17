#!/usr/bin/env python3
"""Generate native locker art from the exact desktop canvas. Build-time tool only.
Requires playwright, Chromium and Pillow. No credentials or live telemetry.
"""
from pathlib import Path
import os, base64, io
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent.parent
folder=root/'locker'; out=folder/'desktop-art'; out.mkdir(exist_ok=True)
source=(root/'wallpaper/index.html').read_text().replace('alpha:false','alpha:true')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for theme in ('twilight',):
        page=browser.new_page(viewport={'width':1440,'height':900}); errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.set_content(source.replace('new URLSearchParams(location.search)',f'new URLSearchParams("theme=dusk&demo=1")'))
        page.wait_for_timeout(300)
        page.evaluate('cancelPaint(); s.storageTotal=null; s.storageAvailable=null; sparks=[]; phase=0; cpu=cpuCurve(.22); mem=memCurve(.45); t=0; themeBlend=themeTarget; paletteWeights=targetWeights.slice(); starBlend=starTarget; palette()')
        def extract(js): return Image.open(io.BytesIO(base64.b64decode(page.evaluate(js).split(',')[1]))).convert('RGBA')
        sky=extract('''()=>{canvas.width=1440;canvas.height=900;g.setTransform(1,0,0,1,0,0);background(false);return canvas.toDataURL()}'''); sky.convert("RGB").save(out/f"sky-{theme}.png")
        bg=extract('''()=>{canvas.width=1440;canvas.height=900;g.setTransform(1,0,0,1,0,0);background();return canvas.toDataURL()}''')
        bg.convert('RGB').save(out/f'background-{theme}.png')
        atlas=Image.new('RGBA',(3584,3584)); last=None
        for i in range(49):
            c=i/48
            img=extract(f'''()=>{{canvas.width=512;canvas.height=512;g.setTransform(1,0,0,1,256-CX,256-CY);open={1-c};turn={c*.9};phase={c*4};s.vpn='connected';eye();return canvas.toDataURL()}}''')
            atlas.paste(img,((i%7)*512,(i//7)*512));last=img
        atlas.save(out/f'seal-{theme}.png',compress_level=3)
        bg.alpha_composite(last,(720-256,414-256));bg.convert('RGB').save(root/'assets'/f'lock-{theme}.png')
        assert not errors,errors
        page.close()
    browser.close()
label=Image.open(folder/'prompt.png').convert('RGBA'); light=Image.new('RGBA',label.size,'#343432'); light.putalpha(label.getchannel('A')); light.save(folder/'prompt-light.png')
print('Generated 49 matched frames per theme, desktop background and fallback artwork.')
