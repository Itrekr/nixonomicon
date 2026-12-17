"""Visual preview and asset geometry test. Does not authenticate or acquire a lock."""
from pathlib import Path
import base64, json
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent.parent
images={str(p.relative_to(root)): 'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode() for p in (root/'locker').rglob('*.png') if p.parent.name=='desktop-art' or p.name.startswith('prompt')}
source=(root/'lock-preview-v09.html').read_text().replace('<script src="locker/FaultArt.js"></script>', '<script>'+ (root/'locker/FaultArt.js').read_text() +'</script>').replace('a.src=path','a.src=('+json.dumps(images)+')[path]')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(source);page.wait_for_function('assets.dark && assets.light');page.wait_for_timeout(300)
    page.locator('#lock').click();page.wait_for_timeout(420);assert 0<page.evaluate('closure')<1
    page.wait_for_timeout(600);assert page.evaluate('closure')==1
    page.evaluate("document.querySelector('nav').style.opacity=0")
    page.screenshot(path='/mnt/data/nixonomicon-v0.8-lock-dark.png')
    a=page.evaluate("canvas.getContext('2d').getImageData(0,690,1440,210).data.reduce((a,b,i)=>(a+((b*(i%101+1))|0))>>>0,0)")
    page.wait_for_timeout(800)
    b=page.evaluate("canvas.getContext('2d').getImageData(0,690,1440,210).data.reduce((a,b,i)=>(a+((b*(i%101+1))|0))>>>0,0)")
    assert a!=b, 'Locked ocean must continue moving' 
    page.evaluate("document.querySelector('#fault').click()")
    page.wait_for_timeout(160)
    page.screenshot(path='/mnt/data/nixonomicon-v0.8-angry-dark.png')
    orange=page.evaluate("Array.from(canvas.getContext('2d').getImageData(510,290,420,250).data).filter((v,i,a)=>i%4===0&&v>170&&a[i+1]>60&&a[i+1]<160&&a[i+2]<85).length")
    assert orange>200,orange
    slices=page.evaluate("faultSlices(1440,900,0.95)")
    assert len(slices)>25 and min(s['y'] for s in slices)<80 and max(s['y'] for s in slices)>800
    page.wait_for_timeout(1350)
    page.evaluate("document.querySelector('#theme').click()")
    page.wait_for_timeout(250);page.screenshot(path='/mnt/data/nixonomicon-v0.8-lock-light.png')
    page.evaluate("document.querySelector('#fault').click()")
    page.wait_for_timeout(160);page.screenshot(path='/mnt/data/nixonomicon-v0.8-angry-light.png')
    page.wait_for_timeout(1350)
    page.evaluate("document.querySelector('#scene').click(); document.querySelector('#unlock').click()")
    page.wait_for_timeout(350);assert 0<page.evaluate('closure')<1
    page.wait_for_timeout(750);assert page.evaluate('closure')==0
    page.set_viewport_size({'width':1920,'height':1080});page.wait_for_timeout(300)
    assert page.evaluate('canvas.width')==1920
    assert not errors,errors
    browser.close()
for theme in ('light','dark'):
    im=Image.open(root/'locker/desktop-art'/f'seal-{theme}.png')
    assert im.size==(3584,3584)
    for i in range(49): assert im.crop((i%7*512,i//7*512,(i%7+1)*512,(i//7+1)*512)).getbbox()
print('PASS: 98 frame assets, lock/unlock timing, both themes, 16:10 and 16:9 preview, no browser errors')
