"""Browser checks for calm desktop motion, not native session-lock validation."""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent.parent
source=(root/'wallpaper/index.html').read_text().replace('new URLSearchParams(location.search)','new URLSearchParams("demo=1&theme=light&load=0&mem=25")')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.set_content(source)
    page.evaluate('s.rx=0;s.tx=0;s.readBps=0;s.writeBps=0;s.disk=0;')
    page.wait_for_timeout(500)
    a=page.evaluate('({phase,t,n:sparks.length})');page.wait_for_timeout(1000);b=page.evaluate('({phase,t,n:sparks.length})')
    assert b['t']>a['t'] and .89<(b['phase']-a['phase'])/(b['t']-a['t'])<.92,(a,b)
    assert b['n']==0 and not errors,(b,errors)
    browser.close()
print('PASS: idle sea advances at 0.90 units/s, no disk particles while idle, no browser errors')
