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
    knots=[(125,115),(122,145),(117,180),(132,225),(170,229),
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
        return p,n,t,w
    def surf(i,v,dx=0):
        p,n,t,w=section(max(0,min(i,len(samples)-1)))
        return (p[0]+n[0]*w*v+t[0]*dx,p[1]+n[1]*w*v+t[1]*dx)
    outer=[surf(i,1) for i in range(len(samples))]
    inner=[surf(i,-1) for i in range(len(samples))]
    polygon(outer+inner[::-1],BODY,INK)
    # Deeply etched sides, longitudinal contours and alternating scale rows.
    for v in (-.87,-.73,.73,.87):
        line([surf(i,v) for i in range(len(samples))],SHADE,.63)
    for i in range(3,len(samples)-5,4):
        for side in (-1,1):
            v=side*(.4+rng.random()*.25)
            line([surf(i,side*.91),surf(i+3,v)],FINE,.65)
            if i%8==3:
                line([surf(i+1,side*.78),surf(i+3,side*.57)],SHADE,.6)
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
            line(arc,FINE,.68)
            if col in (0,3) and i%2:
                side=-1 if col==0 else 1
                line([surface(i+.6,v+side*.12),surface(i+2.1,v+side*.03)],SHADE,.5)
    for i in range(8,len(samples)-8,9):
        line([surf(i,-.92),surf(i+2,-.68)],LIGHT,.8)
    # Crowned serpent of a medieval bestiary: a low brow, long rounded
    # reptilian muzzle, almond-shaped eye and a split tongue. Curves rather
    # than polygonal corners give the face the irregularity of an engraving.
    def cubic(start, controls):
        pts=[start]
        a=start
        for b,c,e in controls:
            for j in range(1,21):
                u=j/20; v=1-u
                pts.append(tuple(v**3*p+3*v*v*u*q+3*v*u*u*r+u**3*s
                                 for p,q,r,s in zip(a,b,c,e)))
            a=e
        return pts
    def curve(start, controls, fill=INK, width=1):
        line(cubic(start,controls),fill,width)

    profile=cubic((139,129),[
        ((143,109),(140,89),(133,75)),
        ((128,63),(118,55),(106,56)),
        ((95,55),(92,62),(86,67)),
        ((77,71),(65,70),(56,74)),
        ((52,76),(51,78),(56,81)),
        ((63,84),(82,81),(93,84)),
        ((84,87),(76,92),(65,90)),
        ((61,88),(59,92),(64,95)),
        ((73,100),(85,101),(96,101)),
        ((105,103),(110,116),(108,129)),
    ])
    polygon(profile,BODY)
    # No closing outline across the throat: it joins the first coil.
    line(profile,INK,1.35)
    curve((136,122),[((136,104),(132,89),(124,79)),
                     ((119,71),(115,69),(111,67))],LIGHT,.87)
    curve((111,124),[((109,113),(106,103),(98,97))],FINE,.8)
    # A long muzzle, nostril, arched brow and softly pointed reptilian eye.
    curve((59,76),[((69,75),(79,74),(87,70))],FINE,.8)
    ellipse(58.5,77.3,1.7,.85,INK,True)
    curve((90,68),[((96,65),(102,65),(108,68))],LIGHT,.85)
    eye=cubic((94,70),[((98,68),(103,68),(106,69)),
                       ((103,72.7),(99,74),(94,70))])
    polygon(eye,(121,124,128,165),INK)
    ellipse(100.2,70.4,.85,1.7,LIGHT,True)
    for x in range(94,108,2):
        curve((x,65.8),[((x+1,65),(x+1.6,63),(x+2.1,62))],SHADE,.52)
    # Dense fine graver strokes in the brow, snout and jaw shadows.
    for j in range(10):
        x=60+j*2.7
        y=78.4-.11*j
        curve((x,y),[((x+1,y+.6),(x+1.8,y+1),(x+2,y+2.1))],SHADE,.47)
    for j in range(8):
        x=66+j*3
        y=94.4+.22*j
        curve((x,y),[((x+1.6,y-1),(x+2.1,y-2),(x+2.5,y-3))],SHADE,.55)
    for j in range(6):
        x=100+j*1.7
        curve((x,91+j*.83),[((x+1,89+j*.8),(x+1.8,87+j*.75),(x+2,85+j*.8))],SHADE,.55)
    curve((109,71),[((111,75),(109,80),(105,83))],FINE,.8)
    curve((86,76),[((92,75),(97,76),(101,79))],SHADE,.7)
    curve((73,85),[((79,85),(84,83),(91,84))],LIGHT,.85)
    curve((65,95),[((74,98),(87,98),(95,94))],FINE,.8)
    # Tiny fangs inside the mouth, and a narrow, curved forked tongue.
    polygon([(69,83.5),(71.5,83.3),(70.5,87.0)],LIGHT)
    polygon([(84,83.5),(86.5,83.4),(85,86.2)],FINE)
    curve((79,87),[((68,85),(59,86),(48,87))],INK,.85)
    curve((48,87),[((45.7,85),(43,84),(41,84))],INK,.8)
    curve((48,87),[((45,89),(42.5,90),(40,90))],INK,.8)
    # Fine cheek hatching and overlapping neck scales continue the body.
    for j in range(7):
        x=79+j*3
        curve((x,95-j*.12),[((x+1,94),(x+2,93),(x+3,92))],SHADE,.52)
    for row in range(7):
        cy=79+row*6
        for col in range(3):
            cx=111+col*7+((row%2)*2.5)
            if cx>132 or (row<2 and col==0): continue
            if (row==0 and col==2): continue
            curve((cx-2.8,cy-2.6),[((cx-2.6,cy+.2),(cx,cy+3.1),(cx+2,cy+3.3)),
                                 ((cx+3.4,cy+1.9),(cx+4,cy-.1),(cx+3.8,cy-2.7))],FINE,.7)
    for j in range(9):
        x=112+j*2.7
        curve((x,126),[((x-1,123),(x-.5,120),(x+1,117))],SHADE,.65)
    # A low manuscript-style coronet: three fleurons over a curved,
    # gemmed band. Shorter and more ornamental than a cartoon crown.
    crown=[(95,55),(93,44),(96,46),(99,46),(100,41),(102,39),
           (104,42),(105,47),(108,47),(110,42),(113,38),
           (115,42),(116,47),(120,48),(122,43),(124,41),
           (126,44),(127,49),(132,47),(130,59)]
    band=cubic((130,59),[((120,62),(104,59),(95,55))])
    polygon(crown+band[1:],BODY,INK)
    curve((95,50),[((104,54),(118,56),(130,54))],LIGHT,.95)
    curve((96,53),[((106,57),(119,59),(130,57))],FINE,.8)
    for x,y in ((101,52),(112,54),(123,54)):
        diamond(x,y,1.8,LIGHT)
    for x,y in ((102,39),(113,38),(124,41)):
        ellipse(x,y,1.25,1.25,INK,True)
    for x in range(98,130,2):
        curve((x,55),[((x,54),(x+1,53),(x+1,52))],SHADE,.46)
    for x,y in ((102,43),(113,42),(124,45)):
        curve((x,y),[((x-1,y+1),(x-1,y+3),(x,y+4))],FINE,.59)
        curve((x,y+4),[((x+1,y+3),(x+1,y+1),(x,y))],FINE,.59)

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
