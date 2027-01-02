"""Small, connected castings and fittings used by both engine banks.

Reduce the number of rails on flat flanges. A hole, bolt, or reinforcing
rib replaces a patch in the casting, keeping its boundary indices.
"""
from math import cos, sin, tau

from geometry import add, corner, cross, dot, mix, mul, sub, unit
from patterns import panel_profile


def strip(s, ends, row, mat):
    """Terminate an odd number of segments against one flat edge."""
    a, b = ends
    mid = len(row)//2
    s.face([a,b,row[mid],row[mid-1]], mat)
    for i in range(1,mid):
        s.face([a,row[i],row[i-1]], mat)
        s.face([b,row[-i-1],row[-i]], mat)


def border(s, rim, sides, mat):
    """Return four straight runs to eight corners without cutting the sides."""
    for i, row in enumerate(sides):
        a, b = rim[2*i:2*i+2]
        strip(s, (a,b), row, mat)
        s.face([rim[2*i-1],a,row[0]], mat)


def panel_grid(s, rim, at, zs, levels, depth, mat):
    rows = [s.loop(at(z,h,depth) for z in zs) for h in levels]
    border(s,rim,[rows[0],[r[-1] for r in rows],rows[-1][::-1],
                   [r[0] for r in reversed(rows)]],mat)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(len(zs)-1):
            yield i,j,[a[i],a[i+1],b[i+1],b[i]]


def hex_seat(s, opening, ring, mat):
    for i,(j,k) in enumerate(((0,1),(2,2),(3,4),(5,5))):
        s.face([opening[i],ring[j],ring[j-1]],mat)
        edge = [opening[i],opening[(i+1)%4],ring[k]]
        s.face(edge+[ring[j]] if j!=k else edge,mat)
    s.seam(ring,closed=True)


def stud(s, opening, mat, normal, scale=1):
    """A captive hex washer, steel nut and turned bevel on a flat pad."""
    a,b,c,d = (s.verts[v] for v in opening)
    center = mix(a,c,.5)
    horiz, vert = unit(sub(b,a)), unit(sub(d,a))

    def hexagon(r,h):
        r,h = r*scale,h*scale
        p = add(center,mul(normal,h))
        return s.loop(add(p,add(mul(horiz,r*cos(t)),mul(vert,r*sin(t))))
                      for t in ((i-2)*tau/6 for i in range(6)))

    ring = hexagon(.0084,0)
    hex_seat(s,opening,ring,mat)
    for radius, height, metal in ((.0084,.0017,"steel"), (.0069,.0021,"alloy"),
                                  (.0069,.0062,"polished"), (.0056,.0072,"silver")):
        nxt = hexagon(radius,height)
        s.bridge(ring,nxt,metal,cut=0)
        ring = nxt
    s.seam(ring,closed=True)
    s.face(ring,"alloy")


def ribs(s, cell, normal, mat, count):
    """Raise narrow ribs locally, leaving the end walls at eight rails."""
    a,b,c,d = (s.verts[v] for v in cell)
    inset = mul(unit(sub(b,a)),.004)
    left, right = [], []
    prev = cell[:2]
    for i in range(count):
        for delta in (-.22,.22):
            t = (i+.5+delta)/count
            left.append(s.vert(add(mix(a,d,t),inset)))
            right.append(s.vert(sub(mix(b,c,t),inset)))
        s.face([*prev,right[-2],left[-2]],mat)
        port = [left[-2],right[-2],right[-1],left[-1]]
        crest = panel_profile(s,port,normal,[(.0015,.0045,mat)],cuts=range(4),seam_end=False)
        s.face(crest,"finEdge")
        prev = [left[-1],right[-1]]
    s.face([*prev,cell[2],cell[3]],mat)
    strip(s,(cell[0],cell[3]),left,mat)
    strip(s,(cell[1],cell[2]),right,mat)


def reduce_ring(s, outer, inner, mat):
    """Reduce twelve sides to six on the flat face of a sleeve."""
    for i,a in enumerate(inner):
        b = inner[(i+1)%6]
        c,d,e = (outer[j%12] for j in (2*i,2*i+1,2*i+2))
        s.face([c,d,b,a],mat)
        s.face([d,e,b],mat)
    s.seam(inner,closed=True)


def hose(s, root, end, curves, radius, material):
    """Parallel transport a round section between two existing socket rims.

    Each cubic supplies its two controls, destination and sample count.
    The final section reuses the nearest matching rail of the other socket.
    """
    def center(ring):
        return tuple(sum(s.verts[i][j] for i in ring)/len(ring) for j in range(3))

    p = center(root)
    tangent = unit(sub(curves[0][0],p))
    axis = unit(sub(s.verts[root[0]],p))
    n = len(root)
    if n != len(end):
        raise ValueError("Match the two hose sockets")
    reverse = dot(cross(axis,sub(s.verts[root[1]],p)),tangent)<0
    if reverse:
        root = root[:1]+root[:0:-1]
    s.seam(root,closed=True)
    s.seam(end,closed=True)
    for k,(a,b,q,count) in enumerate(curves):
        if q is None:
            q = center(end)
        for j in range(1,count+1):
            t = j/count
            left = mix(mix(p,a,t),mix(a,b,t),t)
            right = mix(mix(a,b,t),mix(b,q,t),t)
            origin = mix(left,right,t)
            direction = unit(sub(right,left))
            scale = dot(axis,direction)/(1+dot(tangent,direction))
            axis = unit(sub(axis,mul(add(tangent,direction),scale)))
            tangent = direction
            side = cross(tangent,axis)
            if k==len(curves)-1 and j==count:
                start = max(range(n),key=lambda i: dot(axis,sub(s.verts[end[i]],origin)))
                step = 1 if dot(side,sub(s.verts[end[(start+1)%n]],origin))>0 else -1
                nxt = [end[(start+i*step)%n] for i in range(n)]
            else:
                nxt = s.loop(corner(origin,axis,side,radius*cos(a),radius*sin(a))
                             for a in (i*tau/n for i in range(n)))
            s.bridge(root,nxt,material,smooth=True,cut=0,uv=(0,1))
            root = nxt
        p = q
