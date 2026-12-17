"""Regression checks: native source wiring and shared browser visual primitives."""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
qml=(root/'locker/shell.qml').read_text(); bridge=(root/'locker/SceneBridge.qml').read_text(); module=(root/'modules/default.nix').read_text()
assert 'nixonomicon-prelock' in qml and 'duration: 240' in qml and 'interval: 340' in qml
assert 'source: root.preLock ? (root.sceneFor(modelData.name).wallpaper' in qml
assert 'source: bridge.authenticated && bridge.scene.snapshot' in bridge
assert 'bridge.hasWindows ? bridge.reveal : bridge.settle' in bridge
assert 'onFinished: settling.start()' in qml and 'onFinished: finishRelease.start()' in qml
assert '1-closure' in (root/'locker/Ocean.qml').read_text()
assert 'Rectangle {' not in bridge and 'Repeater {' not in bridge
assert 'if [ "\'\'${1:-}" = --manual ]' in module
assert 'lock_cmd = nixonomicon-lock\n' in (root/'config/hypridle.conf').read_text()
assert 'nixonomicon-lock --manual' in (root/'config/hyprland.lua').read_text()
assert 'if (root.authenticated && lock.secure) { lock.locked = false' in qml
assert 'root.faultSeed=Math.random()*1000' in qml
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1440,'height':900}); page.add_script_tag(content=(root/'locker/FaultArt.js').read_text())
    assert page.evaluate('JSON.stringify(faultSlices(1440,900,.67,11))!==JSON.stringify(faultSlices(1440,900,.67,12))')
    assert page.evaluate('JSON.stringify(faultSlices(1440,900,.67,11))===JSON.stringify(faultSlices(1440,900,.67,11))')
    assert page.evaluate('faultSlices(1440,900,0,11).length===0')
    assert page.evaluate('''()=>{for(let seed=0;seed<30;seed++)for(let i=1;i<100;i++){let s=faultSlices(1440,900,i/100,seed);for(let r of s){if(r.x<0||r.y<0||r.sx<0||r.sy<0||r.x+r.w>1440||r.y+r.h>900||r.sx+r.w>1440||r.sy+r.h>900)return false}}return true}''')
    browser.close()
print('PASS: manual-only prelude, authentication-only screenshot, no silhouettes, eye-first handoff wiring, seeded tear diversity and bounds')
