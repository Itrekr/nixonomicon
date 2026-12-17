"""Visual and packaging regressions; no native Qt/Plymouth runtime required."""
from pathlib import Path
import base64, io
from PIL import Image, ImageChops, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
mod=(root/'modules/default.nix').read_text()
assert 'export NIXONOMICON_SOLAR_PHASE="$' not in mod
assert 'if ! NIXONOMICON_SOLAR_PHASE="$(${python}/bin/python3 ${assets}/ambient.py)"; then' in mod
assert 'export NIXONOMICON_SOLAR_PHASE\n' in mod
boot=root/'boot/theme'; script=(boot/'nixonomicon.script').read_text()
assert 'SetKeyboardInputFunction' not in script
assert 'SetDisplayPasswordFunction(password_callback)' in script
assert 'SetBootProgressFunction(progress_callback)' in script
for stem,n in [('sea',48),('seal',25),('progress',10)]:
    for i in range(n):
        with Image.open(boot/f'{stem}-{i}.png') as im: im.verify()
assert Image.open(boot/'seal-0.png').size==(512,512)
normal=Image.open(boot/'seal-24.png').convert('RGBA'); fault=Image.open(boot/'seal-fault.png').convert('RGBA')
# Entire central iris (interior pixels) stays identical. The perimeter can
# contain antialiasing between the iris edge and the recoloured sclera.
box=(220,220,292,292)
assert ImageChops.difference(normal.crop(box).convert('RGB'),fault.crop(box).convert('RGB')).getbbox() is None
assert fault.getpixel((170,256))[:3]==(237,123,43)
assert normal.getpixel((170,256))!=fault.getpixel((170,256))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1440,'height':900}); errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content((root/'lock-preview.html').read_text().replace('new URLSearchParams(location.search)','new URLSearchParams("demo=1&theme=dusk")'))
    page.wait_for_function('paintCount>2')
    page.evaluate('cancelPaint();s.vpn="disconnected";open=1;turn=0;phase=0;t=0;themeBlend=themeTarget;paletteWeights=targetWeights.slice();palette()')
    def extract(js):return Image.open(io.BytesIO(base64.b64decode(page.evaluate(js).split(',',1)[1]))).convert('RGB')
    normal=extract('()=>{canvas.width=1440;canvas.height=900;g.setTransform(1,0,0,1,0,0);background();faultPigment=false;eye();return canvas.toDataURL()}')
    fault=extract('()=>{g.setTransform(1,0,0,1,0,0);background();faultPigment=true;eye();return canvas.toDataURL()}')
    box=(684,378,756,450)
    assert ImageChops.difference(normal.crop(box),fault.crop(box)).getbbox() is None
    assert fault.getpixel((630,414))==(237,123,43)
    # Native QML Canvas drawing routine, evaluated separately with the same phase.
    native=browser.new_page();native.on('pageerror',lambda e: errors.append(str(e)));native.add_script_tag(content=(root/'locker/FaultArt.js').read_text())
    for phase in ('day','dusk','night'):
        data=native.evaluate('''phase=>{const c=document.createElement('canvas');c.width=320;c.height=200;const x=c.getContext('2d');const out=[];for(const f of [false,true]){x.clearRect(0,0,320,200);drawEye(x,160,100,1,1,0,0,phase!=='day',f,phase);out.push(c.toDataURL())}return out}''',phase)
        imgs=[Image.open(io.BytesIO(base64.b64decode(i.split(',',1)[1]))).convert('RGBA') for i in data]
        assert ImageChops.difference(imgs[0].crop((124,64,196,136)).convert('RGB'),imgs[1].crop((124,64,196,136)).convert('RGB')).getbbox() is None
        assert imgs[1].getpixel((70,100))==(237,123,43,255)
    crops=[im.crop((460,154,980,674)) for im in (normal,fault)]
    comparison=Image.new('RGB',(1064,568),'#17171b');d=ImageDraw.Draw(comparison);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
    for i,img in enumerate(crops):
        comparison.paste(img,(8+i*528,8));d.text((268+i*528,546),('Normal eye','Authentication fault')[i],font=font,fill='#d8d5d9',anchor='mm')
    import os
    if os.environ.get('NIXONOMICON_COMPARISON'): comparison.save(os.environ['NIXONOMICON_COMPARISON'])
    assert not errors,errors
    browser.close()
print('PASS: identical normal/fault iris pixels in HTML, native Canvas and boot artwork; boot assets and callbacks; SC2155 regression')
