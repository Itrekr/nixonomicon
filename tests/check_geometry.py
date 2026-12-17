"""Numerical layout-budget regression check; does not execute QML."""
import math
from itertools import product

SIZES = [(270,38),(440,446),(320,80),(460,286),(380,326),(440,174),(420,186),(420,164),(380,390)]
def inset(w,h):
    return math.ceil(min(w/8,h*.35,14)+min(w/5,h*.44,24)+8)
count=0
for start,end in product(SIZES,repeat=2):
    for t in range(361):
        def ease(t,d): return 1-(1-min(t/d,1))**3
        w=start[0]+(end[0]-start[0])*ease(t,320)
        h=start[1]+(end[1]-start[1])*ease(t,360)
        margin=inset(w,h)
        inner=w-2*margin
        header=min(194,inner)
        side=min(64,(header-54)/2)
        assert header >= 54+2*44, (start,end,t,header)
        assert side >= 44, (start,end,t,side)
        assert 1+34 <= h
        assert (w-header)/2 >= margin-1e-8
        assert h-min(w/8,h*.35,14)-min(w/5,h*.44,24) >=0
        count+=1
for w,h in SIZES:
    print(f'{w}x{h}: interior={w-2*inset(w,h)}; body={max(0,h-60)}')
print(f'Passed {count} interpolated geometry samples')
