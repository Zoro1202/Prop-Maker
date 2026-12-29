"""Front timing castings, lower galleries and external pressure lines.

The case and head both leave one side panel open. Join the two panels by
a tapered gallery just below each barrel. Raise the oil union from the top
of the same casting, and turn the line onto the timing cover. All positions
are metres. The cover and its hardware are fixed, as is the crank pulley.
"""
from math import cos, sin, tau

from boxer_hardware import hose, panel_grid, ribs, stud
from geometry import add, corner, mix, mul, sub, unit
from patterns import transition_2to1


def _union(s, port, direction, start):
    a,b,c,d = (s.verts[v] for v in port)
    origin = mix(a,c,.5)
    u,v = unit(sub(b,a)),unit(sub(d,a))
    scale = .006 if start else .010
    ring = port
    s.seam(ring,closed=True)
    for distance,r,mat in (
        (0,scale,"cast"),(.003,scale,"steel"),(.006,.0095,"brass"),
        (.012,.0095,"brass"),(.013,.008,"gold"),(.015,.006,"black"),
        (.018,.007,"steel"),(.022,.007,"silver"),(.023,.005,"black")):
        center = add(origin,mul(direction,distance))
        nxt = s.loop(corner(center,u,v,r*cos(a),r*sin(a))
                     for a in ((i-2.5)*tau/8 for i in range(8)))
        if ring is port:
            transition_2to1(s,ring,nxt,mat)
        else:
            s.bridge(ring,nxt,mat,cut=0,smooth=mat in ("black","silver"))
            if distance in (.006,.015):
                s.seam(nxt,closed=True)
        ring = nxt
    return ring


def _side(s, panel, sign, case):
    """Keep the stock four corners. Turn locally for two separate seats."""
    x,_,z = s.verts[panel[0]]
    rear = s.verts[panel[1]][2]
    bottom,top = (.130,.173) if case else (.142,.181)
    def pad(z0,z1,lo,hi):
        return s.loop((x,h,d) for d,h in ((z0,lo),(z1,lo),(z1,hi),(z0,hi)))

    gallery = pad(z+.001,rear-.001,bottom,top)
    s.seam(panel,closed=True)
    s.seam(gallery,closed=True)
    for i in (0,1,3):
        j = (i+1)%4
        s.face([panel[i],panel[j],gallery[j],gallery[i]],"cast")
    above = [gallery[3],gallery[2],panel[2],panel[3]]
    if not case:
        s.face(above,"cast")
        return gallery,None
    # This rectangular port leaves room for a brass crimp on the narrow bank.
    port = pad(-.233,-.221,.246,.268)
    s.bridge(above,port,"cast")
    return gallery,_union(s,port,(sign,0,0),True)


def _gallery(s, inner, outer):
    """Form the web and two flanged ends across the small staggered gap."""
    rings = []
    for root in (inner,outer):
        a,b,c,d = (s.verts[i] for i in root)
        x,y,z = mix(a,c,.5)
        w,h = (b[2]-a[2])/2-.001,(d[1]-a[1])/2-.001
        ring = s.loop((x,y+v,z+u) for u,v in (
            (-w+.003,-h),(w-.003,-h),(w,-h+.004),(w,h-.004),
            (w-.003,h),(-w+.003,h),(-w,h-.004),(-w,-h+.004)))
        transition_2to1(s,root,ring,"cast")
        rings.append(ring)
    a,b = rings
    last = a
    # The front wall projects forward. The back wall clears the barrel fins.
    for t,w,h,mat in (
        (.040,0,0,"alloy"),(.055,0,0,"shadow"),(.095,.007,0,"cast"),
        (.135,.007,0,"silver"),(.160,.004,.002,"steel"),
        (.84,.004,.002,"cast"),(.865,.007,0,"steel"),(.905,.007,0,"silver"),
        (.945,0,0,"cast"),(.960,0,0,"gasket"),(1,0,0,"alloy")):
        if t == 1:
            nxt = b
        else:
            def point(i):
                x,y,z = mix(s.verts[a[i]],s.verts[b[i]],t)
                return x,y+(h if i<4 else -h),z-(w if i in (0,5,6,7) else 0)
            nxt = s.loop(point(i) for i in range(8))
        s.bridge(last,nxt,mat)
        for i in (0,2,4,6):
            s.seam([last[i],nxt[i]])
        last = nxt


def _cover(s, rim, sign):
    """A bevelled eight-corner cover carries a raised boss and captive bolts."""
    # The sloped inboard edge already has two bevels. The outer edge needs two.
    def contour(depth,w,h,c):
        return s.loop((sign*(.255+x),.204+y,-depth) for x,y in (
            (-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),
            (w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)))

    s.seam(rim,closed=True)
    new = contour(.239,.047,.080,.009)
    for i,j in enumerate((7,0,1,4,5,6)):
        if i == 2:
            s.face([rim[2],new[1],new[2]],"cast")
            s.face([rim[2],rim[3],new[3],new[2]],"cast")
            s.face([rim[3],new[3],new[4]],"cast")
        else:
            s.face([rim[i],rim[(i+1)%6],new[(j+1)%8],new[j]],"cast")
    rim = new
    s.seam(rim,closed=True)
    for depth,w,h,c,mat in (
        (.244,.052,.083,.012,"cast"),(.246,.052,.083,.012,"silver"),
        (.248,.050,.081,.011,"gasket"),(.250,.052,.083,.012,"steel"),
        (.254,.052,.083,.012,"alloy"),(.256,.050,.081,.011,"silver"),
        (.256,.046,.077,.011,"cast"),(.254,.044,.075,.010,"steel")):
        nxt = contour(depth,w,h,c)
        s.bridge(rim,nxt,mat)
        for i in (0,2,4,6):
            s.seam([rim[i],nxt[i]])
        rim = nxt
    s.seam(rim,closed=True)
    def at(x,y,d):
        return sign*(.255+x),.204+y,-d

    xs = (-.039,-.016,.016,.039)
    ys = (-.065,-.041,.041,.065)
    for i,j,patch in panel_grid(s,rim,at,xs,ys,.254,"cast"):
        if j==2 and i==1:
            feed = _union(s,patch,(0,0,-1),False)
        elif j!=1 and i!=1:
            stud(s,patch,"cast",(0,0,-1))
        elif j==1:
            ribs(s,patch[1:]+patch[:1],(0,0,-1),"cast",2 if i==1 else 1)
        else:
            s.face(patch,"cast")
    return feed


def timing(s, head, core, sign):
    """Join the timing side of one cylinder bank to its crankcase seats."""
    front = s.loop((s.verts[i][0],s.verts[i][1],-.235) for i in head)
    s.seam(head,closed=True)
    s.bridge(head,front,"cast",skip=(5,))
    a,start = _side(s,core,sign,True)
    b,_ = _side(s,[front[0],head[0],head[5],front[5]],sign,False)
    _gallery(s,a,b)
    end = _cover(s,front,sign)
    hose(s,start,end,[
        ((sign*.140,.257,-.227),(sign*.154,.264,-.279),(sign*.185,.270,-.289),7),
        ((sign*.216,.276,-.299),(sign*.255,.257,-.316),None,9)],.005,"lead")
