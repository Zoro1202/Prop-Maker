"""A plate, drum and hanging lead grown from the same open boundary."""
from math import cos, sin, radians, tau
from surface import Surface


def rail(m):
    s = Surface()
    n = 20

    def plate(w, h, corner, depth):
        # Four spans and a chamfer per side match the twenty drum edges.
        sides = [((w,-h+corner), (w,h-corner)), ((w-corner,h), (-w+corner,h)),
                 ((-w,h-corner), (-w,-h+corner)), ((-w+corner,-h), (w-corner,-h))]
        return s.loop((x+(u-x)*i/4, .325+y+(v-y)*i/4, -depth)
                      for (x,y),(u,v) in sides for i in range(5))

    def planar(indices, width, height, cy):
        return [(.5+s.verts[i][0]/width, .5+(s.verts[i][1]-cy)/height) for i in indices]

    back = plate(.3215,.313,.009,0)
    outer = plate(.3335,.325,.016,.012)
    lip = plate(.3335,.325,.016,.04)
    front = plate(.3215,.313,.009,.052)
    centre = s.vert((0,.325,0))
    for i in range(n):
        f = [centre, back[i], back[(i+1)%n]]
        s.face(f, "frame", uv=planar(f,.643,.626,.325))
    s.seam(back, closed=True)
    s.seam(front, closed=True)
    for a,b in ((back,outer),(outer,lip),(lip,front)):
        s.bridge(a,b,"frame",cut=15)

    def drum(depth, radius):
        return s.loop((radius*cos(t),.363+radius*sin(t),-depth)
                      for t in ((i-2)*tau/n for i in range(n)))

    profile = [(.052,.149,"plate"),(.058,.149,"zinc"),(.061,.186,"rubber"),
               (.075,.207,"rubber"),(.191,.207,"coil"),(.204,.189,"rubber"),
               (.205,.202,"enamel"),(.232,.202,"enamel"),(.24,.195,"enamel")]
    rings = [drum(d,r) for d,r,_ in profile]
    # The plate has a real circular opening. No disk is hidden behind the hub.
    for i in range(n):
        j = (i+1)%n
        f = [front[i],front[j],rings[0][j],rings[0][i]]
        s.face(f,"plate",uv=planar(f,.643,.626,.325))
    for i, (a,b) in enumerate(zip(rings,rings[1:]),1):
        s.bridge(a,b,profile[i][2],smooth=True,cut=17,skip=(2,) if i==4 else (),uv=(0,1))
    for i in (0,1,3,4,5,6,8):
        s.seam(rings[i],closed=True)
    s.face(rings[-1],"cover",uv=planar(rings[-1],.39,.39,.363))

    # Turn one side quad of the drum into an eight-edge outlet. The same eight
    # vertices form the first section of the lead, so its root cannot detach.
    port = [rings[3][2],rings[3][3],rings[4][3],rings[4][2]]
    theta = tau/(2*n)
    mid = .207*cos(theta)
    half = .207*sin(theta)
    cx,cy = mid*cos(theta), .363+mid*sin(theta)
    depth = .159
    angles = [radians(-135+45*i) for i in range(8)]

    def section(x,y,z,t,r):
        return s.loop((x-r*cos(a)*sin(t), y+r*cos(a)*cos(t), -z-r*sin(a)) for a in angles)

    outlet = section(cx,cy,depth,theta,.023)
    s.seam(outlet,closed=True)

    def surround(f):
        coords = []
        for i in f:
            x,y,z = s.verts[i]
            across = (y-cy)*cos(theta)-(x-cx)*sin(theta)
            coords.append(((2.5+across/(2*half))/n,(-z-.075)/.116))
        s.face(f,"coil",uv=coords,smooth=True)

    for i in range(4):
        a,b = port[i],port[(i+1)%4]
        u,v,w = [outlet[(2*i+j)%8] for j in range(3)]
        surround([a,b,v])
        surround([a,v,u])
        surround([b,w,v])

    # Bend the cable outboard before dropping it. The bend radius clears both
    # the flange and the inside of the tube, even at the tightest section.
    last = outlet
    for angle in (-15,-40,-65,-90):
        t = radians(angle)
        x = cx+.049*(sin(theta)-sin(t))
        y = cy+.049*(cos(t)-cos(theta))
        next_loop = section(x,y,depth,t,.023)
        s.bridge(last,next_loop,"rubber",cut=1,smooth=True,uv=(0,1))
        last = next_loop
    for x,y,d,a,r,mat in [(.242,.17,.153,-92,.023,"rubber"),
                          (.249,.083,.148,-70,.023,"rubber"),
                          (.253,.075,.146,-64,.031,"ochre"),
                          (.276,.031,.135,-64,.031,"ochre")]:
        next_loop = section(x,y,d,radians(a),r)
        s.bridge(last,next_loop,mat,cut=1,smooth=True,uv=(0,1))
        last = next_loop
    s.seam(last,closed=True)
    s.face(last,"ochre")
    s.finish(m)
