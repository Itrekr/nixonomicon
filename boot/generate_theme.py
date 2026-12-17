#!/usr/bin/env python3
"""Regenerate boot artwork from the production wallpaper renderer (build-time only).
Requires playwright, Chromium, Pillow and Noto Sans Runic. No live telemetry.
The initramfs only needs the resulting PNGs and Plymouth script.
"""
from pathlib import Path
import base64, io, math, os
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
root = Path(__file__).resolve().parents[1]
out = root/'boot/theme'
# Use the actual idle ocean, with integral temporal harmonics for an exact loop.
source = (root/'wallpaper/index.html').read_text().replace('alpha:false','alpha:true')
source = source.replace('new URLSearchParams(location.search)', 'new URLSearchParams("demo=1&theme=night")')
source = source.replace('phase*.18*(i+1)', 'phase*(i+1)').replace('phase*.13', 'phase')
# Only the sclera changes during a fault; no independent iris artwork.
source = source.replace('function eye(omitAperture=false)', 'let bootFault=false;function eye(omitAperture=false)')
source = source.replace("g.fillStyle=gradient(x,y-65,x,y+65,", "g.fillStyle=bootFault?ORANGE:gradient(x,y-65,x,y+65,")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'), args=['--no-sandbox','--disable-dev-shm-usage'])
    page = browser.new_page(viewport={'width':1440,'height':900})
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(source); page.wait_for_function('paintCount>2')
    page.evaluate('cancelPaint();s.storageTotal=null;s.storageAvailable=null;sparks=[];phase=0;cpu=0;mem=memCurve(.28);memStorm=0;io=0;diskFault=0;t=0;turn=0;themeBlend=themeTarget;paletteWeights=targetWeights.slice();starBlend=starTarget;palette()')
    def extract(js):
        data=page.evaluate(js).split(',',1)[1]
        return Image.open(io.BytesIO(base64.b64decode(data))).convert('RGBA')
    sky=extract('()=>{canvas.width=1440;canvas.height=900;g.setTransform(1,0,0,1,0,0);background(false);return canvas.toDataURL()}')
    sky.convert('RGB').save(out/'background.png',optimize=True)
    # 48 compact, transparent lower-band frames; interpolated by Plymouth's refresh loop.
    for i in range(48):
        sea=extract(f'()=>{{canvas.width=960;canvas.height=200;g.setTransform(2/3,0,0,2/3,0,-400);phase={2*math.pi*i/48};landscape();return canvas.toDataURL()}}')
        sea.save(out/f'sea-{i}.png',optimize=True)
    # Same 512 px frame and centre (720,414) as the native Seal.qml atlas.
    def seal(aperture, fault=False):
        return extract(f'()=>{{canvas.width=512;canvas.height=512;g.setTransform(1,0,0,1,256-CX,256-CY);open={aperture};turn=0;phase=0;t=0;s.vpn="connected";bootFault={str(fault).lower()};eye();return canvas.toDataURL()}}')
    for i in range(25):
        p=i/24;seal(p*p*(3-2*p)).save(out/f'seal-{i}.png',optimize=True)
    seal(1,True).save(out/'seal-fault.png',optimize=True)
    # Same runic visual language as the desktop package progress indicator.
    for i in range(10):
        art=extract(f'''()=>{{canvas.width=216;canvas.height=36;g.setTransform(1,0,0,1,0,0);for(let j=0;j<9;j++){{let x=20+j*22,done=j<{i};if(done)circle(x,18,8,'#b9bec5');rune(x,18,j,.82,done?'#22252b':'#7d838c');if(j==={i})circle(x,18,11,null,'#a1a5ac',1)}}return canvas.toDataURL()}}''')
        art.save(out/f'progress-{i}.png',optimize=True)
    assert not errors, errors
    browser.close()
# Pre-render the placeholder so runic fonts are not required in the initramfs.
font=ImageFont.truetype(os.environ.get('RUNE_FONT','/usr/share/fonts/truetype/noto/NotoSansRunic-Regular.ttf'),28)
field=Image.new('RGBA',(520,80));d=ImageDraw.Draw(field)
d.rounded_rectangle((1,1,518,78),radius=39,fill='#202021',outline='#77746e',width=2)
field.save(out/'field.png')
placeholder=Image.new('RGBA',(240,64));ImageDraw.Draw(placeholder).text((120,32),'ᛈᚨᛊᛊᚹᛟᚱᛞ',font=font,fill='#a4a19a',anchor='mm');placeholder.save(out/'prompt.png')
# Exact 1440 × 900 mock-up with the same placement as the script.
base=sky.copy();base.alpha_composite(Image.open(out/'sea-0.png').resize((1440,300),Image.Resampling.LANCZOS),(0,600));base.alpha_composite(Image.open(out/'seal-0.png'),(464,158));base.alpha_composite(field.resize((260,40),Image.Resampling.LANCZOS),(590,666));base.alpha_composite(placeholder.resize((120,32),Image.Resampling.LANCZOS),(660,670))
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);ImageDraw.Draw(base).text((720,724),'Unlock encrypted volume (example device prompt)',font=small,fill='#9d9d97',anchor='mm');base.convert('RGB').save(root/'boot/preview.png')
print('Generated 25 desktop-matched seal frames, 48 looping ocean frames, 10 progress states and runic placeholder.')
