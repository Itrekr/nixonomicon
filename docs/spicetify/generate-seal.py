#!/usr/bin/env python3
"""Generate an original astrological serpent plate and Malleus frame."""
from __future__ import annotations
import base64, io, math, random, re, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

SILVER = (227, 229, 231, 153)
BRIGHT = (227, 229, 231, 220)
DARK = (20, 21, 23, 235)
DIM = (177, 181, 185, 74)
EMBER = (255, 116, 23, 192)

def engraving():
    """Original astrological serpent plate, drawn as dry-point silver ink."""
    W, H, S = 960, 304, 6
    OUTPUT_SCALE = 3  # render true high-resolution geometry, not an upscaled PNG
    im = Image.new("RGBA", (W*S,H*S))
    d = ImageDraw.Draw(im)
    rng = random.Random(1479)
    INK = (178,182,187,190)
    FINE = (177,181,185,118)
    GHOST = (177,181,185,75)
    SHADE = (127,131,136,140)
    BODY = (40,43,47,210)
    LIGHT = (227,229,231,205)

    def xy(p):
        return tuple(round(v*S) for v in p)
    def line(points, fill=INK, width=1):
        d.line([xy(p) for p in points], fill=fill,
               width=max(1,round(width*S)), joint="curve")
    def polygon(points, fill=BODY, outline=None):
        d.polygon([xy(p) for p in points], fill=fill)
        if outline:
            line([*points,points[0]],outline,1.3)
    def ellipse(x,y,rx,ry,fill=INK,solid=False,width=1):
        box=(*xy((x-rx,y-ry)),*xy((x+rx,y+ry)))
        d.ellipse(box, fill=fill if solid else None,
                  outline=fill, width=max(1,round(width*S)))
    def diamond(x,y,r,fill=INK):
        line([(x,y-r),(x+r*.62,y),(x,y+r),(x-r*.62,y),(x,y-r)],fill)
    def star(x,y,r,fill=FINE):
        line([(x-r,y),(x+r,y)],fill)
        line([(x,y-r),(x,y+r)],fill)
        line([(x-r*.7,y-r*.7),(x+r*.7,y+r*.7)],fill,.65)
        line([(x-r*.7,y+r*.7),(x+r*.7,y-r*.7)],fill,.65)
    def glyph(kind,x,y,r=8):
        if kind in ("fire","water","air","earth"):
            s=1 if kind in ("fire","air") else -1
            line([(x,y-s*r),(x-r,y+s*r*.7),(x+r,y+s*r*.7),(x,y-s*r)],INK,1.2)
            if kind in ("air","earth"):
                line([(x-r*.85,y+s*r*.12),(x+r*.85,y+s*r*.12)],INK)
        elif kind=="sun":
            ellipse(x,y,r*.76,r*.76,INK)
            ellipse(x,y,1.7,1.7,LIGHT,True)
            for i in range(8):
                a=i*math.tau/8
                line([(x+r*math.cos(a),y+r*math.sin(a)),
                      (x+r*1.35*math.cos(a),y+r*1.35*math.sin(a))],FINE)
        elif kind=="moon":
            # Crescent, with the two cusps linked by a concave arc.
            pts=[(x+r*math.cos(a),y+r*math.sin(a)) for a in
                 [math.pi/2+i*math.pi/40 for i in range(41)]]
            pts += [(x-r*.42*math.sin(t),y-r*math.cos(t))
                    for t in [i*math.pi/40 for i in range(41)]]
            line(pts,INK,1.2)
        elif kind=="mercury":
            ellipse(x,y,r*.58,r*.58,INK)
            line([(x,y+r*.58),(x,y+r*1.45)],INK)
            line([(x-r*.42,y+r*1.1),(x+r*.42,y+r*1.1)],INK)
            line([(x-r*.65,y-r*1.2),(x-r*.45,y-r*.65),(x,y-r*.58),
                  (x+r*.45,y-r*.65),(x+r*.65,y-r*1.2)],INK)
        else: # salt
            ellipse(x,y,r*.85,r*.85,INK)
            line([(x-r*.85,y),(x+r*.85,y)],INK)

    # A two-rail manuscript cartouche with chamfered corners and tablet keys.
    for off,col in ((0,FINE),(6,GHOST)):
        l,t,r,b=26+off,28+off,W-26-off,H-28-off
        line([(l,t+12),(l+12,t),(r-12,t),(r,t+12),(r,b-12),
              (r-12,b),(l+12,b),(l,b-12),(l,t+12)],col,1)
    for x in (51,W-51):
        for y in (28,H-28):
            diamond(x,y,5,FINE)
    for x,kinds in ((51,("fire","air","earth","water")),
                    (W-51,("sun","mercury","moon","salt"))):
        l,r=x-17,x+17
        line([(l,57),(r,57),(r,247),(l,247),(l,57)],FINE)
        for i,k in enumerate(kinds):
            if i: line([(l,57+i*47.5),(r,57+i*47.5)],FINE)
            glyph(k,x,80.75+i*47.5,9)

    # Splayed astronomical meridians, reminiscent of copperplate charts.
    for i in range(5):
        edge=63+i*44.5
        pts=[]
        for j in range(241):
            u=j/240
            f=0.28+0.72*((u-.5)*2)**2
            y=152+(edge-152)*f
            pts.append((69+(W-138)*u,y))
        line(pts,GHOST if i!=2 else FINE,.75)
    # A very faint armillary, sectional meridians and graduated arcs.
    for rx,ry in ((77,94),(88,105)):
        ellipse(480,152,rx,ry,GHOST)
    for i in range(36):
        a=i*math.tau/36
        line([(480+91*math.cos(a),152+107*math.sin(a)),
              (480+(96 if i%3==0 else 94)*math.cos(a),
               152+(112 if i%3==0 else 109)*math.sin(a))],GHOST,.7)
    for x in (170,325,480,635,790):
        line([(x,35),(x,44)],FINE)
        line([(x,H-44),(x,H-35)],FINE)
    for i in range(7):
        x=270+i*70
        ellipse(x,43,4,4,FINE)
        if i not in (0,6):
            ellipse(x,43,4*math.sin(i*math.pi/6),4,GHOST,True)
        diamond(x,H-43,3,GHOST)
    star(212,42,5,FINE)
    star(856,262,5,FINE)

    # Continuous, tapering, winding snake; dense engraving marks trace its
    # curved surface, rather than a flat zig-zag or a Celtic knot.
    chart=im
    im=Image.new("RGBA", (W*S,H*S))
    d=ImageDraw.Draw(im)
    knots=[(128,113),(122,145),(117,180),(132,225),(170,229),
           (194,198),(192,115),(215,76),(250,75),(278,108),
           (274,172),(300,217),(335,216),(357,187),(357,126),
           (379,99),(412,108),(432,145),(435,184),(459,204),
           (489,195),(505,167),(511,118),(537,96),(569,103),
           (591,140),(590,188),(616,216),(649,216),(676,185),
           (671,115),(692,77),(727,77),(750,110),(748,187),
           (771,227),(810,229),(833,197),(829,128),(830,89),
           (847,65),(868,67),(873,83),(859,94),(850,83)]
    def catmull(p0,p1,p2,p3,t):
        return tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-e)*t*t
                         +(-a+3*b-3*c+e)*t*t*t)
                     for a,b,c,e in zip(p0,p1,p2,p3))
    pts=[]
    k=[knots[0],*knots,knots[-1]]
    for i in range(len(k)-3):
        for j in range(20):
            pts.append(catmull(*k[i:i+4],j/20))
    pts.append(knots[-1])
    # Resample by arc length so hatch density is consistent across bends.
    arc=[0.]
    for a,b in zip(pts,pts[1:]):
        arc.append(arc[-1]+math.dist(a,b))
    length=arc[-1]
    samples=[]
    j=1
    for s in [i*length/850 for i in range(851)]:
        while j<len(arc)-1 and arc[j]<s: j+=1
        t=(s-arc[j-1])/(arc[j]-arc[j-1])
        samples.append(tuple(a+(b-a)*t for a,b in zip(pts[j-1],pts[j])))
    def section(i):
        p=samples[i]
        a,b=samples[max(i-1,0)],samples[min(i+1,len(samples)-1)]
        dx,dy=b[0]-a[0],b[1]-a[1]
        mag=math.hypot(dx,dy)
        n=(-dy/mag,dx/mag); t=(dx/mag,dy/mag)
        u=i/(len(samples)-1)
        w=(16.5+1.4*math.cos(u*math.tau))*min(1,max(.055,(1-u)/.16)**.8)
        w*=.82+.18*min(1,u/.025)  # slender neck, then the original coils
        return p,n,t,w
    def surf(i,v,dx=0):
        p,n,t,w=section(max(0,min(i,len(samples)-1)))
        return (p[0]+n[0]*w*v+t[0]*dx,p[1]+n[1]*w*v+t[1]*dx)
    outer=[surf(i,1) for i in range(len(samples))]
    inner=[surf(i,-1) for i in range(len(samples))]
    polygon(outer+inner[::-1],BODY)
    # Fade the plate's drawn linework in through the neckline, rather than
    # tracing a hard rectangular edge beneath the realistic head.
    def neck_ink(color,i):
        t=min(1,max(0,(i-1)/22))
        return (*color[:3],round(color[3]*t*t*(3-2*t)))
    def neck_path(points,color,width):
        for i in range(1,24):
            line(points[i-1:i+1],neck_ink(color,i),width)
        line(points[23:],color,width)
    neck_path(outer,INK,1.3)
    neck_path(inner,INK,1.3)
    line([outer[-1],inner[-1]],INK,1)
    # Deeply etched sides, longitudinal contours and alternating scale rows.
    for v in (-.87,-.73,.73,.87):
        neck_path([surf(i,v) for i in range(len(samples))],SHADE,.63)
    for i in range(3,len(samples)-5,4):
        for side in (-1,1):
            v=side*(.4+rng.random()*.25)
            line([surf(i,side*.91),surf(i+3,v)],neck_ink(FINE,i),.65)
            if i%8==3:
                line([surf(i+1,side*.78),surf(i+3,side*.57)],neck_ink(SHADE,i),.6)
    # Rounded imbricated scales, staggered like the engraved scales of
    # medieval bestiary serpents. Interpolate the sampled spine for smooth
    # arcs even at the 3× output resolution.
    def surface(pos,v):
        i=max(0,min(int(pos),len(samples)-2))
        f=max(0,min(1,pos-i))
        a,b=surf(i,v),surf(i+1,v)
        return tuple(x+(y-x)*f for x,y in zip(a,b))
    for col,v in enumerate((-.57,-.19,.19,.57)):
        for i in range(5+(col%2)*2,len(samples)-8,5):
            arc=[surface(i+2.9*math.sin(math.pi*j/10),v-.19+.38*j/10)
                 for j in range(11)]
            line(arc,neck_ink(FINE,i),.68)
            if col in (0,3) and i%2:
                side=-1 if col==0 else 1
                line([surface(i+.6,v+side*.12),surface(i+2.1,v+side*.03)],neck_ink(SHADE,i),.5)
    for i in range(8,len(samples)-8,9):
        line([surf(i,-.92),surf(i+2,-.68)],neck_ink(LIGHT,i),.8)
    # Natural-history viper engraving. The source is an original generated
    # illustration of a closed-mouth snake head; no crown, fangs, or horns.
    # It faces right in the PNG. The rest of the plate is drawn in reverse
    # before the final flip, so the neck meets the first segment on the left.
    head=Image.open(Path(__file__).with_name("viper-head.png")).convert("RGBA")
    head=head.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    head=head.resize((104*S,79*S),Image.Resampling.LANCZOS)
    # Match the ink density to the hand-drawn coils; feather only the neck
    # over the first segment. No straight cutoff or visible join.
    alpha=head.getchannel("A")
    feather=Image.new("L",head.size)
    fd=ImageDraw.Draw(feather)
    for y in range(head.height):
        u=y/(head.height-1)
        strength=.87*min(1,max(0,(1-u)/.20))
        fd.line((0,y,head.width-1,y),fill=round(255*strength))
    head.putalpha(ImageChops.multiply(alpha,feather))
    im.alpha_composite(head,(39*S,49*S))

    # Leave a clear gutter between the head and the elemental tablet.
    snake=im.crop((37*S,0,880*S,H*S)).resize((800*S,H*S), Image.Resampling.LANCZOS)
    chart.alpha_composite(snake,(80*S,0))
    im=chart

    # Dust and interrupted ink; do not make a solid, bright block.
    for _ in range(120000):
        x=rng.randrange(W*S); y=rng.randrange(H*S)
        r,g,b,a=im.getpixel((x,y))
        if a and r>100 and rng.random()<.63:
            im.putpixel((x,y),(r,g,b,int(a*.24)))
    im=im.resize((W*OUTPUT_SCALE,H*OUTPUT_SCALE),Image.Resampling.LANCZOS)
    # Cap watermark luminance before the CSS scrim. No bright/text-like marks.
    # Monochrome dry-point plate: one silver ink and quantised coverage.
    # Dark etching becomes negative space and the embedded PNG stays compact.
    r,g,b,alpha=im.split()
    intensity=ImageChops.lighter(ImageChops.lighter(r,g),b)
    intensity=intensity.point(lambda v: round(255*min(1,max(0,(v-27)/204))))
    mask=ImageChops.multiply(intensity,alpha)
    # Palette optimisation: 33 levels of the same low-opacity silver ink.
    # Keeps the 2880×912 lossless embedded image compact.
    mask=mask.point(lambda v: min(32,round(v*.34/2)))
    plate=Image.frombytes("P",im.size,mask.tobytes())
    plate.putpalette([205,208,211]*256)
    plate.info["transparency"]=bytes([min(64,i*2) for i in range(256)])
    return plate.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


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
    serpent, border=engraving(),frame()
    if len(sys.argv)>1:
        target=Path(sys.argv[1])
        css=target.read_text()
        for token,img in (("serpent",serpent),("frame",border)):
            pattern=rf'(?<=--nx-{token}: url\(")(?:NX[A-Z_]+|data:image/png;base64,[A-Za-z0-9+/=]+)(?="\);)'
            css,n=re.subn(pattern,data_uri(img),css)
            if n!=1: raise ValueError(f"Expected one token for {token}, got {n}")
        target.write_text(css)
        # Exact artwork sources for documentation and inspection.
        serpent.save(Path(__file__).with_name("serpent.png"), optimize=True)
        border.save(Path(__file__).with_name("frame.png"), optimize=True)

        # A contrast swatch, not a Spotify screenshot. Uses the exact shipped
        # typefaces and watermark on the Argent Carbon surface colour.
        fonts=target.parent/"fonts"
        plate=Image.new("RGBA",(1440,480),(32,34,37,255))
        plate.alpha_composite(serpent.convert("RGBA").resize(plate.size, Image.Resampling.LANCZOS))
        # Same top-to-bottom ink wash as the shipped CSS. Unlike the old
        # horizontal fade, it keeps the entire snake visible under the title.
        scrim=Image.new("RGBA",plate.size)
        wash=ImageDraw.Draw(scrim)
        for y in range(plate.height):
            a=round(255*(.24+.14*y/(plate.height-1)))
            wash.line((0,y,plate.width-1,y),fill=(20,21,23,a))
        plate.alpha_composite(scrim)
        draw=ImageDraw.Draw(plate)
        draw.text((54,165),"Nocturnal rites",
                  font=ImageFont.truetype(str(fonts/"UnifrakturMaguntia-Book.ttf"),104),
                  fill="#e3e5e7")
        draw.text((60,282),"By the blackened silver archive",
                  font=ImageFont.truetype(str(fonts/"IMFeENrm28P.ttf"),43),
                  fill="#e3e5e7")
        plate.convert("RGB").save(Path(__file__).with_name("watermark-preview.png"), optimize=True)
    else:
        print(data_uri(serpent))
