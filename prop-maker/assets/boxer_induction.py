"""Fixed individual throttle bodies for one bank of the air-cooled six.

The four head edges flare into an eight-sided foot with two stud ears.
Twelve rails carry the casting past the two butterfly shaft ports and a
side feed. Double to 24 only at the top clamp. Roll the open bell back
into a recessed throat. Cut the strips along the inboard wall and across
the shoulders. The linked shaft and fuel rail live on this same surface.
All lengths are in metres. The heads supply the longitudinal positions.
"""

from math import cos, sin, tau

from boxer_hardware import hex_seat, hose, strip
from geometry import add, corner, mul, sub, unit
from patterns import transition_2to1


def _stud(s, opening, sign, x, y, z, direction):
    """Use the flat ear as the washer seat. The head shares its rim."""
    def hexagon(height, r):
        return s.loop((sign*(x-direction*r*cos(a)), y+height, z-direction*r*sin(a))
                      for a in ((i-2)*tau/6 for i in range(6)))

    base = hexagon(0, .0076)
    for i, j in enumerate((0, 1, 3, 4)):
        n = (i+1) % 4
        k = (j+1) % 6
        if i == 1:
            # Fan out at the wide end of the trapezoid on both sides.
            s.face([opening[i], base[k], base[j]], "cast")
            s.face([opening[i], opening[n], base[k+1], base[k]], "cast")
        else:
            s.face([opening[i], opening[n], base[k], base[j]], "cast")
        if i == 3:
            s.face([opening[n], base[(k+1) % 6], base[k]], "cast")
    s.seam(base, closed=True)
    head = hexagon(.0055, .0076)
    bevel = hexagon(.0065, .0061)
    s.bridge(base, head, "steel", cut=4)
    s.bridge(head, bevel, "silver", cut=4)
    s.seam(bevel, closed=True)
    s.face(bevel, "alloy")


def _foot(s, port, sign, x, z, barrel):
    def pad(y, w, h):
        return s.loop((sign*(x+u), y, z+v) for u, v in (
            (-.019,-h), (.019,-h), (w,-.024), (w,.024),
            (.019,h), (-.019,h), (-w,.024), (-w,-.024)))

    s.seam(port, closed=True)
    rim = pad(.285, .040, .058)
    transition_2to1(s, port, rim, "cast")
    for y, w, h, mat in ((.288,.040,.058,"gasket"), (.297,.040,.058,"cast"),
                         (.299,.0385,.0565,"alloy")):
        nxt = pad(y, w, h)
        s.bridge(rim, nxt, mat, cut=6)
        rim = nxt
    s.seam(rim, closed=True)
    s.seam(barrel, closed=True)
    # The four sloping corners each absorb a single extra barrel edge.
    for side in range(4):
        i, j = 2*side, 3*side
        a, b, c = rim[i], rim[i+1], rim[(i+2) % 8]
        d, e, f, g = (barrel[(j+k) % 12] for k in range(4))
        if side in (0, 2):
            ear = [a, b, e, d]
            direction = side-1
            _stud(s, ear, sign, x, .299, z+direction*.045, direction)
        else:
            s.face([a,b,e,d], "cast")
        s.face([b,e,f], "cast")
        s.face([b,c,f], "cast")
        s.face([c,f,g], "cast")


def _stack(s, port, sign, x, z):
    def circle(y, r, n=12):
        # A four-degree outward cant opens the near mouths in a low view.
        slope = .07 if y > .405 else 0
        cx = x+slope*(y-.405)
        return s.loop((sign*(cx+r*cos(a)), y-slope*r*cos(a), z+r*sin(a))
                      for a in ((i-n/4-.5)*tau/n for i in range(n)))

    rim = circle(.299,.034)
    _foot(s, port, sign, x, z, rim)

    def step(y, r, mat, *, seam=False, skip=()):
        nonlocal rim
        nxt = circle(y, r, len(rim))
        s.bridge(rim, nxt, mat, smooth=True, cut=3*len(rim)//4, skip=skip, uv=(0,1))
        ports = []
        for i in skip:
            opening = [rim[i], rim[i+1], nxt[i+1], nxt[i]]
            s.seam(opening, closed=True)
            ports.append(opening)
        if seam:
            s.seam(nxt, closed=True)
        rim = nxt
        return ports

    step(.304, .034, "alloy")
    step(.309, .0295, "cast")
    step(.319, .0295, "shadow")
    step(.323, .035, "cast")
    step(.328, .037, "alloy", seam=True)
    front, rear = step(.348, .037, "cast", skip=(0,6), seam=True)
    step(.355, .035, "cast")
    step(.360, .036, "alloy", seam=True)
    feed, = step(.380, .036, "cast", skip=(3,), seam=True)
    step(.384, .034, "alloy")
    step(.384, .030, "dark")
    step(.396, .030, "rubber")
    step(.398, .032, "steel")
    step(.403, .032, "polished")
    step(.405, .031, "alloy", seam=True)

    mouth = circle(.405, .026, 24)
    transition_2to1(s, rim, mouth, "steel")
    rim = mouth
    step(.419, .026, "intake")
    step(.471, .0285, "intake")
    step(.502, .032, "intake", seam=True)
    step(.524, .037, "intake")
    step(.537, .0425, "intake")
    step(.543, .047, "intake", seam=True)
    step(.545, .050, "silver")
    step(.548, .050, "polished")
    step(.550, .0485, "polished")
    step(.5505, .046, "silver")
    step(.549, .043, "silver", seam=True)
    step(.542, .038, "steel")
    step(.526, .032, "intake")
    step(.500, .027, "shadow", seam=True)
    step(.457, .023, "dark")
    step(.405, .021, "dark", seam=True)
    s.face(rim, "dark")
    return front, [rear[1], rear[0], rear[3], rear[2]], feed


def _socket(s, opening, axis, profile):
    """Turn a rectangular feed port into a short turned union."""
    a,b,_,d = (s.verts[i] for i in opening)
    u,v = unit(sub(b,a)), unit(sub(d,a))
    center = add(a, mul(add(sub(b,a),sub(d,a)),.5))
    ring = opening
    for distance, radius, mat in profile:
        origin = add(center, mul(axis, distance))
        nxt = s.loop(corner(origin,u,v,radius*cos(t),radius*sin(t))
                     for t in ((i-2.5)*tau/8 for i in range(8)))
        if len(ring) == 4:
            transition_2to1(s, ring, nxt, mat)
        else:
            s.bridge(ring, nxt, mat, smooth=True, cut=0, uv=(0,1))
        ring = nxt
    s.seam(ring, closed=True)
    return ring


def _spindle(s, stacks):
    # A common shaft passes through the three castings. Only the exposed
    # lengths between opposed bearing shoulders need geometry.
    previous = None
    for i, (front, rear, _) in enumerate(stacks):
        for direction, opening in ((-1,front),(1,rear)):
            end = (i == 0 and direction < 0) or (i == len(stacks)-1 and direction > 0)
            steps = [(0,.0095,"cast"), (.006,.0095,"alloy"), (.007,.008,"bronze")]
            if end:
                steps.extend([(.011,.008,"brass"), (.012,.0065,"gold"),
                              (.012,.0038,"brass"), (.010,.0038,"steel")])
            else:
                steps.extend([(.012,.008,"brass"), (.014,.0045,"bronze")])
            rim = _socket(s, opening, (0,0,direction), steps)
            if end:
                s.face(rim, "black")
            elif direction < 0:
                s.bridge(previous, rim, "steel", cut=0, smooth=True, uv=(0,1))
            else:
                previous = rim


def _rail_end(s, rim, sign, z, direction):
    """Anodized rail, brass union nut and recessed terminal plug."""
    s.seam(rim, closed=True)
    for depth, r, mat in (
        (.003,.013,"rail"), (.003,.0105,"steel"), (.007,.0105,"black"),
        (.008,.013,"bronze"), (.016,.013,"brass"), (.0175,.011,"gold"),
        (.0175,.008,"bronze"), (.022,.008,"red"), (.023,.0068,"red"),
        (.023,.004,"steel"), (.020,.004,"black")):
        nxt = s.loop((sign*(.324+r*cos(t)), .370+r*sin(t), z+direction*depth)
                     for t in ((i-2.5)*tau/8 for i in range(8)))
        s.bridge(rim, nxt, mat, cut=0, smooth=mat in ("black","red"), uv=(0,1))
        if depth == .007 or depth == .0175 and mat == "gold":
            s.seam(nxt, closed=True)
        rim = nxt
        if direction>0 and r==.0068:
            return rim
    s.seam(rim, closed=True)
    s.face(rim, "dark")


def _comb(s, seat, sign):
    """Route three leads together through a saddle on the top rail face."""
    middle = (s.verts[seat[0]][2]+s.verts[seat[2]][2])/2
    def rectangle(y,w,h):
        return s.loop((sign*(.324+x),y,middle+z)
                      for x,z in ((-w,-h),(w,-h),(w,h),(-w,h)))

    s.seam(seat,closed=True)
    lower = rectangle(.383,.007,.029)
    s.bridge(seat,lower,"rail")
    s.seam(lower,closed=True)
    foot = rectangle(.386,.008,.029)
    s.bridge(lower,foot,"steel",cut=0)
    top = rectangle(.404,.008,.029)
    s.bridge(foot,top,"rail",skip=(1,3))
    rim = rectangle(.406,.006,.027)
    s.bridge(top,rim,"steel",cut=0)
    s.seam(rim,closed=True)
    s.face(rim,"black")

    result = []
    for direction,i,j in ((1,1,2),(-1,0,3)):
        x = .324+.008*direction
        box = [foot[i],foot[j],top[j],top[i]]
        s.seam(box,closed=True)
        panels = [s.loop((sign*x,y,middle+offset) for offset in (-.024,-.008,.008,.024))
                  for y in (.388,.402)]
        strip(s,box[:2],panels[0],"rail")
        strip(s,box[2:][::-1],panels[1],"rail")
        for a,b,k in ((0,3,0),(1,2,3)):
            s.face([box[a],box[b],panels[1][k],panels[0][k]],"rail")
        holes = []
        for k in range(3):
            end = [*panels[0][k:k+2],*panels[1][k:k+2][::-1]]
            z = middle+(k-1)*.016
            for d,r,mat in ((0,.006,"rail"),(.002,.006,"steel"),(.003,.004,"rubber")):
                nxt = s.loop((sign*(x+direction*d),.395+r*sin(t),z+r*cos(t))
                             for t in ((i-2)*tau/6 for i in range(6)))
                if not d:
                    hex_seat(s,end,nxt,mat)
                else:
                    s.bridge(end,nxt,mat,cut=0)
                end = nxt
            holes.append(end)
        result.append(holes)
    return list(zip(*result))


def _fuel_rail(s, feeds, sign):
    def section(z):
        return s.loop((sign*(.324+u),.370+v,z) for u,v in (
            (-.008,-.013), (.008,-.013), (.012,-.009), (.012,.009),
            (.008,.013), (-.008,.013), (-.012,.009), (-.012,-.009)))

    start, end = feeds[0][0]-.058, feeds[-1][0]+.058
    rim = section(start)
    _rail_end(s, rim, sign, start, -1)
    for station,(z,feed) in enumerate(feeds):
        a, b = section(z-.010), section(z+.010)
        s.bridge(rim, a, "rail", cut=7, skip=(4,) if station==2 else ())
        if station==2:
            guides = _comb(s,[rim[5],rim[4],a[4],a[5]],sign)
        s.bridge(a, b, "rail", cut=7, skip=(2,6))
        plug = [a[2], b[2], b[3], a[3]]
        s.seam(plug, closed=True)
        recess = _socket(s, plug, (sign,0,0), [
            (0,.0065,"rail"), (.002,.0065,"steel"), (.003,.0055,"silver"),
            (.003,.003,"alloy"), (.001,.003,"shadow")])
        s.face(recess, "black")
        outlet = [a[7], b[7], b[6], a[6]]
        s.seam(outlet, closed=True)
        # Leave a narrow visible injector body between the union collars.
        tip = _socket(s, feed, (sign,0,0),
                      [(0,.009,"cast"),(.004,.009,"bronze"),(.006,.0065,"brass")])
        root = _socket(s, outlet, (-sign,0,0),
                       [(0,.0085,"rail"),(.004,.0085,"steel"),(.005,.0065,"black")])
        s.bridge(tip, root, "black", cut=0, smooth=True, uv=(0,1))
        rim = b
    last = section(end)
    s.bridge(rim, last, "rail", cut=7)
    outlet = _rail_end(s,last,sign,end,1)
    return guides,outlet


def return_lines(s, pad, rails):
    """Twin hoses from the rail outlets to a common rear pressure regulator."""
    def ring(z,r):
        return s.loop((r*cos(a),.354+r*sin(a),z) for a in ((i-2.5)*tau/8 for i in range(8)))

    s.seam(pad,closed=True)
    rim = ring(.209,.014)
    transition_2to1(s,pad,rim,"red")
    # Several shoulders share the same depth. Cut only the outer return.
    for z,r,mat,cut in (
        (.214,.014,"steel",False),(.219,.023,"alloy",False),(.221,.029,"rail",True),
        (.225,.031,"steel",False),(.229,.029,"rail",True),(.253,.029,"rail",True),
        (.255,.031,"steel",False),(.258,.031,"gold",False),(.260,.029,"bronze",True),
        (.260,.026,"steel",False),(.266,.022,"black",False),(.267,.016,"rail",True),
        (.267,.012,"gold",False),(.274,.012,"brass",False),(.275,.010,"gold",True),
        (.275,.006,"steel",False),(.273,.006,"black",True)):
        nxt = ring(z,r)
        split = z==.253
        s.bridge(rim,nxt,mat,cut=0,skip=(2,6) if split else ())
        if split:
            for sign,i in ((1,2),(-1,6)):
                seat = [rim[i],rim[i+1],nxt[i+1],nxt[i]]
                s.seam(seat,closed=True)
                tip = _socket(s,seat,(sign,0,0),[
                    (0,.010,"rail"),(.004,.010,"steel"),(.008,.011,"brass"),
                    (.015,.011,"gold"),(.016,.009,"brass"),(.022,.009,"black"),
                    (.025,.0068,"silver")])
                end = rails[sign]
                # Leave a short straight section at the brass fitting. The long
                # sweep clears the fan housing and the clutch-flange fasteners.
                def point(x,y,z):
                    return sign*x,y,z
                hose(s,tip,end,[
                    (point(.107,.354,.241),point(.158,.349,.236),point(.224,.360,.254),7),
                    (point(.281,.370,.270),point(.324,.370,.290),None,9)],.0068,"lead")
        if cut:
            s.seam(nxt,closed=True)
        rim = nxt
    s.face(rim,"dark")


def induction(s, ports, sign):
    """Extend the three open head panels, in increasing Z, on the parent shell."""
    stacks, feeds = [], []
    for port in ports:
        x, _, z = mul(add(s.verts[port[0]],s.verts[port[2]]),.5)
        stack = _stack(s, port, sign, abs(x), z)
        stacks.append(stack)
        feeds.append((z, stack[2]))
    _spindle(s, stacks)
    return _fuel_rail(s, feeds, sign)
