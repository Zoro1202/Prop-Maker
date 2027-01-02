"""Blender UV0 unwrapping. Authored cuts are stored on the editable mesh."""
from collections import defaultdict
from html import escape

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from strip_uv import straighten


def _prism_cuts(mesh):
    """Find a closed belt of rectangular sides, including chamfered box sides."""
    points = [v.co for v in mesh.vertices]
    # Blender stores float32 positions. Subtracting two translated vertices
    # can lose appreciable precision relative to a millimetre-wide chamfer.
    tolerance = 1e-6*max((p.length for p in points), default=0.)
    across = defaultdict(list)
    for face in mesh.polygons:
        if face.loop_total != 4:
            continue
        a,b,c,d = (points[i] for i in face.vertices)
        u,v = b-a,d-a
        if (u-(c-d)).length > tolerance or abs(u.dot(v)) > tolerance*(u.length+v.length):
            continue
        edges = [mesh.loops[i].edge_index for i in face.loop_indices]
        for i,e in enumerate(edges):
            across[e].append((edges[(i+2)%4], face.index, edges[i-1], edges[(i+1)%4]))

    def span(e):
        a,b = mesh.edges[e].vertices
        return points[b]-points[a]

    def underside(e):
        a,b = mesh.edges[e].vertices
        centre = points[a]+points[b]
        return centre.z, centre.y, centre.x

    # A box admits three directions. Wrap it along its longest dimension.
    for start in sorted(across, key=lambda e: span(e).length, reverse=True):
        if start not in across:
            continue
        rails, sides, rims = [], set(), set()
        edge = start
        while edge in across:
            links = across.pop(edge)
            if len(links) != 2:
                break
            rails.append(edge)
            edge, face, a, b = next(link for link in links if link[1] not in sides)
            sides.add(face)
            rims.update((a,b))
        if edge != start or len(rails) < 3:
            continue
        # Reject partial belts on stepped or more complex bodies.
        axis = span(start).normalized()
        if any(abs(f.normal.dot(axis)) < .5 for f in mesh.polygons if f.index not in sides):
            continue
        # A very long strip (e.g. all four walls of a cube) limits the
        # texel density of the entire atlas. Split it once on the far side.
        perimeter = sum(span(i).length for i in rims)/2
        opening = min(rails, key=underside)
        rims.add(opening)
        if perimeter > 2.5*span(start).length:
            rims.add(rails[(rails.index(opening)+len(rails)//2)%len(rails)])
        return rims


def _mark_defaults(mesh):
    """Fallback for simple primitives. Explicit seam paths always take precedence."""
    if any(e.use_seam for e in mesh.edges):
        return
    cuts = _prism_cuts(mesh)
    if cuts:
        for i in cuts:
            mesh.edges[i].use_seam = True
        return
    normals = defaultdict(list)
    for poly in mesh.polygons:
        for key in poly.edge_keys:
            normals[key].append(poly.normal.copy())
    for e in mesh.edges:
        a,b = normals[e.key]
        e.use_seam = a.dot(b) < .8
    if not any(e.use_seam for e in mesh.edges):
        raise ValueError(f"{mesh.name}: mark seams along the back and around the caps")


def check_intersections(mesh):
    """Reject intersections between triangles with no common index."""
    mesh.calc_loop_triangles()
    faces = [tuple(tri.vertices) for tri in mesh.loop_triangles]
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices],faces,all_triangles=True)
    for a,b in tree.overlap(tree):
        if a<b and set(faces[a]).isdisjoint(faces[b]):
            raise ValueError(f"{mesh.name}: self-intersection at triangles {a} and {b}")


def unfold(meshes, size):
    """Unwrap unique data blocks together. Only a temporary layer holds source UVs."""
    objects = []
    bpy.ops.object.select_all(action="DESELECT")
    for mesh in meshes:
        _mark_defaults(mesh)
        mesh.uv_layers.active.name = "Source"
        mesh.uv_layers.new(name="UVMap",do_init=False)
        mesh.uv_layers.active_index = 1
        obj = bpy.data.objects.new("UV_"+mesh.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.select_set(True)
        objects.append(obj)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.context.view_layer.update()
    margin = max(3, size//512)/size
    try:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.unwrap(method="CONFORMAL",fill_holes=True,correct_aspect=False,margin=.0001)
        bpy.ops.object.mode_set(mode="OBJECT")
        for mesh in meshes:
            straighten(mesh)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", scale=True, merge_overlap=False,
                                shape_method="CONCAVE", margin_method="ADD", margin=margin)
    finally:
        if bpy.context.mode == "EDIT_MESH":
            bpy.ops.object.mode_set(mode="OBJECT")
        for obj in objects:
            bpy.data.objects.remove(obj,do_unlink=True)
    for mesh in meshes:
        mesh.uv_layers.active_index = 1
        mesh.uv_layers.active.active_render = True
        mesh.update()
        mesh.calc_loop_triangles()


def coords(mesh, name):
    data = np.empty(2*len(mesh.loops),np.float32)
    mesh.uv_layers[name].data.foreach_get("uv", data)
    return data.reshape(-1,2)


def _cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def _intersects(p,q):
    # Strict separating-axis test. Adjacent triangles may share an edge or a point.
    for first,second in ((p,q),(q,p)):
        for i,a in enumerate(first):
            b = first[(i+1)%3]
            if max(_cross(a,b,x) for x in second) <= 1e-13:
                return False
    return True


def _islands(mesh, uv):
    # Inspect the actual UV coordinates, not just the seam flags.
    first, adjacent = {}, [[] for _ in mesh.polygons]
    seams = 0
    for f in mesh.polygons:
        loops = list(f.loop_indices)
        for i, index in enumerate(loops):
            e = mesh.loops[index].edge_index
            a,b = index,loops[(i+1)%len(loops)]
            if mesh.loops[a].vertex_index > mesh.loops[b].vertex_index:
                a,b = b,a
            if e not in first:
                first[e] = (f.index,a,b)
                continue
            other,c,d = first.pop(e)
            split = any(abs(float(uv[l,k])-float(uv[r,k]))>1e-6
                        for l,r in ((a,c),(b,d)) for k in (0,1))
            if split:
                mesh.edges[e].use_seam = True
                seams += 1
            else:
                adjacent[f.index].append(other)
                adjacent[other].append(f.index)
    if first:
        raise ValueError(f"{mesh.name}: open boundary after unwrap")
    seen = set()
    islands = 0
    for i in range(len(adjacent)):
        if i in seen:
            continue
        islands += 1
        seen.add(i)
        pending = [i]
        while pending:
            for k in adjacent[pending.pop()]:
                if k not in seen:
                    pending.append(k)
                    seen.add(k)
    return dict(seamEdges=seams, uvIslands=islands)


def inspect(meshes):
    """Reject folded, degenerate, overlapping and out-of-bounds UV triangles."""
    table, records, bad = {}, [], []
    for mesh in meshes:
        uv = coords(mesh,"UVMap")
        if not np.all(np.isfinite(uv)) or uv.min()<0 or uv.max()>1:
            raise ValueError(f"{mesh.name}: UV outside 0..1")
        table[mesh] = _islands(mesh,uv)
        area = 0.
        for tri in mesh.loop_triangles:
            pts = tuple(tuple(map(float,uv[i])) for i in tri.loops)
            label = (mesh.name,tri.polygon_index)
            signed = _cross(*pts)*.5
            if signed <= 1e-13:
                bad.append(("fold",label))
                continue
            area += signed
            x,y = zip(*pts)
            records.append((min(x),max(x),min(y),max(y),label,pts))
        table[mesh]["uvArea"] = round(area,7)
    active = []
    for left,right,bottom,top,label,pts in sorted(records):
        active = [r for r in active if r[0]>left]
        for end,y0,y1,other,q in active:
            if bottom<y1 and top>y0 and _intersects(pts,q):
                bad.append(("overlap",label,other))
        active.append((right,bottom,top,label,pts))
    if bad:
        raise ValueError(f"UV errors ({len(bad)}): {bad[:12]}")
    return table


def diagram(meshes, row, folder):
    """A scale-independent inspection sheet made from the actual primary UVs."""
    target = folder/"UV"
    target.mkdir(exist_ok=True)
    palette = ("#69cebb","#edbb67","#7baef2","#b09bec","#fa8a6c","#bbd776")
    height = 1190+34*((len(meshes)+2)//3)
    title = escape(row["id"])
    stats = f'{row["size"]} px · {row["uvIslands"]} islands · {row["uvArea"]:.1%} area'
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1104 {height}" '
           f'width="1104" height="{height}" font-family="system-ui, sans-serif">',
           f'<title>{title} UV0</title><rect width="100%" height="100%" fill="#111923"/>',
           f'<text x="40" y="58" font-size="29" font-weight="bold" fill="#f3f6fb">{title} / UV0</text>',
           f'<text x="1064" y="56" font-size="20" text-anchor="end" fill="#afc4d9">{stats}</text>',
           '<rect x="40" y="90" width="1024" height="1024" fill="#202e3d" stroke="#708299"/>']
    for i in range(1,8):
        svg.append(f'<path d="M{40+128*i} 90v1024 M40 {90+128*i}h1024" stroke="#304052"/>')
    for i,mesh in enumerate(meshes):
        color = palette[i%len(palette)]
        uv = coords(mesh,"UVMap")
        name = escape(mesh.name.removesuffix("_Geo"))
        polygons = []
        for f in mesh.polygons:
            verts = [f"{40+1024*u:.2f},{90+1024*(1-v):.2f}" for u,v in uv[list(f.loop_indices)]]
            polygons.append("M"+" ".join(verts)+"Z")
        d = " ".join(polygons)
        x,y = 40+(i%3)*345,1160+34*(i//3)
        svg.extend([f'<g><title>{name}</title><path d="{d}" fill="{color}" stroke="#101c29" '
                    'stroke-width=".58" stroke-linejoin="round"/>',
                    f'<rect x="{x}" y="{y-15}" width="16" height="16" rx="3" fill="{color}"/>',
                    f'<text x="{x+25}" y="{y}" font-size="18" fill="#e7f0f8">{name}</text></g>'])
    svg.append("</svg>")
    (target/(row["id"]+".svg")).write_text("\n".join(svg),encoding="utf-8")
