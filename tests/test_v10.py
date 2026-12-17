"""Release-specific regression checks; native Hyprland/PAM not covered."""
from pathlib import Path
import sys
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'wallpaper'))
from ambient import classify
base=datetime(2026,12,17,tzinfo=timezone.utc)
e=[base+timedelta(hours=h) for h in (7,8,16,17)]
assert [classify(t,e) for t in e]==['dawn','day','dusk','night']
assert [classify(t-timedelta(microseconds=1),e) for t in e]==['night','dawn','day','dusk']
assert 'style = "smoke"' in (root/'modules/smoke.nix').read_text()
assert 'default = true' in (root/'modules/smoke.nix').read_text()
assert 'nixonomicon-effects start' in (root/'config/hyprland.lua').read_text()
assert 'placeholderText: "ᛈᚨᛊᛊᚹᛟᚱᛞ"' in (root/'locker/shell.qml').read_text()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    errors=[]
    for name in ['wallpaper/index.html','lock-preview.html']:
        page=browser.new_page(viewport={"width":1440,"height":900});page.on("pageerror",lambda e: errors.append(str(e)))
        src=(root/name).read_text().replace('new URLSearchParams(location.search)','new URLSearchParams("demo=1&theme=dawn&date=2026-12-17T12:00:00%2B01:00")')
        page.set_content(src);page.wait_for_function('paintCount>2')
        result=page.evaluate('''()=>{let a=targetWeights.slice(),t=themeTarget,b=starTarget;themeMode='dusk';updateTheme();return [a.join()==targetWeights.join(),t===themeTarget,b===starTarget]}''')
        assert all(result),result
        assert page.evaluate('''()=>{let e=solarEvents(ambientTime());return e.map(t=>classifyPhase(t)).join()==='dawn,day,dusk,night'}''')
        if name.startswith('wallpaper'):
            data=page.evaluate('JSON.parse(window.nixonomiconTransition("v10"))')
            assert data['ambientPhase']=='dusk' and data['plate'].startswith('data:image/jpeg;base64,')
            page.evaluate('window.nixonomiconTransition("")')
        else:
            page.locator('#sealButton').click();page.wait_for_timeout(1000)
            assert page.locator('#password').get_attribute('placeholder')=='ᛈᚨᛊᛊᚹᛟᚱᛞ'
            page.locator('#faultButton').click();page.wait_for_timeout(1050)
            page.locator('#unsealButton').click();page.wait_for_timeout(1050)
            assert page.evaluate('previewState().lockAmount')==0
        page.close()
    assert not errors,errors
    browser.close()
print('PASS: identical dawn/dusk palette, phase boundaries, capture metadata, password placeholder, preview fault and unlock; Smoke source wiring')
