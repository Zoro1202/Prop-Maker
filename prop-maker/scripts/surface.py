"""Author one indexed shell by extending existing boundary loops."""
from bisect import bisect_left, bisect_right
from math import isfinite

from geometry import Part, cross, dot, length, mul, point, projected, sub, _winding


def check_edges(meshes, *, tolerance=1e-8):
    """Check (name, positions, faces) in a common frame, preserving real clearances.

    Any positive-length collinear overlap has an endpoint on the other segment.
    Search the narrowest sorted coordinate range for those endpoints, then test
    distances in 3D. One indexed edge shared by two faces is visited only once.
    """
    points, labels, links = [], [], []
    for name, verts, faces in meshes:
        base = len(points)
        points.extend(verts)
        labels.extend((name, i) for i in range(len(verts)))
        links.extend(set() for _ in verts)
        for face in faces:
            for a, b in zip(face, face[1:]+face[:1]):
                links[base+a].add(base+b)
                links[base+b].add(base+a)
    axes = [sorted((p[k], i) for i,p in enumerate(points)) for k in range(3)]

    def candidates(a, b):
        best = len(points)+1
        for axis, x, y in zip(axes, a, b):
            lo = bisect_left(axis, (min(x,y)-tolerance, -1))
            hi = bisect_right(axis, (max(x,y)+tolerance, len(points)))
            if hi-lo < best:
                best, selected, start, end = hi-lo, axis, lo, hi
        for i in range(start,end):
            yield selected[i][1]

    def edge(i,j):
        return f"{labels[i][0]}[{labels[i][1]}, {labels[j][1]}]"

    for a, neighbours in enumerate(links):
        for b in neighbours:
            if b <= a:
                continue
            start, end = points[a], points[b]
            vector = sub(end, start)
            span = length(vector)
            if span <= tolerance:
                raise ValueError(f"collapsed edge {edge(a,b)}")
            axis = mul(vector, 1/span)
            for v in candidates(start, end):
                if v == a or v == b:
                    continue
                offset = sub(points[v], start)
                t = dot(offset, axis)
                if t < -tolerance or t > span+tolerance or length(cross(offset, axis)) > tolerance:
                    continue
                # Contact at one point is permitted between separate moving parts.
                for w in links[v]:
                    other = sub(points[w], start)
                    if length(cross(other, axis)) > tolerance:
                        continue
                    u = dot(other, axis)
                    overlap = min(span, max(t,u))-max(0., min(t,u))
                    if overlap > tolerance:
                        raise ValueError(f"overlapping edges {edge(a,b)} and {edge(v,w)}. "
                                         "Remove the buried faces and reuse the boundary indices.")
                if labels[a][0] == labels[v][0] and tolerance < t < span-tolerance:
                    raise ValueError(f"T-junction at vertex {labels[v][1]} on {edge(a,b)}. "
                                     "Split the edge and share the vertex.")


def check_surface(verts, faces, seams, name):
    """Check edge incidence, vertex fans, distinct positions and authored cuts."""
    if len(set(verts)) != len(verts):
        raise ValueError(f"{name}: coincident vertices, reuse boundary indices")
    fans = [{} for _ in verts]
    for face in faces:
        for i, v in enumerate(face):
            a, b = face[i-1], face[(i+1) % len(face)]
            fans[v].setdefault(a, set()).add(b)
            fans[v].setdefault(b, set()).add(a)
    for i, links in enumerate(fans):
        if not links or any(len(n) != 2 for n in links.values()):
            raise ValueError(f"{name}: isolated vertex or open fan at {i}")
        seen = set()
        pending = [next(iter(links))]
        while pending:
            v = pending.pop()
            if v not in seen:
                seen.add(v)
                pending.extend(links[v]-seen)
        if len(links) != len(seen):
            raise ValueError(f"{name}: pinched vertex at {i}")
    for a, b in seams:
        if not 0 <= a < len(fans) or b not in fans[a]:
            raise ValueError(f"{name}: seam {(a,b)} is not a mesh edge")


class Surface(Part):
    """One surface per rigid part. Indices are local to this construction."""
    def __init__(self):
        super().__init__("Surface")

    def vert(self, p):
        self.verts.append(point(p))
        return len(self.verts)-1

    def loop(self, points):
        return [self.vert(p) for p in points]

    def face(self, indices, mat, *, uv=None, smooth=False):
        f = tuple(indices)
        if len(f)<3 or len(set(f)) != len(f) or min(f)<0 or max(f)>=len(self.verts):
            raise ValueError(f"Invalid face {f}")
        coords = list(uv) if uv is not None else projected([self.verts[i] for i in f])
        if len(coords)!=len(f) or any(not (isfinite(t) and -1e-6<=t<=1.000001)
                                      for u,v in coords for t in (u,v)):
            raise ValueError(f"Invalid source UV on {f}")
        self.faces.append(f)
        self.mats.append(mat)
        self.smooth.append(bool(smooth))
        self.uv.append(coords)

    def bridge(self, a, b, mat, *, smooth=False, cut=None, skip=(), uv=None):
        """Join corresponding vertices. Omitted quads leave ports for other loops."""
        n = len(a)
        if n < 3 or len(b)!=n or (not isinstance(mat,str) and len(mat)!=n):
            raise ValueError("Mismatched bridge loops or materials")
        if cut is not None:
            self.seam([a[cut], b[cut]])
        for i in range(n):
            if i in skip:
                continue
            j = (i+1)%n
            st = None
            if uv is not None:
                v0, v1 = uv
                st = [(i/n,v0), ((i+1)/n,v0), ((i+1)/n,v1), (i/n,v1)]
            self.face([a[i],a[j],b[j],b[i]], mat if isinstance(mat,str) else mat[i],
                      smooth=smooth, uv=st)

    def finish(self, part):
        """Commit only a complete manifold, without welding close but unrelated edges."""
        if part.verts or not self.faces:
            raise ValueError("Use one complete surface on an empty part")
        if _winding(self.verts,self.faces)[1] != 1:
            raise ValueError(f"{part.name}: expected one connected shell")
        check_surface(self.verts,self.faces,self.seams,part.name)
        part._append(self.verts,self.faces,self.mats,self.uv,self.smooth)
        part.seams.update(self.seams)
        return part
