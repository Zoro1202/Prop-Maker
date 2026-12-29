"""Transmission end of the static boxer. Z increases towards the gearbox.

Open the eight case edges out to 16, then 32 on the flat seating land.
The mounting ears and friction face share the denser circular rails.
The eight webs reduce it to 16 before the bolted hub. Add the extra rails
for the axial splines locally and finish inside the recessed pilot bore.
"""
from itertools import cycle
from math import cos, sin, tau

from boxer_drive import CRANK
from patterns import transition_2to1


def _ring(s, z, radii, angles):
    """Repeat one radial pitch for the scalloped flange and shaft teeth."""
    if isinstance(radii,(float,int)):
        radii = (radii,)
    return s.loop((r*cos(a),CRANK+r*sin(a),z) for r,a in zip(cycle(radii),angles))


def _turn(s, rim, angles, courses, *, cuts=(0,)):
    """Follow the radial profile and open the underside of each strip."""
    s.seam(rim,closed=True)
    for z,r,mat,split in courses:
        nxt = _ring(s,z,r,angles)
        curved = z != s.verts[rim[0]][2]
        s.bridge(rim,nxt,mat,smooth=curved,uv=(0,1))
        for i in cuts:
            s.seam([rim[i],nxt[i]])
        if split:
            s.seam(nxt,closed=True)
        rim = nxt
    return rim


def _socket(s, seat, a):
    """Cut a chamfered bolt hole in a transmission mounting lug."""
    x,y = .101*cos(a), CRANK+.101*sin(a)
    def bore(r,z):
        return s.loop((x+r*cos(t),y+r*sin(t),z)
                      for t in (a+(j-.5)*tau/8 for j in range(8)))

    rim = bore(.0066,.266)
    transition_2to1(s,seat,rim,"alloy")
    for r,z,mat in ((.005,.2645,"polished"),(.005,.253,"shadow")):
        nxt = bore(r,z)
        s.bridge(rim,nxt,mat,smooth=True,cut=4)
        rim = nxt
    s.seam(rim,closed=True)
    s.face(rim,"dark")


def _web(s, outer, inner, a):
    """A cast radial web left between two tapered reliefs."""
    rim = outer+inner
    pts = ((-.27,.055),(-.19,.058),(0,.058),(.19,.058),
           (.27,.055),(.21,.043),(0,.042),(-.21,.043))
    for z,mat,margin in ((.275,"steel",0),(.265,"shadow",.0015)):
        points = []
        for j,(angle,radius) in enumerate(pts):
            t = a+angle*(.90 if margin else 1)
            r = radius+(-margin if j<5 else margin)
            points.append((r*cos(t),CRANK+r*sin(t),z))
        nxt = s.loop(points)
        s.bridge(rim,nxt,mat,cut=0 if margin else None)
        s.seam(nxt,closed=True)
        rim = nxt
    s.face(rim,"black")


def _bolt(s, pad, a):
    x,y = .032*cos(a), CRANK+.032*sin(a)
    def hexagon(r,z):
        return s.loop((x+r*cos(t),y+r*sin(t),z)
                      for t in (a+(j-.5)*tau/6 for j in range(6)))

    rim = hexagon(.0056,.294)
    for i,(first,last) in enumerate(((0,1),(2,2),(3,4),(5,5))):
        s.face([pad[i],rim[first],rim[first-1]],"alloy")
        face = [pad[i],pad[(i+1)%4],rim[last]]
        if first!=last:
            face.append(rim[first])
        s.face(face,"alloy")
    s.seam(rim,closed=True)
    for r,z,mat in ((.0056,.299,"steel"),(.0046,.300,"silver")):
        nxt = hexagon(r,z)
        s.bridge(rim,nxt,mat,cut=2)
        rim = nxt
    s.seam(rim,closed=True)
    s.face(rim,"alloy")


def _pilot(s, rim, angles):
    # Pair the two crests and the two roots of each key on one hub sector.
    fine = [angles[0]+(j+.5)*tau/32 for j in range(32)]
    teeth = (.018,.018,.015,.015)
    root = _ring(s,.300,teeth,fine)
    transition_2to1(s,rim,root,"gold")
    end = _ring(s,.322,teeth,fine)
    s.bridge(root,end,["silver","steel","shadow","steel"]*8,cut=2)
    bevel = _ring(s,.325,[r-.0016 for r in teeth],fine)
    s.bridge(end,bevel,"polished",cut=2)
    s.seam(bevel,closed=True)
    radial = fine[::2]
    bore = _ring(s,.325,.0095,radial)
    for i,v in enumerate(bore):
        a,b,c = (bevel[j%32] for j in (2*i,2*i+1,2*i+2))
        w = bore[(i+1)%16]
        s.face([a,b,w,v],"alloy")
        s.face([b,c,w],"alloy")
    end = _turn(s,bore,radial,[(.323,.008,"steel",False),(.302,.008,"shadow",True)])
    s.face(end,"dark")


def output(s, cap):
    """Continue the rear opening through the flange and recessed flywheel."""
    s.seam(cap,closed=True)
    angles = [(i-4.5)*tau/16 for i in range(16)]
    collar = _ring(s,.235,.087,angles)
    transition_2to1(s,cap,collar,"cast")
    fine = [(i-8.5)*tau/32 for i in range(32)]
    root = _ring(s,.235,.078,fine)
    transition_2to1(s,collar,root,"shadow")
    # Quarter the wide annuli on radial seams to keep the UV charts compact.
    for i in range(0,8,2):
        s.seam([cap[i],collar[2*i],root[4*i]])

    lobes = (.113,.113,.103,.103)
    rim = _turn(s,root,fine,[
        (.241,.078,"steel",False),(.247,.096,"cast",True),
        (.249,lobes,"cast",False),(.264,lobes,"cast",False),
        (.266,(.111,.111,.101,.101),"silver",True)],cuts=(0,8,16,24))
    throat = _ring(s,.266,.091,fine)
    s.bridge(rim,throat,"alloy",skip=range(0,32,4))
    for i in range(2,32,8):
        s.seam([rim[i],throat[i]])
    for i in range(0,32,4):
        seat = [rim[i],rim[i+1],throat[i+1],throat[i]]
        _socket(s,seat,fine[i]+tau/64)

    # The dark reveal separates the fixed casting and the bright friction face.
    outer = _turn(s,throat,fine,[
        (.256,.091,"shadow",False),(.256,.087,"dark",True),
        (.276,.087,"steel",False),(.279,.084,"polished",True),
        (.279,.065,"silver",True),(.275,.062,"steel",True)],cuts=(0,8,16,24))
    angles = fine[::2]
    inner = _ring(s,.275,.038,angles)
    for i in range(8):
        arc = [outer[(4*i+j)%32] for j in range(5)]
        base = [inner[(2*i+j)%16] for j in (2,1,0)]
        _web(s,arc,base,fine[4*i+2])
        if i%2==0:
            s.seam([arc[0],base[-1]])

    hub = _turn(s,inner,angles,[
        (.285,.038,"black",False),(.287,.043,"steel",True),
        (.292,.043,"alloy",False),(.294,.041,"polished",True)])
    center = _ring(s,.294,.023,angles)
    s.bridge(hub,center,"alloy",skip=range(0,16,2))
    for i in range(0,16,4):
        s.seam([hub[i],center[i]])
    for i in range(0,16,2):
        pad = [hub[i],hub[i+1],center[i+1],center[i]]
        _bolt(s,pad,angles[i]+tau/32)
    pilot = _turn(s,center,angles,[
        (.298,.023,"bronze",False),(.300,.0215,"brass",True)])
    _pilot(s,pilot,angles)
