"""Reusable indexed mesh patterns in metres. Run this file with --list or --show NAME."""
from dataclasses import dataclass
from math import cos, isfinite, pi, sin, tau

if __name__ == "__main__":
    from pathlib import Path
    import sys
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import Y, add, cross, dot, length, mul, point, sub, unit
from surface import Surface


def _positive(*values):
    if any(not isfinite(x) or x <= 0 for x in values):
        raise ValueError("Expected positive finite dimensions in metres")


def _repeats(count):
    if type(count) is not int or count < 1:
        raise ValueError("Expected a positive integer repeat count")


def _check_corners(points, normal):
    """A flat join must triangulate cleanly along either diagonal."""
    for i,p in enumerate(points):
        turn = cross(sub(p,points[i-1]),sub(points[(i+1)%len(points)],p))
        if dot(turn,normal)<=1e-12:
            raise ValueError("Align the section corners to avoid a collapsed or concave face")


def transition_2to1(s, coarse, dense, mat):
    """Join existing N and 2N loops on a flat flange without adding vertices.

    Follow the same winding. Pair dense[2*i:2*i+2] with coarse edge i.
    Keep both boundaries open before calling. The dense loop gets a UV seam.
    """
    if (len(coarse)<3 or len(dense)!=2*len(coarse) or
            len(set(coarse).union(dense))!=len(coarse)+len(dense)):
        raise ValueError("Use disjoint N and 2N loops with at least three corners")
    a,b,c = (s.verts[coarse[i]] for i in (0,1,-1))
    normal = unit(cross(sub(b,a),sub(c,a)))
    if any(abs(dot(sub(s.verts[j],a),normal))>1e-8 for ring in (coarse,dense) for j in ring):
        raise ValueError("Keep the two transition loops on one flat flange")
    faces = []
    for i,a in enumerate(coarse):
        b = coarse[(i+1)%len(coarse)]
        faces.append([a, dense[2*i], dense[2*i-1]])
        faces.append([a, b, dense[2*i+1], dense[2*i]])
    for face in faces:
        _check_corners([s.verts[v] for v in face],normal)
    for face in faces:
        s.face(face,mat)
    s.seam(dense, closed=True)


def _cuts(indices, n):
    cuts = tuple(indices)
    if not cuts or any(type(i) is not int or not 0<=i<n for i in cuts):
        raise ValueError("Choose one or more UV cuts at existing corner indices")
    return cuts


def fin_stack(s, root, outer, axis, *, count, lead, pitch, thickness, core, shoulder, edge, cuts=None):
    """Extend a convex open loop through cooling fins, returning the last open core.

    root holds vertex indices. outer holds matching XYZ points in the same
    plane, in the same order. axis points out of that plane. lead measures the
    first gap, pitch the start-to-start spacing. Continue the core before capping.
    UV strips split at all four corners on a four-sided core and at index 0
    otherwise. Pass cuts=(...) to choose specific rails.
    """
    _repeats(count)
    _positive(lead,pitch,thickness)
    axis = unit(point(axis))
    inner = [s.verts[i] for i in root]
    outer = [point(p) for p in outer]
    n = len(root)
    if n < 3 or n != len(outer) or thickness >= pitch:
        raise ValueError("Match the two profiles and keep thickness below pitch")
    if cuts is None:
        cuts = range(4) if n==4 else (0,)
    cuts = _cuts(cuts,n)
    if any(abs(dot(sub(p,inner[0]),axis)) > 1e-8 for p in inner+outer):
        raise ValueError("Put both sections on the same plane perpendicular to the fin axis")
    # Each shoulder quad must turn the same way at all four corners. A shifted,
    # reversed or crossing profile can otherwise leave a twisted strip.
    turn = cross(sub(inner[1],inner[0]),sub(inner[-1],inner[0]))
    outward = mul(axis,-1) if dot(turn,axis)>0 else axis
    for i in range(n):
        _check_corners([inner[i-1],inner[i],outer[i],outer[i-1]],outward)
    rim = root
    s.seam(rim,closed=True)
    for i in range(count):
        a = lead+i*pitch
        for section,d,mat,smooth in ((inner,a,core,False), (outer,a,shoulder,True),
                                     (outer,a+thickness,edge,False), (inner,a+thickness,shoulder,True)):
            nxt = s.loop(add(p,mul(axis,d)) for p in section)
            s.bridge(rim,nxt,mat,smooth=smooth)
            for j in cuts:
                s.seam([rim[j],nxt[j]])
            rim = nxt
    s.seam(rim,closed=True)
    return rim


def panel_profile(s, root, axis, steps, *, cuts=(0,), seam_end=True):
    """Extend a rectangular opening through a trim, bevel or recess.

    Give the four existing corners in order and an outward normal. Each step
    is (inset, depth, material) in metres relative to the original rectangle.
    Positive depth projects outward. Negative depth recesses the panel.
    Split long UV strips at the specified corners. Continue the returned
    four indices or make a face to close the recess. For a shallow capped
    bevel, cut the four corners and set seam_end=False to keep one island.
    """
    if len(root)!=4:
        raise ValueError("Use a four-corner rectangle")
    cuts = _cuts(cuts,4)
    a,b,c,d = (s.verts[i] for i in root)
    u,v,normal = unit(sub(b,a)),unit(sub(d,a)),unit(point(axis))
    if (abs(dot(u,v))>1e-7 or length(sub(sub(c,d),sub(b,a)))>1e-7 or
            abs(dot(u,normal))>1e-7 or abs(dot(v,normal))>1e-7):
        raise ValueError("The root must be rectangular and the axis perpendicular to it")
    limit = min(length(sub(b,a)),length(sub(d,a)))/2
    steps = list(steps)
    if not steps:
        raise ValueError("Supply at least one profile step")
    inset = depth = previous_rise = 0
    for w,z,mat in steps:
        if not isfinite(w) or not isfinite(z) or w<inset or w>=limit or not mat:
            raise ValueError("Increase the inset without collapsing the panel")
        if w==inset and (z==depth or (z-depth)*previous_rise<0):
            raise ValueError("Avoid repeated or retraced profile edges")
        previous_rise = z-depth if w==inset else 0
        inset,depth = w,z

    rim = root
    s.seam(rim,closed=True)
    corners = [(a,1,1),(b,-1,1),(c,-1,-1),(d,1,-1)]
    for w,z,mat in steps:
        nxt = s.loop(add(add(p,mul(normal,z)),add(mul(u,i*w),mul(v,j*w))) for p,i,j in corners)
        s.bridge(rim,nxt,mat)
        for i in cuts:
            s.seam([rim[i],nxt[i]])
        rim = nxt
    if seam_end:
        s.seam(rim,closed=True)
    return rim


def wound_lead(*, radius, cable_radius, start, end, rear, front, stations, tail):
    """Sample clockwise cable turns and a straight tangent leaving a reel.

    Supply unwrapped angles in radians (start > end), orbit radius to the cable
    centre, axial depths toward the viewer and stations per turn. The caller
    owns the first ring. For each returned (x, y, depth, heading, seam) extend
    the same cable cross section. The last sample ends the straight tail.
    """
    _repeats(stations)
    _positive(radius,cable_radius,tail)
    if (not all(isfinite(n) for n in (start,end,rear,front)) or
            radius<=cable_radius or stations<8 or stations%4 or
            start-end<tau/stations or front<=rear):
        raise ValueError("Use a clockwise arc, increasing depth and a multiple of four stations")
    advance = (front-rear)/(start-end)
    if start-end>=tau and advance*tau<=2*cable_radius:
        raise ValueError("Leave space between adjacent cable turns")
    if pi < start-end < tau:
        # Before a full turn, the tangent can still run straight into the
        # inlet. Include the axial advance when finding the nearest point.
        tangent = sin(end),-cos(end),advance/radius
        inlet = radius*(cos(start)-cos(end)),radius*(sin(start)-sin(end)),rear-front
        along = max(0,min(tail,dot(inlet,tangent)/dot(tangent,tangent)))
        if length(sub(inlet,mul(tangent,along)))<=2*cable_radius:
            raise ValueError("Leave space between the cable inlet and the free tail")
    step = tau/stations
    samples = []
    # Work backwards from release so that the flats align on successive turns.
    for i in reversed(range(round((start-end)/step))):
        a = end+i*step
        samples.append((radius*cos(a),radius*sin(a),rear+advance*(start-a),a-tau/4,
                        (i+1)%stations==3*stations//4))
    x,y = radius*cos(end),radius*sin(end)
    samples.append((x+tail*sin(end),y-tail*cos(end),front+tail*advance/radius,end-tau/4,False))
    return samples


def roof_courses(s, *, width, run, rise, rows, lip, thickness, tiles, edge, soffit, open_back=False):
    """Build one pitched roof slope with real stepped edges and one top quad per course.

    Start under the eave at Y=0, Z=-run and climb to the wall at Z=0. Alternate the
    supplied tile swatches. Their U direction spans the width. Use open_back
    to return the four existing indices at the high end for a continuous join.
    """
    _repeats(rows)
    _positive(width,run,rise,lip,thickness)
    if lip>=min(thickness,rise/rows):
        raise ValueError("Keep each lip smaller than both the course rise and roof thickness")
    if not tiles or isinstance(tiles,str) or not all(isinstance(m,str) and m for m in tiles):
        raise ValueError("Give a nonempty sequence of tile swatch names")

    def pair(y,z):
        return s.loop([(-width/2,y,z),(width/2,y,z)])

    bottom, top = pair(0,-run), pair(thickness,-run)
    s.face(bottom+top[::-1],edge)
    for k in (0,1):
        s.seam([bottom[k],top[k]])
    side = top
    for i in range(1,rows+1):
        y,z = rise*i/rows,run*(i-rows)/rows
        foot = pair(y,z)
        low = pair(y+thickness-lip,z)
        high = pair(y+thickness,z) if i<rows else low
        s.face(top+low[::-1],tiles[(i-1)%len(tiles)],uv=[(0,0),(1,0),(1,1),(0,1)])
        s.face(bottom+foot[::-1],soffit)
        if i<rows:
            s.face(low+high[::-1],edge)
        for k in (0,1):
            # End grain follows the step. Do not run vertical tile joints
            # across the underside or close each row as a separate box.
            s.face([bottom[k],side[k],low[k],foot[k]],edge)
            if i>1:
                s.face([side[k],top[k],low[k]],edge)
            s.seam([bottom[k],foot[k]])
            s.seam([top[k],low[k]])
            if i<rows:
                s.seam([low[k],high[k]])
        bottom,side,top = foot,low,high
    rim = bottom+top[::-1]
    s.seam(rim,closed=True)
    if open_back:
        return rim
    s.face(rim,edge)


@dataclass(frozen=True)
class ArchedOpening:
    """Cut a round-headed passage through a wall, optionally fitting a hinged leaf.

    clear_width controls the radius, mouldings and hinge clearances.
    spring_height locates the start of the curved head above the floor.
    Call build(prop, leaf_name=None) for an empty opening, or supply a
    confirmed moving leaf name. Use reveal(surface) to continue a larger wall.
    """
    clear_width: float = 1.16
    spring_height: float = 1.76
    wall_width: float = 2.64
    wall_height: float = 2.83
    wall_depth: float = .28

    def __post_init__(self):
        _positive(self.clear_width,self.spring_height,self.wall_width,self.wall_height,self.wall_depth)
        if (self.wall_width/2 <= .742*self.scale or
                self.wall_height <= self.spring_height+.742*self.scale or
                self.spring_height <= .173*self.scale):
            raise ValueError("Leave room around the outer arch and below the spring line")

    @property
    def scale(self):
        return self.clear_width/1.16

    @property
    def panel_span(self):
        return self.spring_height+.288*self.scale, .922*self.scale

    def _arch(self, s, radius, base, z, offset=0):
        r = radius*self.scale
        points = [(-r,base*self.scale), (r,base*self.scale)]
        points.extend((r*cos(i*pi/12),self.spring_height+r*sin(i*pi/12)) for i in range(13))
        return s.loop((x+offset,y,z) for x,y in points)

    def _elevation(self, s, z, opening):
        # Reduce twelve arch segments to four edges on the flat spandrels.
        w,h,t = self.wall_width/2,self.wall_height,self.spring_height
        edge = s.loop((x,y,z) for x,y in [
            (-w,0), (w,0), (w,t), (w,h), (0,h), (-w,h), (-w,t)])
        for i,j in [(0,1),(1,2),(-1,0)]:
            s.face([edge[i],edge[j],opening[j],opening[i]],"plaster")
        for k in range(4):
            a,b = edge[k+2:k+4]
            p,q,r,t = opening[2+3*k:6+3*k]
            s.face([a,p,q],"plaster")
            s.face([a,b,r,q],"plaster")
            s.face([b,t,r],"plaster")
        s.seam(edge,closed=True)
        return edge

    def _profile(self, s, root, steps, offset=0):
        s.seam(root,closed=True)
        for radius,base,z,material in steps:
            ring = self._arch(s,radius,base,z,offset)
            s.bridge(root,ring,material,smooth=True)
            for i in (0,1,2,-1):
                s.seam([root[i],ring[i]])
            root = ring
        s.seam(root,closed=True)
        return root

    def reveal(self, s):
        """Return live front and rear loops. Fill the wall up to them, leaving the passage open."""
        z,u = -self.wall_depth/2,self.scale
        rim = self._arch(s,.742,.016,z)
        back = self._profile(s,rim,[
            (.742,.016,z-.033*u,"sandstone"), (.725,.022,z-.050*u,"limestone"),
            (.660,.028,z-.050*u,"sandstone"), (.655,.033,z-.040*u,"shade"),
            (.631,.040,z-.040*u,"shade"), (.620,.051,z-.065*u,"limestone"),
            (.594,.056,z-.065*u,"sandstone"), (.580,.065,z-.050*u,"limestone"),
            (.580,.065,-z,"sandstone")])
        return rim,back

    def _leaf(self, part):
        s = Surface()
        u,x = self.scale,-part.pivot[0]
        rim = self._arch(s,.548,.086,.061*u,x)
        s.face(rim,"timber")
        panel = self._profile(s,rim,[
            (.555,.079,.054*u,"timber"), (.555,.079,.008*u,"timber"),
            (.547,.087,0,"enamel"), (.490,.144,0,"enamel"),
            (.484,.150,.006*u,"brass"), (.472,.162,.006*u,"brass"),
            (.461,.173,.018*u,"timber")],x)
        height,width = self.panel_span
        uv = [((s.verts[i][1]-.173*u)/height,.5-(s.verts[i][0]-x)/width) for i in panel]
        s.face(panel,"boards",uv=uv)
        s.finish(part)

    def build(self, prop, *, leaf_name):
        """Finish one standalone wall. A named leaf swings outward about +Y toward -Z."""
        s = Surface()
        rim,reveal = self.reveal(s)
        front = self._elevation(s,-self.wall_depth/2,rim)
        back = self._elevation(s,self.wall_depth/2,reveal)
        s.bridge(front,back,"plaster")
        for i in (0,1,3,5):
            s.seam([front[i],back[i]])
        s.finish(prop)
        if leaf_name is not None:
            pivot = (-.555*self.scale,0,-self.wall_depth/2-.021*self.scale)
            self._leaf(prop.part(leaf_name,pivot,joint=("rotate",Y)))


# Derive CLI signatures and descriptions from the public functions themselves.
EXAMPLES = {ArchedOpening:"portal.py", roof_courses:"canopy.py",
            panel_profile:"sash.py", wound_lead:"printshop_reel.py",
            transition_2to1:"flat_six.py", fin_stack:"flat_six.py"}


def main():
    import argparse
    import inspect
    entries = {f.__name__: f for f in EXAMPLES}
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list",action="store_true",help="List patterns and example recipes")
    action.add_argument("--show",choices=entries,help="Show call signature and boundary rules")
    action.add_argument("--gallery",metavar="NEW.html",help="Write an offline, interactive mesh gallery")
    parser.add_argument("--lang",choices=("en","ko"),default="en",help="Initial gallery language")
    args = parser.parse_args()
    if args.gallery:
        from pattern_gallery import write
        write(args.gallery,args.lang)
        return
    for name,f in entries.items():
        if args.show and args.show!=name:
            continue
        docs = inspect.getdoc(f)
        if args.show:
            print(f"{name}{inspect.signature(f)}\n{docs}\nExample: assets/{EXAMPLES[f]}")
        else:
            print(f"{name:18} {docs.splitlines()[0]}  [assets/{EXAMPLES[f]}]")


if __name__=="__main__":
    main()
