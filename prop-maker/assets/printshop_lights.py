"""Closed, seam-cut lights. Each attachment grows out of an open socket."""
from itertools import accumulate
from math import cos, dist, sin, tan, tau

from geometry import add, sub, unit
from surface import Surface


def _socket(s, outer, rim, mat, links, smooth=False):
    """Bridge a hole to a round rim, accommodating one or two rim edges per side."""
    s.seam(rim, closed=True)
    for i, a in enumerate(outer):
        j = (i+1) % len(outer)
        b = outer[j]
        lo, hi = links[i], links[j]
        if (lo+1) % len(rim) == hi:
            s.face([a, b, rim[hi], rim[lo]], mat, smooth=smooth)
        else:
            mid = rim[lo+1]
            s.face([a, b, mid], mat, smooth=smooth)
            s.face([a, mid, rim[lo]], mat, smooth=smooth)
            s.face([b, rim[hi], mid], mat, smooth=smooth)


def _window(a, b, i, step=1):
    # Six edges left by two adjacent missing quads.
    return [ring[k % len(ring)] for ring, d in ((a, step), (b, -step))
            for k in (i-d, i, i+d)]


def lamp(m):
    s = Surface()
    step = tau/16
    profile = [(0,.101), (.03,.105), (.103,.084), (.121,.085), (.137,.066),
               (.267,.066), (.267,.084), (.289,.084), (.307,.061)]
    rings = [s.loop((r*cos(i*step),y,r*sin(i*step)) for i in range(16)) for y,r in profile]
    guards = (2,6,10,14)
    holes = [j for i in guards for j in (i-1,i)]
    gaps = {1:[11,12], 3:holes, 5:holes, 6:[7,8,15,0]}
    tiles = ["rubber","ochre","frame","frame","lens","frame","frame","ochre"]
    for j,key in enumerate(tiles):
        # The flat underside can stay in one planar chart around the lens opening.
        s.bridge(rings[j], rings[j+1], key, skip=gaps.get(j,()),
                 cut=None if j==5 else 4, smooth=j!=5, uv=(0,1))
    for j in (0,3,4,5,6,7,8):
        s.seam(rings[j], closed=True)
    s.face(rings[0], "rubber")
    s.face(rings[-1], "ochre")

    # Conform the switch to the two facets of the tapered base.
    circle = [(.021*cos(tau*(i-5)/12), .069+.021*sin(tau*(i-5)/12)) for i in range(12)]
    slope = (.105-.084)/(.103-.03)
    bevel = tan(step/2)
    root = s.loop((x,y,-.105+(y-.03)*slope+abs(x)*bevel) for x,y in circle)
    tip = s.loop((x,y,-.101) for x,y in circle)
    _socket(s, _window(rings[1],rings[2],12), root, "ochre", range(0,12,2), True)
    s.bridge(root, tip, "frame", cut=2, uv=(0,1))
    s.seam(tip, closed=True)
    s.face(tip, "frame")

    # Each guard connects the sloping lower lip to the underside of the lid.
    for i in guards:
        c,d = cos(i*step), sin(i*step)
        bottom, top = [], []
        for j in range(6):
            angle = tau*(j-1)/6
            r,t = .0745+.005*cos(angle), .005*sin(angle)
            x,z = r*c-t*d, r*d+t*c
            y = .121+(.085-r-abs(t)*bevel)*.016/.019
            bottom.append(s.vert((x,y,z)))
            top.append(s.vert((x,.267,z)))
        for rim,a,b in ((bottom,3,4), (top,6,5)):
            s.bridge(_window(rings[a],rings[b],i),rim,"frame",smooth=a==3)
            s.seam(rim, closed=True)
        s.bridge(bottom,top,"zinc",cut=4,uv=(0,1))

    # The handle's end rings lie on the lid itself. The swept section has no end caps.
    path = [(-.084,.278,0),(-.094,.3092,0),(-.101,.317,0),(-.088,.403,0),(-.04,.426,0)]
    path += [(-x,y,0) for x,y,_ in reversed(path)]
    lengths = list(accumulate((dist(a,b) for a,b in zip(path,path[1:])), initial=0))
    v = [d/lengths[-1] for d in lengths]
    tube = []
    section = [(.008*sin(tau*(i-3)/8), -.008*cos(tau*(i-3)/8)) for i in range(8)]
    for i,p in enumerate(path):
        x,y,_ = p
        if i in (0,len(path)-1):
            side = -1 if i==0 else 1
            rim = s.loop((x-side*abs(z)*bevel,y+h,z) for h,z in section)
            hole = _window(rings[6],rings[7],8 if side<0 else 0,-side)
            _socket(s,hole,rim,"frame",[0,1,2,4,5,6],True)
        else:
            dx,dy,_ = unit(add(unit(sub(p,path[i-1])),unit(sub(path[i+1],p))))
            rim = s.loop((x+dy*h,y-dx*h,z) for h,z in section)
        if tube:
            s.bridge(tube,rim,"black",cut=7,smooth=True,uv=(v[i-1],v[i]))
        tube = rim
    s.finish(m)


def pendant(m):
    s = Surface()
    # Traverse the housing, lower lip and diffuser as a single section along X.
    def section(x, half):
        return s.loop((x,y,z) for z,y in half+[(-z,y) for z,y in reversed(half)])

    body = [(.0975,-.203),(.1115,-.217),(.1115,-.261),
            (.087,-.275),(.087,-.2975),(.069,-.3155)]
    trim = [(.103,-.205),(.116,-.218),(.116,-.260),
            (.109,-.275),(.107,-.301),(.090,-.318)]
    inset = [(z*.93,(y+.263)*.858-.263) for z,y in trim]
    beam = [section(x,body) for x in (-.5015,-.2785,.2785,.5015)]
    tiles = ["frame"]*3+["lens"]*5+["frame"]*4
    for i,(a,b) in enumerate(zip(beam,beam[1:])):
        s.bridge(a,b,tiles,skip=[11] if i!=1 else [],cut=0)
        s.seam([a[11],b[11]])
    for side, end in ((-1,beam[0]), (1,beam[-1])):
        s.seam(end,closed=True)
        for x,profile in [(.5175,trim),(.5635,trim),(.5725,inset)]:
            rim = section(side*x,profile)
            s.bridge(end,rim,"ochre",cut=0)
            end = rim
        s.seam(end,closed=True)
        s.face(end,"ochre")

    # Top openings continue through the rods up to the chamfered ceiling pads.
    for x,a,b in ((-.39,beam[0],beam[1]),(.39,beam[2],beam[3])):
        def shaft(y):
            return s.loop((x+.016*cos(tau*(i-3)/8), y, .016*sin(tau*(i-3)/8))
                          for i in range(8))

        def pad(y,w,d):
            return s.loop((x+u*w,y,v*d) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)))

        bottom, top = shaft(-.203),shaft(-.038)
        _socket(s,[a[11],b[11],b[0],a[0]],bottom,"frame",range(0,8,2))
        s.bridge(bottom,top,"black",cut=5,smooth=True,uv=(0,1))
        rim = pad(-.038,.0595,.06)
        _socket(s,rim,top,"zinc",range(0,8,2))
        s.seam(rim,closed=True)
        for y,w,d in [(-.033,.0645,.065),(-.005,.0645,.065),(0,.0595,.06)]:
            cap = pad(y,w,d)
            s.bridge(rim,cap,"zinc",cut=3)
            rim = cap
        s.face(rim,"zinc")
        s.seam(rim,closed=True)
    s.finish(m)
