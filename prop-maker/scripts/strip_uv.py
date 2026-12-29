"""Straighten complete quad strips between conformal unwrap and island packing."""
from collections import defaultdict
from math import sqrt


def _grid(chart, links):
    """Propagate unit squares through uncut edges, never through shared UV values."""
    first = chart[0]
    cells = {first: ((0,0), (1,0), (1,1), (0,1))}
    for face in chart:
        corners = cells[face]
        for side, (other, back) in links[face].items():
            a, b = corners[side], corners[(side+1)%4]
            dx, dy = b[1]-a[1], a[0]-b[0]
            across = (b, a, (a[0]+dx,a[1]+dy), (b[0]+dx,b[1]+dy))
            expected = across[-back:] + across[:-back]
            if cells.setdefault(other, expected) != expected:
                return
    occupied = {min(square) for square in cells.values()}
    x, y = zip(*occupied)
    w, h = max(x)-min(x)+1, max(y)-min(y)+1
    # A complete rectangle has exactly this many paired internal edges.
    # In particular, a slit ending inside the grid must stay open.
    if len(occupied) != len(chart) or w*h != len(chart):
        return
    if sum(len(links[f]) for f in chart) != 2*((w-1)*h+(h-1)*w):
        return
    return cells


def _lengths(points, axis):
    """Average each interval across the strip, preserving unequal segment lengths."""
    groups = defaultdict(list)
    dx, dy = (1,0) if axis == 0 else (0,1)
    for (x,y), p in points.items():
        q = points.get((x+dx,y+dy))
        if q is not None:
            groups[(x,y)[axis]].append((q-p).length)
    offsets = {min(groups): 0.}
    for k, lengths in sorted(groups.items()):
        mean = sum(lengths)/len(lengths)
        if min(lengths) <= 1e-10 or max(lengths) > mean*1.5 or min(lengths)*1.5 < mean:
            return
        offsets[k+1] = offsets[k] + mean
    return offsets


def _straighten(mesh, cells):
    uv = mesh.uv_layers["UVMap"].data
    points, corners = {}, {}
    area = 0.
    for face, square in cells.items():
        loops = list(mesh.polygons[face].loop_indices)
        for i, xy in zip(loops, square):
            corners[i] = xy
            points[xy] = mesh.vertices[mesh.loops[i].vertex_index].co
        a,b,c,d = [uv[i].uv for i in loops]
        area += abs((c-a).cross(d-b))*.5
        # Reject skewed or collapsed corners that would be forced to 90 degrees.
        p = [points[xy] for xy in square]
        edges = [(p[(j+1)%4]-p[j]).normalized() for j in range(4)]
        if any(abs(e.dot(edges[j-1])) > .6 for j,e in enumerate(edges)):
            return False
    u, v = _lengths(points, 0), _lengths(points, 1)
    if not u or not v or area <= 1e-15:
        return False
    width, height = max(u.values()), max(v.values())
    scale = sqrt(area/(width*height))
    cx, cy = [sum(uv[i].uv[k] for i in corners)/len(corners) for k in (0,1)]
    for i,(x,y) in corners.items():
        uv[i].uv = cx+(u[x]-width/2)*scale, cy+(v[y]-height/2)*scale
    return True


def straighten(mesh):
    """Return the number of adjusted UVMap charts. Call in object mode before packing."""
    uses = defaultdict(list)
    links = [{} for _ in mesh.polygons]
    for f in mesh.polygons:
        for side, i in enumerate(f.loop_indices):
            e = mesh.loops[i].edge_index
            if not mesh.edges[e].use_seam:
                uses[e].append((f.index,side))
    for pair in uses.values():
        if len(pair) == 2:
            (f,i),(g,j) = pair
            links[f][i], links[g][j] = (g,j), (f,i)
    seen = set()
    count = 0
    for start in range(len(links)):
        if start in seen:
            continue
        seen.add(start)
        chart = [start]
        for f in chart:
            for g,_ in links[f].values():
                if g not in seen:
                    seen.add(g)
                    chart.append(g)
        if len(chart) < 2 or any(mesh.polygons[f].loop_total != 4 for f in chart):
            continue
        cells = _grid(chart,links)
        if cells and _straighten(mesh,cells):
            count += 1
    return count
