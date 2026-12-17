"""Visual and source regressions; not a substitute for native Qt/Wayland tests."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64, json
root=Path(__file__).resolve().parents[1]
images={str(p.relative_to(root)):'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode() for p in (root/'locker').rglob('*.png') if p.parent.name=='desktop-art' or p.name.startswith('prompt')}
source=(root/'lock-preview-v09.html').read_text().replace('<script src="locker/FaultArt.js"></script>','<script>'+ (root/'locker/FaultArt.js').read_text() +'</script>').replace('a.src=path','a.src=('+json.dumps(images)+')[path]')
frag=(root/'locker/fault.frag').read_text().replace('#version 440','#version 300 es\nprecision highp float;').replace('layout(location = 0) in vec2','in vec2').replace('layout(std140, binding = 0)','layout(std140)').replace('layout(binding = 1) uniform','uniform')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':1440,'height':900}); errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.set_content(source)
    page.wait_for_function('assets.dark && assets.light && assets.light.frozen');page.wait_for_timeout(300)
    for theme in ['dark','light']:
        page.evaluate(f'dark={str(theme=="dark").lower()}')
        page.evaluate('animate(1)');page.wait_for_timeout(1000)
        assert page.evaluate('closure')==1
        page.evaluate('animate(0)');page.wait_for_timeout(1150)
        assert page.evaluate('closure')==0
        assert page.evaluate('''()=>{let b=document.createElement('canvas');b.width=canvas.width;b.height=canvas.height;b.getContext('2d').drawImage(assets[dark?'dark':'light'].frozen,0,0,b.width,b.height);return b.toDataURL()===canvas.toDataURL()}'''), 'Final frame differs from original wallpaper'
    assert page.evaluate('faultAperture(.91)>.99 && faultAperture(.01)<.02 && shockPulse(.96)>.9 && shockPulse(.8)===0')
    result=page.evaluate('''fragment=>{const gl=document.createElement('canvas').getContext('webgl2');if(!gl)return 'WebGL2 unavailable';const s=gl.createShader(gl.FRAGMENT_SHADER);gl.shaderSource(s,fragment);gl.compileShader(s);return gl.getShaderParameter(s,gl.COMPILE_STATUS)?'ok':gl.getShaderInfoLog(s)}''',frag)
    if result=='WebGL2 unavailable': print('SKIP: WebGL2 shader compilation unavailable in this container')
    else: assert result=='ok',result
    assert not errors,errors
    browser.close()
qml=(root/'locker/Fault.qml').read_text(); assert qml.count('ShaderEffectSource {')==1 and 'model: 42' not in qml
qml=(root/'locker/shell.qml').read_text(); assert qml.count('root.authenticated = true')==1 and 'result === PamResult.Success' in qml and 'interval: 180; onTriggered: root.begin()' in qml
print('PASS: identical preview return frames in both palettes, quick aperture/shock envelopes, source-level guard checks')
