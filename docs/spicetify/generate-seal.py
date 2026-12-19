#!/usr/bin/env python3
"""Generate original interlaced Celtic-inspired Malleus engraving and frame."""
from __future__ import annotations
import base64, io, math, random, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SILVER = (227, 229, 231, 153)
BRIGHT = (227, 229, 231, 220)
DARK = (20, 21, 23, 235)
DIM = (177, 181, 185, 74)
EMBER = (255, 116, 23, 192)

def engraving():
    W, H = 360, 320
    cx, cy = 180, 161
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)

    def xy(x, y): return (round(cx+x), round(cy+y))
    def path(pts, fill=SILVER, width=1): d.line([xy(x,y) for x,y in pts], fill=fill, width=width, joint="curve")
    def diamond(x,y,r,fill=SILVER):
        path([(x,y-r),(x+r*.75,y),(x,y+r),(x-r*.75,y),(x,y-r)],fill)
    def circle(x,y,r,fill=DIM):
        d.ellipse((cx+x-r,cy+y-r,cx+x+r,cy+y+r),outline=fill,width=1)

    # Stepped typographic cartouche, deliberately not an eye or an iris.
    for k in (0, 4):
        q = 143-k
        path([(-q,-96),(-q,-114),(-q+13,-127),(-38,-127)],DIM)
        path([(q,-96),(q,-114),(q-13,-127),(38,-127)],DIM)
        path([(-q,96),(-q,114),(-q+13,127),(-38,127)],DIM)
        path([(q,96),(q,114),(q-13,127),(38,127)],DIM)
        path([(-q,-73),(-q,73)],DIM)
        path([(q,-73),(q,73)],DIM)
        for side in (-1,1):
            diamond(side*(q+1),0,8-k,SILVER)

    # Tall ritual staff: branching terminals, crescents, incisions and lozenges.
    path([(0,-145),(0,-102)],BRIGHT,2)
    diamond(0,-146,6,BRIGHT)
    path([(-17,-132),(-10,-142),(0,-136),(10,-142),(17,-132)],SILVER,2)
    diamond(0,-113,8,EMBER)
    path([(0,93),(0,145)],BRIGHT,2)
    path([(-24,118),(-11,125),(0,120),(11,125),(24,118)],SILVER,2)
    path([(-19,135),(-7,140),(0,135),(7,140),(19,135)],SILVER)
    diamond(0,148,9,BRIGHT)

    # A single closed trefoil ribbon, with over/under intersections.
    # Projection of a (2,3) torus knot, rotated so one lobe crowns the staff.
    N=720
    samples=[]
    for i in range(N+1):
        t=math.tau*i/N
        r=2+math.cos(3*t)
        a=2*t-math.pi/2
        samples.append((r*33*math.cos(a),r*33*math.sin(a),math.sin(3*t)))
    def ribbon(seq):
        pts=[(x,y) for x,y,_ in seq]
        path(pts,DARK,17)
        path(pts,BRIGHT,13)
        path(pts,(64,66,69,235),9)
        path(pts,SILVER,3)
    ribbon(samples)

    # Locate crossings from pairs of nonadjacent segments, then redraw
    # the upper strand with a dark rim so the interlacing remains legible.
    crossings=[]
    def intersect(a,b,c,e):
        ux,uy=b[0]-a[0],b[1]-a[1]
        vx,vy=e[0]-c[0],e[1]-c[1]
        det=ux*vy-uy*vx
        if abs(det)<1e-8: return None
        wx,wy=c[0]-a[0],c[1]-a[1]
        s=(wx*vy-wy*vx)/det
        t=(wx*uy-wy*ux)/det
        if 0<=s<1 and 0<=t<1:
            return a[0]+s*ux,a[1]+s*uy,s,t
    for i in range(N):
        for j in range(i+40,N):
            if N-j+i<40: continue
            cross=intersect(samples[i],samples[i+1],samples[j],samples[j+1])
            if not cross: continue
            x,y,s,t=cross
            if any(math.hypot(x-a,y-b)<6 for a,b in crossings): continue
            crossings.append((x,y))
            z1=samples[i][2]*(1-s)+samples[i+1][2]*s
            z2=samples[j][2]*(1-t)+samples[j+1][2]*t
            k=i if z1>z2 else j
            ribbon([samples[u%N] for u in range(k-15,k+16)])
    assert len(crossings)==3, crossings

    # Six tiny knot petals (engraved, angular, non-ocular), flanking the staff.
    for side in (-1,1):
        for y in (-83,0,83):
            x=side*118
            diamond(x,y,8,SILVER)
            path([(x-12,y),(x,y-12),(x+12,y),(x,y+12),(x-12,y)],DIM)
            diamond(x,y,3,EMBER if y==0 else BRIGHT)
        for y in range(-65,66,13):
            x=side*137
            path([(x-3,y-3),(x+3,y+3)],DIM)
    # Central mark is a small lozenge rather than an eyeball.
    diamond(0,0,12,SILVER)
    diamond(0,0,5,BRIGHT)
    path([(-22,0),(-15,0)],DIM)
    path([(15,0),(22,0)],DIM)

    # Distressed metal-type incisions (deterministic).
    rng=random.Random(1376)
    for _ in range(1500):
        x=rng.randrange(W); y=rng.randrange(H)
        r,g,b,a=im.getpixel((x,y))
        if a and (r>100) and rng.random()<.58:
            im.putpixel((x,y),(r,g,b,int(a*.33)))
    # This is explicitly a watermark, not a foreground illustration. Keep
    # every line under a quarter of its original opacity; the bright frame is
    # generated independently and is not affected.
    alpha=im.getchannel("A")
    im.putalpha(alpha.point(lambda a: round(a*.25)))
    return im

def frame():
    """Nine-slice engraved frame: 24px corners and repeating knot rail."""
    S=96
    im=Image.new("RGBA",(S,S))
    d=ImageDraw.Draw(im)
    d.rectangle((1,1,S-2,S-2),outline=(177,181,185,120),width=1)
    d.rectangle((5,5,S-6,S-6),outline=DIM,width=1)
    # Tiny alternating diamonds on each rail; no filled middle.
    for i in (27,39,51,63):
        d.line([(i,3),(i+3,1),(i+6,3),(i+3,5),(i,3)],fill=SILVER)
        d.line([(i,S-4),(i+3,S-2),(i+6,S-4),(i+3,S-6),(i,S-4)],fill=SILVER)
        d.line([(3,i),(1,i+3),(3,i+6),(5,i+3),(3,i)],fill=SILVER)
        d.line([(S-4,i),(S-2,i+3),(S-4,i+6),(S-6,i+3),(S-4,i)],fill=SILVER)
    # Layered wrought-iron knot brackets, mirrored onto all four corners.
    for ox,oy,sx,sy in [(0,0,1,1),(S-1,0,-1,1),(0,S-1,1,-1),(S-1,S-1,-1,-1)]:
        def corner(pts,col,width=1):
            d.line([(ox+sx*x,oy+sy*y) for x,y in pts],fill=col,width=width)
        corner([(2,23),(2,9),(9,2),(23,2)],BRIGHT,2)
        corner([(6,20),(6,11),(11,6),(20,6)],SILVER)
        corner([(4,14),(14,4),(22,12),(12,22),(4,14)],SILVER,2)
        corner([(9,14),(14,9),(19,14),(14,19),(9,14)],BRIGHT)
        corner([(1,23),(5,23),(9,19)],DIM)
    return im

def data_uri(image):
    out=io.BytesIO()
    image.save(out,format="PNG",optimize=True)
    return "data:image/png;base64,"+base64.b64encode(out.getvalue()).decode()

if __name__=="__main__":
    seal, border=engraving(),frame()
    if len(sys.argv)>1:
        target=Path(sys.argv[1])
        css=target.read_text()
        for token,img in (("seal",seal),("frame",border)):
            pattern=rf'(?<=--nx-{token}: url\(")(?:NX[A-Z_]+|data:image/png;base64,[A-Za-z0-9+/=]+)(?="\);)'
            css,n=re.subn(pattern,data_uri(img),css)
            if n!=1: raise ValueError(f"Expected one token for {token}, got {n}")
        target.write_text(css)
        # Exact artwork sources for documentation and inspection.
        seal.save(Path(__file__).with_name("sigil.png"), optimize=True)
        border.save(Path(__file__).with_name("frame.png"), optimize=True)

        # A contrast swatch, not a Spotify screenshot. Uses the exact shipped
        # typefaces and watermark on the Argent Carbon surface colour.
        fonts=target.parent/"fonts"
        plate=Image.new("RGBA",(700,360),(32,34,37,255))
        plate.alpha_composite(seal.resize((180,160), Image.Resampling.LANCZOS),(495,100))
        draw=ImageDraw.Draw(plate)
        draw.text((24,115),"Nocturnal rites",
                  font=ImageFont.truetype(str(fonts/"UnifrakturMaguntia-Book.ttf"),65),
                  fill="#e3e5e7")
        draw.text((28,198),"By the blackened silver archive",
                  font=ImageFont.truetype(str(fonts/"IMFeENrm28P.ttf"),27),
                  fill="#e3e5e7")
        plate.save(Path(__file__).with_name("watermark-preview.png"), optimize=True)
    else:
        print(data_uri(seal))
