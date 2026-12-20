#!/usr/bin/env python3
"""Check embedded artwork and byte-exact licensed font sources."""
import base64, hashlib, io, re
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
theme=root/"config/spicetify"
css=(theme/"user.css").read_text()
docs=root/"docs/spicetify"
for var, name, size in (("serpent","serpent.png",(2880,912)),("frame","frame.png",(96,96))):
    match=re.search(r'--nx-'+var+r': url\("data:image/png;base64,([^"]+)"\);',css)
    assert match, var
    data=base64.b64decode(match.group(1),validate=True)
    assert data==(docs/name).read_bytes(), name
    image=Image.open(io.BytesIO(data))
    assert image.size==size and image.mode==("P" if var=="serpent" else "RGBA")
    image.verify()
    image=Image.open(io.BytesIO(data)).convert("RGBA")
    assert image.getpixel((0,0))[3]==0
    if var=="frame":
        assert image.getpixel((48,48))[3]==0, "frame blocks interior"
    else:
        assert image.getchannel("A").getextrema()[1] <= 64, "serpent is too opaque"
        # Test the actual watermark over the lightest main panel colour.
        composed=Image.alpha_composite(Image.new("RGBA",size,(32,34,37,255)),image)
        assert max(hi for lo,hi in composed.convert("RGB").getextrema()) <= 94, "serpent too bright for text"
        # Worst-case ink wash: 24% at the top. Every lower row is darker.
        composed=Image.alpha_composite(composed,Image.new("RGBA",size,(20,21,23,61)))
        peak=max(hi for lo,hi in composed.convert("RGB").getextrema())
        assert peak<=68, f"banner is too bright: {peak}"
        def luminance(rgb):
            def linear(c):
                v=c/255
                return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
            return sum(w*linear(c) for w,c in zip((.2126,.7152,.0722),rgb))
        contrast=(luminance((227,229,231))+.05)/(luminance((peak,)*3)+.05)
        assert contrast>=7, f"foreground contrast too low: {contrast:.2f}"
        print(f"Serpent plate: conservative white-text contrast {contrast:.2f}:1")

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
assert Image.open(docs/"watermark-preview.png").size==(1440,480)
source=Image.open(docs/"serpent-engraving-source.png")
assert source.size==(2172,604) and source.mode=="LA"
assert "viper-head.png" not in (docs/"generate-seal.py").read_text()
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
assert "var(--nx-serpent) center / 100% 100% no-repeat var(--nx-slate) !important" in css
for selector in (".main-actionBarBackground-background", ".main-topBar-background", ".playlist-playlist-playlistContent"):
    assert "background: var(--nx-ink) !important" in css.split(selector,1)[1].split("}",1)[0]
assert "--bgColor: transparent !important" in css and "background: transparent !important" in css
assert 'min(70%, 560px)' not in css and 'min(76%, 360px)' not in css
assert 'var(--nx-serpent)' in css and '--nx-seal' not in css
assert 'color-mix(in srgb, var(--nx-ink) 24%, transparent)' in css
assert 'color-mix(in srgb, var(--nx-ink) 38%, transparent)' in css
assert 'player-controls__buttons::before' not in css and 'nx-ritual' not in css
assert 'font-family: var(--nx-serif) !important' in css
assert 'font-family: var(--nx-blackletter) !important' in css
print("Malleus: artwork, fonts, opaque-window policy, full-banner serpent and native controls passed source checks.")
