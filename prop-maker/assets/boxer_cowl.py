"""Formed cooling tin, rear louvres and two fixed ignition packs.

Start with 22 points around the fan. The lower rails spread over the six
barrels and fold back towards the case. Five crown faces and a single flat
on either side become service openings. Keep the outside free of overlays.
"""
from math import cos, sin, tau

from boxer_hardware import border, hex_seat, panel_grid, strip, stud
from geometry import add, mix, mul, sub, unit


def _coil_pack(s, opening, sign):
    """Raise one sealed casting with three stepped spark-terminal boots."""
    s.seam(opening,closed=True)
    def panel(x,dz,dy):
        return s.loop((sign*x,y,z) for z,y in (
            (-.021+dz,.358+dy),(.093-dz,.358+dy),
            (.093-dz,.406-dy),(-.021+dz,.406-dy)))

    for x,inset,mat in ((.164,0,"red"),(.168,0,"steel"),(.169,.002,"gasket"),
                        (.177,.002,"rail"),(.179,.004,"black")):
        nxt = panel(x,inset,inset)
        s.bridge(opening,nxt,mat,cut=3)
        if x in (.164,.169):
            s.seam(nxt,closed=True)
        opening = nxt
    s.seam(opening,closed=True)
    rails = [s.loop((sign*.179,y,z) for z in (-.0145,.019,.053,.0865))
             for y in (.366,.398)]
    strip(s,opening[0:2],rails[0],"rail")
    strip(s,opening[2:4],rails[1][::-1],"rail")
    for a,b,i in ((0,3,0),(1,2,3)):
        s.face([opening[a],opening[b],rails[1][i],rails[0][i]],"rail")

    terminals = []
    for i in range(3):
        start = [*rails[0][i:i+2],*rails[1][i:i+2][::-1]]
        z = (s.verts[start[0]][2]+s.verts[start[1]][2])*.5
        rim = start
        for x,r,mat in ((.179,.0135,"rail"),(.182,.0135,"silver"),(.183,.011,"black"),
                        (.190,.010,"rubber"),(.191,.0075,"brass"),(.195,.0075,"rubber"),
                        (.196,.004,"rubber")):
            nxt = s.loop((sign*x,.382+r*sin(a),z+r*cos(a)) for a in
                         ((j-2)*tau/6 for j in range(6)))
            if rim is start:
                hex_seat(s,start,nxt,mat)
            else:
                s.bridge(rim,nxt,mat,cut=0,smooth=mat=="rubber")
            rim = nxt
        terminals.append(rim)
    return terminals


def _vents(s, a, b):
    """A recessed rear grille with folded lips and four captive fasteners."""
    across = unit(sub(s.verts[a[-1]],s.verts[a[0]]))
    down = unit(sub(s.verts[b[0]],s.verts[a[0]]))
    normal = (0,down[2],-down[1])
    center = mix(s.verts[a[0]],s.verts[b[-1]],.5)

    def at(x,y,d):
        return add(center,add(mul(across,x),add(mul(down,y),mul(normal,d))))

    def frame(pad,d):
        w,h = .087-pad,.061-pad
        return s.loop(at(x,y,d) for x,y in (
            (-w+.008,-h),(w-.008,-h),(w,-h+.008),(w,h-.008),
            (w-.008,h),(-w+.008,h),(-w,h-.008),(-w,-h+.008)))

    rim = frame(0,0)
    border(s,rim,[a,[a[-1],b[-1]],b[::-1],[b[0],a[0]]],"red")
    s.seam(rim,closed=True)
    for pad,d,mat in [(.002,.002,"red"),(.004,.002,"gasket"),(.005,.006,"black")]:
        end = frame(pad,d)
        s.bridge(rim,end,mat,cut=0)
        rim = end
    s.seam(rim,closed=True)
    xs = (-.078,-.058,.058,.078)
    ys = (-.051,-.032,.032,.051)
    for i,j,face in panel_grid(s,rim,at,xs,ys,.006,"rail"):
        if i==1:
            # Close the recess behind each slot. The long lip catches a glint
            # even at a low camera angle. Short chamfers control the end caps.
            count = 4 if j==1 else 1
            left,right = [],[]
            last = face[:2]
            for k in range(count):
                span = (ys[j+1]-ys[j])/count
                for offset in (.18,.84):
                    t = ys[j]+(k+offset)*span
                    left.append(s.vert(at(-.056,t,.006)))
                    right.append(s.vert(at(.056,t,.006)))
                s.face([*last,right[-2],left[-2]],"rail")
                seat = [left[-2],right[-2],right[-1],left[-1]]
                lead = ys[j]+(k+.42)*span
                lip = s.loop(at(x,t,d) for x,t,d in (
                    (-.053,lead,.009),(.053,lead,.009),
                    (.053,lead+.005,.013),(-.053,lead+.005,.013)))
                s.seam(seat,closed=True)
                s.bridge(seat,lip,["steel","black","dark","black"],cut=0)
                s.seam(lip,closed=True)
                s.face(lip,"black")
                last = [left[-1],right[-1]]
            s.face([*last,face[2],face[3]],"rail")
            strip(s,[face[0],face[3]],left,"rail")
            strip(s,[face[1],face[2]],right,"rail")
        elif j==1:
            s.face(face,"rail")
        else:
            stud(s,face,"rail",normal)


def cowl(s, base):
    """Follow the six consecutive panels from the fan ring to the rear lip."""
    # Half sections in millimetres. The side folds sit above the cooling fins.
    sections = [
        (-126,[(22,316),(99,311),(174,301),(180,314),(165,348),(151,390),
               (138,451),(119,504),(94,539),(59,560),(19,568)]),
        (-78,[(22,316),(100,311),(187,297),(192,310),(168,354),(158,404),
              (139,450),(120,492),(96,522),(59,538),(19,545)]),
        (-25,[(22,316),(100,311),(190,295),(195,309),(164,355),(164,409),
              (143,448),(120,478),(96,491),(59,491),(19,491)]),
        (97,[(22,316),(100,311),(190,295),(195,309),(164,355),(164,409),
             (146,418),(120,426),(96,432),(59,432),(19,432)]),
        (177,[(22,316),(100,311),(187,297),(192,310),(170,351),(156,374),
              (140,386),(117,395),(96,399),(59,402),(19,403)]),
        (199,[(22,316),(100,311),(179,298),(184,310),(165,345),(153,360),
              (137,373),(115,382),(93,387),(59,390),(19,391)])]

    rows = [s.loop((.133*sin(a),.317+.1275*(1-cos(a)),-.161)
                   for a in ((i-.5)*tau/22 for i in range(22)))]
    for z,profile in sections:
        pairs = profile+[(-x,y) for x,y in reversed(profile)]
        rows.append(s.loop((x/1000,y/1000,z/1000) for x,y in (pairs[-1:]+pairs[:-1])))

    packs = {}
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        middle = i==3
        cuts = (0,5,17,9,10,11,12,13) if middle else (0,)
        colors = ["red"]*22
        if i:
            colors[3] = colors[19] = "gasket"
        s.bridge(a,b,colors,smooth=True,skip=cuts)
        for k in (0,1,3,4,19,20):
            s.seam([a[k],b[k]])
        if middle:
            _vents(s,a[9:15],b[9:15])
            for sign,j in ((1,5),(-1,17)):
                lo,hi = (j,j+1) if sign>0 else (j+1,j)
                packs[sign] = _coil_pack(s,[a[lo],b[lo],b[hi],a[hi]],sign)
        else:
            s.seam([a[11],b[11]])
        if i in (0,2,3):
            s.seam(b[1:]+b[:1])
    s.seam(rows[0],closed=True)
    s.seam(rows[-1],closed=True)
    for side in (0,1):
        lower = base[side]
        upper = [row[side] for row in rows]
        for i in range(3):
            p,q = lower[i:i+2]
            a,b,c = upper[2*i:2*i+3]
            s.face([p,q,b,a],"shadow")
            s.face([q,c,b],"shadow")
        s.seam([lower[0],upper[0]])
        s.seam([lower[-1],upper[-1]])
    for k in (0,-1):
        s.face([base[0][k],base[1][k],rows[k][1],rows[k][0]],"cast")

    # Fold the rear edge back over the gasket. Join each opposing station on
    # the flat return so the side ledges keep their concave outline.
    rim = rows[-1]
    for depth,scale,mat in ((.203,1,"gasket"),(.207,.99,"red"),(.209,.96,"red")):
        nxt = s.loop((x*scale,.344+(y-.344)*scale,depth) for x,y,_ in
                     (s.verts[v] for v in rows[-1]))
        s.bridge(rim,nxt,mat)
        for j in (0,3,9,14,20):
            s.seam([rim[j],nxt[j]])
        rim = nxt
    s.seam(rim,closed=True)
    regulator = [rim[0],rim[1],rim[11],rim[12]]
    for sign in (1,-1):
        for face in ((1,2,10,11),(2,3,4,5),(2,5,6,7),(2,7,8,9),(2,9,10)):
            s.face([rim[i if sign>0 else (23-i)%22] for i in face],"red")
    return rows[0][6:]+rows[0][:6],packs,regulator
