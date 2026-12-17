from pathlib import Path
from math import sin,cos,pi
p=Path(__file__).parent
C='#bdbab1'
def svg(name,body):
    (p/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 640"><g fill="none" stroke="{C}" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')
def circ(r,w=1,opacity=1):return f'<circle cx="320" cy="320" r="{r}" stroke-width="{w}" opacity="{opacity}"/>'
def point(r,a):return (320+r*cos(a),320+r*sin(a))
def line(r,s,a,w=1):
    x,y=point(r,a); X,Y=point(s,a);return f'<path d="M{x:.3f} {y:.3f}L{X:.3f} {Y:.3f}" stroke-width="{w}"/>'
def diamond(r,a,z):
    x,y=point(r,a); return f'<path d="M{x} {y-z}l{z} {z} -{z} {z} -{z} -{z}Z" stroke-width="1.5"/>'
outer=circ(292,1.2,.6)+circ(280,2)+circ(253,1,.65)
for i in range(96):outer+=line(280,270 if i%4==0 else 275,i*pi/48,1.5 if i%4==0 else .7)
for i in range(12):outer+=diamond(263,i*pi/6,4)
svg('outer.svg',outer)
mid=circ(241,1.4)+circ(203,1.2,.7)
patterns=['M0 -9V9 M0 -9L8 -2 0 3','M-6 -9L6 0 -6 9 M0 -9V9','M0 -9V9 M0 -5L-7 1 M0 0L7 6','M-7 -8L7 8 M7 -8L-7 8','M0 -10L7 0 0 10 -7 0Z','M-7 -8H7L-7 8H7']
for i in range(24):
    a=i*15;mid+=f'<g transform="translate(320 320) rotate({a}) translate(0 -222)"><path d="{patterns[i%6]}" stroke-width="1.9"/></g>'
svg('middle.svg',mid)
inner=circ(190,2)+circ(168,1,.65)+circ(132,1,.65)
for i in range(6):
    a=i*pi/3; x,y=point(180,a); inner+=f'<circle cx="{x}" cy="{y}" r="5" fill="{C}" stroke="none"/>'
for phase in (0,pi):
    pts=[point(161,-pi/2+phase+i*2*pi/3) for i in range(3)];inner+='<polygon points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)+'" stroke-width="1.3" opacity=".55"/>'
svg('inner.svg',inner)
svg('eye.svg','<path d="M211 320Q320 215 429 320Q320 425 211 320Z" fill="#d5d0c4" stroke="#d5d0c4" stroke-width="3"/><circle cx="320" cy="320" r="49" fill="#242425" stroke="#171719" stroke-width="3"/><circle cx="320" cy="320" r="38" stroke-width="1.2" opacity=".65"/><path d="M320 288L342 320 320 352 298 320Z" fill="#0c0c0d" stroke="#9a968c" stroke-width="1.1"/>')
svg('lid.svg','<path d="M211 320Q320 357 429 320" stroke-width="4"/>')
