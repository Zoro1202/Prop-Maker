"""Air-cooled flat-six study, in metres. Proportions are illustrative.

Motion plan: static display prop. The pulley, heads and case share one shell.
Flow: eight case rails along Z. Each of six open side panels fans from four
corners to eight edges on the flat flange. Keep that order through all six
fin steps and the head. A second open panel turns upward into the intake.
"""
from math import cos, sin, tau

from geometry import Kit
from surface import Surface


H = .148  # crank centre
PITCH = .19


def _double(s, outer, inner, mat):
    """Terminate extra edges on the flat flange. Vertex 0 follows corner 0."""
    assert len(inner) == 2*len(outer)
    for i,a in enumerate(outer):
        b = outer[(i+1)%len(outer)]
        s.face([a, inner[2*i-1], inner[2*i]], mat)
        s.face([a, b, inner[2*i+1], inner[2*i]], mat)
    s.seam(inner, closed=True)


def _intake(s, opening, sign, z):
    """A recessed throat with a rolled lip. Leave the head open at its root."""
    x = sum(s.verts[v][0] for v in opening)/4
    def circle(y, r):
        return s.loop((x+sign*r*cos(a), y, z+r*sin(a))
                      for a in ((i-1.5)*tau/8 for i in range(8)))

    rim = circle(H+.089, .034)
    _double(s, opening, rim, "alloy")
    for y,r,metal,cut in [
        (.251,.034,"shadow",True), (.255,.031,"edgeTrim",False),
        (.306,.034,"bronze",False), (.335,.046,"bronze",True),
        (.341,.046,"edgeTrim",False), (.341,.040,"bronze",True),
        (.332,.039,"bronze",False), (.306,.029,"shadow",False),
        (.251,.026,"dark",True)
    ]:
        nxt = circle(y, r)
        s.bridge(rim, nxt, metal, smooth=True, cut=0, uv=(0,1))
        if cut:
            s.seam(nxt, closed=True)
        rim = nxt
    s.face(rim, "dark")


def _barrel(s, opening, sign, z):
    def ring(x, w, h, c):
        return s.loop((sign*x, H+v, z+u) for u,v in (
            (-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),
            (w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)))

    rim = ring(.114,.072,.077,.018)
    _double(s, opening, rim, "cast")

    def step(x, w, h, c, mat, *, port=False, smooth=False):
        nonlocal rim
        nxt = ring(x,w,h,c)
        s.bridge(rim, nxt, mat, skip=(4,) if port else (), cut=0, smooth=smooth)
        if port:
            socket = [rim[5], nxt[5], nxt[4], rim[4]]
            s.seam(socket, closed=True)
            _intake(s, socket, sign, z)
        rim = nxt

    step(.128,.072,.077,.018,"alloy")
    step(.134,.056,.059,.012,"cast")
    s.seam(rim, closed=True)
    # Core -> shoulder -> outer edge -> return. Each step reuses the previous
    # eight vertices. Open one UV strip along the underside. Broad corner
    # cuts limit the skew between the smaller and larger sections.
    for i in range(6):
        a = .143 + i*.021
        step(a,      .056,.059,.012,"shadow")
        step(a,      .079,.083,.020,"alloy",smooth=True)
        step(a+.006, .079,.083,.020,"finEdge")
        step(a+.006, .056,.059,.012,"alloy",smooth=True)
    s.seam(rim, closed=True)
    step(.265,.056,.059,.012,"shadow")
    step(.265,.081,.086,.015,"cast")
    step(.274,.084,.089,.015,"alloy")
    s.seam(rim, closed=True)
    step(.348,.084,.089,.015,"cast",port=True)
    s.seam(rim, closed=True)
    step(.348,.078,.083,.013,"shadow")
    step(.355,.078,.083,.013,"shadow")
    step(.358,.084,.089,.016,"red")
    step(.373,.084,.089,.016,"red")
    step(.383,.075,.080,.015,"red")
    s.seam(rim, closed=True)
    s.face(rim,"cover")


def _crank(s, panel):
    # Carry the same 16 rails through the bearing, shaft, pulley and hub.
    def circle(depth, radius):
        return s.loop((radius*cos(a), H+radius*sin(a), -depth)
                      for a in ((i-4.5)*tau/16 for i in range(16)))

    rim = circle(.304,.095)
    _double(s,panel,rim,"cast")
    for d,r,m in [
        (.314,.095,"alloy"),(.322,.087,"cast"),(.322,.051,"cast"),
        (.327,.051,"edgeTrim"),(.327,.026,"shadow"),
        (.339,.026,"shadow"),(.339,.085,"shadow"),(.345,.085,"edgeTrim"),
        (.349,.075,"shadow"),(.363,.075,"dark"),(.367,.085,"shadow"),
        (.373,.085,"edgeTrim"),(.373,.070,"shadow"),(.366,.063,"cast"),
        (.366,.032,"cast"),(.377,.032,"bronze"),(.377,.021,"bronze"),
        (.385,.021,"edgeTrim")
    ]:
        nxt = circle(d,r)
        s.bridge(rim,nxt,m,cut=0,smooth=True,uv=(0,1))
        s.seam(nxt,closed=True)
        rim = nxt
    s.face(rim, "hub")


def _casting(body):
    s = Surface()
    def section(z):
        return s.loop((x,y,z) for x,y in [
            (-.071,.023),(.071,.023),(.114,.057),(.114,.239),
            (.071,.273),(-.071,.273),(-.114,.239),(-.114,.057)])

    front, rear = section(-.304), section(.304)
    rows = [section(PITCH*k) for k in (-1.5,-.5,.5,1.5)]
    for cap, row in ((front,rows[0]), (rear,rows[-1])):
        s.bridge(cap,row,"alloy",cut=0)
        s.seam(cap,closed=True)
        s.seam(row,closed=True)
    s.face(rear, "cast")
    _crank(s,front)
    for k,(a,b) in enumerate(zip(rows,rows[1:])):
        # Side windows, sump and top cover all use the original case rails.
        s.bridge(a,b,"cast",skip=(0,2,4,6))
        for i in range(8):
            s.seam([a[i],b[i]])
        for sign,low,high in ((1,2,3), (-1,7,6)):
            socket = [a[low],b[low],b[high],a[high]]
            s.seam(socket,closed=True)
            _barrel(s,socket,sign,(k-1)*PITCH+sign*.006)
    for a,b,profile in (
        (0,1,[(.013,.071,"shadow"),(0,.059,"cast")]),
        (5,4,[(.278,.069,"shadow"),(.291,.069,"red"),(.301,.059,"red")])
    ):
        # End the two longitudinal panel divisions on the flat cap.
        outer = [row[a] for row in rows]+[row[b] for row in reversed(rows)]
        s.seam(outer,closed=True)
        for y,w,m in profile:
            inner = s.loop((x,y,s.verts[v][2]) for x,values in ((-w,outer[:4]),(w,outer[4:])) for v in values)
            s.bridge(outer,inner,m,cut=0)
            outer = inner
        s.seam(outer,closed=True)
        for j in range(3):
            s.face([outer[j],outer[j+1],outer[6-j],outer[7-j]], "lid" if a else "cast")
    s.finish(body)


def build():
    kit = Kit("flat-six", "Flat-six", unwrap=True)
    red = dict(kind="paint", color="#A53624", metal=.33, rough=.42, wear=.12)
    kit.palette("Engine", {
        "cast": dict(kind="metal",color="#65747B",rough=.56,metal=.64),
        "alloy": dict(kind="metal",color="#A6B0B1",rough=.46,metal=.74),
        "finEdge": dict(kind="metal",color="#CFD2CC",rough=.31,metal=.79),
        "edgeTrim": dict(kind="metal",color="#C4C4BC",rough=.33,metal=.78),
        "bronze": dict(kind="metal",color="#CB894A",rough=.35,metal=.78),
        "shadow": dict(kind="metal",color="#303C43",rough=.57,metal=.57),
        "dark": dict(kind="metal",color="#171C22",rough=.73,metal=.27),
        "red": red,
        "cover": dict(red,span=(.15,.16),details=[
            dict(kind="screw",center=(x,y),radius=.008,height=.0016,color="#D8D7CA",metal=.85)
            for x in (-.055,.055) for y in (-.061,.061)]+[
            dict(kind="strip",center=(0,y),size=(.118,.009),bevel=.003,height=.0018)
            for y in (-.027,-.009,.009,.027)]),
        "lid": dict(red,span=(.118,.19),details=[
            dict(kind="line",along="v",offset=x,width=.006,height=-.0012)
            for x in (-.033,-.022,-.011,0,.011,.022,.033)]),
        "hub": dict(kind="metal",color="#AAB4B5",span=(.042,.042),details=[
            dict(kind="screw",radius=.012,height=.002,color="#363F42",metal=.85)]),
    })
    body = kit.prop("FlatSix","Flat-six","Engine",view=(.75,.83,-1))
    _casting(body)
    return kit
