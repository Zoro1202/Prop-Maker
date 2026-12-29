"""Two fixed rocker housings sharing the eight existing head rails.

All dimensions are in metres. Reduce the deck divisions on the flange,
turn the eight bevel rails through the gasket, and split the face locally
for each well and stud. The leads turn into a common coil pack.
Cut the profiles at their shoulders, and the wires along the inside bend.
"""
from math import cos, sin, tau

from geometry import add, cross, mix, mul, sub, unit
from boxer_hardware import border, hose, panel_grid, reduce_ring, ribs, strip, stud
from patterns import transition_2to1


def _housing(s, low, high, exhaust):
    start, end = s.verts[low[0]], s.verts[high[0]]
    up = unit(sub(end,start))
    sign = 1 if start[0] > 0 else -1
    normal = (sign*up[1], -sign*up[0], 0)
    origin = mix(start,s.verts[high[-1]],.5)

    def at(z, h, depth):
        p = add(origin,add(mul(up,h),mul(normal,depth)))
        return (p[0], p[1], p[2]+z)

    def contour(w,h,c,d):
        return s.loop(at(z,y,d) for z,y in (
            (-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),
            (w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)))

    if exhaust:
        courses = ((.207,.039,.010,0,"cast"), (.207,.039,.010,.003,"gasket"),
                   (.208,.040,.011,.005,"alloy"), (.208,.040,.011,.008,"steel"),
                   (.204,.037,.010,.009,"shadow"), (.202,.036,.010,.015,"shadow"),
                   (.199,.033,.009,.018,"cast"))
    else:
        courses = ((.207,.047,.012,0,"alloy"), (.207,.047,.012,.003,"gasket"),
                   (.208,.0475,.012,.005,"silver"), (.208,.0475,.012,.007,"alloy"),
                   (.205,.046,.011,.009,"red"), (.205,.046,.011,.016,"red"),
                   (.201,.043,.010,.020,"red"))
    rim = contour(*courses[0][:4])
    border(s,rim,[low,[low[-1],high[-1]],high[::-1],[high[0],low[0]]],courses[0][-1])
    s.seam(rim,closed=True)
    for w,h,c,d,mat in courses[1:]:
        nxt = contour(w,h,c,d)
        s.bridge(rim,nxt,mat)
        for j in (0,1,4,5):
            s.seam([rim[j],nxt[j]])
        rim = nxt
    s.seam(rim,closed=True)
    return rim, at, normal


def _well(s, opening, at, z):
    def ring(r,d):
        return s.loop(at(z+r*cos(a),r*sin(a),d)
                      for a in ((i-4)*tau/12 for i in range(12)))

    rim = ring(.019,.020)
    for i,v in enumerate(opening):
        j = 3*i
        w = opening[(i+1)%4]
        s.face([v,rim[j],rim[j-1]],"red")
        s.face([v,rim[j+1],rim[j]],"red")
        s.face([v,w,rim[j+1]],"red")
        s.face([w,rim[j+2],rim[j+1]],"red")
    s.seam(rim,closed=True)
    for r,d,mat in ((.017,.0215,"red"),(.0155,.0215,"alloy"),(.0155,.012,"shadow"),
                    (.0135,.012,"black"),(.0135,.0205,"rubber"),(.011,.0245,"rubber"),
                    (.007,.026,"rubber"),(.006,.032,"black")):
        nxt = ring(r,d)
        s.bridge(rim,nxt,mat,cut=0,smooth=True)
        if mat in ("alloy","black"):
            s.seam(nxt,closed=True)
        rim = nxt
    return rim


def _lead(s, boot, terminal, guides, sign, start, normal, index):
    """Pass all three leads through the comb, fanning out at the ignition pack."""
    def point(x,y,z):
        return (sign*x,y,z)

    # The boot retains the twelve-sided well. Six rails describe a lead.
    side = mul(unit((-normal[1],normal[0],0)),sign)
    axis = mul(cross(normal,side),sign)
    lead = s.loop(add(start,add(mul(axis,.004*cos(a)),mul(side,.004*sin(a))))
                  for a in ((j-2)*tau/6 for j in range(6)))
    reduce_ring(s,boot,lead,"rubber")

    outside,inside = guides
    gap = sum(s.verts[v][2] for v in outside)/len(outside)
    tail = sum(s.verts[v][2] for v in terminal)/len(terminal)
    # A broad sweep along the outer shoulder gathers the three plug wires.
    # The shorter inner runs fan out behind the middle throttle.
    z = start[2]
    turn = (.024,.037,-.024)[index]
    hose(s,lead,outside,[
        (add(start,mul(normal,.044)),point(.405,.305,z+turn),
         point(.395,.339,(z+gap)*.5),9),
        (point(.385,.373,gap-turn),point(.368,.395,gap),None,8)],.004,"lead")
    hose(s,inside,terminal,[
        (point(.275,.395,gap),point(.255,.402,gap),point(.238,.398,gap-.003),4),
        (point(.219,.394,gap-.006),point(.219,.382,tail),None,7)],.004,"lead")


def _filler(s, cell, at, z):
    """One machined oil cap with eight positive grip lands on the raised rim."""
    def circle(d,r,count):
        return s.loop(at(z+r*cos(a),r*sin(a),d)
                      for a in ((i-count/4-.5)*tau/count for i in range(count)))

    s.seam(cell,closed=True)
    rim = circle(.020,.019,8)
    transition_2to1(s,cell,rim,"red")
    for d,r,mat in ((.024,.019,"red"),(.025,.018,"silver"),
                    (.026,.016,"gasket"),(.028,.016,"black")):
        end = circle(d,r,8)
        s.bridge(rim,end,mat,cut=0)
        rim = end
    end = circle(.028,.014,16)
    transition_2to1(s,rim,end,"black")
    rim = end
    for d,r,mat in ((.030,.017,"bronze"),(.039,.017,"brass"),
                    (.041,.015,"gold"),(.041,.011,"gold"),
                    (.040,.010,"black"),(.040,.008,"steel")):
        if d in (.030,.039):
            end = s.loop(at(z+radius*cos(a),radius*sin(a),d)
                         for i in range(16)
                         for a,radius in [((i-4.5)*tau/16,r if i%2 else .0155)])
        else:
            end = circle(d,r,16)
        s.bridge(rim,end,mat,cut=0,smooth=d==.040)
        if d in (.030,.041):
            s.seam(end,closed=True)
        rim = end
    s.seam(rim,closed=True)
    s.face(rim,"black")


def _cam_end(s, cap, sign, direction):
    """Terminate the irregular end wall around the turned cam plug."""
    def circle(r,d,n=12):
        z = s.verts[cap[0]][2] + direction*d
        return s.loop((sign*(.330+r*cos(a)),.201+r*sin(a),z)
                      for a in ((-1/3-i/n)*tau for i in range(n)))

    ring = circle(.023,0)
    # One spoke per edge. Corners on the tall inboard edge take the most cuts.
    spokes = (2,5,7,8,9,11)
    for i,v in enumerate(cap):
        stop = spokes[i]
        s.face([v,cap[(i+1)%6],ring[stop]],"cast")
        for j in range(spokes[i-1] if i else -1,stop):
            s.face([v,ring[j],ring[j+1]],"cast")
    s.seam(ring,closed=True)
    for radius,depth,mat in ((.021,.0025,"alloy"),(.0185,.0025,"silver"),
                             (.017,.001,"gasket"),(.0155,.0032,"steel")):
        nxt = circle(radius,depth)
        s.bridge(ring,nxt,mat,cut=0,smooth=True)
        ring = nxt
    s.seam(ring,closed=True)
    nut = circle(.009,.0032,6)
    reduce_ring(s,ring,nut,"cast")
    head = circle(.008,.006,6)
    s.bridge(nut,head,"polished",cut=0)
    s.seam(head,closed=True)
    s.face(head,"steel")


def rocker(s, rim, sign, terminals, guides):
    """Continue one open head, with the low edge ordered from front to rear."""
    s.seam(rim,closed=True)
    base, deck = rim[:4],rim[4:][::-1]

    def rail(x,y,stations=(0,-1)):
        return s.loop((sign*x,y,s.verts[base[i]][2]) for i in stations)

    crown = rail(.322,.285,range(4))
    ridge, lip, sill = rail(.367,.198),rail(.367,.192),rail(.332,.116)
    strip(s,sill,base,"cast")
    s.face([ridge[0],ridge[1],lip[1],lip[0]],"alloy")
    for j in (0,-1):
        cap = [row[j] for row in (base,deck,crown,ridge,lip,sill)]
        s.seam(cap,closed=True)
        _cam_end(s,cap,sign,-1 if j==0 else 1)
    for rail_ids in (crown,ridge,lip,sill):
        s.seam(rail_ids)
    for i in range(3):
        s.face([deck[i],deck[i+1],crown[i+1],crown[i]],"cast")

    upper, at, normal = _housing(s,ridge,crown,False)
    zs = (-.188,-.164,-.104,-.030,.030,.104,.164,.188)
    levels = (-.039,-.0205,.0205,.039)
    for i,j,cell in panel_grid(s,upper,at,zs,levels,.020,"red"):
        if j == 1 and i in (1,3,5):
            z = (zs[i]+zs[i+1])/2
            boot = _well(s,cell,at,z)
            _lead(s,boot,terminals[i//2],guides[i//2],sign,at(z,0,.032),normal,i//2)
        elif j==1 and i==2 and sign==1:
            _filler(s,cell,at,(zs[i]+zs[i+1])*.5)
        elif j == 1 and i in (2,4):
            ribs(s,cell,normal,"red",3)
        elif j != 1 and i in (0,2,4,6):
            stud(s,cell,"red",normal)
        else:
            s.face(cell,"red")

    lower, at, normal = _housing(s,sill,lip,True)
    zs = (-.187,-.161,.161,.187)
    levels = (-.030,-.010,.010,.030)
    for i,j,cell in panel_grid(s,lower,at,zs,levels,.018,"shadow"):
        if i == 1:
            ribs(s,cell,normal,"shadow",1)
        elif j != 1:
            stud(s,cell,"shadow",normal)
        else:
            s.face(cell,"shadow")
