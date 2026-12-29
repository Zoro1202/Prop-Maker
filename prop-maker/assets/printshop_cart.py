"""The tub, runners, bearings and handle share one continuous skin."""
from math import cos, sin, tau

from geometry import Y, add, corner, cross, sub, unit
from surface import Surface


def _side(s, low, high, sign):
    # Leave the four outer edges intact. Raise the two stiffeners out of
    # the middle of this panel so each has a shared, open root.
    a, b = low
    c, d = high
    def row(t):
        x, y = sign*(.356+.06*t), .342+.328*t
        return s.loop((x, y, sign*z) for z in (-.389,-.346,.346,.389))

    bottom, top = row(.035), row(.965)
    for left, right, inner in ((a,b,bottom), (c,d,top)):
        s.face([left,inner[0],inner[1]], "enamel")
        s.face([left,right,inner[2],inner[1]], "enamel")
        s.face([right,inner[2],inner[3]], "enamel")
    for i, left, right in ((0,a,c), (3,b,d)):
        s.face([left,bottom[i],top[i],right], "enamel")
    panel = [bottom[1],bottom[2],top[2],top[1]]
    uv = [(.5+sign*s.verts[i][2]/1.242, (s.verts[i][1]-.342)/.328) for i in panel]
    s.face(panel, "side", uv=uv)
    for j in (0,2):
        root = [bottom[j],bottom[j+1],top[j+1],top[j]]
        rim = s.loop((x+sign*.009, y+(.006 if y<.5 else -.006),
                      z+(.005 if i in (0,3) else -.005)*sign)
                     for i,(x,y,z) in enumerate(s.verts[k] for k in root))
        s.bridge(root, rim, "frame")
        s.face(rim, "frame")
        s.seam(root, closed=True)
        for edge in zip(root,rim):
            s.seam(edge)


def _pan(s):
    def station(w,z,y,cut=.039):
        return s.loop((x,y,v) for x,v in [
            (-w+cut,-z),(w-cut,-z),(w,-z+cut),(w,z-cut),
            (w-cut,z),(-w+cut,z),(-w,z-cut),(-w,-z+cut)])
    base, low, high, step, lip, inner, neck, bed = [station(*dims) for dims in (
        (.342,.54,.327,.027),(.356,.55,.342),(.416,.66,.67),(.435,.68,.677),
        (.435,.68,.715),(.397,.639,.715),(.397,.639,.683),(.333,.529,.366))]
    s.bridge(base,low,"frame")
    s.bridge(low,high,"enamel",skip=(2,6))
    _side(s,low[2:4],high[2:4],1)
    _side(s,low[6:8],high[6:8],-1)
    s.bridge(high,step,"frame")
    s.bridge(step,lip,"frame")
    s.bridge(lip,inner,"frame")
    s.bridge(inner,neck,"enamel",cut=6)
    s.bridge(neck,bed,"enamel")
    s.face(bed,"enamel")
    for ring in (low,high,lip,inner,neck,bed):
        s.seam(ring,closed=True)
    for i in (0,2,4,6):
        s.seam([low[i],high[i],step[i],lip[i],inner[i]])
        s.seam([neck[i],bed[i]])

    # The underside is open exactly where each longitudinal runner begins.
    sockets = s.loop((x,.327,z) for x,z in [
        (-.242,-.5),(.242,-.5),(.322,-.5),(.322,.5),
        (.242,.5),(-.242,.5),(-.322,.5),(-.322,-.5)])
    s.bridge(base,sockets,"frame")
    s.face([sockets[i] for i in (0,1,4,5)],"frame")
    return [[sockets[i] for i in ids] for ids in ((0,7,6,5),(1,2,3,4))]


def _cheek(s, front, back):
    # Two eight-sided bores in each runner carry the axle across the cart.
    x = s.verts[front][0]
    bores, outline = [], []
    for z in (-.435,.435):
        rim = s.loop((x,y,z+dz) for dz,y in [
            (-.065,.263),(-.065,.183),(-.04,.153),(0,.145),
            (.04,.153),(.065,.183),(.065,.263),(0,.263)])
        bore = s.loop((x,.183+.026*sin(t),z+.026*cos(t))
                      for t in ((i+3)*tau/8 for i in range(8)))
        s.bridge(rim,bore,"frame")
        s.seam(bore,closed=True)
        bores.append(bore)
        outline.extend(rim[:7])
        edge = front if z<0 else back
        s.face([edge,rim[0],rim[7]],"frame")
        s.face([edge,rim[7],rim[6]],"frame")
    s.face([front,outline[6],outline[7],back],"frame")
    s.seam([front,*outline,back],closed=True)
    return outline, bores


def _runner(s, port):
    a,b,c,d = port
    inside, inner_bores = _cheek(s,a,d)
    outside, outer_bores = _cheek(s,b,c)
    s.seam(port,closed=True)
    for i in range(len(inside)-1):
        s.face([inside[i],outside[i],outside[i+1],inside[i+1]],"frame")
    s.face([d,c,outside[-1],inside[-1]],"frame")
    sign = 1 if s.verts[a][0]>0 else -1
    for bore in outer_bores:
        end = s.loop((sign*.388,s.verts[k][1],s.verts[k][2]) for k in bore)
        s.bridge(bore,end,"zinc",cut=3,smooth=True,uv=(0,1))
        s.face(end,"zinc")
        s.seam(end,closed=True)
    socket = [b,a,inside[0],outside[0]]
    s.seam(socket,closed=True)
    return socket, inner_bores


def _handle(s, sockets):
    left = [(-.282,.295,-.5),(-.282,.295,-.681),(-.282,.813,-1.155),
            (-.248,.863,-1.194),(-.221,.863,-1.194),(-.203,.863,-1.194)]
    path = left+[(-x,y,z) for x,y,z in reversed(left)]
    tangents = [unit(sub(b,a)) for a,b in zip(path,path[1:])]
    rings = []
    for i,p in enumerate(path):
        axis = unit(add(tangents[max(i-1,0)],tangents[min(i,len(tangents)-1)]))
        u = unit(cross(Y,axis))
        v = cross(axis,u)
        r = .033 if 4<=i<=7 else .021
        # At each square socket, point every third vertex at a corner.
        phase = .5 if i in (0,len(path)-1) else 0
        angles = ((j+phase)*tau/12 for j in range(12))
        rings.append(s.loop(corner(p,u,v,r*cos(t),r*sin(t)) for t in angles))
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        mat = {4:"ochre",5:"rubber",6:"ochre"}.get(i,"frame")
        s.bridge(a,b,mat,cut=9,smooth=True,uv=(0,1))
    for i in (0,3,4,7,8,11):
        s.seam(rings[i],closed=True)
    # Four open socket edges meet twelve tube edges. No hidden end caps.
    for port,ring in zip(sockets,(rings[0],rings[-1])):
        for i,a in enumerate(port):
            b = port[(i+1)%4]
            j,k,l,r = [ring[(3*i+d)%12] for d in (1,2,3,4)]
            s.face([a,j,k],"frame")
            s.face([a,b,l,k],"frame")
            s.face([b,l,r],"frame")


def body(m):
    s = Surface()
    sockets, axles = zip(*(_runner(s,port) for port in _pan(s)))
    for a,b in zip(*axles):
        s.bridge(a,b,"zinc",cut=3,smooth=True,uv=(0,1))
    _handle(s,sockets)
    s.finish(m)
