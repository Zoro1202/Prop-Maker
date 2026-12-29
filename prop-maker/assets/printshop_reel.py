"""One continuous surface from the wall plate through the spindle, windings and plug."""
from math import atan2, cos, radians, sin, tau
from surface import Surface


COVER_RADIUS = .177
AXIS_Y = .363
STATIONS = 20  # Five sectors per quadrant on both the drum and the winding.


def rail(m):
    s = Surface()

    def plate(w, h, corner, depth):
        # Only the eight corners change the rectangular outline.
        points = [(w,-h+corner),(w,h-corner),(w-corner,h),(-w+corner,h),
                  (-w,h-corner),(-w,-h+corner),(-w+corner,-h),(w-corner,-h)]
        return s.loop((x,.325+y,-depth) for x,y in points)

    def planar(indices, width, height, cy):
        return [(.5+s.verts[i][0]/width, .5+(s.verts[i][1]-cy)/height) for i in indices]

    back = plate(.3215,.313,.009,0)
    outer = plate(.3335,.325,.016,.012)
    lip = plate(.3335,.325,.016,.04)
    front = plate(.3215,.313,.009,.052)
    s.face(back,"frame",uv=planar(back,.643,.626,.325))
    s.seam(back,closed=True)
    s.seam(front,closed=True)
    for a,b in ((back,outer),(outer,lip),(lip,front)):
        s.bridge(a,b,"frame",cut=6)

    n = STATIONS
    spindle = .164

    def drum(depth, radius):
        return s.loop((radius*cos(t),AXIS_Y+radius*sin(t),-depth)
                      for t in ((i-2)*tau/n for i in range(n)))

    profile = [(.052,spindle,"plate"),(.204,spindle,"black"),(.204,.179,"enamel"),
               (.209,.185,"enamel"),(.233,.185,"enamel"),(.24,COVER_RADIUS,"enamel")]
    rings = [drum(d,r) for d,r,_ in profile]
    # Terminate the extra circular edges on the flat annulus, before the bevel.
    for i in range(4):
        a,b,c = (front[(2*i+j)%8] for j in range(3))
        u,v,w,x,y,z = (rings[0][(5*i+j)%n] for j in range(6))
        # One pole per flat keeps the short circular edges away from the corners.
        p = s.vert((.214*cos(i*tau/4), .349+.214*sin(i*tau/4), -.052))
        for f in ([a,p,v,u],[p,w,v],[p,x,w],[p,b,y,x],[a,b,p],[b,c,z,y]):
            s.face(f,"plate",uv=planar(f,.643,.626,.325))

    # Three adjacent open quads give an eight-edge boundary for the first turn.
    slot = 14
    gap = range(slot-1,slot+2)
    for i, (a,b) in enumerate(zip(rings,rings[1:]),1):
        s.bridge(a,b,profile[i][2],smooth=True,cut=17,skip=gap if i==1 else (),uv=(0,1))
    for i in (0,1,2,3,5):
        s.seam(rings[i],closed=True)
    cover = rings[-1]
    s.face(cover,"cover",uv=planar(cover,2*COVER_RADIUS,2*COVER_RADIUS,AXIS_Y))
    port = rings[0][slot-1:slot+3] + rings[1][slot-1:slot+3][::-1]
    wind_cord(s, port, (slot-1.5)*tau/n, spindle*cos(tau/(2*n)))
    s.finish(m)


def wind_cord(s, port, phi, hub):
    """Turn out of the spindle, wind towards the viewer, then peel off tangentially."""
    radius = .018
    rear, front = .080, .181
    # A flat of the octagon faces the spindle, another faces the viewer.
    angles = [(i-3.5)*tau/8 for i in range(8)]

    def section(x,y,depth,heading,r):
        return s.loop((x-r*cos(a)*sin(heading), AXIS_Y+y+r*cos(a)*cos(heading),
                       -depth-r*sin(a)) for a in angles)

    last = section(hub*cos(phi),hub*sin(phi),rear,phi,radius)
    s.bridge(port,last,"black",smooth=True)
    s.seam(last,closed=True)

    def sweep(x,y,d,heading,r=radius,mat="cord"):
        nonlocal last
        ring = section(x,y,d,heading,r)
        s.bridge(last,ring,mat,cut=7,smooth=True,uv=(0,1))
        last = ring

    # The elbow ends tangent to the orbit about the reel axis.
    orbit = .183
    bend = (orbit*orbit-hub*hub)/(2*orbit)
    offset = atan2(bend,hub)
    for i in range(1,4):
        a = (tau/4+offset)*i/3
        radial = hub + bend*sin(a)
        along = bend*(1-cos(a))
        sweep(radial*cos(phi)+along*sin(phi),radial*sin(phi)-along*cos(phi),rear,phi-a)
    s.seam(last,closed=True)

    start = phi-offset
    step = tau/STATIONS
    end = step-2*tau
    advance = (front-rear)/(start-end)
    # Count backwards from the release point to keep the loops aligned on every turn.
    steps = round((start-end)/step)
    for i in reversed(range(steps)):
        a = end + i*step
        depth = rear + advance*(start-a)
        sweep(orbit*cos(a),orbit*sin(a),depth,a-tau/4)
        if (i+1)%STATIONS == 3*STATIONS//4:  # underside
            s.seam(last,closed=True)

    # The free lead shares the last winding section and follows its tangent.
    x,y = orbit*cos(end), orbit*sin(end)
    run = .106
    sweep(x+run*sin(end),y-run*cos(end),front+run*advance/orbit,end-tau/4)
    sweep(.225,-.153,.184,radians(-81))
    sweep(.235,-.249,.180,-tau/4)
    s.seam(last,closed=True)
    for y,r,mat in [(-.254,.022,"rubber"),(-.268,.022,"rubber"),
                    (-.273,.028,"ochre"),(-.315,.028,"ochre"),
                    (-.319,.030,"rubber"),(-.328,.030,"rubber")]:
        sweep(.235,y,.180,-tau/4,r,mat)
    s.seam(last,closed=True)
    s.face(last,"rubber")
