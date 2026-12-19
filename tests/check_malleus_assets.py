#!/usr/bin/env python3
"""Check embedded artwork and byte-exact licensed font sources."""
import base64, hashlib, io, re
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
theme=root/"config/spicetify"
css=(theme/"user.css").read_text()
docs=root/"docs/spicetify"
for var, name, size in (("serpent","serpent.png",(960,304)),("frame","frame.png",(96,96))):
    match=re.search(r'--nx-'+var+r': url\("data:image/png;base64,([^"]+)"\);',css)
    assert match, var
    data=base64.b64decode(match.group(1),validate=True)
    assert data==(docs/name).read_bytes(), name
    image=Image.open(io.BytesIO(data))
    assert image.size==size and image.mode=="RGBA"
    image.verify()
    image=Image.open(io.BytesIO(data))
    assert image.getpixel((0,0))[3]==0
    if var=="frame":
        assert image.getpixel((48,48))[3]==0, "frame blocks interior"
    else:
        assert image.getchannel("A").getextrema()[1] <= 64, "serpent is too opaque"
        # Test the actual watermark over the lightest main panel colour.
        composed=Image.alpha_composite(Image.new("RGBA",size,(32,34,37,255)),image)
        assert max(hi for lo,hi in composed.convert("RGB").getextrema()) <= 94, "serpent too bright for text"

fonts={
    "UnifrakturMaguntia-Book.ttf":"6429ce25445be1568534f5bd7f2b42f42fb6ff17",
    "IMFeENrm28P.ttf":"275d754ed6be5d26e37c6ccdb4934a0930dcbe3f",
    "IMFeENit28P.ttf":"d9afa7e097d525cefa294f2575efc4bef66e1dda",
    "UnifrakturMaguntia-OFL.txt":"2794d29c2d604ba1b2fc485f1819b5400d51d8d2",
    "IMFellEnglish-OFL.txt":"68632c17836e943c708fa94b0ac067265867d1bf",
}
for name,expected in fonts.items():
    data=(theme/"fonts"/name).read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
    assert blob==expected, name
preview=(docs/"preview.html").read_text()
for url in re.findall(r'(?:url\("|href="|src=")(\.\./[^"]+)"',preview):
    assert (docs/url).resolve().is_file(), url
# Source-level regression: opacity is explicit, compatibility smoke policy is
# independent, and the theme cannot add the retired playback ornament.
home=(root/"home.nix").read_text()
smoke=(root/"modules/smoke.nix").read_text()
spice=(root/"spicetify.nix").read_text()
assert 'opacity = "1.0 override 1.0 override 1.0 override"' in home
assert 'opaque = true' in home and 'no_blur = true' in home
assert 'nixonomicon-malleus-glass' not in home
assert 'makeLua "compat" compat "224" "false"' in smoke
assert 'injectThemeJs = false' in spice
assert 'min(70%, 560px)' in css and 'min(76%, 360px)' in css
assert 'var(--nx-serpent)' in css and '--nx-seal' not in css
assert 'transparent 70%' in css
assert 'player-controls__buttons::before' not in css and 'nx-ritual' not in css
assert 'font-family: var(--nx-serif) !important' in css
assert 'font-family: var(--nx-blackletter) !important' in css
print("Malleus: artwork, fonts, opaque-window policy, faded serpent banner and native controls passed source checks.")
