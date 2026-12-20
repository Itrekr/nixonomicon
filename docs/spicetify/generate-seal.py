#!/usr/bin/env python3
"""Compile the complete alchemical serpent engraving and Malleus frame."""
from __future__ import annotations
import base64, io, re, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

SILVER = (227, 229, 231, 153)
BRIGHT = (227, 229, 231, 220)
DARK = (20, 21, 23, 235)
DIM = (177, 181, 185, 74)
EMBER = (255, 116, 23, 192)

def engraving():
    """Compile one complete natural-history engraving into an Argent watermark.

    The bundled source is a single generated image of the entire serpent and
    its chart. No individually drawn body, pasted-in head, or separate scale
    texture is used. Only uniform tonal treatment and resizing are applied.
    """
    source=Image.open(Path(__file__).with_name("serpent-engraving-source.png")).convert("RGBA")
    source=source.resize((2880,912),Image.Resampling.LANCZOS)
    r,g,b,alpha=source.split()
    # Translate the grayscale engraving into a single silver ink. The floor
    # ensures that the faint dark celestial lines do not disappear completely.
    intensity=ImageChops.lighter(ImageChops.lighter(r,g),b)
    coverage=intensity.point(lambda value: round(255*(.055+.195*value/255)))
    mask=ImageChops.multiply(alpha,coverage)
    mask=mask.point(lambda value: min(32,round(value/2)))
    plate=Image.frombytes("P",source.size,mask.tobytes())
    plate.putpalette([205,208,211]*256)
    plate.info["transparency"]=bytes([min(64,i*2) for i in range(256)])
    return plate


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
