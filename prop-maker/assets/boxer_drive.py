"""Front drive for the static boxer. Units are metres, front points toward -Z.

The pulley grooves each give up two radial faces to the straight belt runs.
The eleven blade roots use existing windows in the fan hub. Each blade sweeps
towards the housing and stops short of the inner lip. The rotor stays fixed.
"""
from math import asin, cos, pi, sin, tau

from boxer_cowl import cowl
from boxer_hardware import stud
from patterns import transition_2to1


CRANK = .204
FAN = .448
LOWER, UPPER = .070, .037
TANGENT = asin((LOWER-UPPER)/(FAN-CRANK))


def _ring(s, center, depth, radius, angles):
    return s.loop((radius*cos(a), center+radius*sin(a), -depth) for a in angles)


def _profile(s, rim, center, angles, steps, *, cuts=(0,)):
    """Lathe onto an existing circular boundary, keeping cuts on the returns."""
    s.seam(rim,closed=True)
    for depth,radius,material,split in steps:
        end = _ring(s,center,depth,radius,angles)
        s.bridge(rim,end,material,smooth=True,uv=(0,1))
        for i in cuts:
            s.seam([rim[i],end[i]])
        if split:
            s.seam(end,closed=True)
        rim = end
    s.seam(rim,closed=True)
    return rim


def _angles(n):
    """Station zero and station k are the two exact external tangent points."""
    top = pi-2*TANGENT
    k = round(n*top/tau)
    return ([TANGENT+i*top/k for i in range(k)] +
            [pi-TANGENT+i*(tau-top)/(n-k) for i in range(n-k)]),k


def _belt_wrap(s, rim, center, radius, angles, k, upper):
    """Part of the wheel groove remains visible between the tangent points."""
    n = len(rim)
    contact = list(range(k+1)) if upper else list(range(k,n))+[0]
    back = _ring(s,center,.290,radius,angles)
    front = _ring(s,center,.305,radius,angles)
    s.bridge(rim,back,"steel",smooth=True,cut=0)
    s.seam(back,closed=True)
    s.bridge(back,front,"dark",smooth=True,skip=contact[:-1])
    s.seam(front,closed=True)
    strip = [angles[i] for i in contact]
    outer = _ring(s,center,.290,radius+.008,strip)
    lip = _ring(s,center,.305,radius+.008,strip)
    for j,(a,b) in enumerate(zip(contact,contact[1:])):
        s.face([back[a],back[b],outer[j+1],outer[j]],"rubber")
        s.face([outer[j],outer[j+1],lip[j+1],lip[j]],"belt",smooth=True)
        s.face([lip[j],lip[j+1],front[b],front[a]],"rubber")
    s.seam(outer)
    s.seam(lip)
    sockets = []
    for i in (0,k):
        j = contact.index(i)
        port = [back[i],outer[j],lip[j],front[i]]
        s.seam(port,closed=True)
        sockets.append(port)
    return front,sockets


def _nut(s, root, center, depth, r):
    """End the circular rails on a flat washer and raise a six-flat spindle nut."""
    angles = [(i+.25)*tau/6 for i in range(6)]
    hexagon = _ring(s,center,depth,r,angles)
    # Each hex corner sits under the centre of one pair of washer edges.
    for i in range(6):
        a,b,c = (root[j%12] for j in (2*i,2*i+1,2*i+2))
        s.face([a,b,hexagon[i]],"steel")
        s.face([b,c,hexagon[(i+1)%6],hexagon[i]],"steel")
    s.seam(hexagon,closed=True)
    for d,k,mat in ((.008,1,"polished"),(.010,.86,"silver"),(.010,.58,"steel"),
                     (.009,.50,"dark")):
        nxt = _ring(s,center,depth+d,r*k,angles)
        s.bridge(hexagon,nxt,mat,cut=0)
        hexagon=nxt
    s.seam(hexagon,closed=True)
    s.face(hexagon,"shadow")


def _dish(s, outer):
    """Eight recessed pockets around the crank fastener. Each reuses a sector."""
    inner = _ring(s,CRANK,.313,.026,[i*tau/16 for i in range(16)])
    s.seam(inner,closed=True)
    for i in range(8):
        # Four straight radial steps divide a sector, leaving eight sides.
        boundary = [outer[(4*i+j)%32] for j in range(5)] + [
                    inner[(2*i+j)%16] for j in (2,1,0)]
        a = (i+.5)*tau/8
        x,y = .043*cos(a),CRANK+.043*sin(a)
        def pocket(r,d):
            return s.loop((x+r*cos(t), y+r*sin(t), -d)
                          for t in (a+(j-2)*tau/8 for j in range(8)))
        rim = pocket(.0105,.313)
        s.bridge(boundary,rim,"steel")
        s.seam(rim,closed=True)
        for r,d,mat in ((.009,.3115,"alloy"),(.009,.301,"shadow")):
            nxt=pocket(r,d)
            s.bridge(rim,nxt,mat,cut=4,smooth=True)
            rim=nxt
        s.seam(rim,closed=True)
        s.face(rim,"dark")
    angles=[i*tau/16 for i in range(16)]
    hub = _profile(s,inner,CRANK,angles,[
        (.317,.024,"black",False),(.318,.024,"polished",False),
        (.318,.021,"gold",True),(.322,.021,"bronze",False),(.324,.019,"gold",True)])
    _spindle(s,hub,CRANK,.324,.0125)


def _spindle(s, root, center, d, radius):
    """Reduce 16 or 44 circular rails to a machined twelve-sided washer."""
    n = len(root)
    angles = [i*tau/12 for i in range(12)]
    inner = _ring(s,center,d,radius*1.2,angles)
    # Advance the outer and inner paths together. Each edge is used once.
    j=0
    for i in range(12):
        stop=round((i+1)*n/12)
        middle=(j+stop-1)//2
        for a in range(j,stop):
            row=[root[a],root[(a+1)%n]]
            if a>=middle:
                row.append(inner[(i+1)%12])
            if a<=middle:
                row.append(inner[i])
            s.face(row,"brass")
        j=stop
    _nut(s,inner,center,d,radius)


def _crank(s, panel):
    angles=[(i-4.5)*tau/16 for i in range(16)]
    rim=_ring(s,CRANK,.235,.089,angles)
    transition_2to1(s,panel,rim,"cast")
    rim=_profile(s,rim,CRANK,angles,[
        (.244,.089,"alloy",False),(.251,.083,"cast",True)])
    # Concentric rings move the density change onto the flat bearing face.
    arc=[(i-8.5)*tau/32 for i in range(32)]
    fine=_ring(s,CRANK,.251,.071,arc)
    transition_2to1(s,rim,fine,"cast")
    # Cyclic shift aligns angle zero with the tangent rails at the pulley.
    fine=fine[9:]+fine[:9]
    angles,k=_angles(32)
    rim=_profile(s,fine,CRANK,angles,[
        (.256,.069,"cast",False),(.260,.060,"alloy",True),
        (.260,.049,"steel",True),(.265,.047,"shadow",False),
        (.265,.029,"dark",True),(.277,.029,"steel",False),
        (.279,.064,"black",True),(.281,.075,"steel",False),
        (.284,.076,"polished",False),(.286,.076,"alloy",False),
        (.289,LOWER,"shadow",True)])
    rim,ports=_belt_wrap(s,rim,CRANK,LOWER,angles,k,False)
    rim=_profile(s,rim,CRANK,angles,[
        (.307,LOWER,"shadow",False),(.309,.075,"steel",False),
        (.312,.075,"polished",False),(.315,.072,"black",True),
        (.315,.064,"steel",False),(.313,.060,"black",True)])
    # The dish has uniform sectors. Absorb the small change across the bevel.
    end=_ring(s,CRANK,.313,.056,[i*tau/32 for i in range(32)])
    s.bridge(rim,end,"alloy",cut=0)
    s.seam(end,closed=True)
    _dish(s,end)
    return ports


def _impeller(s, rim):
    """Eleven cast blades. A tilted six-edge section carries the twist to the tip."""
    rows=[]
    angles = [i*tau/11+u for i in range(11) for u in (-.049,.049,.201,.361)]
    for j,(depth,twist) in enumerate(((.209,-.176),(.229,.023),(.251,.205))):
        nxt = _ring(s,FAN,depth,.056,[a+twist for a in angles])
        s.bridge(rim,nxt,"alloy",skip=range(0,44,4) if j else (),smooth=True)
        for q in range(0,44,4):
            if j:
                s.seam([rim[q],nxt[q]])
                s.seam([rim[q+1],nxt[q+1]])
            elif not q:
                s.seam([rim[q],nxt[q]])
        if j!=1:
            s.seam(nxt,closed=True)
        rows.append(nxt)
        rim=nxt
    for i in range(11):
        a,b = i*4,i*4+1
        root=[rows[0][a],rows[0][b],rows[1][b],rows[2][b],rows[2][a],rows[1][a]]
        for r,offset,chord,half in (
            (.059,.008,.39,.032),(.070,.048,.43,.024),
            (.089,.126,.47,.019),(.105,.228,.49,.017),
            (.118,.327,.50,.014),(.120,.346,.49,.010)):
            section=[]
            for edge,side in ((-1,-1),(-1,1),(0,1),(1,1),(1,-1),(0,-1)):
                theta=i*tau/11 + offset + chord*edge/2 + half*side + (.055 if edge==0 else 0)
                depth=.230+(.021+.067*(r-.056))*edge-.0011*side
                section.append((r*cos(theta),FAN+r*sin(theta),-depth))
            end=s.loop(section)
            s.bridge(root,end,"silver",smooth=True)
            for j in (0,1,3,4):
                s.seam([root[j],end[j]])
            root=end
        s.seam(root,closed=True)
        s.face([root[0],root[1],root[2],root[5]],"alloy")
        s.face([root[5],root[2],root[3],root[4]],"alloy")
    # At the front of the hub return to regularly spaced stations.
    uniform=[i*tau/44+.17 for i in range(44)]
    rim=_profile(s,rim,FAN,uniform,[
        (.256,.056,"silver",False),(.262,.053,"silver",False),
        (.266,.047,"polished",True),(.266,.035,"alloy",False),
        (.268,.033,"shadow",True),(.268,.024,"dark",False),
        (.275,.024,"steel",True)])
    return rim


def _fan(s, aperture):
    # The outer polished rim rolls inward to a dark, deep diffuser.
    angles=[(i+.5)*tau/44 for i in range(44)]
    rim=_ring(s,FAN,.161,.100,angles)
    transition_2to1(s,aperture,rim,"red")
    rim=_profile(s,rim,FAN,angles,[
        (.171,.100,"gasket",False),(.179,.119,"shadow",True),
        (.183,.133,"red",False),(.191,.138,"red",False),
        (.209,.138,"red",False),(.210,.140,"steel",True),
        (.213,.141,"polished",False),(.235,.141,"steel",False),
        (.238,.140,"polished",False),(.239,.138,"black",True),
        (.255,.138,"red",False),(.259,.142,"shadow",False),
        (.266,.144,"rail",False),(.270,.142,"rail",False),
        (.272,.141,"steel",True)],cuts=(0,11,22,33))
    # Flat lands keep the eight small nuts independent of the curved wall.
    inside=_ring(s,FAN,.272,.127,angles)
    stations=(4,10,16,21,26,32,38,43)
    s.bridge(rim,inside,"rail",skip=stations)
    for i in stations:
        j=(i+1)%44
        stud(s,[rim[i],rim[j],inside[j],inside[i]],"rail",(0,0,-1),scale=.60)
    rim=_profile(s,inside,FAN,angles,[
        (.270,.124,"polished",False),(.267,.123,"alloy",True),
        (.202,.123,"shadow",False),(.194,.119,"dark",True),
        (.194,.096,"dark",False),(.197,.093,"black",True),
        (.197,.069,"dark",False),(.202,.065,"shadow",False),
        (.202,.056,"black",True)],cuts=(0,11,22,33))
    rim=_impeller(s,rim[-2:]+rim[:-2])
    angles,k=_angles(44)
    rim=_profile(s,rim,FAN,angles,[
        (.279,.028,"bronze",False),(.280,.040,"gold",True),
        (.283,.043,"alloy",False),(.286,.043,"polished",False),
        (.289,UPPER,"shadow",True)])
    rim,ports=_belt_wrap(s,rim,FAN,UPPER,angles,k,True)
    rim=_profile(s,rim,FAN,angles,[
        (.307,UPPER,"shadow",False),(.309,.043,"gold",False),
        (.312,.043,"polished",False),(.314,.041,"gold",True),
        (.314,.034,"bronze",False),(.312,.032,"gold",False),
        (.312,.027,"dark",True),(.317,.027,"steel",False),
        (.320,.024,"polished",True)])
    # Shift the ring so its first vertex is close to angle zero.
    _spindle(s,rim[-1:]+rim[:-1],FAN,.320,.013)
    return ports


def drive(s, panel, base):
    low=_crank(s,panel)
    mouth,packs,regulator=cowl(s,base)
    high=_fan(s,mouth)
    for a,b in zip(low,high):
        s.bridge(a,b,["rubber","belt","rubber","rubber"])
        for i in range(4):
            s.seam([a[i],b[i]])
    return packs,regulator
