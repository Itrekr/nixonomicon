#!/usr/bin/env python3
"""Generate the original pixel-engraved Malleus seal into a CSS data URL."""
import base64, io, math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw

W, H = 340, 280
cx, cy = 170, 140
im = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(im)
silver = (227, 229, 231, 82)
dim = (177, 181, 185, 38)
bright = (227, 229, 231, 121)

def circle(r, col=dim):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=col,width=1)

def polar(r,a):
    return (round(cx+r*math.cos(a)), round(cy+r*math.sin(a)))

def poly(r,n,a=0,col=silver):
    pts=[polar(r,a+i*2*math.pi/n) for i in range(n)]
    d.line(pts+[pts[0]],fill=col,width=1)

# Astronomical calendar and chisel-cut quatrefoil, with asymmetric abrasions.
for r in (130,127,116,112,96,92,75,71):
    circle(r, silver if r in (127,112,92,71) else dim)
for i in range(144):
    a=2*math.pi*i/144
    d.line([polar(117 if i%6 else 111,a),polar(126,a)],fill=bright if i%6==0 else dim)
for i in range(12):
    a=math.tau*i/12
    d.line([polar(96,a),polar(109,a)],fill=silver)
    x,y=polar(103,a+math.pi/12)
    d.polygon([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],outline=silver)
poly(92,8,math.pi/8)
poly(91,4,0)
poly(91,4,math.pi/4)
poly(72,3,-math.pi/2,bright)
poly(72,3,math.pi/2,dim)
for i in range(4):
    a=i*math.pi/2
    pts=[polar(107,a),polar(93,a+.13),polar(81,a),polar(93,a-.13)]
    d.line(pts+[pts[0]],fill=bright)
    for j in range(5):
        d.line([polar(77+j*2,a-.045),polar(77+j*2,a+.045)],fill=dim)

# Central eye: original angular woodcut lines and iris.
for j in range(5):
    ww=57-j*4
    hh=25-j*4
    upper=[(cx+x,cy-round(hh*(1-(x/ww)**2))) for x in range(-ww,ww+1)]
    lower=[(cx+x,cy+round(hh*(1-(x/ww)**2))) for x in range(-ww,ww+1)]
    d.line(upper,fill=bright if j==0 else dim)
    d.line(lower,fill=bright if j==0 else dim)
for r in (19,17,14,9):
    circle(r,bright if r in (19,9) else silver)
for i in range(36):
    a=math.tau*i/36
    d.line([polar(10,a),polar(17,a)],fill=silver)
d.ellipse((cx-5,cy-5,cx+5,cy+5), fill=bright)
d.rectangle((cx-1,cy-8,cx+1,cy+8),fill=(255,116,23,145))
# Side etching: invented angular glyphs, not borrowed artwork.
for side in (-1,1):
    for i in range(9):
        x=cx+side*(143+(i%2)*5); y=58+i*20
        d.line([(x-4,y+4),(x,y-5),(x+4,y+4)],fill=dim)
        d.line([(x-4,y),(x+4,y)],fill=silver)
        if i%3==0:
            d.line([(x,y-7),(x,y+7)],fill=dim)
# Knock small irregular holes in the engraving, like damaged metal type.
rng=random.Random(926)
for _ in range(2300):
    x=rng.randrange(W); y=rng.randrange(H)
    if im.getpixel((x,y))[3] and rng.random()<.58:
        im.putpixel((x,y),(0,0,0,0))
out=io.BytesIO()
im.save(out,format="PNG",optimize=True)
uri="data:image/png;base64,"+base64.b64encode(out.getvalue()).decode()
if len(sys.argv)>1:
    path=Path(sys.argv[1])
    import re
    css=path.read_text()
    css=re.sub(r'(?<=--nx-seal: url\(")(?:NXSEAL_IMAGE|data:image/png;base64,[A-Za-z0-9+/=]+)(?="\);)',uri,css)
    path.write_text(css)
else:
    print(uri)
