"""Original monochrome landscape, deterministic, no network resources."""
from PIL import Image, ImageDraw
import math
from pathlib import Path
w,h=2880,1920
im=Image.new('RGB',(w,h),(240,240,240))
d=ImageDraw.Draw(im)
# Layered soft ridgelines: broad low-frequency contours, no visual noise.
for base, amp, tone, phase in [(0.56,.022,221,2),(0.61,.028,191,4),(0.65,.048,94,1.4),(0.71,.054,48,3),(0.82,.042,27,5),(0.91,.039,9,2.1)]:
    points=[]
    for x in range(0,w+1,4):
        t=x/w
        y=h*(base+amp*(.67*math.sin(5.5*t+phase)+.28*math.sin(13*t+phase*2)+.09*math.sin(29*t+phase)))
        points.append((x,round(y)))
    d.polygon(points+[(w,h),(0,h)],fill=(tone,)*3)
im.save(Path(__file__).with_name('wallpaper.png'),optimize=True)
