#!/usr/bin/env python3
"""Regenerate illustrative README GIFs from the actual shipped artwork.
Requires Pillow. No credentials, compositor capture, or synthetic smoke.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
ART = ROOT / "locker/desktop-art"
BOOT = ROOT / "boot/theme"
W, H = 720, 450
RESAMPLE = Image.Resampling.LANCZOS

def rgba(p, size=None):
    im = Image.open(p).convert("RGBA")
    return im.resize(size, RESAMPLE) if size else im

def palette_gif(images, durations, path):
    # A shared adaptive palette reduces flicker between frames.
    sheet = Image.new("RGB", (W, H * min(12, len(images))))
    for j in range(min(12, len(images))):
        sheet.paste(images[j * (len(images)-1)//max(1, min(12, len(images))-1)].convert("RGB"), (0,j*H))
    colors = sheet.quantize(colors=128)
    frames = [im.convert("RGB").quantize(palette=colors, dither=Image.Dither.NONE) for im in images]
    frames[0].save(path, save_all=True, append_images=frames[1:], loop=0,
                   duration=durations, optimize=True, disposal=1)

def place(dst, im, center):
    dst.alpha_composite(im, (round(center[0]-im.width/2), round(center[1]-im.height/2)))

def lock_frame(theme, index, field_opacity):
    bg = rgba(ART / f"background-{theme}.png", (W,H))
    atlas = rgba(ART / f"seal-{theme}.png")
    x, y = index % 7 * 512, index // 7 * 512
    eye = atlas.crop((x,y,x+512,y+512)).resize((256,256),RESAMPLE)
    place(bg,eye,(W//2,207))
    if field_opacity:
        field = Image.new("RGBA",(132,22))
        d = ImageDraw.Draw(field)
        light = theme == "light"
        d.rounded_rectangle((1,1,130,20),radius=10,
                            fill="#f4f4f1" if light else "#202021",outline="#77746e")
        prompt = rgba(ROOT/"locker"/("prompt-light.png" if light else "prompt.png"))
        prompt.thumbnail((74,13), RESAMPLE)
        place(field,prompt,(66,11))
        field.putalpha(field.getchannel("A").point(lambda x: round(x*field_opacity)))
        place(bg,field,(W//2,343))
    return bg

# The art follows the native QML atlas geometry, but is not a recording
# of the Wayland/PAM locker, live ocean or compositor handoff.
frames, times = [], []
for theme in ("dark","light"):
    indices = [0]+list(range(0,49,4))+[48]+list(range(48,-1,-4))+[0]
    for j,i in enumerate(indices):
        frames.append(lock_frame(theme,i,max(0,min(1,(i-31)/12))))
        times.append(1000 if j in (0,len(indices)-1) else 1200 if j==14 else 85)
palette_gif(frames,times,OUT/"seal-demo.gif")

# Reproduce the Plymouth theme's lower-band ocean and opening seal from its actual assets.
bg = rgba(BOOT/"background.png",(W,H))
seas = [rgba(BOOT/f"sea-{i}.png",(W,H//3)) for i in range(48)]
eyes = [rgba(BOOT/f"seal-{i}.png",(256,256)) for i in range(25)]
field = rgba(BOOT/"field.png",(130,20))
prompt = rgba(BOOT/"prompt.png",(60,16))
progress = [rgba(BOOT/f"progress-{i}.png",(108,18)) for i in range(10)]
frames,times=[],[]
for t in range(48):
    im=bg.copy()
    im.alpha_composite(seas[t],(0,H-H//3))
    ix=min(24,max(0,(t-15)*2))
    place(im,eyes[ix],(W//2,207))
    if t<15:
        place(im,field,(W//2,343))
        place(im,prompt,(W//2,343))
    else:
        place(im,progress[min(9,(t-15)//3)],(W//2,343))
    frames.append(im);times.append(90 if t<47 else 1000)
palette_gif(frames,times,OUT/"boot-demo.gif")

# A still from each desktop palette, with its own artwork rather than invented UI.
thumb=Image.new("RGB",(W*3,H))
for i,theme in enumerate(("light","twilight","dark")):
    thumb.paste(lock_frame(theme,0,0).convert("RGB"),(W*i,0))
thumb.resize((1080,225),RESAMPLE).save(OUT/"palettes.png",optimize=True)
