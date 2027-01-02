"""Static, welded flat-six headers. Dimensions are in metres.

Roll each open head port from four to eight to twelve rails at the flange.
Three paired creases close the inner halves of the primaries. The remaining
eighteen rails form the tapered collector and clamp. A final change to 24
rounds the hollow lip. Two lugs share a draw bolt across the band.
Cut the sweeps lengthwise, with separate charts for the saddles and hardware.
"""
from math import cos, dist, sin, tau

from boxer_hardware import hex_seat
from geometry import X, add, corner, cross, dot, mix, mul, sub, unit
from patterns import panel_profile, transition_2to1


def _shoulder(s, coarse, dense, mat):
    """Map two edges to three, keeping a triangle between two quads."""
    for i in range(len(coarse)//2):
        a, b, c = (coarse[k % len(coarse)] for k in range(2*i, 2*i+3))
        p, q, r, t = (dense[k % len(dense)] for k in range(3*i, 3*i+4))
        s.face((a,b,q,p), mat)
        s.face((b,r,q), mat)
        s.face((b,c,t,r), mat)
    s.seam(coarse, closed=True)
    s.seam(dense, closed=True)


def _bend(p, a, b, q, steps):
    """Sample a cubic bend and its exact tangents, skipping the shared start."""
    for j in range(1, steps+1):
        t = j/steps
        u, v, w = mix(p,a,t), mix(a,b,t), mix(b,q,t)
        left, right = mix(u,v,t), mix(v,w,t)
        yield mix(left,right,t), unit(sub(right,left))


def _runner(s, port, sign, z, path):
    u, tangent = X, (0,-1,0)

    def section(center, r, n=12):
        v = cross(tangent,u)
        points = (corner(center,u,v,r*cos(a),r*sin(a))
                  for a in (i*tau/n-5*tau/16 for i in range(n)))
        return s.loop((sign*x,y,d) for x,y,d in points)

    rim = section((.259,.123,z), .032, 8)
    s.seam(port,closed=True)
    transition_2to1(s,port,rim,"cast")
    for y, r, mat in [(.116,.032,"shadow"), (.113,.030,"alloy")]:
        nxt = section((.259,y,z), r, 8)
        s.bridge(rim,nxt,mat,cut=0)
        rim = nxt

    rim12 = section((.259,.113,z), .021)
    _shoulder(s,rim,rim12,"alloy")
    rim = rim12

    def step(point, r, mat):
        nonlocal rim
        nxt = section(point,r)
        s.bridge(rim,nxt,mat,cut=8,smooth=True,uv=(0,1))
        rim = nxt

    for y,r,mat in [(.110,.021,"weld"),(.108,.018,"blued"),(.102,.018,"blued")]:
        step((.259,y,z), r, mat)
    s.seam(rim,closed=True)

    # Parallel transport keeps the rails stable through the outboard return.
    p = (.259,.102,z)
    for k,(a,b,q,steps) in enumerate(path):
        for j,(point,axis) in enumerate(_bend(p,a,b,q,steps)):
            scale = dot(u,axis)/(1+dot(tangent,axis))
            u = unit(sub(u,mul(add(tangent,axis),scale)))
            tangent = axis
            if k and k == len(path)-1 and j == 3:
                # The long primaries are fabricated from two sections.
                step(add(point,mul(axis,-.006)), .018, "pipe")
                step(add(point,mul(axis,-.004)), .0195, "straw")
                step(add(point,mul(axis, .004)), .0195, "weld")
                step(add(point,mul(axis, .006)), .018, "blued")
            else:
                step(point, .018, "straw" if k == 0 and j < 2 else "pipe")
        p = q
        s.seam(rim,closed=True)
    x,y,z = p
    for offset,r,mat in [(.003,.019,"straw"),(.008,.019,"weld"),(.010,.018,"blued")]:
        step((x,y,z-offset),r,mat)
    s.seam(rim,closed=True)
    return rim


def _clamp(s, back, front, sign):
    """Form two raised ears from band cells 10 and 12. Share a tangential bolt."""
    angle = tau/18
    radial = (sign*cos(angle),sin(angle),0)
    tangent = (-sign*sin(angle),cos(angle),0)
    forward = (0,0,-1)
    origin = (sign*.305,.059,-.287)

    def ring(t,r,n):
        center = corner(origin,tangent,radial,t,.045)
        return s.loop(corner(center,radial,forward,r*cos(a),r*sin(a))
                      for a in ((i-(2.5 if n==8 else 2))*tau/n for i in range(n)))

    ends = []
    for side,inner,outer in ((-1,11,10),(1,12,13)):
        # The bolt axis is straight. Lift both band edges to a common height
        # above the curved strap, retaining flat faces for the holes.
        high = []
        for i in (inner,outer):
            lift = .051-dot(sub(s.verts[back[i]],origin),radial)
            high.append(s.loop(add(s.verts[v],mul(radial,lift)) for v in (back[i],front[i])))
        inside,outside = high
        s.seam([back[inner],back[outer],front[outer],front[inner]],closed=True)
        for j,row in enumerate((back,front)):
            s.face([row[inner],row[outer],outside[j],inside[j]],"alloy")
        top = panel_profile(s,inside+outside[::-1],radial,[(.0015,.0015,"polished")],
                            cuts=range(4),seam_end=False)
        s.face(top,"alloy")

        shaft = ring(side*.040*sin(tau/36),.0027,8)
        opening = [back[inner],*inside,front[inner]]
        s.seam(opening,closed=True)
        transition_2to1(s,opening,shaft,"shadow")
        ends.append(shaft)

        # Hex head below, captive nut and a short projecting stud above.
        nut = ring(side*.020,.0048,6)
        opening = [back[outer],*outside,front[outer]]
        s.seam(opening,closed=True)
        hex_seat(s,opening,nut,"alloy")
        for t,r,mat in [(.024,.0048,"brass"),(.025,.0041,"polished")]:
            nxt = ring(side*t,r,6)
            s.bridge(nut,nxt,mat,cut=0)
            nut = nxt
        s.seam(nut,closed=True)
        if side > 0:
            stud = ring(.025,.0027,6)
            tip = ring(.030,.0027,6)
            s.bridge(nut,stud,"brass")
            s.seam(stud,closed=True)
            s.bridge(stud,tip,"shadow",cut=0)
            s.seam(tip,closed=True)
            s.face(tip,"polished")
        else:
            s.face(nut,"brass")
    s.bridge(*ends,"polished",smooth=True,cut=0)


def _collector(s, runners, sign):
    def polar(angle, r, depth):
        return sign*(.305+r*cos(angle)), .059+r*sin(angle), -depth

    start = -7*tau/12
    center = s.vert(polar(0,0,.248))
    spokes = []
    for i in range(3):
        a = start+i*tau/3
        spokes.append([center] + s.loop(polar(a,r,d) for r,d in
                                      [(.010,.241),(.020,.237),(.032,.246)]))

    # Each saddle shares both creases with its neighbours. Only the scalloped
    # outer arcs survive as the perimeter of the common collector.
    outer = []
    for i,ring in enumerate(runners):
        left, right = spokes[i], spokes[(i+1)%3]
        angle = start+i*tau/3
        arc = s.loop(polar(angle+j*tau/18,r,.246) for j,r in
                     enumerate((.038,.042,.044,.042,.038),1))
        saddle = left[-1:] + arc + right[:0:-1] + left[:3]
        outer.extend(saddle[:6])
        # The runner ends clockwise when viewed in local XY. Pair its nearest
        # rail to this lobe's crown, avoiding a twist at the weld.
        apex = s.verts[arc[2]]
        k = min(range(12), key=lambda j: dist(s.verts[ring[j]],apex))
        end = [ring[(k+3-j)%12] for j in range(12)]
        s.bridge(end,saddle,"pipe",smooth=True,cut=9,uv=(0,1))
        s.seam(saddle,closed=True)

    def circle(n,r,d):
        return s.loop(polar(start+j*tau/n,r,d) for j in range(n))

    rim = outer
    for d,r,mat,cut in [
        (.257,.038,"pipe",True),(.270,.033,"pipe",False),
        (.274,.033,"blued",False),(.277,.036,"weld",False),
        (.281,.040,"polished",True),(.293,.040,"bronze",True),
        (.297,.036,"polished",False),(.299,.033,"weld",True)
    ]:
        nxt = circle(18,r,d)
        latch = mat == "bronze"
        band = [mat]*11 + ["shadow"] + [mat]*6 if latch else mat
        s.bridge(rim,nxt,band,cut=6,smooth=True,skip=(10,12) if latch else (),uv=(0,1))
        if latch:
            _clamp(s,rim,nxt,sign)
        if cut:
            s.seam(nxt,closed=True)
        rim = nxt

    # Gain one rail per sextant along the straight outlet, away from the lip.
    lip = circle(24,.033,.320)
    for i in range(6):
        a,b,c,d = (rim[k%18] for k in range(3*i,3*i+4))
        p,q,r,t,u = (lip[k%24] for k in range(4*i,4*i+5))
        s.face((a,b,q,p),"pipe",smooth=True)
        s.face((b,r,q),"pipe",smooth=True)
        s.face((b,c,t,r),"pipe",smooth=True)
        s.face((c,d,u,t),"pipe",smooth=True)
    s.seam([rim[6],lip[8]])
    s.seam(lip,closed=True)
    rim = lip
    for d,r,mat,cut in [
        (.322,.032,"polished",False),(.322,.029,"polished",True),
        (.317,.029,"shadow",False),(.275,.029,"dark",True)
    ]:
        nxt = circle(24,r,d)
        s.bridge(rim,nxt,mat,cut=8,smooth=True,uv=(0,1))
        if cut:
            s.seam(nxt,closed=True)
        rim = nxt
    s.face(rim,"dark")


def headers(s, ports, sign):
    """Connect a bank of three adjacent four-edge head openings, front first."""
    centers = [sum(s.verts[v][2] for v in port)/4 for port in ports]
    front, middle, rear = centers
    paths = [
        [((.259,.064,front),(.281,.046,-.177),(.281,.046,-.211),8)],
        [((.259,.070,middle),(.289,.037,middle-.006),(.326,.037,middle-.022),6),
         ((.384,.037,middle-.047),(.329,.046,-.144),(.329,.046,-.211),8)],
        [((.259,.064,rear),(.299,.041,rear+.030),(.340,.055,rear+.030),7),
         ((.379,.068,rear+.030),(.388,.098,rear+.003),(.386,.096,rear-.049),6),
         ((.384,.093,rear-.118),(.305,.087,-.110),(.305,.087,-.211),7)]
    ]
    runners = [_runner(s,port,sign,z,path) for port,z,path in zip(ports,centers,paths)]
    _collector(s,runners,sign)
