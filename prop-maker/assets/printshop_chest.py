"""A cabinet drawn from the perimeter of a single shell, including both side grips."""
from math import cos, pi, sin

from surface import Surface


def _rim(s, y, w=.4795, d=.284, c=.018):
    # Halfway points on each long edge divide the underside into four foot sockets.
    outline = [(-w+c, -d), (0, -d), (w-c, -d), (w, -d+c), (w, 0), (w, d-c)]
    return s.loop((x, y, z) for x, z in outline + [(-x, -z) for x, z in outline])


def _feet(s, bottom):
    middle = s.vert((0, .096, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            start = 1 if sz < 0 else 7
            sector = [bottom[(start-sx*sz*i) % 12] for i in range(4)] + [middle]
            outline = [(.380, .268), (.458, .268), (.466, .260), (.466, .184), (.380, .184)]
            root = s.loop((sx*x, .096, sz*z) for x,z in outline)
            tip = s.loop((sx*x, 0, sz*z) for x,z in outline)
            s.bridge(sector, root, "frame")
            s.bridge(root, tip, "black", cut=4)
            s.face(tip, "black")
            s.seam(root, closed=True)
            s.seam(tip, closed=True)


def _drawer(s, opening, y, h, paint):
    def section(y0, w, r, z):
        return s.loop((x, y0+dy, z) for x,dy in
                      [(-w,-r), (w,-r), (w,r), (-w,r)])

    def artwork(ids, mat, w, h, cy):
        # The handle socket cuts a hole in the printed face, not in the artwork's UV frame.
        s.face(ids, mat, uv=[(.5+s.verts[i][0]/w, .5+(s.verts[i][1]-cy)/h) for i in ids])

    root = section(y, .434, h/2, -.284)
    lip = section(y, .434, h/2, -.3025)
    front = section(y, .427, h/2-.007, -.3095)
    # Terminate the two centre lines in the surrounding flat metal.
    for i, j in ((0,0), (3,2)):
        a,b,c = opening[i:i+3]
        s.face([a,b,root[j]], "frame")
        s.face([b,c,root[j+1]], "frame")
        s.face([b,root[j+1],root[j]], "frame")
        s.face([c,opening[(i+3)%6],root[(j+2)%4],root[j+1]], "frame")
    s.bridge(root, lip, "enamel", cut=0)
    s.bridge(lip, front, "enamel", cut=0)
    cy = y+.18*h
    base = section(cy, .345, .019, -.3095)
    edge = section(cy, .345, .019, -.356)
    grip = section(cy, .339, .013, -.362)
    for i in range(4):
        j = (i+1) % 4
        artwork([front[i], front[j], base[j], base[i]], paint, .854, h-.014, y)
    s.bridge(base, edge, "black", cut=0)
    s.bridge(edge, grip, "black", cut=0)
    artwork(grip, "trim", .678, .026, cy)
    for loop in (root, front, base, grip):
        s.seam(loop, closed=True)


def _rail(s, side, low, high):
    # Tube ends replace two panels on the side. The grip is open through the middle.
    x = .5458995-.014
    spine = [(.4795, -.178, 0), (x-.025, -.178, 0),
             (x-.00732, -.17068, pi/4), (x, -.153, pi/2)]
    spine += [(u,-z,pi-a) for u,z,a in reversed(spine)]
    rings = []
    for u,z,a in spine:
        rings.append(s.loop((side*(u-.014*sin(a)*sin(t)), .817+.014*cos(t), z+.014*cos(a)*sin(t))
                            for t in (i*pi/4 for i in range(8))))
    for i, (a,b) in enumerate(zip(rings,rings[1:])):
        s.bridge(a,b,"zinc", cut=4, smooth=True, uv=(i/7,(i+1)/7))
    outer = [3,4,5] if side > 0 else [11,10,9]
    for end, a, b in ((rings[0],outer[0],outer[1]), (rings[-1],outer[2],outer[1])):
        corners = [high[b], low[b], low[a], high[a]]
        for i, p in enumerate(corners):
            j = 2*i
            q = corners[(i+1)%4]
            s.face([p, end[j], end[j+1]], "frame")
            s.face([p, end[j+1], end[(j+2)%8]], "frame")
            s.face([p, q, end[(j+2)%8]], "frame")
        s.seam(end, closed=True)


def chest(m):
    s = Surface()
    rows = [_rim(s,y) for y in (.096,.4035,.604,.785,.906)]
    _feet(s, rows[0])
    drawers = [(.265,.257),(.503,.183),(.697,.163),(.844,.103)]
    for i, (y,h) in enumerate(drawers):
        low, high = rows[i:i+2]
        skip = (0,1,3,4,9,10) if i==3 else (0,1)
        s.bridge(low, high, "frame", cut=8, skip=skip)
        _drawer(s, low[:3]+high[2::-1], y, h, "label" if i==0 else "enamel")
    for side in (-1,1):
        _rail(s, side, rows[-2], rows[-1])

    # Continue out along the underside, around the oak top and across the work surface.
    base = _rim(s, .906, .513, .3195, .015)
    rim = _rim(s, .967, .513, .3195, .015)
    top = _rim(s, .98, .500, .3065, .008)
    s.bridge(rows[-1], base, "oak")
    s.bridge(base, rim, "oak")
    s.bridge(rim, top, "oak")
    for i in (0,3,6,9):
        s.seam([rows[-1][i],base[i],rim[i],top[i]])
    lid = [top[i:i+4] for i in (1,4,7)] + [top[10:]+top[:2], top[1::3]]
    for face in lid:
        s.face(face, "oak", uv=[(s.verts[i][0]+.5, s.verts[i][2]/.613+.5) for i in face])
    for loop in (rows[0], rows[-1], base, top):
        s.seam(loop, closed=True)
    s.finish(m)
